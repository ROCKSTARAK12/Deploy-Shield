#!/bin/bash
set -euo pipefail

# ==============================================================================
# DeployShield Automated Blue-Green Deployment Engine
# Uses AWS ALB weighted target groups, S3 immutable artifacts, and AWS SSM.
# Supports bidirectional deployment (Blue -> Green and Green -> Blue),
# strict pre-switch validation, and automatic post-switch rollback.
# ==============================================================================

log() {
  echo "[$(date -u '+%Y-%m-%dT%H:%M:%SZ')] $*"
}

fail() {
  echo "[$(date -u '+%Y-%m-%dT%H:%M:%SZ')] ERROR: $*" >&2
  exit 1
}

for cmd in aws jq curl node tar; do
  command -v "$cmd" >/dev/null 2>&1 || fail "Required command not found: $cmd"
done

AWS_REGION="${AWS_REGION:-ap-south-1}"
ARTIFACT_BUCKET="${ARTIFACT_BUCKET:?ARTIFACT_BUCKET is required}"
LISTENER_ARN="${LISTENER_ARN:?LISTENER_ARN is required}"
BLUE_TG_ARN="${BLUE_TG_ARN:?BLUE_TG_ARN is required}"
GREEN_TG_ARN="${GREEN_TG_ARN:?GREEN_TG_ARN is required}"
BLUE_ASG="${BLUE_ASG:?BLUE_ASG is required}"
GREEN_ASG="${GREEN_ASG:?GREEN_ASG is required}"
ALB_URL="${ALB_URL:?ALB_URL is required}"

GIT_COMMIT="${GIT_COMMIT:-$(git rev-parse --short HEAD)}"
FORCE_UNHEALTHY="${FORCE_UNHEALTHY:-false}"
SIMULATE_POST_SWITCH_FAILURE="${SIMULATE_POST_SWITCH_FAILURE:-false}"

EXPECTED_VERSION=$(node -e "const r = require('./release.json'); console.log(r.version);")
RELEASE_HEALTHY=$(node -e "const r = require('./release.json'); console.log(String(r.healthy));")

log "=========================================================="
log "DeployShield Blue-Green Deployment Starting"
log "Commit: ${GIT_COMMIT} | App Version: ${EXPECTED_VERSION} | release.json healthy=${RELEASE_HEALTHY}"
log "FORCE_UNHEALTHY=${FORCE_UNHEALTHY} | SIMULATE_POST_SWITCH_FAILURE=${SIMULATE_POST_SWITCH_FAILURE}"
log "=========================================================="

# ------------------------------------------------------------------------------
# 1. Read current ALB listener configuration & determine active/standby slots
# ------------------------------------------------------------------------------
LISTENER_JSON=$(aws elbv2 describe-listeners \
  --region "$AWS_REGION" \
  --listener-arns "$LISTENER_ARN" \
  --output json)

ORIGINAL_FORWARD_CONFIG=$(echo "$LISTENER_JSON" | jq -c '.Listeners[0].DefaultActions[0].ForwardConfig')
[ "$ORIGINAL_FORWARD_CONFIG" != "null" ] || fail "Listener forward configuration missing"

BLUE_WEIGHT=$(echo "$ORIGINAL_FORWARD_CONFIG" | jq -r --arg arn "$BLUE_TG_ARN" '.TargetGroups[] | select(.TargetGroupArn == $arn) | .Weight // 0')
GREEN_WEIGHT=$(echo "$ORIGINAL_FORWARD_CONFIG" | jq -r --arg arn "$GREEN_TG_ARN" '.TargetGroups[] | select(.TargetGroupArn == $arn) | .Weight // 0')

BLUE_WEIGHT="${BLUE_WEIGHT:-0}"
GREEN_WEIGHT="${GREEN_WEIGHT:-0}"

log "Current ALB listener weights -> Blue: ${BLUE_WEIGHT}, Green: ${GREEN_WEIGHT}"

if [ "$BLUE_WEIGHT" -ge "$GREEN_WEIGHT" ]; then
  ACTIVE_ENV="blue"
  ACTIVE_TG_ARN="$BLUE_TG_ARN"
  ACTIVE_ASG="$BLUE_ASG"
  TARGET_ENV="green"
  TARGET_TG_ARN="$GREEN_TG_ARN"
  TARGET_ASG="$GREEN_ASG"
