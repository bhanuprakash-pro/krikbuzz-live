"""Check the new international-only edition and schedule."""
import random, unittest, itertools, json
from engine import TEAMS,FIXTURES,fixture,new_match,deliver,invariant
from analytics import tournament,season
import test_api
from test_api import server
from pathlib import Path

CODES={'IND','AUS','ENG','NZ','SA','PAK','SL','AFG','BAN','WI'}

class InternationalEngineTests(unittest.TestCase):
 def test_squads_and_full_round_robin(self):
  self.assertEqual(set(TEAMS),CODES)
  self.assertEqual(len(set(p for t in TEAMS.values() for p in t['players'])),110)
  self.assertTrue(all(len(t['players'])==11 and len(t['bowlers'])>=5 for t in TEAMS.values()))
  self.assertEqual({frozenset((a,b)) for a,b,_ in FIXTURES},{frozenset(p) for p in itertools.combinations(CODES,2)})
  self.assertEqual(len(FIXTURES),45)
  for n in range(0,45,5):self.assertEqual({t for a,b,_ in FIXTURES[n:n+5] for t in (a,b)},CODES)
  self.assertEqual(fixture(46)['teams'],fixture(1)['teams'])
  self.assertEqual((season(45),season(46)),(1,2))
 def test_complete_season_scores(self):
  rng=random.Random(9);matches=[]
  for n in range(1,46):
   m=new_match(n,rng)
   for _ in range(10):m,_,_=deliver(m,rng,'bowled');invariant(m)
   m,_,_=deliver(m,rng,'1');invariant(m)
   self.assertEqual(m['status'],'completed');matches.append(m)
  t=tournament(matches,45)
  self.assertEqual(t['completed'],45);self.assertEqual(t['total_fixtures'],45)
  self.assertTrue(all(x['played']==9 for x in t['standings']))
  self.assertEqual(sum(x['points'] for x in t['standings']),90)

class InternationalAPITests(unittest.TestCase):
 setUp=test_api.APITests.setUp
 tearDown=test_api.APITests.tearDown
 def test_points_flags_search_and_queue(self):
  self.assertEqual(set(self.c.get('/api/teams').json()),CODES)
  t=self.c.get('/api/tournament').json()
  self.assertEqual({x['team'] for x in t['standings']},CODES);self.assertEqual(t['total_fixtures'],45)
  all_players=[p for t in TEAMS.values() for p in t['players']]
  self.assertEqual(self.c.post('/api/v4/favourites',headers=self.h,json={'teams':sorted(CODES),'players':all_players}).status_code,200)
  for code in CODES:
   r=self.c.get('/flags/'+code+'.png')
   self.assertEqual(r.status_code,200);self.assertTrue(r.content.startswith(b'\x89PNG'))
  for old in ('Coastal Falcons','Deccan Comets','Hill Rangers','Metro Mariners'):
   self.assertEqual(self.c.get('/api/v41/search',params={'q':old}).json()['results'],[])
  r=self.c.post('/api/v4/admin/series',headers=self.a,json={'teams':sorted(CODES),'format':'T20','tournament_name':'International Cup','knockout':False})
  self.assertEqual(r.status_code,200,r.text);self.assertEqual(r.json()['scheduled'],45)
  self.assertEqual(self.c.get('/api/tournament',params={'season_no':2}).status_code,404)
 def test_45_match_season_boundary(self):
  with server.db(True) as c:
   m=server.state(c,'demo');m['match_no']=45;c.execute('UPDATE state SET data=? WHERE mid=?',(json.dumps(m),'demo'))
  self.assertEqual(self.c.get('/api/tournament?season_no=1').status_code,200)
  self.assertEqual(self.c.get('/api/tournament?season_no=2').status_code,404)
  with server.db(True) as c:
   m['match_no']=46;c.execute('UPDATE state SET data=? WHERE mid=?',(json.dumps(m),'demo'))
  self.assertEqual(self.c.get('/api/tournament?season_no=2').json()['season'],2)
 def test_no_bracket_panel_and_offline_flags(self):
  root=Path(server.__file__).parent/'static'
  self.assertNotIn('loadBrackets41', (root/'v41-ui.js').read_text())
  self.assertNotIn('series-knockout', (root/'v4-ui.js').read_text())
  cache=(root/'sw.js').read_text()
  for code in CODES:self.assertIn('/flags/'+code+'.png',cache)
