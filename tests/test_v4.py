import unittest,random,sqlite3,tempfile,os,time,subprocess,sys
from pathlib import Path
from unittest.mock import patch
import test_api
import app as server
from engine import new_match,deliver,invariant,max_balls,prediction_slot
from v4 import bowler_cap,impact
class FormatTests(unittest.TestCase):
 def test_full_formats(self):
  for f in ('T20','ODI','TEST'):
   r=random.Random(37);m=new_match(1,r,{'format':f,'pitch':'Green','weather':'Clear'})
   for k in range(4000):
    m,b,_=deliver(m,r);invariant(m)
    t=b['telemetry'];self.assertTrue(0<=t['line']<=1);self.assertTrue(0<=t['length']<=1)
    if m['status']=='completed':break
   self.assertEqual(m['status'],'completed',f)
   regular=[i for i in m['innings'] if not i.get('super_over')]
   self.assertTrue(all(i['format']==f for i in regular))
   if f=='TEST':self.assertIn(len(regular),(3,4));self.assertTrue(all(not i['super_over'] for i in m['innings']))
   else:self.assertEqual(len(regular),2)
 def test_rain_and_odi_cap(self):
  m=new_match(1,random.Random(8),{'format':'ODI','weather':'Rain'});r=random.Random(10)
  for _ in range(30):m,b,_=deliver(m,r,'0')
  self.assertEqual(m['rain']['revised_overs'],40);self.assertEqual(max_balls(m['innings'][0]),240)
  self.assertIn('Rain',m['break_reason']);self.assertEqual(bowler_cap(m['innings'][0]),48)
  for _ in range(210):m,b,_=deliver(m,r,'0');invariant(m)
  self.assertTrue(m['innings'][0]['ended'])
  m,b,_=deliver(m,r,'1');self.assertEqual(m['innings'][1]['ball_limit'],240);self.assertEqual(m['status'],'completed')
 def test_test_four_innings_and_no_free_hit(self):
  r=random.Random(13);m=new_match(1,r,{'format':'TEST'})
  m,b,_=deliver(m,r,'NB');self.assertFalse(m['innings'][0]['free_hit'])
  m,b,_=deliver(m,r,'W');self.assertTrue(b['wicket'])
  # First side has no-ball runs, second and third score zero; fourth chases the aggregate.
  for _ in range(9):m,b,_=deliver(m,r,'W')
  for _ in range(10):m,b,_=deliver(m,r,'W')
  for _ in range(10):m,b,_=deliver(m,r,'W')
  target=m['innings'][0]['runs']+1
  m,b,_=deliver(m,r,'1')
  while m['status']!='completed':m,b,_=deliver(m,r,'1');invariant(m)
  self.assertEqual(len(m['innings']),4);self.assertEqual(m['innings'][3]['target'],target)
 def test_drs_decisions(self):
  r=random.Random(42);m=new_match(1,r);seen=set()
  for _ in range(1500):
   m,b,_=deliver(m,r);invariant(m)
   if b.get('review'):
    decision=b['review']['decision'];seen.add(decision)
    self.assertEqual(b['wicket'],decision.startswith('Upheld'))
   if len(seen)==2:break
  self.assertEqual(len(seen),2)
 def test_custom_lineup_and_ratings(self):
  r=random.Random(3);from engine import TEAMS
  xi=list(reversed(TEAMS['IND']['players']));m=new_match(1,r,{'teams':['IND','AUS'],'lineups':{'IND':xi},'ratings':{xi[0]:{'batting':90}}})
  self.assertEqual(m['lineups']['IND'],xi)
  if m['innings'][0]['batting']=='IND':self.assertEqual(m['innings'][0]['striker'],xi[0])
  else:self.assertEqual(list(m['innings'][0]['bowlers']),xi)
 def test_odi_full_overs_cap(self):
  r=random.Random(15);m=new_match(1,r,{'format':'ODI'})
  for _ in range(300):m,b,_=deliver(m,r,'0');invariant(m)
  self.assertTrue(m['innings'][0]['ended']);self.assertEqual(max_balls(m['innings'][0]),300)
  self.assertTrue(all(b['balls']<=60 for b in m['innings'][0]['bowlers'].values()))
 def test_test_innings_win(self):
  r=random.Random(17);m=new_match(1,r,{'format':'TEST'})
  for _ in range(10):m,b,_=deliver(m,r,'W')
  m,b,_=deliver(m,r,'4')
  for _ in range(10):m,b,_=deliver(m,r,'W')
  for _ in range(10):m,b,_=deliver(m,r,'W')
  self.assertEqual(m['status'],'completed');self.assertIn('innings',m['result'])
 def test_test_time_limit_draw(self):
  r=random.Random(17);m=new_match(1,r,{'format':'TEST'})
  # Cap each innings at six legal balls to force a time-limited fourth innings.
  m['innings'][0]['ball_limit']=6
  for _ in range(6):m,b,_=deliver(m,r,'1')
  for number in (2,3,4):
   m,b,_=deliver(m,r,'0');m['innings'][-1]['ball_limit']=6
   for _ in range(5):m,b,_=deliver(m,r,'0')
  self.assertEqual(m['status'],'completed');self.assertIn('drawn',m['result'])
