"""Defaults to inventory only. --execute removes this demo fleets/artifact versions.
Then review Terraform destroy separately to remove the remaining billable stack.
"""
import argparse,json,subprocess
p=argparse.ArgumentParser();p.add_argument('--execute',action='store_true');a=p.parse_args()
AWS=r'C:\Program Files\Amazon\AWSCLIV2\aws.exe'
ACCOUNT='692260005966'; BUCKET=f'deployshield-production-artifacts-{ACCOUNT}-ap-south-1'
def aws(*args):
 x=subprocess.run([AWS,*args,'--profile','deployshield','--region','ap-south-1','--output','json','--no-cli-pager'],capture_output=True,text=True,check=True)
 return json.loads(x.stdout) if x.stdout.strip() else {}
if aws('sts','get-caller-identity')['Account']!=ACCOUNT:raise SystemExit('Wrong account')
groups=[g for g in aws('autoscaling','describe-auto-scaling-groups')['AutoScalingGroups'] if any(t['Key']=='Project' and t['Value']=='deployshield' for t in g['Tags'])]
print('Demo fleets:',[g['AutoScalingGroupName'] for g in groups]);print('Artifact bucket:',BUCKET)
if not a.execute:print('DRY RUN. No deletions. Use --execute only AFTER the demo.');raise SystemExit()
aws('deploy','delete-deployment-group','--application-name','deployshield-production','--deployment-group-name','deployshield-production')
for g in groups:
 n=g['AutoScalingGroupName'];aws('autoscaling','update-auto-scaling-group','--auto-scaling-group-name',n,'--min-size','0','--desired-capacity','0');aws('autoscaling','delete-auto-scaling-group','--auto-scaling-group-name',n,'--force-delete')
while True:
 listing=aws('s3api','list-object-versions','--bucket',BUCKET,'--max-keys','1000','--no-paginate')
 items=[{'Key':v['Key'],'VersionId':v['VersionId']} for k in ['Versions','DeleteMarkers'] for v in listing.get(k,[])]
 if not items:break
 aws('s3api','delete-objects','--bucket',BUCKET,'--delete',json.dumps({'Objects':items,'Quiet':True}))
print('Fleets/artifacts removed. Review/run Terraform destroy NOW: ALB/NAT/EIP continue billing until deleted.')