else
  ACTIVE_ENV="green"
  ACTIVE_TG_ARN="$GREEN_TG_ARN"
  ACTIVE_ASG="$GREEN_ASG"
  TARGET_ENV="blue"
  TARGET_TG_ARN="$BLUE_TG_ARN"
  TARGET_ASG="$BLUE_ASG"
fi

log "Active environment: ${ACTIVE_ENV} (${ACTIVE_ASG})"
log "Standby target environment: ${TARGET_ENV} (${TARGET_ASG})"

# Verify active environment has at least one healthy target before deploying
ACTIVE_HEALTHY_COUNT=$(aws elbv2 describe-target-health \
  --region "$AWS_REGION" \
  --target-group-arn "$ACTIVE_TG_ARN" \
  --query "length(TargetHealthDescriptions[?TargetHealth.State=='healthy'])" \
  --output text)

log "Currently healthy targets in active (${ACTIVE_ENV}) TG: ${ACTIVE_HEALTHY_COUNT}"
if [ "${ACTIVE_HEALTHY_COUNT}" -lt 1 ]; then
  log "WARNING: Active environment has 0 healthy targets right now; rollback safety degraded."
fi

# ------------------------------------------------------------------------------
# 2. Retrieve standby Auto Scaling Group instances & check SSM connectivity
# ------------------------------------------------------------------------------
ASG_JSON=$(aws autoscaling describe-auto-scaling-groups \
  --region "$AWS_REGION" \
  --auto-scaling-group-names "$TARGET_ASG" \
  --output json)

DESIRED_CAPACITY=$(echo "$ASG_JSON" | jq -r '.AutoScalingGroups[0].DesiredCapacity')
TARGET_INSTANCE_IDS=$(echo "$ASG_JSON" | jq -r '[.AutoScalingGroups[0].Instances[] | select(.LifecycleState == "InService") | .InstanceId] | join(" ")')
INSTANCE_COUNT=$(echo "$TARGET_INSTANCE_IDS" | wc -w | tr -d ' ')

log "Standby ASG ${TARGET_ASG}: desired=${DESIRED_CAPACITY}, in-service=${INSTANCE_COUNT} (${TARGET_INSTANCE_IDS})"

[ "$INSTANCE_COUNT" -ge 1 ] || fail "No InService EC2 instances found in standby ASG ${TARGET_ASG}"
if [ "$INSTANCE_COUNT" -lt "$DESIRED_CAPACITY" ]; then
  fail "Standby ASG ${TARGET_ASG} has fewer InService instances (${INSTANCE_COUNT}) than DesiredCapacity (${DESIRED_CAPACITY})"
fi

SSM_INFO=$(aws ssm describe-instance-information --region "$AWS_REGION" --output json)
for iid in $TARGET_INSTANCE_IDS; do
  PING_STATUS=$(echo "$SSM_INFO" | jq -r --arg id "$iid" '.InstanceInformationList[] | select(.InstanceId == $id) | .PingStatus // "Missing"')
  log "SSM connectivity check: ${iid} -> ${PING_STATUS}"
  [ "$PING_STATUS" = "Online" ] || fail "Instance ${iid} is not Online in AWS SSM (status=${PING_STATUS})"
done

# ------------------------------------------------------------------------------
# 3. Package & upload immutable commit-based artifact to Amazon S3
# ------------------------------------------------------------------------------
TIMESTAMP=$(date -u '+%Y%m%d%H%M%S')
S3_KEY="${S3_KEY:-releases/${GIT_COMMIT}/deployshield-${TARGET_ENV}-${GIT_COMMIT}-${TIMESTAMP}.tar.gz}"

if [ -n "${LOCAL_ARTIFACT_PATH:-}" ] && [ -f "${LOCAL_ARTIFACT_PATH}" ]; then
  ARTIFACT_FILE="${LOCAL_ARTIFACT_PATH}"
  log "Using pre-built artifact: ${ARTIFACT_FILE}"
