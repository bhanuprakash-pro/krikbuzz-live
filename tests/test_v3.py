import unittest, random
from engine import new_match,deliver,invariant,prediction_slot,max_balls,ability,TEAMS,FIXTURES
from analytics import estimate,tournament
class V3Tests(unittest.TestCase):
 def setUp(self):self.r=random.Random(19);self.m=new_match(1,self.r)
 def step(self,d):
  self.m,b,s=deliver(self.m,self.r,d);invariant(self.m);return self.m['innings'][-1],b,s
 def test_named_dismissals(self):
  for kind in ['caught','bowled','lbw','run out','stumped']:
   i,b,_=self.step(kind)
   self.assertTrue(b['wicket']);self.assertTrue(b['dismissal'])
  self.assertEqual(i['wickets'],5);self.assertEqual(i['runouts'],1);self.assertEqual(sum(x['wickets'] for x in i['bowlers'].values()),4)
 def test_powerplay(self):
  i,b,_=self.step('WD')
  for _ in range(36):i,b,_=self.step('1')
  self.assertEqual(i['powerplay'],{'runs':37,'wickets':0,'balls':36})
  i,b,_=self.step('4');self.assertEqual(i['powerplay']['runs'],37)
 def test_milestone(self):
  seen=[]
  for _ in range(24):
   i,b,_=self.step('6');seen.extend(b['milestones'])
  self.assertTrue(any(x['value']==50 for x in seen));self.assertEqual(seen,i['milestones'])
 def test_super_over_and_tournament(self):
  for _ in range(10):self.step('bowled')
  for _ in range(10):self.step('bowled')
  self.assertEqual(self.m['status'],'live');self.assertEqual(prediction_slot(self.m),{'match_no':2,'innings':1,'over':1})
  for _ in range(6):i,b,s=self.step('1');self.assertTrue(b['super_over']);self.assertIsNone(s)
  self.assertEqual(i['runs'],6);self.assertEqual(i['legal'],6);self.assertTrue(i['ended'])
  for _ in range(6):i,b,s=self.step('0');self.assertTrue(b['super_over']);self.assertIsNone(s)
  self.assertEqual(self.m['status'],'completed');self.assertIn('Super Over',self.m['result'])
  t=tournament([self.m],1);self.assertEqual(t['completed'],1);self.assertEqual(t['standings'][0]['points'],2);self.assertEqual(t['orange_cap'],[])
  self.assertEqual(sum(x['wickets'] for x in t['purple_cap']),20)
  i,b,s=self.step('1');self.assertEqual(self.m['match_no'],2)
 def test_repeated_tie(self):
  for _ in range(20):self.step('bowled')
  for _ in range(12):self.step('0')
  self.assertEqual(self.m['status'],'live');self.assertEqual(len(self.m['innings']),4)
  i,b,_=self.step('6');self.assertTrue(i['super_over']);self.assertEqual(i['number'],5)
 def test_analytics_and_ability(self):
  p=list(TEAMS.values())[0]['players'];self.assertNotEqual(ability(p[0]),ability(p[-1]))
  for _ in range(10):self.step('4')
  x=estimate(self.m);self.assertEqual(x['batting_probability']+x['bowling_probability'],100);self.assertGreaterEqual(x['projected_score'],40)
  t=tournament([self.m],1);self.assertEqual(t['completed'],0);self.assertTrue(t['live_included']);self.assertGreater(t['orange_cap'][0]['runs'],0);self.assertEqual(len(FIXTURES),45)
