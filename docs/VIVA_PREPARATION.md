# DeployShield Viva Preparation Guide (55 Questions & Answers)

Each question includes:
- **Hinglish Explanation**: Simple intuition you can revise quickly.
- **Formal English Answer**: Clear, confident answer to speak during the viva.

---

## Section 1: DevOps & CI/CD Fundamentals

### 1. What is DevOps?
- **Hinglish:** DevOps ek culture aur engineering practice hai jo Development aur Operations teams ko saath laati hai taaki software fast, reliable aur automated tarike se release ho sake.
- **Formal Answer:** DevOps is a set of practices, automation tools, and cultural collaboration between software development and IT operations teams that shortens the software development lifecycle while delivering reliable, tested releases continuously.

### 2. What is CI/CD?
- **Hinglish:** CI matlab har code push par automated build aur test chalna; CD matlab us tested build ko automatically staging ya production tak deploy karna.
- **Formal Answer:** Continuous Integration (CI) automates building, testing, and auditing code changes whenever developers push to a repository. Continuous Delivery/Deployment (CD) automates packaging and safely promoting verified artifacts to target environments.

### 3. Difference between Continuous Delivery and Continuous Deployment?
- **Hinglish:** Continuous Delivery mein deployment ke liye ek manual approval step hota hai, jabki Continuous Deployment mein saare tests pass hone par bina manual approval ke live deploy ho jaata hai.
- **Formal Answer:** In Continuous Delivery, artifacts are validated and ready to release at any time, typically awaiting a manual approval gate. In Continuous Deployment, every change that passes automated checks is automatically deployed to production—which is what our `main` branch push trigger does.

### 4. What is Blue-Green Deployment?
- **Hinglish:** Do identical environments (Blue aur Green) hote hain. Ek live traffic handle karta hai aur doosra standby rehta hai. Naya version standby par deploy aur test karke load balancer ka traffic instantaneously switch kar diya jaata hai.
- **Formal Answer:** Blue-Green deployment is a release strategy that runs two identical production-grade environments—Blue (active) and Green (standby). A new release is deployed and verified on the inactive environment before the Load Balancer routes live traffic to it, enabling near-zero downtime and instant rollback.

### 5. Compare Blue-Green, Canary, and Rolling deployments.
- **Hinglish:** Rolling mein ek-ek karke same servers update hote hain; Canary mein pehle 5–10% users ko naya version milta hai; Blue-Green mein poora standby fleet alag ready hota hai aur 100% traffic cleanly switch hota hai.
- **Formal Answer:** Rolling deployment updates instances in-place incrementally, saving infrastructure cost but making rollback slower. Canary deployment shifts a small percentage of traffic first to limit blast radius. Blue-Green deployment maintains a full parallel fleet, offering isolated pre-switch validation and immediate single-step ALB rollback.

### 6. Why did you choose Blue-Green over In-Place Rolling for DeployShield?
- **Hinglish:** E-commerce site mein checkout break nahi hona chahiye aur agar bug aaye toh 5 second mein purane healthy fleet par wapas aana zaroori hai. Blue-Green mein purana fleet untouched rehta hai.
- **Formal Answer:** For an e-commerce application, leaving the previous production fleet intact allows immediate traffic restoration if post-switch validation fails, without waiting to re-install an older package across active servers.

---

## Section 2: Infrastructure as Code & Terraform

### 7. What is Infrastructure as Code (IaC)?
- **Hinglish:** Manual AWS console clicks ki jagah code files mein servers, VPC, ALB define karna taaki setup repeatable aur version-controlled ho.
- **Formal Answer:** IaC is the practice of provisioning and managing cloud infrastructure using declarative configuration files rather than manual console actions, ensuring reproducibility, auditability, and version control.

### 8. Why Terraform instead of AWS CloudFormation?
- **Hinglish:** Terraform multi-cloud hai, HCL syntax clean hai, aur `terraform plan` apply karne se pehle exact diff dikha deta hai.
- **Formal Answer:** Terraform uses declarative HCL syntax, supports multiple cloud providers, and provides an explicit execution plan (`terraform plan`) before modifying live infrastructure.