else
  TMP_WORK=$(mktemp -d)
  trap 'rm -rf "$TMP_WORK"' EXIT
  ARTIFACT_FILE="${TMP_WORK}/deployshield-${GIT_COMMIT}.tar.gz"
  sed -i 's/\r$//' scripts/*.sh
  tar -czf "$ARTIFACT_FILE" app scripts package.json package-lock.json release.json
  log "Built immutable deployment archive: ${ARTIFACT_FILE}"
fi

log "Uploading artifact to s3://${ARTIFACT_BUCKET}/${S3_KEY}"
aws s3 cp "$ARTIFACT_FILE" "s3://${ARTIFACT_BUCKET}/${S3_KEY}" --region "$AWS_REGION" --only-show-errors

# ------------------------------------------------------------------------------
# 4. Deploy artifact to every standby EC2 instance via AWS SSM Run Command
# ------------------------------------------------------------------------------
read -r -d '' REMOTE_SCRIPT <<EOF || true
set -euo pipefail

rm -rf /opt/deployshield/app-release.new
mkdir -p /opt/deployshield/app-release.new

aws s3 cp "s3://${ARTIFACT_BUCKET}/${S3_KEY}" /tmp/deployshield-release.tar.gz --region "${AWS_REGION}" --only-show-errors
tar -xzf /tmp/deployshield-release.tar.gz -C /opt/deployshield/app-release.new
rm -f /tmp/deployshield-release.tar.gz

cd /opt/deployshield/app-release.new
npm ci --omit=dev --no-audit --no-fund

# Atomic release directory swap to avoid stale files from previous versions
rm -rf /opt/deployshield/app-release.prev
if [ -d /opt/deployshield/app-release ]; then
  mv /opt/deployshield/app-release /opt/deployshield/app-release.prev
fi
mv /opt/deployshield/app-release.new /opt/deployshield/app-release
rm -rf /opt/deployshield/app-release.prev
chown -R ec2-user:ec2-user /opt/deployshield/app-release

# Refresh EC2 metadata via IMDSv2
IMDS_TOKEN=\$(curl -fsS -X PUT "http://169.254.169.254/latest/api/token" -H "X-aws-ec2-metadata-token-ttl-seconds: 21600")
INSTANCE_ID=\$(curl -fsS -H "X-aws-ec2-metadata-token: \$IMDS_TOKEN" "http://169.254.169.254/latest/meta-data/instance-id")
AWS_AZ=\$(curl -fsS -H "X-aws-ec2-metadata-token: \$IMDS_TOKEN" "http://169.254.169.254/latest/meta-data/placement/availability-zone")

cat > /etc/deployshield.env <<ENVFILE
INSTANCE_ID=\${INSTANCE_ID}
AWS_AZ=\${AWS_AZ}
AWS_REGION=${AWS_REGION}
GIT_COMMIT=${GIT_COMMIT}
DEPLOY_ENV=${TARGET_ENV}
FORCE_UNHEALTHY=${FORCE_UNHEALTHY}
ENVFILE

cd /opt/deployshield/app-release
bash scripts/start_server.sh
bash scripts/validate_service.sh

VERSION_JSON=\$(curl -fsS --max-time 5 http://127.0.0.1:3000/version)
echo "Localhost /version response: \${VERSION_JSON}"

node -e '
  const data = JSON.parse(process.argv[1]);
  if (data.release === "bootstrap") throw new Error("Bootstrap placeholder detected");
  if (data.version !== process.argv[2]) throw new Error("Version mismatch: " + data.version + " != " + process.argv[2]);
  if (data.release !== process.argv[3]) throw new Error("Environment mismatch: " + data.release + " != " + process.argv[3]);
  if (data.commit !== process.argv[4]) throw new Error("Commit mismatch: " + data.commit + " != " + process.argv[4]);
' "\$VERSION_JSON" "${EXPECTED_VERSION}" "${TARGET_ENV}" "${GIT_COMMIT}"

INFO_JSON=\$(curl -fsS --max-time 5 http://127.0.0.1:3000/api/info)
echo "Localhost /api/info response: \${INFO_JSON}"
EOF

PARAMS_JSON=$(jq -n --arg cmd "$REMOTE_SCRIPT" '{commands: [$cmd]}')

log "Dispatching SSM deployment command to standby instances: ${TARGET_INSTANCE_IDS}"
COMMAND_ID=$(aws ssm send-command \
  --region "$AWS_REGION" \
  --instance-ids $TARGET_INSTANCE_IDS \
  --document-name "AWS-RunShellScript" \
  --comment "DeployShield ${TARGET_ENV} release ${EXPECTED_VERSION} (${GIT_COMMIT})" \
  --timeout-seconds 300 \
  --parameters "$PARAMS_JSON" \
  --query "Command.CommandId" \
  --output text)

log "SSM Command ID: ${COMMAND_ID}"

# Wait for every target instance to finish
SSM_FAILED=0
MAX_SSM_POLLS=90
for iid in $TARGET_INSTANCE_IDS; do
  POLL=0
  STATUS="Pending"
  while [ "$POLL" -lt "$MAX_SSM_POLLS" ]; do
    INV_JSON=$(aws ssm get-command-invocation \
      --region "$AWS_REGION" \
      --command-id "$COMMAND_ID" \
      --instance-id "$iid" \
      --output json 2>/dev/null || echo '{"Status":"Pending"}')
    STATUS=$(echo "$INV_JSON" | jq -r '.Status')
    case "$STATUS" in
      Success|Failed|Cancelled|TimedOut|DeliveryTimedOut)
        break
        ;;
      *)
        sleep 3
        POLL=$((POLL + 1))
        ;;
    esac
  done

  log "--- SSM Output for ${iid} (Status: ${STATUS}) ---"
  echo "$INV_JSON" | jq -r '.StandardOutputContent // ""'
  ERR_OUT=$(echo "$INV_JSON" | jq -r '.StandardErrorContent // ""')
  if [ -n "$ERR_OUT" ]; then
    echo "STDERR (${iid}):"
    echo "$ERR_OUT"
  fi

  if [ "$STATUS" != "Success" ]; then
    SSM_FAILED=1
  fi
done

if [ "$SSM_FAILED" -ne 0 ]; then
  fail "Pre-switch standby deployment/validation failed on one or more instances. ALB traffic NOT switched; production (${ACTIVE_ENV}) remains intact."
fi

# ------------------------------------------------------------------------------
# 5. Confirm all standby ALB targets report healthy
# ------------------------------------------------------------------------------
log "Waiting for all standby targets in ${TARGET_ENV} TG to report healthy..."
ALL_HEALTHY=0
for attempt in $(seq 1 24); do
  TG_HEALTH=$(aws elbv2 describe-target-health \
    --region "$AWS_REGION" \
    --target-group-arn "$TARGET_TG_ARN" \
    --output json)

  HEALTHY_LIST=$(echo "$TG_HEALTH" | jq -r '[.TargetHealthDescriptions[] | select(.TargetHealth.State == "healthy") | .Target.Id] | join(" ")')
  MISSING=0
  for iid in $TARGET_INSTANCE_IDS; do
    if ! echo " $HEALTHY_LIST " | grep -q " $iid "; then
      MISSING=1
    fi
  done

  if [ "$MISSING" -eq 0 ]; then
    ALL_HEALTHY=1
    log "All standby targets healthy in ${TARGET_ENV} TG: ${HEALTHY_LIST}"
    break
  fi

  SUMMARY=$(echo "$TG_HEALTH" | jq -r '[.TargetHealthDescriptions[] | "\(.Target.Id)=\(.TargetHealth.State)"] | join(", ")')
  log "ALB target health check attempt ${attempt}/24: ${SUMMARY}"
  sleep 5
done

if [ "$ALL_HEALTHY" -ne 1 ]; then
  fail "Standby targets in ${TARGET_ENV} did not all become healthy in ALB within timeout. Traffic NOT switched."
fi

# ------------------------------------------------------------------------------
# 6. Switch ALB listener traffic (100% -> TARGET_ENV, 0% -> ACTIVE_ENV)
# ------------------------------------------------------------------------------
rollback_listener() {
  local reason="$1"
  log "!!! POST-SWITCH VALIDATION FAILED: ${reason} !!!"
  log "Initiating automatic rollback to original listener configuration (${ACTIVE_ENV})..."

  local rollback_action
  rollback_action=$(jq -n --argjson fc "$ORIGINAL_FORWARD_CONFIG" '[{Type: "forward", ForwardConfig: $fc}]')

  aws elbv2 modify-listener \
    --region "$AWS_REGION" \
    --listener-arn "$LISTENER_ARN" \
    --default-actions "$rollback_action" >/dev/null

  log "Original listener weights restored. Verifying public endpoint recovery..."
  for r_try in $(seq 1 12); do
    sleep 5
    if PUB_VER=$(curl -fsS --max-time 5 "${ALB_URL}/version" 2>/dev/null) && \
       curl -fsS --max-time 5 "${ALB_URL}/health" >/dev/null 2>&1; then
      PUB_ENV=$(echo "$PUB_VER" | jq -r '.release')
      if [ "$PUB_ENV" = "$ACTIVE_ENV" ]; then
        log "ROLLBACK VERIFIED: Public traffic restored to ${ACTIVE_ENV} -> ${PUB_VER}"
        exit 1
      fi
      log "Rollback verification attempt ${r_try}/12: still observing ${PUB_ENV}, waiting for ALB propagation..."
    else
      log "Rollback verification attempt ${r_try}/12: waiting for healthy response..."
    fi
  done

  fail "Rollback listener modify succeeded, but public verification did not confirm ${ACTIVE_ENV} within timeout."
}

NEW_ACTIONS=$(jq -n \
  --arg target_arn "$TARGET_TG_ARN" \
  --arg active_arn "$ACTIVE_TG_ARN" \
  '[{
    Type: "forward",
    ForwardConfig: {
      TargetGroups: [
        {TargetGroupArn: $target_arn, Weight: 100},
        {TargetGroupArn: $active_arn, Weight: 0}
      ],
      TargetGroupStickinessConfig: {Enabled: false}
    }
  }]')

log "Switching ALB production traffic: ${ACTIVE_ENV} (100 -> 0) | ${TARGET_ENV} (0 -> 100)"
aws elbv2 modify-listener \
  --region "$AWS_REGION" \
  --listener-arn "$LISTENER_ARN" \
  --default-actions "$NEW_ACTIONS" >/dev/null

# ------------------------------------------------------------------------------
# 7. Post-switch public validation (with automatic rollback on failure)
# ------------------------------------------------------------------------------
if [ "$SIMULATE_POST_SWITCH_FAILURE" = "true" ]; then
  sleep 5
  rollback_listener "Controlled post-switch fault injection enabled (SIMULATE_POST_SWITCH_FAILURE=true)"
fi

POST_OK=0
for p_try in $(seq 1 15); do
  sleep 4
  HEALTH_CODE=$(curl -s -o /dev/null -w "%{http_code}" --max-time 5 "${ALB_URL}/health" || echo "000")
  HOME_CODE=$(curl -s -o /dev/null -w "%{http_code}" --max-time 5 "${ALB_URL}/" || echo "000")
  VER_BODY=$(curl -fsS --max-time 5 "${ALB_URL}/version" 2>/dev/null || echo "{}")

  OBS_VER=$(echo "$VER_BODY" | jq -r '.version // ""')
  OBS_ENV=$(echo "$VER_BODY" | jq -r '.release // ""')
  OBS_SHA=$(echo "$VER_BODY" | jq -r '.commit // ""')

  log "Post-switch check ${p_try}/15: /health=${HEALTH_CODE}, /=${HOME_CODE}, version=${OBS_VER}, env=${OBS_ENV}, commit=${OBS_SHA}"

  if [ "$HEALTH_CODE" = "200" ] && [ "$HOME_CODE" = "200" ] && \
     [ "$OBS_VER" = "$EXPECTED_VERSION" ] && [ "$OBS_ENV" = "$TARGET_ENV" ] && [ "$OBS_SHA" = "$GIT_COMMIT" ]; then
    POST_OK=1
    break
  fi
done

if [ "$POST_OK" -ne 1 ]; then
  rollback_listener "Public ALB validation failed to confirm version=${EXPECTED_VERSION}, env=${TARGET_ENV}, commit=${GIT_COMMIT}"
fi

# Save latest verified release pointer for this environment in S3
POINTER_JSON=$(jq -n \
  --arg key "$S3_KEY" \
  --arg env "$TARGET_ENV" \
  --arg ver "$EXPECTED_VERSION" \
  --arg sha "$GIT_COMMIT" \
  --arg ts "$(date -u '+%Y-%m-%dT%H:%M:%SZ')" \
  '{s3Key: $key, environment: $env, version: $ver, commit: $sha, deployedAt: $ts}')

echo "$POINTER_JSON" | aws s3 cp - "s3://${ARTIFACT_BUCKET}/releases/latest-${TARGET_ENV}.json" --region "$AWS_REGION" --only-show-errors

log "=========================================================="
log "DEPLOYMENT SUCCEEDED"
log "Traffic Transition: ${ACTIVE_ENV} (100% -> 0%) => ${TARGET_ENV} (0% -> 100%)"
log "Live Version: ${EXPECTED_VERSION} | Commit: ${GIT_COMMIT}"
log "S3 Artifact: s3://${ARTIFACT_BUCKET}/${S3_KEY}"
log "=========================================================="
