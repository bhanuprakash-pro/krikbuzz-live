"""Optional Node-based DOM harness. No graphical browser required."""
import json,random,tempfile,subprocess,shutil,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine import TEAMS,new_match,deliver
from analytics import estimate,summarize,tournament
if not shutil.which('node'):raise SystemExit('Install Node.js to run optional frontend harness.')
r=random.Random(44);m=new_match(1,r);fixture={'teams':TEAMS,'initial':m,'balls':[]}
for seq,d in enumerate(['0','1','4','6','bowled','WD','NB'],1):
 m,b,_=deliver(m,r,d);m['seq']=b['seq']=seq;m['analytics']=estimate(m);m['analysis_summary']=summarize(m);fixture['balls'].append(b)
fixture['tournament']=tournament([m],m['match_no'])
with tempfile.TemporaryDirectory() as p:
 f=Path(p)/'fixture.json';f.write_text(json.dumps(fixture))
 subprocess.run(['node',str(Path(__file__).with_suffix('.js')),str(f)],check=True)