### 9. What is Terraform State (`terraform.tfstate`) and why must it never be committed to Git?
- **Hinglish:** `terraform.tfstate` mein real AWS resource IDs aur metadata track hota hai. Isse Git mein commit nahi karte kyunki usmein sensitive metadata ho sakta hai aur team conflicts hote hain.
- **Formal Answer:** Terraform state maps configuration files to real AWS resource IDs and attributes. It is excluded via `.gitignore` because it may contain sensitive resource details and must be managed outside source code (or in an encrypted remote backend like S3 in multi-engineer teams).

### 10. Why does `aws_lb_listener.http` use `lifecycle { ignore_changes = [default_action] }`?
- **Hinglish:** Kyunki deployment ke time GitHub Actions/deploy.sh ALB weights ko Blue↔Green switch karta hai. Agar `ignore_changes` na ho toh agla `terraform apply` weights ko wapas default Blue 100 par reset kar dega!
- **Formal Answer:** Because `scripts/deploy.sh` dynamically switches ALB target group weights during Blue-Green deployments, `ignore_changes = [default_action]` prevents Terraform from reverting live production routing back to its initial Blue-100/Green-0 definition on subsequent applies.

### 11. How do you prevent accidental deletion or surprise changes in Terraform?
- **Hinglish:** Hamesha `terraform validate` aur `terraform plan` inspect karke hi `apply` karte hain.
- **Formal Answer:** We run `terraform validate` and review the `terraform plan` output (saving explicit plan files) before running `terraform apply` so no unexpected replacements or deletions occur.

---

## Section 3: AWS Networking & Security Architecture

### 12. Explain your VPC and subnet design.
- **Hinglish:** Ek VPC (`10.0.0.0/16`) hai 2 Availability Zones (`ap-south-1a`, `ap-south-1b`) mein: 2 public subnets (ALB aur NAT Gateway ke liye) aur 2 private subnets (4 EC2 instances ke liye).
- **Formal Answer:** The VPC (`10.0.0.0/16`) spans two Availability Zones (`ap-south-1a`, `ap-south-1b`) with two public subnets hosting the ALB and NAT Gateway, and two private subnets hosting the Blue and Green EC2 fleets.

### 13. Why are EC2 instances placed in private subnets?
- **Hinglish:** Taaki internet se koi direct EC2 par attack ya SSH na kar sake. Sirf public ALB hi port 3000 par EC2 se baat kar sakta hai.
- **Formal Answer:** Placing EC2 instances in private subnets without public IP addresses eliminates direct internet exposure. Inbound traffic enters strictly through the ALB on port 3000.

### 14. Why is a NAT Gateway required if EC2 instances are private?
- **Hinglish:** Private EC2 instances ko outbound internet chahiye `npm ci` packages download karne, Amazon S3 se artifact lane, aur AWS SSM endpoints se connect hone ke liye—bina kisi ko inbound access diye.
- **Formal Answer:** The NAT Gateway allows private EC2 instances to initiate outbound HTTPS (port 443) connections for SSM agent registration, S3 artifact downloads, and `npm` package installation while blocking unsolicited inbound internet traffic.

### 15. How do your Security Groups enforce least privilege?
- **Hinglish:** ALB SG port 80 public se leta hai aur sirf App SG ke port 3000 ko bhejta hai. App SG sirf ALB SG se port 3000 accept karta hai aur outbound sirf HTTPS (443) allow karta hai.
- **Formal Answer:** `deployshield-alb-sg` accepts HTTP (80) from `0.0.0.0/0` and forwards port 3000 exclusively to `deployshield-app-sg`. `deployshield-app-sg` allows port 3000 ingress solely from `deployshield-alb-sg` and restricts egress to TCP 443.

### 16. How do you manage EC2 instances without SSH keys or bastion hosts?
- **Hinglish:** AWS Systems Manager (SSM) agent aur EC2 IAM role (`AmazonSSMManagedInstanceCore`) ke through outbound HTTPS connection se remote commands chalate hain.
- **Formal Answer:** Instances use the `AmazonSSMManagedInstanceCore` IAM policy and the SSM Agent, allowing AWS SSM Run Command to execute deployment scripts securely without opening port 22 or maintaining SSH keys.

