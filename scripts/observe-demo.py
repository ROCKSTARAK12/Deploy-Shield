"""Sample public health/version for up to 60 seconds; no AWS mutations."""
import json,time,urllib.request,datetime,argparse
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--seconds',type=int,default=60);a=p.parse_args()
if not 1<=a.seconds<=60:raise SystemExit('seconds must be 1..60')
base='http://deployshield-demo-977253469.ap-south-1.elb.amazonaws.com'
rows=[];end=time.monotonic()+a.seconds
while time.monotonic()<end:
 row={'time':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 try:
  with urllib.request.urlopen(base+'/health',timeout=5) as response:row['health_status']=response.status
  with urllib.request.urlopen(base+'/version',timeout=5) as response:row['version']=json.load(response)
 except Exception as e:row['error']=str(e)
 rows.append(row);time.sleep(3)
out=Path(__file__).resolve().parents[1]/'demo-artifacts'/'availability-samples.json'
old=json.loads(out.read_text()) if out.exists() else []
out.write_text(json.dumps(old+rows,indent=2))
print(json.dumps({'samples':len(rows),'errors':sum('error' in x for x in rows),'versions':list({str(x.get('version')) for x in rows}),'evidence':str(out)},indent=2))
