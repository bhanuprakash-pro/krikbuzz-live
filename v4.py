"""V4 helpers: cricket format rules, simulation telemetry and verified match insights."""
import math
FORMATS={'T20':{'balls':120,'powerplay':36,'baseline':8.0},'ODI':{'balls':300,'powerplay':60,'baseline':5.6},'TEST':{'balls':720,'powerplay':0,'baseline':3.4}}
PITCHES=('Balanced','Green','Dry','Flat')
WEATHER=('Clear','Overcast','Rain')
def format_name(f):return 'Test' if f=='TEST' else f
def ball_cap(i):return 6 if i.get('super_over') else i.get('ball_limit',FORMATS.get(i.get('format','T20'),FORMATS['T20'])['balls'])
def bowler_cap(i):
 if i.get('super_over'):return 6
 if i.get('format')=='TEST':return ball_cap(i)
 # At least one extra over per bowler is permitted when the total is not divisible by five.
 return math.ceil(ball_cap(i)/30)*6
def shot_telemetry(rng,delivery,bat_runs,wicket):
 # Synthetic landing positions, independent of real tracking technology.
 length=rng.choices(['Yorker','Full','Good length','Short'],[12,23,46,19])[0]
 y={'Yorker':.83,'Full':.65,'Good length':.45,'Short':.22}[length]
 x=round(max(.06,min(.94,rng.gauss(.5,.18))),3);y=round(max(.05,min(.95,y+rng.uniform(-.08,.08))),3)
 angle=round(rng.uniform(0,360),1) if bat_runs else None
 radius=round(rng.uniform(.83,1.0) if bat_runs>=4 else rng.uniform(.3,.78) if bat_runs else 0,3)
 return {'line':x,'length':y,'length_name':length,'angle':angle,'radius':radius,'runs':bat_runs,'wicket':wicket,'delivery':delivery}
def rain_plan(i,m):
 # One planned mid-innings interruption per rain-weather limited-overs match.
 # Equal shortened quota in both innings; not DLS and never called DLS.
 if m.get('weather')!='Rain' or i['number']!=1 or i.get('format')=='TEST' or i.get('super_over') or m.get('rain'):return None
 old=ball_cap(i);trigger=6 if old==120 else 30
 if i['legal']!=trigger:return None
 new=old-30 if old==120 else old-60
 return {'original_overs':old//6,'revised_overs':new//6,'revised_balls':new,'at_over':trigger//6,'method':'Equal shortened first and second innings quotas; educational rain simulation, not DLS.','pause_seconds':8}
def rain_estimate(first_score,first_balls,chase_balls):
 # For what-if scenario only: proportional overs; ignores wicket/resources.
 return math.floor(first_score*chase_balls/max(1,first_balls))+1
def impact(m):
 scores={}
 for i in m['innings']:
  if i.get('super_over'):continue
  for p,b in i['batters'].items():scores[p]=scores.get(p,0)+b['runs']
  for p,b in i['bowlers'].items():scores[p]=scores.get(p,0)+24*b['wickets']+3*b['maidens']
 return sorted(({'name':p,'impact':v} for p,v in scores.items()),key=lambda x:(-x['impact'],x['name']))
def preview(m,teams,ability):
 a,b=m['teams']
 def strength(c):
  lineup=m.get('lineups',{}).get(c,teams[c]['players'])
  return round(sum(ability(p)['batting'] for p in lineup)/len(lineup),1)
 return [f"{teams[a]['name']} vs {teams[b]['name']} — {format_name(m.get('format','T20'))}.",
 f"Venue: {m['venue']}. Synthetic pitch: {m.get('pitch','Balanced')}; weather: {m.get('weather','Clear')}.",
 f"Illustrative batting ratings: {teams[a]['name']} {strength(a)}, {teams[b]['name']} {strength(b)}. These are demo ratings, not athlete assessments.",
 "The engine varies shot risk, wicket probability and bowling rotation with conditions and format."]

def delivery_profile(rng,bowler,telemetry,bat_runs):
 # Stable synthetic bowling family, and simulated ball speed, not actual athlete tracking.
 spin=sum(ord(c) for c in bowler)%4==0
 style=rng.choice(['Off break','Leg break','Arm ball']) if spin else rng.choice(['Seam','Swing','Cutter','Slower ball'])
 speed=round(rng.uniform(72,99) if spin else rng.uniform(108,145),1)
 shot='No scoring shot' if not bat_runs else ('Straight drive','Cover drive','Cut','Pull','Sweep','Flick')[int((telemetry.get('angle') or 0)//60)%6]
 return {'delivery_type':style,'speed_kph':speed,'shot':shot}