### 17. What is IMDSv2 and why did you enforce it?
- **Hinglish:** Instance Metadata Service v2 session-token based metadata access deta hai (`http_tokens = "required"`), jo SSRF attacks se bachata hai. Hum isse instance ID aur AZ dynamically fetch karte hain.
- **Formal Answer:** IMDSv2 requires a short-lived `PUT` session token (`X-aws-ec2-metadata-token`) before reading EC2 metadata, mitigating SSRF vulnerabilities. Our deployment script uses IMDSv2 to dynamically populate `INSTANCE_ID` and `AWS_AZ`.

### 18. Why did Helmet originally break CSS/JS loading over HTTP, and how did you fix it?
- **Hinglish:** Helmet default `upgrade-insecure-requests` header bhejta tha jisse browser HTTP ALB par CSS/JS ko HTTPS par upgrade karne ki koshish karta aur fail hota tha. Humne demo ALB ke liye `upgradeInsecureRequests: null` aur `strictTransportSecurity: false` set kiya.
- **Formal Answer:** Helmet's default CSP includes `upgrade-insecure-requests`, causing browsers on an HTTP-only ALB to attempt HTTPS asset fetches that time out. We disabled `upgradeInsecureRequests` and HSTS for the HTTP demonstration while preserving `nosniff` and other Helmet protections, and documented that real production requires HTTPS/ACM.

### 19. How is the S3 artifact bucket secured?
- **Hinglish:** Bucket completely private hai (`BlockPublicAcls`, `BlockPublicPolicy`, `IgnorePublicAcls`, `RestrictPublicBuckets`), AES-256 server-side encryption enabled hai, aur versioning on hai.
- **Formal Answer:** `deployshield-artifacts-855203299893` enforces all four S3 Public Access Block settings, AES-256 server-side encryption, and bucket versioning, accessible only to IAM roles with scoped permissions.

---

## Section 4: Compute, ALB & High Availability

### 20. Explain the role of Auto Scaling Groups (Blue and Green) in this project.
- **Hinglish:** Blue ASG aur Green ASG dono 2-2 `t3.micro` instances across 2 AZs maintain karte hain (`desired_capacity = 2`). Agar ek instance fail ho toh ASG naya launch karta hai. Note: dynamic CPU scaling policies abhi configured nahi hain.
- **Formal Answer:** Each environment has a dedicated ASG maintaining 2 `t3.micro` instances across `ap-south-1a` and `ap-south-1b` (`min=2, max=4, desired=2`) for multi-AZ high availability and automatic unhealthy instance replacement. Dynamic load-based scaling policies are not configured in this demo scope.

### 21. How does the Application Load Balancer route traffic in Blue-Green mode?
- **Hinglish:** Port 80 listener ke `ForwardConfig` mein Blue TG aur Green TG dono attached hain weights ke saath (`100` aur `0`). `modify-listener` call se weights swap karte hi traffic shift ho jaata hai.
- **Formal Answer:** The HTTP listener uses a multi-target-group `forward` action assigning weights `100` and `0` to the active and standby target groups, switched atomically via `aws elbv2 modify-listener`.

### 22. What is Target Group Health Check vs Application `/health` endpoint?
- **Hinglish:** ALB periodically `/health` hit karta hai; 2 consecutive HTTP 200 milne par target `healthy` hota hai. Hamara deploy script pehle EC2 localhost par `/health` check karta hai aur phir ALB target health confirm karta hai.
- **Formal Answer:** The ALB probes `/health` (port 3000, HTTP 200 matcher, threshold 2) to mark targets healthy. During deployment, `scripts/deploy.sh` validates `/health` locally first and then waits for ALB `DescribeTargetHealth` to report every standby instance `healthy` before switching traffic.

### 23. Why do we check `deregistration_delay` when rolling an active fleet?
- **Hinglish:** Target deregister karne par ALB 30 seconds tak existing requests finish hone deta hai (`draining` state). Isse active customer requests drop nahi hote.
- **Formal Answer:** Target groups have `deregistration_delay = 30`, allowing in-flight requests to drain gracefully before an instance is restarted during in-place rolling maintenance (as used in our Phase D baseline rollout).

### 24. How is High Availability achieved even if one Availability Zone fails?
- **Hinglish:** Dono Blue aur Green ASGs mein 1 instance `ap-south-1a` mein aur 1 `ap-south-1b` mein hai, aur ALB bhi dono public subnets mein spread hai.
- **Formal Answer:** Both the ALB and each ASG span two Availability Zones (`ap-south-1a` and `ap-south-1b`), so an AZ impairment leaves healthy capacity serving requests in the surviving AZ.

