import test_api
import unittest
class SubmissionUpdateTests(unittest.TestCase):
 setUp=test_api.APITests.setUp
 tearDown=test_api.APITests.tearDown
 ball=test_api.APITests.ball
 def test_overs_history_and_moderation(self):
  self.ball('WD');self.ball('4');self.ball('0')
  rows=self.c.get(self.path+'/overs?match_no=1').json()['balls']
  self.assertEqual([b['delivery'] for b in rows],['WD','4','0'])
  self.assertEqual(sum(b['ball_runs'] for b in rows),5)
  self.assertEqual(sum(b['legal_ball'] for b in rows),2)
  self.assertTrue(all('state' not in b for b in rows))
  self.assertEqual(self.c.get('/api/matches/arena-2/overs?match_no=1').json()['balls'],[])
  for q in ['idiot','లంజ','चूतिया']:
   self.assertEqual(self.c.post(self.path+'/ask',json={'question':q}).json()['answer'],'Please use respectful language.')
   self.assertEqual(self.c.post(self.path+'/chat',headers=self.h,json={'text':q}).status_code,422)
