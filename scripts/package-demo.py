"""Package ONLY allowlisted source files; never credentials, state or node_modules."""
import argparse, json, subprocess, zipfile
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('--color',choices=['blue','green'],default='blue')
p.add_argument('--version',default='1.0.0')
p.add_argument('--unhealthy',action='store_true')
p.add_argument('--fail-after-traffic',action='store_true')
a=p.parse_args()
root=Path(__file__).resolve().parents[1]
out=root/'demo-artifacts'; out.mkdir(exist_ok=True)
filename=out/('post-traffic-failure.zip' if a.fail_after_traffic else ('unhealthy.zip' if a.unhealthy else a.color+'.zip'))
files=[root/n for n in ['package.json','package-lock.json','appspec.yml','buildspec.yml','scripts/write-build-metadata.js']]
files+=list((root/'app').rglob('*'))+list((root/'scripts/deploy').rglob('*.sh'))
commit=subprocess.check_output(['git','rev-parse','--short','HEAD'],cwd=root,text=True).strip()
with zipfile.ZipFile(filename,'w',zipfile.ZIP_DEFLATED) as z:
 for f in files:
  if f.is_file(): z.writestr(f.relative_to(root).as_posix(), f.read_bytes().replace(bytes([13,10]),bytes([10])))
 z.writestr('release.json',json.dumps({'version':a.version,'release':a.color,'healthy':not a.unhealthy,'commit':commit,'failAfterTraffic':a.fail_after_traffic},indent=2))
print(filename)