---

## Section 5: GitHub Actions, OIDC & Project-Specific Decisions

### 25. Why was AWS CodeDeploy replaced with GitHub Actions + S3 + SSM?
- **Hinglish:** Hamare AWS Free account plan par `codedeploy:CreateDeployment` / CodeDeploy service `SubscriptionRequiredException` de rahi thi bina paid upgrade ke. Isliye humne paid upgrade kiye bina genuine Blue-Green pipeline GitHub Actions OIDC + S3 + SSM + ALB se banayi.
- **Formal Answer:** AWS CodeDeploy returned `SubscriptionRequiredException` on this AWS Free account plan. Rather than upgrading the account or abandoning Blue-Green deployment, we implemented an equivalent, transparent Blue-Green engine using GitHub Actions, OIDC, S3 artifacts, AWS SSM Run Command, and ALB listener weight switching.

### 26. What are `buildspec.yml` and `appspec.yml` doing in the repo then?
- **Hinglish:** Woh initial AWS-native CodeBuild/CodeDeploy design ke time ke files hain, reference ke liye rakhe hain, par active pipeline unhe execute nahi karta.
- **Formal Answer:** They are retained from the initial AWS-native CodeBuild/CodeDeploy architecture attempt and are not executed by the active GitHub Actions + SSM deployment workflow.

### 27. What is GitHub OIDC and why is it safer than AWS Access Keys in GitHub Secrets?
- **Hinglish:** OIDC se GitHub temporary short-lived STS tokens leta hai `AssumeRoleWithWebIdentity` se—koi permanent `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` GitHub Secrets mein store nahi karna padta.
- **Formal Answer:** GitHub OpenID Connect issues a signed short-lived JWT per workflow run (`id-token: write`), which AWS STS exchanges for temporary credentials via `AssumeRoleWithWebIdentity`. No long-lived IAM user keys exist in GitHub Secrets.

### 28. What special OIDC `sub` issue did you encounter and solve in this repo?
- **Hinglish:** GitHub ne naye repos par `use_immutable_subject: true` on kiya hai, toh `sub` claim mein owner aur repo ki numeric IDs (`ROCKSTARAK12@180742723/Deploy-Shield@1494355546`) aati hain. Humne Terraform mein trust policy update karke exact immutable `sub` allow kiya.
- **Formal Answer:** GitHub enabled `use_immutable_subject` on this repository, emitting `repo:ROCKSTARAK12@180742723/Deploy-Shield@1494355546:ref:refs/heads/main`. We verified this via the GitHub API and updated `infrastructure/github-oidc.tf` to trust that exact `main`-branch subject claim.

### 29. How did you restrict GitHub Actions SSM permissions?
- **Hinglish:** `ssm:SendCommand` ko split karke EC2 instances par condition lagayi ki sirf `Project = deployshield` tag wale instances par hi command bhej sake.
- **Formal Answer:** In `github-oidc.tf`, the `ssm:SendCommand` EC2 instance statement enforces `Condition: StringEquals: { "ssm:resourceTag/Project": "deployshield" }`.

### 30. How does `concurrency` in `.github/workflows/deploy.yml` protect deployments?
- **Hinglish:** `group: deployshield-production-deployment` aur `cancel-in-progress: false` ensure karta hai ki do deployments ek saath run hokar ALB weights ko corrupt na karein.
- **Formal Answer:** Concurrency grouping queues overlapping pushes to `main` instead of running simultaneous deployments or cancelling an active traffic transition mid-flight.

---

## Section 6: Deployment Engine (`scripts/deploy.sh`) & Rollback

### 31. How does `scripts/deploy.sh` know whether to deploy to Blue or Green?
- **Hinglish:** Hardcoded nahi hai! Script live ALB listener query karke dekhti hai kiska weight zyada hai (`100`). Jo `0` par hota hai, wahi target banta hai—isliye Blue→Green aur Green→Blue dono kaam karte hain.
- **Formal Answer:** It calls `aws elbv2 describe-listeners`, compares current weights, selects the higher-weight slot as `ACTIVE_ENV`, and targets the opposite standby slot (`TARGET_ENV`), supporting full bidirectional deployment.

