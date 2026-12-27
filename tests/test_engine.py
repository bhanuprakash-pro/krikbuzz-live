import unittest,random
from engine import new_match,deliver,invariant,prediction_slot
class EngineTests(unittest.TestCase):
 def setUp(self):self.r=random.Random(12);self.m=new_match(1,self.r)
 def step(self,d):
  self.m,b,s=deliver(self.m,self.r,d);invariant(self.m);return self.m['innings'][-1],b,s
 def test_strike_and_wide(self):
  i=self.m['innings'][0];a,b=i['striker'],i['non_striker'];bowler=i['bowler']
  i,ball,_=self.step('WD');self.assertEqual((i['legal'],i['striker'],i['runs']),(0,a,1));self.assertEqual(prediction_slot(self.m)['over'],2)
  i,_,_=self.step('1');self.assertEqual(i['striker'],b);self.assertEqual(i['batters'][a]['runs'],1)
  for _ in range(5):i,_,_=self.step('0')
  self.assertEqual(i['striker'],a);self.assertNotEqual(i['bowler'],bowler);self.assertEqual(i['legal'],6);self.assertEqual(i['last_over'],['WD','1','0','0','0','0','0'])
 def test_wicket(self):
  old=self.m['innings'][0]['striker'];i,b,_=self.step('W');self.assertEqual(i['wickets'],1);self.assertEqual(i['batters'][old]['status'],'out');self.assertNotEqual(old,i['striker']);self.assertEqual(i['fall'][0]['player'],old)
 def test_noball_free_hit(self):
  i,_,_=self.step('NB');self.assertTrue(i['free_hit']);self.assertEqual(i['legal'],0)
  i,b,_=self.step('W');self.assertEqual(i['wickets'],0);self.assertEqual(b['delivery'],'0');self.assertFalse(i['free_hit'])
 def test_innings_and_loop(self):
  for _ in range(10):i,_,_=self.step('W')
  self.assertTrue(i['ended']);self.assertEqual(prediction_slot(self.m)['innings'],2)
  i,b,_=self.step('1');self.assertEqual(i['target'],1);self.assertEqual(self.m['status'],'completed')
  i,b,_=self.step('0');self.assertEqual(self.m['match_no'],2)
 def test_many_deliveries(self):
  for _ in range(2500):self.m,b,s=deliver(self.m,self.r);invariant(self.m)
  self.assertGreater(self.m['match_no'],5)
if __name__=='__main__':unittest.main()
