"""Derived simulation-only analytics. No real-world prediction model or player statistics."""
import math
from v4 import FORMATS
from engine import TEAMS,FIXTURES,ability,max_balls,max_wickets,overs,rate
def estimate(m):
 i=m['innings'][-1]; remaining=max(0,max_balls(i)-i['legal']); wk=max(0,max_wickets(i)-i['wickets'])
 cr=rate(i['runs'],i['legal']); baseline=FORMATS.get(i.get('format','T20'),FORMATS['T20'])['baseline'] if not i.get('super_over') else 10.0
 # Shrink tiny samples toward baseline, account for remaining wickets and phase.
 runpace=(i['runs']+baseline*2)/(i['legal']/6+2)
 expected=max(0,remaining/6*runpace*(.6+.4*wk/max_wickets(i)))
 projected=i['runs']+round(expected)
 if i['ended']:projected=i['runs']
 if i.get('target') and not i['ended']:projected=min(projected,max(i['target'],i['runs']))
 target=i.get('target')
 if m['status']=='completed':p=(100 if m['winner']==i['batting'] else 0) if m['winner'] else 50
 elif i['ended'] and target and i['runs']>=target:p=100
 elif target:
  need=max(0,target-i['runs'])
  if not remaining or not wk:p=50 if i['runs']==target-1 else 0
  else:
   z=(expected-need)/max(4,math.sqrt(remaining)*1.8)
   p=round(100/(1+math.exp(-max(-20,min(20,z)))))
 else:
  z=(projected-(baseline*max_balls(i)/6 if not i.get('super_over') else 12))/35
  p=round(100/(1+math.exp(-max(-20,min(20,z)))))
 if m['status']!='completed':p=max(1,min(99,p))
 return {"batting":i['batting'],"bowling":i['bowling'],"batting_probability":p,"bowling_probability":100-p,"projected_score":projected,"remaining_balls":remaining,"required_rate":round((max(0,target-i['runs'])*6/remaining),2) if target and remaining else None,"powerplay":i.get('powerplay',{"runs":0,"wickets":0,"balls":0}),"method":"Illustrative run-pace and wicket heuristic; not calibrated or real-world odds."}
def summarize(m):
 i=m['innings'][-1];a=estimate(m);name=TEAMS[i['batting']]['name']
 lines=[f"{name} {i['runs']}/{i['wickets']} after {overs(i['legal'])} overs, current rate {rate(i['runs'],i['legal']):.2f}."]
 if i['target'] is not None:lines.append(f"Target {i['target']}; {max(0,i['target']-i['runs'])} runs needed from {a['remaining_balls']} legal balls.")
 else:lines.append(f"Estimated finish: {a['projected_score']} runs (simulation heuristic).")
 leaders=sorted([(p,b['runs']) for p,b in i['batters'].items() if b['status']!='not bat'],key=lambda x:-x[1])
 if leaders:lines.append(f"Leading batter this innings: {leaders[0][0]} ({leaders[0][1]} runs).")
 if i['partnership']['runs']:lines.append(f"Current partnership: {i['partnership']['runs']} runs in {i['partnership']['balls']} legal balls.")
 if m.get('result'):lines.append(m['result'])
 if m['status']=='completed':
  lines.extend(f"{TEAMS[x['batting']]['name']} finished regular innings on {x['runs']}/{x['wickets']} ({overs(x['legal'])} overs)." for x in m['innings'] if not x.get('super_over'))
  if m.get('player_of_match'):lines.append(f"Player of the match: {m['player_of_match']}.")
 return lines
def season(n):return (n-1)//len(FIXTURES)+1
def tournament(matches,current_no,selected_season=None):
 sn=selected_season or season(current_no)
 stats_matches=[m for m in matches if season(m['match_no'])==sn]
 relevant=[m for m in stats_matches if m['status']=='completed']
 table={c:dict(team=c,name=t['name'],played=0,won=0,lost=0,tied=0,points=0,nrr=0,runs_for=0,balls_for=0,runs_against=0,balls_against=0) for c,t in TEAMS.items()}
 people={p:dict(name=p,team=c,runs=0,wickets=0,matches=0,balls=0,conceded=0,bowled=0,fifties=0,hundreds=0,best_runs=0,best_wickets=0) for c,t in TEAMS.items() for p in t['players']}
 for m in relevant:
  for t in m['teams']:
   row=table[t];row['played']+=1;row['won']+=m.get('winner')==t;row['lost']+=bool(m.get('winner') and m['winner']!=t);row['tied']+=not m.get('winner');row['points']+=2 if m.get('winner')==t else 1 if not m.get('winner') else 0
  for i in m['innings']:
   if i.get('super_over') or m.get('format')=='TEST':continue
   a=table[i['batting']];b=table[i['bowling']];balls=max_balls(i) if i['wickets']==10 else i['legal'];a['runs_for']+=i['runs'];a['balls_for']+=balls;b['runs_against']+=i['runs'];b['balls_against']+=balls
 for m in stats_matches:
  for t in m['teams']:
   for p in m.get('lineups',{}).get(t,TEAMS[t]['players']):people[p]['matches']+=1
  for i in m['innings']:
   if i.get('super_over'):continue
   for p,v in i['batters'].items():
    q=people[p];q['runs']+=v['runs'];q['balls']+=v['balls'];q['best_runs']=max(q['best_runs'],v['runs']);q['fifties']+=50<=v['runs']<100;q['hundreds']+=v['runs']>=100
   for p,v in i['bowlers'].items():
    q=people[p];q['wickets']+=v['wickets'];q['conceded']+=v['runs'];q['bowled']+=v['balls'];q['best_wickets']=max(q['best_wickets'],v['wickets'])
 for v in table.values():v['nrr']=round((v['runs_for']*6/v['balls_for'] if v['balls_for'] else 0)-(v['runs_against']*6/v['balls_against'] if v['balls_against'] else 0),3)
 b=sorted(people.values(),key=lambda p:(-p['runs'],p['balls'],p['name']));w=sorted(people.values(),key=lambda p:(-p['wickets'],p['conceded'],p['name']))
 return {"season":sn,"seasons":list(range(1,season(current_no)+1)),"live_included":any(m["status"]!="completed" for m in stats_matches),"completed":len(relevant),"total_fixtures":len(FIXTURES),"standings":sorted(table.values(),key=lambda t:(-t['points'],-t['nrr'],t['name'])),"orange_cap":[p for p in b if p['runs']>0][:10],"purple_cap":[p for p in w if p['wickets']>0][:10],"records":{"highest_score":max(b,key=lambda p:p['best_runs']) if any(p['best_runs'] for p in b) else None,"most_wickets_innings":max(w,key=lambda p:p['best_wickets']) if any(p['best_wickets'] for p in w) else None}}
