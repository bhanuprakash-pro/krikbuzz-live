import random,unittest
from unittest.mock import patch
import test_api
from test_api import server
from engine import new_match,deliver

class MultiTests(unittest.TestCase):
 setUp=test_api.APITests.setUp
 tearDown=test_api.APITests.tearDown
 def ball(self,mid,d):
  with patch.object(server,'deliver',side_effect=lambda m,**kw:deliver(m,forced=d,**kw)):
   r=self.c.post(f'/api/matches/{mid}/simulate',headers=self.a)
  self.assertEqual(r.status_code,200,r.text);return r.json()
 def recent(self,mid):return self.c.get(f'/api/matches/{mid}/recent').json()['state']
 def test_channel_isolation_and_replay(self):
  rows=self.c.get('/api/v41/live').json()['matches'];self.assertEqual([r['id'] for r in rows],['demo','arena-2'])
  self.assertEqual(len(self.c.get('/api/matches').json()['matches']),2)
  self.assertEqual(self.recent('arena-2')['format'],'ODI')
  with self.c.websocket_connect('/ws?matchId=demo&since=0') as a,self.c.websocket_connect('/ws?matchId=arena-2&since=0') as b:
   a1=self.ball('demo','4');b1=self.ball('arena-2','6')
   self.assertEqual((a.receive_json()['matchId'],b.receive_json()['matchId']),('demo','arena-2'))
   self.assertEqual((a1['seq'],b1['seq']),(1,1))
   self.ball('arena-2','1');self.assertEqual(b.receive_json()['seq'],2)
   self.ball('demo','0');self.assertEqual(a.receive_json()['seq'],2)
  self.assertEqual(self.recent('demo')['innings'][0]['runs'],4)
  self.assertEqual(self.recent('arena-2')['innings'][0]['runs'],7)
  with self.c.websocket_connect('/ws?matchId=arena-2&since=1') as b:self.assertEqual(b.receive_json()['seq'],2)
  self.assertIn('7 runs',self.c.post('/api/matches/arena-2/ask',json={'question':'Who is top scorer?'}).json()['answer'])
 def test_fan_and_controls_isolate(self):
  for mid in ('demo','arena-2'):
   self.assertEqual(self.c.post(f'/api/matches/{mid}/predictions',headers=self.h,json={'innings':1,'over':1,'bucket':'0-5'}).status_code,200)
  self.assertEqual(self.c.post('/api/matches/arena-2/chat',headers=self.h,json={'text':'Second match is fun'}).status_code,200)
  self.assertFalse(self.c.get('/api/matches/demo/chat').json()['messages'])
  for _ in range(6):self.ball('arena-2','0')
  profile=self.c.get('/api/v41/profile',headers=self.h).json()
  self.assertEqual(profile['points'],10);self.assertEqual(profile['settled'],1)
  self.assertIn('Multi-match fan',profile['achievements'])
  self.assertEqual(self.c.post('/api/v4/admin/control?matchId=arena-2',headers=self.a,json={'paused':True,'interval':1}).status_code,200)
  self.assertTrue(self.c.get('/api/v4/control?matchId=arena-2').json()['paused'])
  self.assertFalse(self.c.get('/api/v4/control').json()['paused'])
 def test_search_pdf_records(self):
  self.ball('arena-2','6')
  r=self.c.get('/api/v41/scorecard/arena-2/1.pdf');self.assertEqual(r.status_code,200);self.assertTrue(r.content.startswith(b'%PDF'))
  self.assertIn('application/pdf',r.headers['content-type'])
  self.assertEqual(self.c.get('/api/v41/archive/arena-2/1').json()['match']['id'],'arena-2')
  self.assertTrue(self.c.get('/api/v41/search?q=South%20Africa').json()['results'])
  self.assertEqual(len(self.c.get('/api/v41/records').json()['rankings']),10)
  self.assertEqual(len(self.c.get('/api/v41/fantasy-suggestion?matchId=arena-2').json()['players']),3)
  self.assertEqual(self.c.get('/api/v41/player-form',params={'name':'Rohit Sharma'}).status_code,200)
 def test_knockout_entire_tournament(self):
  mid='arena-2';q='?matchId='+mid
  r=self.c.post('/api/v4/admin/series'+q,headers=self.a,json={'teams':['SA','PAK','SL','AFG'],'format':'T20','tournament_name':'International Cup','knockout':True})
  self.assertEqual(r.status_code,200,r.text);self.assertEqual(r.json()['scheduled'],6)
  def finish():
   m=self.recent(mid)
   if m['status']=='completed':self.ball(mid,'bowled');m=self.recent(mid)
   for _ in range(25):
    if m['status']=='completed':return
    i=m['innings'][-1];d='bowled' if i['number']==1 and not i['ended'] else '1'
    m=self.ball(mid,d)['state']
   self.fail('Fixture did not complete')
  for _ in range(10):finish()
  b=self.c.get('/api/v41/brackets'+q).json()['brackets'][0]
  self.assertEqual(b['phase'],'completed');self.assertEqual(len(b['results']),9)
  self.assertEqual(len(b['semifinals']),2);self.assertTrue(b['champion'])
  self.assertEqual(self.c.get('/api/v41/brackets').json()['brackets'],[])
  self.assertGreater(len(self.c.get('/api/v41/records').json()['venues']),0)

class RuleTests(unittest.TestCase):
 def test_engine_milestones_and_hat_trick(self):
  rng=random.Random(31);m=new_match(1,rng,{'format':'ODI'})
  seen=[];p=m['innings'][0]['striker']
  for _ in range(35):
   m,b,_=deliver(m,rng,'6')
   seen.extend(x['value'] for x in b['milestones'] if x['kind']=='batting' and x['player']==p)
  self.assertIn(50,seen);self.assertIn(100,seen)
  m=new_match(1,rng)
  for _ in range(3):m,b,_=deliver(m,rng,'bowled')
  self.assertTrue(any(x['kind']=='hat-trick' for x in b['milestones']))
 def test_follow_on(self):
  rng=random.Random(41);m=new_match(1,rng,{'format':'TEST'})
  for _ in range(35):m,b,_=deliver(m,rng,'6')
  for _ in range(20):m,b,_=deliver(m,rng,'bowled')
  self.assertTrue(m.get('follow_on'))
  second=m['innings'][-1]['batting']
  m,b,_=deliver(m,rng,'0');self.assertEqual(m['innings'][-1]['batting'],second)
  self.assertEqual(m['innings'][-1]['number'],3)