### 32. How do you avoid stale files or broken dependencies on EC2 during deployments?
- **Hinglish:** Naya tarball `/opt/deployshield/app-release.new` mein extract hota hai, `npm ci --omit=dev` chalta hai, aur phir atomic directory swap se purana `.prev` delete ho jaata hai.
- **Formal Answer:** Releases extract into a clean staging directory (`app-release.new`), install deterministic dependencies via `npm ci --omit=dev`, atomically swap `/opt/deployshield/app-release`, and delete the previous directory so obsolete files never persist.

### 33. Why do you remove `/etc/systemd/system/deployshield.service.d` in `start_server.sh`?
- **Hinglish:** Taaki purane manual drop-in conf files (`metadata.conf`) naye `/etc/deployshield.env` values (`GIT_COMMIT`, `DEPLOY_ENV`) ko override na karein.
- **Formal Answer:** Removing legacy systemd drop-ins ensures `/etc/deployshield.env` is the single authoritative source of runtime metadata (`INSTANCE_ID`, `AWS_AZ`, `GIT_COMMIT`, `DEPLOY_ENV`) on every release.

### 34. How do you ensure a `bootstrap.js` placeholder isn't mistaken for a real app release?
- **Hinglish:** Script sirf `/health` HTTP 200 nahi dekhta, woh `/version` check karke verify karta hai ki `release !== "bootstrap"` aur `version`, `DEPLOY_ENV`, aur `GIT_COMMIT` exact match karte hain.
- **Formal Answer:** `deploy.sh` validates `/version` JSON via Node.js, explicitly rejecting `release === "bootstrap"` and asserting exact matches for `version`, `release` (`TARGET_ENV`), and `commit` (`GIT_COMMIT`).

### 35. What happens if one of the two standby EC2 instances fails health validation?
- **Hinglish:** `SSM_FAILED` flag set hota hai aur `deploy.sh` ALB listener touch karne se pehle hi exit 1 kar deta hai. Partial deployment kabhi promote nahi hota.
- **Formal Answer:** `deploy.sh` polls SSM invocation status for every standby instance. Any failure aborts before `modify-listener` is called, preventing partial or unhealthy promotion.

### 36. Distinguish between Pre-Switch Failure Rejection and Post-Switch Rollback.
- **Hinglish:** Pre-switch rejection mein standby 503 deta hai toh traffic kabhi switch hi nahi hota (Scenario 1). Post-switch rollback mein traffic switch hone ke baad public validation fail hoti hai toh ALB ko turant purane weights par wapas mod diya jaata hai (Scenario 2).
- **Formal Answer:** Pre-switch rejection blocks unhealthy code (`HTTP 503`) on standby before any customer traffic shifts. Post-switch rollback restores `ORIGINAL_FORWARD_CONFIG` on the ALB listener when public verification fails after cutover.

### 37. Why did `deploy.sh` retry public `/version` 3 times right after `modify-listener`?
- **Hinglish:** Kyunki ALB weight change propagate hone mein kuch seconds lagte hain, pehle 1–2 checks purane slot par ja sakte hain. Bounded retries (15 × 4s) false rollback se bachate hain.
- **Formal Answer:** ALB routing updates experience brief propagation latency (observed ~8–12s in our runs). Bounded polling retries prevent false-positive rollbacks during normal ALB propagation.

### 38. Is your rollback triggered by CloudWatch alarms or pipeline validation?
- **Hinglish:** Pipeline post-switch validation (`scripts/deploy.sh`) se automatically trigger hota hai; CloudWatch alarms monitoring aur alerting ke liye hain (false claim nahi karna ki CloudWatch Lambda rollback trigger karta hai).
- **Formal Answer:** Automatic rollback is driven by pipeline post-switch validation inside `scripts/deploy.sh`. CloudWatch alarms monitor production error rates and latency independently.

---

## Section 7: ShopShield Application, Node.js, Testing & Load Testing

### 39. Why is feature availability decoupled from deployment environment (`blue`/`green`)?
- **Hinglish:** Kyunki jab `v2.0.0` Blue par deploy hoga (Green se Blue transition), toh `SAVE10` coupon band nahi hona chahiye! Isliye feature flags `release.json` ke `version` / `features.coupon` par depend karte hain, `DEPLOY_ENV` par nahi.
- **Formal Answer:** Blue and Green are interchangeable slots. Binding features to `release.json` (`features.coupon` / semantic version) rather than `DEPLOY_ENV === "green"` ensures `v2.0.0` features work identically on both Blue and Green.

