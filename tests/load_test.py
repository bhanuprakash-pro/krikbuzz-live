"""Actual 50-client fanout + disconnect/replay test on a fresh temporary server.
Optional: --url http://127.0.0.1:8000 to test a running server.
"""
import argparse,asyncio,json,os,subprocess,sys,tempfile,time,socket
from pathlib import Path
import httpx,websockets
ROOT=Path(__file__).resolve().parents[1]
def port():
 with socket.socket() as s:s.bind(('127.0.0.1',0));return s.getsockname()[1]
async def exercise(url,n,rounds):
 wsurl=url.replace('https://','wss://').replace('http://','ws://')
 async with httpx.AsyncClient(base_url=url,timeout=15,trust_env=False) as h:
  for _ in range(100):
   try:
    if (await h.get('/api/health')).status_code==200:break
   except Exception:pass
   await asyncio.sleep(.1)
  else:raise RuntimeError('Server did not start')
  lanes=['demo','arena-2']; starts={mid:(await h.get(f'/api/matches/{mid}/recent')).json()['state'].get('seq',0) for mid in lanes}
  async def client(k):
   mid=lanes[k%2];start=starts[mid]
   async with websockets.connect(f'{wsurl}/ws?matchId={mid}&since={start}',max_size=2**22,proxy=None) as ws:
    data=[]
    while len(data)<rounds:
     e=json.loads(await asyncio.wait_for(ws.recv(),12))
     if e['type']=='ball':
      assert e['matchId']==mid;data.append((e['seq'],max(0,time.time()-e['timestamp'])))
    return data
  results=await asyncio.gather(*(client(k) for k in range(n)))
  assert all([s for s,_ in a]==list(range(starts[lanes[k%2]]+1,starts[lanes[k%2]]+rounds+1)) for k,a in enumerate(results)), 'Missing or unordered delivery'
  # First event may have been replayed because clients took time to establish; use later events for live latency.
  lat=[l for a in results for _,l in a[1:]]
  assert max(lat)<1,(max(lat),'live delivery over 1s')
  await asyncio.sleep(6.4)
  recovered_count=0
  for mid in lanes:
   last=starts[mid]+rounds
   expected=(await h.get(f'/api/matches/{mid}/balls',params={'since':last})).json()['balls']
   assert len(expected)>=2
   async with websockets.connect(f'{wsurl}/ws?matchId={mid}&since={last}',max_size=2**22,proxy=None) as ws:
    recovered=[]
    while len(recovered)<len(expected):
     event=json.loads(await asyncio.wait_for(ws.recv(),5))
     if event['type']=='ball':
      assert event['matchId']==mid;recovered.append(event['seq'])
    assert recovered==[b['seq'] for b in expected]
    recovered_count+=len(recovered)
  print(f'PASS: {n} simultaneous WebSocket clients across two channels, {rounds} ordered balls/client, {len(lat)} live observations, max live latency {max(lat)*1000:.1f} ms; recovered {recovered_count} missed balls in order.')
async def main():
 p=argparse.ArgumentParser();p.add_argument('--url');p.add_argument('--clients',type=int,default=50);p.add_argument('--rounds',type=int,default=4);a=p.parse_args()
 if a.url:return await exercise(a.url,a.clients,a.rounds)
 with tempfile.TemporaryDirectory() as t:
  prt=port();env={**os.environ,'DB_PATH':str(Path(t)/'load.db'),'BALL_INTERVAL':'3','SIMULATOR':'1','GEMINI_API_KEY':'','REDIS_URL':''}
  with open(Path(t)/'server.log','w+') as log:
   proc=subprocess.Popen([sys.executable,'-m','uvicorn','app:app','--host','127.0.0.1','--port',str(prt)],cwd=ROOT,env=env,stdout=log,stderr=log)
   try:await exercise(f'http://127.0.0.1:{prt}',a.clients,a.rounds)
   except Exception:log.seek(0);print(log.read());raise
   finally:proc.terminate();proc.wait(timeout=10)
if __name__=='__main__':asyncio.run(main())
