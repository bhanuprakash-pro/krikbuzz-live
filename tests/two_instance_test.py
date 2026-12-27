"""Start two instances sharing SQLite; optional real Redis via REDIS_URL environment."""
import asyncio,json,os,subprocess,sys,tempfile,time
from pathlib import Path
import httpx,websockets
from load_test import port,ROOT
async def main():
 with tempfile.TemporaryDirectory() as t:
  ports=[port(),port()];url=[f'http://127.0.0.1:{p}' for p in ports]
  env={**os.environ,'DB_PATH':str(Path(t)/'shared.db'),'BALL_INTERVAL':'3','SIMULATOR':'1','GEMINI_API_KEY':''}
  processes=[]
  try:
   for p in ports:
    processes.append(subprocess.Popen([sys.executable,'-m','uvicorn','app:app','--host','127.0.0.1','--port',str(p)],cwd=ROOT,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL))
   async with httpx.AsyncClient(timeout=5,trust_env=False) as h:
    for _ in range(100):
     try:
      responses=await asyncio.gather(*(h.get(u+'/api/health') for u in url))
      if all(r.status_code==200 for r in responses):break
     except Exception:pass
     await asyncio.sleep(.1)
    else:raise RuntimeError('Two instances failed to start')
    lanes=['demo','arena-2'];starts={mid:(await h.get(url[0]+f'/api/matches/{mid}/recent')).json()['state'].get('seq',0) for mid in lanes}
    async def fan(k):
     mid=lanes[(k//2)%2];start=starts[mid]
     async with websockets.connect(url[k%2].replace('http:','ws:')+f'/ws?matchId={mid}&since={start}',proxy=None) as w:
      seen=[]
      while len(seen)<3:
       b=json.loads(await asyncio.wait_for(w.recv(),12))
       if b['type']=='ball':
        assert b['matchId']==mid;seen.append((b['seq'],b['timestamp'],time.time()))
      return seen
    result=await asyncio.gather(*(fan(k) for k in range(50)))
    assert all([x[0] for x in s]==list(range(starts[lanes[(k//2)%2]]+1,starts[lanes[(k//2)%2]]+4)) for k,s in enumerate(result))
    assert all(s[2][1]-s[1][1]>=2.8 for s in result),'Double simulator tick'
    maxlag=max(x[2]-x[1] for s in result for x in s[1:])
    assert maxlag<1,maxlag
    status=(await h.get(url[1]+'/api/matches/demo/recent')).json()
    if env.get('REDIS_URL'):assert status['redis_enabled'],'Configured Redis did not connect'
    print(f"PASS: 50 clients split across 2 instances, two isolated simulator streams, max live latency {maxlag*1000:.1f} ms, Redis {'connected' if status['redis_enabled'] else 'not configured (SQLite event polling)'}")
  finally:
   for proc in processes:proc.terminate()
   for proc in processes:proc.wait(timeout=10)
if __name__=='__main__':asyncio.run(main())