### 40. How does the shopping cart persist when traffic switches from Blue to Green?
- **Hinglish:** Cart aur applied coupon browser ke `localStorage` (`shopshield-cart`, `shopshield-coupon`) mein stored hain, isliye server slot badalne par bhi customer ka bag khali nahi hota.
- **Formal Answer:** Cart items and coupon state are persisted client-side in `localStorage`, keeping customer sessions intact across Blue-Green server cutovers without requiring a shared session database.

### 41. Why did you disable `x-powered-by` and use `helmet` in Express?
- **Hinglish:** `x-powered-by` chhupata hai ki backend Express par chal raha hai; Helmet security headers (`X-Content-Type-Options: nosniff`, CSP, frameguard) add karta hai.
- **Formal Answer:** Disabling `x-powered-by` reduces server fingerprinting, and Helmet sets standard defensive HTTP response headers such as `X-Content-Type-Options: nosniff` and Content-Security-Policy.

### 42. Why is `Cache-Control: no-store` set on `/health`, `/version`, and `/api/info`?
- **Hinglish:** Taaki browser ya koi proxy purana release metadata cache na kare aur Blue-Green switch turant dikhe.
- **Formal Answer:** Setting `Cache-Control: no-store` guarantees clients, health probes, and the monitoring dashboard always receive live instance and release metadata.

### 43. How do Jest and Supertest test your Express app without starting a real port?
- **Hinglish:** `server.js` mein `if (require.main === module)` check hai, toh tests `app` object import karke Supertest se in-memory HTTP assertions karte hain.
- **Formal Answer:** `app/server.js` exports `app` and only calls `app.listen` when executed directly. Supertest issues simulated requests against the Express app instance directly in-process.

### 44. What does `npm audit --omit=dev --audit-level=high` check in CI?
- **Hinglish:** Yeh sirf production dependencies (`express`, `helmet`, `dotenv`) mein high ya critical CVEs check karta hai; dev-only packages ko production failure se alag rakhta hai.
- **Formal Answer:** It scans production runtime dependencies for known high or critical security vulnerabilities while excluding devDependencies (like Jest), blocking vulnerable builds before packaging.

### 45. Why did you use `systemd` on EC2 for running Node.js?
- **Hinglish:** `systemd` OS-level process manager hai jo crash hone par auto-restart (`Restart=always`) karta hai aur boot par service start karta hai.
- **Formal Answer:** `systemd` supervises the Node.js process as a daemon, automatically restarts it on unexpected exits (`RestartSec=5`), and integrates cleanly with `/etc/deployshield.env`.

### 46. What did your `k6` load tests actually measure?
- **Hinglish:** Baseline (8 VUs, 20s) mein 1,200 requests 0% failure ke saath; aur live Green→Blue V2 transition (25 VUs, 95s) mein **17,970 requests**, **0 failed (0.00%)**, avg latency **32.21 ms**, p95 **40.94 ms**, aur **1,417 V1 → 2,177 V2** responses!
- **Formal Answer:** Under our 25-VU, 95-second live transition test, `k6` sent 17,970 HTTP requests with 0 failures (`0.00%`), `32.21 ms` average latency, `40.94 ms` p95 latency, and observed 1,417 Green V1 responses transition cleanly to 2,177 Blue V2 responses.

### 47. Can you claim "zero downtime under all possible internet conditions"?
- **Hinglish:** Nahi! Hum sirf measured evidence ke basis par bolte hain ki hamare 95-second 25-VU test window mein zero failed requests record hui.
- **Formal Answer:** No—we state specifically that zero failed requests were measured across the 17,970 requests during our 95-second synthetic transition test, rather than making an unverified universal claim.

---

## Section 8: CloudWatch, Limitations & Future Improvements

### 48. What metrics and alarms exist in your `DeployShield-Production` CloudWatch dashboard?
- **Hinglish:** ALB `RequestCount`, `HTTPCode_Target_5XX_Count`, `HTTPCode_ELB_5XX_Count`, `TargetResponseTime` (avg & p95), Blue vs Green `HealthyHostCount`, aur EC2 ASG `CPUUtilization` + 2 alarms (Target 5XX > 5 aur latency > 1s).
- **Formal Answer:** The dashboard tracks ALB request count, 5XX errors, average/p95 latency, Blue and Green healthy host counts, and ASG CPU utilization, paired with two CloudWatch metric alarms for elevated 5XX errors and high response latency.

