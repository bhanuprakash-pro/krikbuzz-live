import os,tempfile,unittest,time
from unittest.mock import patch
from fastapi.testclient import TestClient
os.environ['SIMULATOR']='0'
os.environ['ADMIN_EMAIL']='testadmin@example.com';os.environ['ADMIN_PASSWORD']='admin-test-pass'
os.environ['GEMINI_API_KEY']=''
import app as server
from engine import deliver
class APITests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();server.DB=os.path.join(self.tmp.name,'test.db')
  self.context=TestClient(server.app);self.c=self.context.__enter__()
  self.fan=self.c.post('/api/auth/signup',json={'name':'Fan','email':'fan@example.com','password':'test-pass-123'}).json()
  self.h={'Authorization':'Bearer '+self.fan['token']}
  self.admin=self.c.post('/api/auth/login',json={'email':'testadmin@example.com','password':'admin-test-pass'}).json()
  self.a={'Authorization':'Bearer '+self.admin['token']};self.path='/api/matches/demo'
 def tearDown(self):self.context.__exit__(None,None,None);self.tmp.cleanup()
 def ball(self,d='0'):
  with patch.object(server,'deliver',side_effect=lambda m:deliver(m,forced=d)):
   r=self.c.post(self.path+'/simulate',headers=self.a);self.assertEqual(r.status_code,200);return r.json()
 def test_contract_and_auth(self):
  self.assertEqual(self.c.get('/api/health').json(),{'status':'ok'});self.assertEqual(self.fan['user']['role'],'fan');self.assertEqual(self.admin['user']['role'],'admin')
  self.assertEqual(self.c.post(self.path+'/simulate',headers=self.h).status_code,403)
  self.assertEqual(self.c.post(self.path+'/simulate').status_code,401)
  self.assertEqual(self.c.post('/api/auth/signup',json={'name':'Other','email':'fan@example.com','password':'test-pass-123'}).status_code,409)
  self.assertEqual(self.c.post('/api/auth/login',json={'email':'fan@example.com','password':'bad'}).status_code,401)
  self.assertEqual(self.c.get('/api/matches').json()['matches'][0]['id'],'demo')
  self.assertEqual(self.c.get('/api/matches/bad/balls').status_code,404)
  self.assertEqual(self.c.get('/api/players').status_code,200)
  self.assertEqual(self.c.get('/api/teams').status_code,200)
 def test_predictions_lock_score(self):
  data={'innings':1,'over':1,'bucket':'0-5'}
  self.assertEqual(self.c.post(self.path+'/predictions',json=data,headers=self.h).status_code,200)
  self.assertEqual(self.c.post(self.path+'/predictions',json=data,headers=self.h).status_code,409)
  self.ball('WD')
  self.assertEqual(self.c.post(self.path+'/predictions',json=data,headers=self.h).status_code,409)
  for _ in range(6):self.ball()
  self.assertEqual(self.c.get(self.path+'/leaderboard').json()['leaderboard'][0]['points'],10)
 def test_replay_and_socket(self):
  b1=self.ball('1');b2=self.ball('4')
  self.assertEqual([b['seq'] for b in self.c.get(self.path+'/balls',params={'since':b1['seq']}).json()['balls']],[b2['seq']])
  with self.c.websocket_connect('/ws?matchId=demo&since='+str(b1['seq'])) as ws:
   self.assertEqual(ws.receive_json()['seq'],b2['seq'])
   b3=self.ball();self.assertEqual(ws.receive_json()['seq'],b3['seq'])
 def test_chat_moderation_and_rate(self):
  self.assertEqual(self.c.post(self.path+'/chat',json={'text':'you are an idiot'},headers=self.h).status_code,422)
  for k in range(4):self.assertEqual(self.c.post(self.path+'/chat',json={'text':'Great game '+str(k)},headers=self.h).status_code,200)
  self.assertEqual(self.c.post(self.path+'/chat',json={'text':'One more'},headers=self.h).status_code,429)
  self.assertEqual(len(self.c.get(self.path+'/chat').json()['messages']),4)
 def test_grounded_questions(self):
  b=self.ball('6')
  a=self.c.post(self.path+'/ask',json={'question':'Who is the top scorer?'}).json()['answer']
  self.assertIn(b['batter'],a);self.assertIn('6 runs',a)
  self.assertEqual(self.c.post(self.path+'/ask',json={'question':'What is the weather tomorrow?'}).json()['answer'],server.REFUSAL)
 def test_static_shell(self):
  page=self.c.get('/')
  self.assertEqual(page.status_code,200)
  self.assertIn('Live cricket',page.text)
  for path in ['/styles.css','/app.js','/sw.js','/manifest.webmanifest','/icon-192.png','/icon-512.png']:
   self.assertEqual(self.c.get(path).status_code,200,path)
 def test_adjacent_and_wrong_bucket(self):
  for idx,bucket in enumerate(['6-10','11+']):
   u=self.c.post('/api/auth/signup',json={'name':'Fan'+str(idx),'email':f'an{idx}@example.com','password':'test-pass-123'}).json()
   h={'Authorization':'Bearer '+u['token']}
   self.assertEqual(self.c.post(self.path+'/predictions',json={'innings':1,'over':1,'bucket':bucket},headers=h).status_code,200)
  for _ in range(6):self.ball()
  results={r['name']:r['points'] for r in self.c.get(self.path+'/leaderboard').json()['leaderboard']}
  self.assertEqual(results,{'Fan0':3,'Fan1':0})
 def test_ai_selection_guardrails(self):
  with patch.object(server,'ask_gemini',return_value='999'):
   self.assertEqual(server.select_llm('test',['verified','refusal']),('verified',False))
  with patch.object(server,'ask_gemini',return_value='1'):
   self.assertEqual(server.select_llm('test',['verified','refusal']),('refusal',True))
  with patch.object(server,'ask_gemini',return_value='ABUSE'):
   self.assertEqual(self.c.post(self.path+'/chat',json={'text':'moderation test'},headers=self.h).status_code,422)
 def test_v3_contract(self):
  b=self.ball('4')
  self.assertEqual(b['delivery'],'4');self.assertIn('analytics',b);self.assertEqual(b['analytics']['batting_probability']+b['analytics']['bowling_probability'],100)
  a=self.c.get(self.path+'/analysis').json();self.assertEqual(a['seq'],b['seq']);self.assertIn('4/0',' '.join(a['summary']))
  self.assertEqual(self.c.get('/api/tournament').json()['orange_cap'][0]['runs'],4)
  self.assertEqual(self.c.get('/api/photos').json(), {});self.assertEqual(self.c.get('/flags/IND.png').status_code,200)
  self.assertTrue(self.c.get('/api/players').json()['players'][0]['ability'])
  self.assertIn('Projected',self.c.post(self.path+'/ask',json={'question':'Projected score?'}).json()['answer'].replace('Estimated final innings score','Projected score'))
  self.assertEqual(self.c.get(self.path+'/predictions/me',headers=self.h).json()['stats']['settled'],0)
 def test_logout(self):
  self.assertEqual(self.c.post('/api/auth/logout',json={},headers=self.h).status_code,200)
  self.assertEqual(self.c.get('/api/auth/me',headers=self.h).status_code,401)
if __name__=='__main__':unittest.main()