class V4APITests(unittest.TestCase):
 setUp=test_api.APITests.setUp
 tearDown=test_api.APITests.tearDown
 def ball(self,d='0'):
  with patch.object(server,'deliver',side_effect=lambda m,**kw:deliver(m,forced=d,**kw)):
   r=self.c.post(self.path+'/simulate',headers=self.a);self.assertEqual(r.status_code,200,r.text);return r.json()
 def test_v4_static_and_telemetry(self):
  for path in ['/', '/v4-ui.js','/sw.js']:
   self.assertEqual(self.c.get(path).status_code,200)
  b=self.ball('4');self.assertIn('telemetry',b)
  r=self.c.get('/api/v4/insights').json();self.assertEqual(r['deliveries'][0]['seq'],b['seq']);self.assertTrue(r['synthetic'])
  h=self.c.get('/api/v4/head-to-head',params={'batter':b['batter'],'bowler':b['bowler']}).json();self.assertEqual(h['runs'],4);self.assertEqual(h['fours'],1)
  self.assertEqual(self.c.get('/api/v4/rain-estimate?score=150&first_overs=20&chase_overs=15').json()['target'],113)
  self.assertTrue(self.c.get('/api/v4/report?kind=preview&match_no=2').json()['lines'])
  self.assertTrue(self.c.get('/api/v4/report?kind=report').json()['lines'])
  self.assertEqual(self.c.get('/api/v4/rain-estimate?score=150&first_overs=20&chase_overs=30').status_code,422)
 def test_control_roles(self):
  d={'paused':True,'interval':.5}
  self.assertEqual(self.c.post('/api/v4/admin/control',json=d,headers=self.h).status_code,403)
  self.assertEqual(self.c.post('/api/v4/admin/control',json=d,headers=self.a).status_code,200)
  self.assertEqual(self.c.get('/api/v4/control').json()['paused'],1)
  self.assertTrue(self.ball()['state']['simulation']['paused'])
 def test_queue_transition_and_validation(self):
  d={'teams':['ENG','NZ'],'format':'ODI','pitch':'Dry','weather':'Rain','tournament_name':'V4 test'}
  self.assertEqual(self.c.post('/api/v4/admin/queue',json=d,headers=self.h).status_code,403)
  self.assertEqual(self.c.post('/api/v4/admin/queue',json={**d,'teams':['NZ','NZ']},headers=self.a).status_code,422)
  self.assertEqual(self.c.post('/api/v4/admin/queue',json=d,headers=self.a).status_code,200)
  self.assertEqual(self.c.get('/api/matches').json()['upcoming'][0]['format'],'ODI')
  for _ in range(10):self.ball('bowled')
  self.ball('1')
  b=self.ball();self.assertEqual(b['state']['format'],'ODI');self.assertEqual(b['state']['teams'],['ENG','NZ'])
  self.assertEqual(self.c.get('/api/v4/admin/queue',headers=self.a).json()['queue'],[])
 def test_tournament_queue(self):
  d={'teams':['IND','AUS','NZ'],'format':'T20','tournament_name':'Challenge'}
  r=self.c.post('/api/v4/admin/series',json=d,headers=self.a);self.assertEqual(r.json()['scheduled'],3)
  self.assertEqual(self.c.get('/api/v4/series?name=Challenge').json()['queued'],3)
  q=self.c.get('/api/v4/admin/queue',headers=self.a).json()['queue']
  self.assertEqual(self.c.delete('/api/v4/admin/queue/'+str(q[0]['id']),headers=self.a).status_code,200)
 def test_fan_features(self):
  self.assertEqual(self.c.post('/api/v4/favourites',json={'teams':['IND'],'players':['Virat Kohli']},headers=self.h).status_code,200)
  self.assertEqual(self.c.get('/api/v4/favourites',headers=self.h).json()['teams'],['IND'])
  m=self.c.get('/api/v4/poll').json();t=list(m['votes'])[0]
  self.assertEqual(self.c.post('/api/v4/poll',json={'team':t},headers=self.h).json()['votes'][t],1)
  self.assertEqual(self.c.post('/api/v4/poll',json={'team':t},headers=self.h).json()['votes'][t],1)
  f=self.c.get('/api/v4/fantasy',headers=self.h).json()['next']
  pool=server.TEAMS[f['teams'][0]]['players'][:3]
  d={'match_no':f['match_no'],'players':pool,'captain':pool[0]}
  self.assertEqual(self.c.post('/api/v4/fantasy',json=d,headers=self.h).status_code,200)
  self.assertEqual(self.c.get('/api/v4/fantasy',headers=self.h).json()['records'][0]['status'],'Pending')
  self.assertEqual(self.c.post('/api/v4/admin/queue',json={'teams':['AUS','NZ']},headers=self.a).status_code,409)
 def test_telugu_and_backup(self):
  b=self.ball('4')
  reply=self.c.post(self.path+'/ask',json={'question':'స్కోర్ ఎంత?','language':'te'}).json()
  self.assertIn('4/0',reply['answer']);self.assertIn('ఓవర్లు',reply['answer'])
  self.assertEqual(self.c.get('/api/v4/admin/backup',headers=self.h).status_code,403)
  backup=self.c.get('/api/v4/admin/backup',headers=self.a)
  self.assertEqual(backup.status_code,200)
  path=Path(self.tmp.name)/'copy.db';path.write_bytes(backup.content)
  with sqlite3.connect(path) as c:self.assertEqual(c.execute('PRAGMA integrity_check').fetchone()[0],'ok')
  dst=Path(self.tmp.name)/'restored.db';r=subprocess.run([sys.executable,str(Path(server.__file__).parent/'restore_backup.py'),str(path),'--target',str(dst),'--confirm-stopped'],capture_output=True,text=True)
  self.assertEqual(r.returncode,0,r.stderr)
  with sqlite3.connect(dst) as c:self.assertEqual(c.execute('SELECT COUNT(*) FROM balls').fetchone()[0],1)
 def test_delivery_index_wickets(self):
  b=self.ball('run out');h=self.c.get('/api/v4/head-to-head',params={'batter':b['batter'],'bowler':b['bowler']}).json()
  self.assertEqual(h['dismissals'],0)
if __name__=='__main__':unittest.main()