### 49. What happens if an Auto Scaling Group terminates and launches a fresh EC2 instance?
- **Hinglish:** Currently `user-data.sh` naye instance par `bootstrap.js` start karta hai. Although `deploy.sh` S3 mein `latest-blue.json` / `latest-green.json` pointer save karta hai, Launch Template ke `user-data.sh` ko modify karke auto-restore hook karna hamari known limitation / future improvement hai (existing running infrastructure ko risky rebuild se bachane ke liye untouched rakha gaya).
- **Formal Answer:** Currently, the Launch Template's `user-data.sh` starts `bootstrap.js` on newly launched instances; restoring the active slot's latest S3 release (`latest-<env>.json`) automatically at boot is documented as a known limitation and planned improvement, as modifying the Launch Template was avoided to keep running fleets undisturbed.

### 50. Why did the browser console show a Cross-Origin-Opener-Policy notice on the live ALB?
- **Hinglish:** Kyunki demo ALB HTTP (port 80) par chal raha hai bina HTTPS domain/certificate ke, toh Chromium COOP header ko non-HTTPS origin par ignore karne ka notice deta hai.
- **Formal Answer:** Browsers treat plain HTTP origins (except `localhost`) as non-secure contexts and ignore `Cross-Origin-Opener-Policy`. Enabling HTTPS with an ACM certificate on an ALB port 443 listener resolves this in production.

### 51. Does this project have a database? Why or why not?
- **Hinglish:** Nahi, unnecessary RDS cost bachane ke liye product catalogue static aur cart `localStorage` par hai. Production mein DynamoDB ya RDS Multi-AZ use hoga.
- **Formal Answer:** No database is provisioned to stay within AWS Free account credits and focus on stateless Blue-Green deployment mechanics; a real production store would use Amazon RDS or DynamoDB with backward-compatible schema migrations.

### 52. What are the biggest cost-consuming AWS resources in your setup?
- **Hinglish:** NAT Gateway (`nat-0a8cf87eb3e9e8f2f`), ALB (`deployshield-alb`), aur 4 `t3.micro` EC2 instances.
- **Formal Answer:** The NAT Gateway, Application Load Balancer, and four running `t3.micro` instances account for nearly all ongoing hourly credit usage, so `docs/CLEANUP_GUIDE.md` provides a post-viva `terraform destroy` procedure.

### 53. Why did `monitor.html` label the Blue/Green count as "Browser-observed samples"?
- **Hinglish:** Kyunki browser client-side polling sirf apne observed responses ginta hai—use actual ALB configured listener weights (`100` vs `0`) nahi samajhna chahiye.
- **Formal Answer:** The client browser only observes responses returned to its own polling requests, which can differ from configured ALB weights during DNS/keep-alive reuse or cutover windows, so it is explicitly labeled as browser-observed samples.

### 54. How would you upgrade DeployShield to HTTPS in a real production environment?
- **Hinglish:** Custom domain (Route 53) + AWS Certificate Manager (ACM) SSL certificate + ALB Port 443 HTTPS listener (aur Port 80 -> 443 redirect) + Helmet mein `upgradeInsecureRequests` aur HSTS wapas enable karna.
- **Formal Answer:** Register a domain in Route 53, provision an ACM TLS certificate, add an HTTPS:443 listener on the ALB with HTTP:80-to-443 redirection, and re-enable Helmet HSTS and CSP `upgrade-insecure-requests`.

### 55. What other improvements would you add next for enterprise production?
- **Hinglish:** Auto-restore in `user-data.sh` from `latest-<env>.json`, Canary weighted steps (`10% -> 50% -> 100%`), automated rollback webhook triggered by CloudWatch Alarms, WAF on ALB, aur Terraform remote S3 state backend with locking.
- **Formal Answer:** Key next steps include boot-time release restoration from S3 pointers in `user-data.sh`, staged weighted canary shifting, AWS WAF on the ALB, remote Terraform state in S3, and EventBridge/Lambda-driven rollback tied to CloudWatch alarms.
