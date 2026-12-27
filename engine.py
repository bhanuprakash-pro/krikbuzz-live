"""Synthetic T20 engine. No external live-score feed or real player statistics."""
from copy import deepcopy
import random, time, hashlib, math
from v4 import FORMATS, ball_cap, bowler_cap, shot_telemetry, rain_plan, delivery_profile
TEAMS = {
 "IND": {"name":"India","color":"#3568e8","players":["Rohit Sharma","Shubman Gill","Virat Kohli","Suryakumar Yadav","Rishabh Pant","Hardik Pandya","Ravindra Jadeja","Axar Patel","Kuldeep Yadav","Jasprit Bumrah","Arshdeep Singh"],"bowlers":[5,6,7,8,9,10]},
 "AUS": {"name":"Australia","color":"#dba91d","players":["Travis Head","David Warner","Mitchell Marsh","Glenn Maxwell","Marcus Stoinis","Tim David","Matthew Wade","Pat Cummins","Mitchell Starc","Adam Zampa","Josh Hazlewood"],"bowlers":[3,4,7,8,9,10]},
 "ENG": {"name":"England","color":"#e35b73","players":["Jos Buttler","Phil Salt","Harry Brook","Jonny Bairstow","Liam Livingstone","Moeen Ali","Sam Curran","Chris Jordan","Adil Rashid","Jofra Archer","Reece Topley"],"bowlers":[4,5,6,7,8,9,10]},
 "NZ": {"name":"New Zealand","color":"#8490a4","players":["Finn Allen","Devon Conway","Kane Williamson","Daryl Mitchell","Glenn Phillips","Mark Chapman","Mitchell Santner","Tim Southee","Trent Boult","Lockie Ferguson","Ish Sodhi"],"bowlers":[4,6,7,8,9,10]},
 "SA": {"name":"South Africa","color":"#12865e","players":["Quinton de Kock","Reeza Hendricks","Aiden Markram","Heinrich Klaasen","David Miller","Tristan Stubbs","Marco Jansen","Keshav Maharaj","Kagiso Rabada","Anrich Nortje","Tabraiz Shamsi"],"bowlers":[2,6,7,8,9,10]},
 "PAK": {"name":"Pakistan","color":"#27875d","players":["Mohammad Rizwan","Babar Azam","Fakhar Zaman","Usman Khan","Iftikhar Ahmed","Shadab Khan","Imad Wasim","Shaheen Afridi","Haris Rauf","Naseem Shah","Mohammad Amir"],"bowlers":[4,5,6,7,8,9,10]},
 "SL": {"name":"Sri Lanka","color":"#3059b9","players":["Pathum Nissanka","Kusal Mendis","Kusal Perera","Charith Asalanka","Sadeera Samarawickrama","Dasun Shanaka","Wanindu Hasaranga","Maheesh Theekshana","Matheesha Pathirana","Dushmantha Chameera","Dilshan Madushanka"],"bowlers":[3,5,6,7,8,9,10]},
 "AFG": {"name":"Afghanistan","color":"#4375c9","players":["Rahmanullah Gurbaz","Ibrahim Zadran","Najibullah Zadran","Azmatullah Omarzai","Mohammad Nabi","Gulbadin Naib","Karim Janat","Rashid Khan","Mujeeb Ur Rahman","Naveen-ul-Haq","Fazalhaq Farooqi"],"bowlers":[3,4,5,6,7,8,9,10]},
 "BAN": {"name":"Bangladesh","color":"#297e55","players":["Litton Das","Tanzid Hasan","Najmul Hossain Shanto","Towhid Hridoy","Mahmudullah","Shakib Al Hasan","Mahedi Hasan","Rishad Hossain","Taskin Ahmed","Mustafizur Rahman","Tanzim Hasan Sakib"],"bowlers":[4,5,6,7,8,9,10]},
 "WI": {"name":"West Indies","color":"#922d50","players":["Brandon King","Johnson Charles","Nicholas Pooran","Shai Hope","Rovman Powell","Sherfane Rutherford","Andre Russell","Romario Shepherd","Akeal Hosein","Alzarri Joseph","Gudakesh Motie"],"bowlers":[6,7,8,9,10]},
}
# Illustrative historical squads; not current official selections.
VENUES={"IND":"Mumbai Cricket Ground","AUS":"Sydney Cricket Ground","ENG":"London Cricket Ground","NZ":"Auckland Cricket Ground","SA":"Cape Town Cricket Ground","PAK":"Lahore Cricket Ground","SL":"Colombo Cricket Ground","AFG":"Kabul Cricket Ground","BAN":"Dhaka Cricket Ground","WI":"Bridgetown Cricket Ground"}
# Balanced 10-team round robin: five games per round, nine rounds, every pairing once.
# Preserve the original two opening fixtures, introduce the six new teams next.
rotation=["IND","ENG","SA","SL","BAN","WI","AFG","PAK","NZ","AUS"]
FIXTURES=[]
for _ in range(len(rotation)-1):
 for a,b in zip(rotation[:len(rotation)//2],reversed(rotation[len(rotation)//2:])):
  FIXTURES.append((a,b,VENUES[a]))
 rotation=[rotation[0],rotation[-1],*rotation[1:-1]]

def overs(n): return f"{n//6}.{n%6}"
def rate(n,b): return round(n*6/b,2) if b else 0
def fixture(n):
 a,b,v=FIXTURES[(n-1)%len(FIXTURES)]
 return {"match_no":n,"teams":[a,b],"venue":v,"format":"T20","title":f"{TEAMS[a]['name']} vs {TEAMS[b]['name']}"}
def ability(name):
 # Stable, intentionally synthetic ratings based on squad role, not actual career data.
 for t in TEAMS.values():
  if name in t["players"]:
   pos=t["players"].index(name); raw=int(hashlib.sha256(name.encode()).hexdigest()[:8],16)
   bat=(76 if pos<5 else 64 if pos<8 else 38)+(raw%20)-9
   bowl=(80 if pos>=7 else 67 if pos in t["bowlers"] else 32)+((raw//20)%18)-8
   return {"batting":max(20,min(95,bat)),"bowling":max(20,min(95,bowl)),"aggression":40+(raw//360)%48}
 return {"batting":50,"bowling":50,"aggression":50}
def max_balls(i): return ball_cap(i)
def max_wickets(i): return 2 if i.get("super_over") else 10
def rated(name, i):
 a=ability(name); a.update(i.get("ratings",{}).get(name,{}));return a
def choose_bowler(i,rng):
 players=i.get("bowling_xi",TEAMS[i["bowling"]]["players"])
 specialist=[TEAMS[i["bowling"]]["players"][k] for k in TEAMS[i["bowling"]]["bowlers"]]
 eligible=[p for p in players if p in specialist and i["bowlers"][p]["balls"]<bowler_cap(i) and p!=i.get("bowler") and p not in i.get("substitute_fielders",{})]
 if not eligible:eligible=[p for p in players if i["bowlers"][p]["balls"]<bowler_cap(i) and p!=i.get("bowler") and p not in i.get("substitute_fielders",{})]
 phase=i["legal"]//6; cap=bowler_cap(i)
 weights=[max(4,rated(p,i)["bowling"]-i["bowlers"][p]["balls"]*18/max(6,cap)+(12 if i["legal"]>=max_balls(i)*.8 and rated(p,i)["bowling"]>=80 else 0)) for p in eligible]
 return rng.choices(eligible,weights)[0]
def innings(n,bat,bowl,rng,target=None,super_over=False,match=None):
 match=match or {}; fmt=match.get("format","T20"); p=match.get("lineups",{}).get(bat,TEAMS[bat]["players"]); bp=match.get("lineups",{}).get(bowl,TEAMS[bowl]["players"])
 cap=match.get("rain",{}).get("revised_balls",FORMATS[fmt]["balls"])
 if fmt=="TEST":cap=min(cap,max(1,2700-sum(x["legal"] for x in match.get("innings",[]))))
 i={"number":n,"batting":bat,"bowling":bowl,"target":target,"runs":0,"wickets":0,"legal":0,"over_runs":0,"over_balls":[],"last_over":[],"overs_runs":[],"overs_progress":[],"striker":p[0],"non_striker":p[1],"next_batter":2,"bowler":None,"free_hit":False,"ended":False,"extras":{"wide":0,"no_ball":0,"bye":0,"leg_bye":0},"batters":{x:{"runs":0,"balls":0,"fours":0,"sixes":0,"status":"not bat","dismissal":""} for x in p},"bowlers":{x:{"balls":0,"runs":0,"wickets":0,"maidens":0,"wides":0,"no_balls":0} for x in bp},"fall":[],"partnership":{"runs":0,"balls":0},"partnerships":[],"dots":0,"boundaries":0,"summary":[]}
 i.update({"format":fmt,"ball_limit":6 if super_over else cap,"batting_xi":p,"bowling_xi":bp,"ratings":match.get("ratings",{}),"super_over":super_over,"powerplay":{"runs":0,"wickets":0,"balls":0},"milestones":[],"over_conceded":0,"runouts":0,"reviews":{bat:2,bowl:2},"retired_hurt":[],"injury_events":[],"substitute_fielders":{},"declared":False})
 i["partnership"].update({"players":[p[0],p[1]]})
 i["batters"][p[0]]["status"]=i["batters"][p[1]]["status"]="not out"
 i["bowler"]=choose_bowler(i,rng)
 return i
def new_match(n,rng=random,config=None):
 f=fixture(n);f.update(config or {}); f["match_no"]=n; a,b=f["teams"]; toss=rng.choice([a,b]); decision=rng.choice(["bat","field"]); bat=toss if decision=="bat" else (b if toss==a else a); bowl=b if bat==a else a
 m={**f,"id":"demo","status":"live","toss":f"{TEAMS[toss]['name']} won the toss and chose to {decision}","started":time.time(),"innings":[],"result":"","winner":None,"player_of_match":None,"pitch":f.get("pitch","Balanced"),"weather":f.get("weather","Clear"),"lineups":f.get("lineups",{}),"ratings":f.get("ratings",{}),"tournament_name":f.get("tournament_name","Demo series")}
 m["innings"].append(innings(1,bat,bowl,rng,match=m));return m
def prediction_slot(m):
 i=m["innings"][-1]
 if m["status"]=="completed":return {"match_no":m["match_no"]+1,"innings":1,"over":1}
 if i.get("super_over") or (i["number"]==2 and i["ended"] and m.get("format")!="TEST"):return {"match_no":m["match_no"]+1,"innings":1,"over":1}
 if i["ended"]:return {"match_no":m["match_no"],"innings":i["number"]+1,"over":1}
 over=i["legal"]//6+1+bool(i["over_balls"])
 if over>math.ceil(max_balls(i)/6):
  if m.get("format")=="TEST":return {"match_no":m["match_no"]+(i["number"]==4),"innings":1 if i["number"]==4 else i["number"]+1,"over":1}
  return {"match_no":m["match_no"]+(i["number"]==2),"innings":1 if i["number"]==2 else 2,"over":1}
 return {"match_no":m["match_no"],"innings":i["number"],"over":over}
def highlights(i):
 top=max(i["batters"],key=lambda x:i["batters"][x]["runs"])
 best=max(i["bowlers"],key=lambda x:(i["bowlers"][x]["wickets"],-i["bowlers"][x]["runs"]))
 return [f"{TEAMS[i['batting']]['name']} finished on {i['runs']}/{i['wickets']} in {overs(i['legal'])} overs.",f"{top} led the batting with {i['batters'][top]['runs']} runs.",f"{best} took {i['bowlers'][best]['wickets']} wickets; {i['boundaries']} boundaries were hit."]
def player_of_match(m):
 scores={}
 for i in m["innings"]:
  if i.get("super_over"):continue
  for p,b in i["batters"].items(): scores[p]=scores.get(p,0)+b["runs"]
  for p,b in i["bowlers"].items(): scores[p]=scores.get(p,0)+b["wickets"]*24
 return max(scores,key=scores.get)
def deliver(m,rng=random,forced=None,next_config=None):
 """Exactly one delivery; return immutable snapshot data and optional settled over."""
 m=deepcopy(m)
 if m["status"]=="completed": m=new_match(m["match_no"]+1,rng,next_config)
 elif m["innings"][-1]["ended"]:
  a=m["innings"][-1]; n=a["number"]+1
  if m.get("format")=="TEST":
   target=None
   if n==4:
    sums={c:sum(x["runs"] for x in m["innings"] if x["batting"]==c) for c in m["teams"]}
    target=sums[a["batting"]]-sums[a["bowling"]]+1
   if n==3 and m.get("follow_on"):
    m["innings"].append(innings(n,a["batting"],a["bowling"],rng,target,match=m))
   else:m["innings"].append(innings(n,a["bowling"],a["batting"],rng,target,match=m))
  elif n==2:m["innings"].append(innings(2,a["bowling"],a["batting"],rng,a["runs"]+1,match=m))
  elif n%2==1:m["innings"].append(innings(n,a["batting"],a["bowling"],rng,super_over=True,match=m))
  else:m["innings"].append(innings(n,a["bowling"],a["batting"],rng,a["runs"]+1,super_over=True,match=m))
 i=m["innings"][-1]; m.pop("break_until",None);m.pop("break_reason",None);m["result"]=""; over=i["legal"]//6+1; batter=i["striker"]; bowler=i["bowler"]; bs=i["batters"][batter]; bw=i["bowlers"][bowler]
 # The current over is locked from its first delivery, even if it is illegal.
 a=rated(batter,i); z=rated(bowler,i); fmt=i.get("format","T20"); attack=(a["batting"]-z["bowling"])/100; aggression=a["aggression"]/100
 fatigue=min(.28,bw["balls"]/max(1,bowler_cap(i))*.20); fitness=round(max(50,100-fatigue*100)); form=max(-.1,min(.1,(bs["runs"]/max(1,bs["balls"])-1)*.06)) if bs["balls"]>=6 else 0
 attack+=(.05 if m.get("day_night") and i["number"]>=2 else 0)+fatigue+form+({"Flat":.13,"Green":-.10,"Dry":-.05}.get(m.get("pitch"),0))-(.08 if m.get("weather")=="Overcast" else 0)
 death=(fmt!="TEST" and i["legal"]>=max_balls(i)*.75) or i.get("super_over"); pp=i["legal"]<FORMATS[fmt]["powerplay"]
 chase=(i["target"]-i["runs"])/max(1,max_balls(i)-i["legal"]) if i["target"] else 1
 boost=1+.4*aggression+.25*bool(death)+.18*bool(pp)+.12*max(0,chase-1)
 pace={"T20":1,"ODI":.73,"TEST":.44}[fmt] if not i.get("super_over") else 1
 d=forced or rng.choices(["0","1","2","3","4","6","W","WD","NB","B","LB"],[max(12,(82 if fmt=="TEST" else 48 if fmt=="ODI" else 34)-12*attack),24 if fmt=="TEST" else 30,7 if fmt=="TEST" else 11 if fmt=="ODI" else 12,1,max(3,12*(1+attack)*boost*pace),max(.5,(2 if fmt=="TEST" else 4 if fmt=="ODI" else 6)*(1+attack)*boost*pace),max(1,3.4*(1-attack)*boost*pace),2,1,.5,.5])[0]
 # Forced named dismissals are available to deterministic tests, not client input.
 forced_kind=None
 if d in ("caught","bowled","lbw","run out","stumped"):forced_kind=d;d="W"
 if d=="W" and i["free_hit"]: d="0"
 review=None
 candidate_kind=(forced_kind or rng.choices(["caught","bowled","lbw","run out","stumped"],[53,25,12,7,3])[0]) if d=="W" else None
 if d=="W" and not forced:
  if candidate_kind in ("run out","stumped"):
   overturned=rng.random()<.18
   review={"decision":"Overturned — not out" if overturned else "Upheld — out","team":i["batting"],"type":"Third umpire","detail":candidate_kind.title()+" review","retained":True}
   if overturned:d="0"
  elif candidate_kind in ("caught","lbw") and rng.random()<.30 and i.get("reviews",{}).get(i["batting"],0)>0:
   overturned=rng.random()<.28;umpires_call=not overturned and candidate_kind=="lbw" and rng.random()<.35
   review={"decision":"Overturned — not out" if overturned else "Upheld — out","team":i["batting"],"type":"DRS","detail":"Umpire's Call" if umpires_call else "Decision review","retained":bool(overturned or umpires_call)}
   if overturned:d="0"
   elif not umpires_call:i["reviews"][i["batting"]]-=1
 # On a no-ball allow additional bat runs; no wicket on a free hit in this simplified model.
 bat_runs=int(d) if d.isdigit() else (rng.choice([0,0,1,2,4,6]) if d=="NB" else 0)
 extra=1 if d in ("WD","NB","B","LB") else 0
 legal=d not in ("WD","NB"); wicket=d=="W"; total=bat_runs+extra
 if extra: i["extras"][{"WD":"wide","NB":"no_ball","B":"bye","LB":"leg_bye"}[d]]+=extra
 if d=="WD": bw["wides"]+=1
 if d=="NB": bw["no_balls"]+=1
 bw["runs"]+=bat_runs+(extra if d in ("WD","NB") else 0); i["over_conceded"]+=bat_runs+(extra if d in ("WD","NB") else 0)
 previous_runs=bs["runs"]; bs["runs"]+=bat_runs; bs["fours"]+=bat_runs==4; bs["sixes"]+=bat_runs==6; i["boundaries"]+=bat_runs in (4,6)
 if legal: i["legal"]+=1; bw["balls"]+=1; i["partnership"]["balls"]+=1; i["dots"]+=total==0
 # Batting balls faced exclude wides; include no-balls on which batter scores.
 if legal or (d=="NB" and bat_runs): bs["balls"]+=1
 i["runs"]+=total; i["over_runs"]+=total; i["partnership"]["runs"]+=total
 if not i.get("super_over") and (i["legal"]<=FORMATS[fmt]["powerplay"] if legal else i["legal"]<FORMATS[fmt]["powerplay"]):
  i["powerplay"]["runs"]+=total;i["powerplay"]["balls"]+=int(legal);i["powerplay"]["wickets"]+=int(wicket)
 milestones=[]
 for threshold in (50,100,150,200):
  if previous_runs<threshold<=bs["runs"]:milestones.append({"player":batter,"label":f"{threshold} runs","kind":"batting","value":threshold})
 symbol=("NB+"+str(bat_runs) if d=="NB" and bat_runs else d)
 i["over_balls"].append(symbol)
 if wicket:
  i["wickets"]+=1; bs["status"]="out"
  kind=candidate_kind
  fielder=rng.choice([p for p in i.get("bowling_xi",TEAMS[i["bowling"]]["players"]) if p!=bowler]);fielder=i.get("substitute_fielders",{}).get(fielder,fielder)
  keeper={"IND":"Rishabh Pant","AUS":"Matthew Wade","ENG":"Jos Buttler","NZ":"Devon Conway"}.get(i["bowling"],i["bowling_xi"][4])
  descs={"caught":f"c {fielder} b {bowler}","bowled":f"b {bowler}","lbw":f"lbw b {bowler}","run out":f"run out ({fielder})","stumped":f"st {keeper} b {bowler}"}
  bs["dismissal"]=descs[kind]
  if kind=="run out":i["runouts"]+=1;bw["streak"]=0
  else:
   bw["wickets"]+=1;bw["streak"]=bw.get("streak",0)+1
   if bw["streak"]==3:milestones.append({"player":bowler,"label":"Hat-trick!","kind":"hat-trick","value":3})
   if bw["wickets"] in (3,5):milestones.append({"player":bowler,"label":f"{bw['wickets']} wickets","kind":"bowling","value":bw["wickets"]})
  i["fall"].append({"player":batter,"score":i["runs"],"wicket":i["wickets"],"overs":overs(i["legal"])})
  i["partnerships"].append({**i["partnership"],"ended_by":batter}); i["partnership"]={"runs":0,"balls":0,"players":[]}
  if i["next_batter"]<11:
   p=i.get("batting_xi",TEAMS[i["batting"]]["players"])[i["next_batter"]]; i["next_batter"]+=1; i["striker"]=p; i["batters"][p]["status"]="not out";i["partnership"]["players"]=[p,i["non_striker"]]
  elif i.get("retired_hurt"):
   p=i["retired_hurt"].pop(0);i["striker"]=p;i["batters"][p]["status"]="not out";i["partnership"]["players"]=[p,i["non_striker"]]
  else: i["striker"]=None
 elif (bat_runs if d=="NB" else (0 if d=="WD" else total))%2:
  i["striker"],i["non_striker"]=i["non_striker"],i["striker"]
 if not wicket:bw["streak"]=0
 injury=None;substitute=None
 if legal and not wicket and not forced and not i.get("super_over") and i["legal"]<max_balls(i) and (i["target"] is None or i["runs"]<i["target"]):
  if i["next_batter"]<11 and not i.get("injury_events") and rng.random()<.0008:
   injured=i["striker"];i["batters"][injured]["status"]="retired hurt";i["retired_hurt"].append(injured)
   p=i["batting_xi"][i["next_batter"]];i["next_batter"]+=1;i["striker"]=p;i["batters"][p]["status"]="not out"
   i["partnerships"].append({**i["partnership"],"ended_by":injured,"retired":True})
   i["partnership"]={"runs":0,"balls":0,"players":[p,i["non_striker"]]}
   injury={"player":injured,"kind":"Retired hurt (simulated)","replacement":p};i["injury_events"].append(injury)
  if not i.get("substitute_fielders") and rng.random()<.0005:
   injured=rng.choice([p for p in i["bowling_xi"] if p!=i["bowler"]]);substitute={"player":injured,"kind":"Fielding substitute","replacement":"Reserve fielder"};i["substitute_fielders"][injured]="Reserve fielder"
 if legal: i["free_hit"]=False
 if d=="NB": i["free_hit"]=fmt!="TEST"
 i["milestones"].extend(milestones)
 rain=rain_plan(i,m) if legal else None
 if rain:
  m["rain"]=rain;i["ball_limit"]=rain["revised_balls"];m["break_until"]=time.time()+rain["pause_seconds"];m["break_reason"]="Rain interruption"
 # An over limit reduction never invalidates already bowled overs.
 i["ended"]=i["legal"]>=max_balls(i) or i["wickets"]>=max_wickets(i) or (i["target"] is not None and i["runs"]>=i["target"])
 completed_over=legal and i["legal"]%6==0
 if fmt=="TEST" and not forced and not i["ended"] and completed_over and i["number"]<4 and i["legal"]>=300:
  sums={c:sum(x["runs"] for x in m["innings"] if x["batting"]==c) for c in m["teams"]}
  if i["runs"]>=250 and (i["number"]==1 or sums[i["batting"]]-sums[i["bowling"]]>=250):
   i["ended"]=True;i["declared"]=True
 settled=None
 if completed_over or i["ended"]:
  settled={"match_no":m["match_no"],"innings":i["number"],"over":over,"runs":i["over_runs"]}
  i["overs_runs"].append(i["over_runs"]); i["overs_progress"].append(i["runs"]); i["last_over"]=i["over_balls"][:]
  if completed_over and i["over_conceded"]==0: bw["maidens"]+=1
  i["over_conceded"]=0
  i["over_balls"]=[]; i["over_runs"]=0
  if not i["ended"]:
   i["striker"],i["non_striker"]=i["non_striker"],i["striker"]; i["bowler"]=choose_bowler(i,rng)
 if i["ended"]:
  i["summary"]=highlights(i)
  if fmt=="TEST":
   sums={c:sum(x["runs"] for x in m["innings"] if x["batting"]==c) for c in m["teams"]}
   n=i["number"]; total_balls=sum(x["legal"] for x in m["innings"])
   if n==2 and sums[i["bowling"]]-sums[i["batting"]]>=200:
    m["follow_on"]=True;m["result"]="Follow-on enforced"

   # 120-over per innings and 450-over match demonstration limits.
   winner=None; result=None
   if n==3 and sums[i["batting"]]<sums[i["bowling"]]:winner=i["bowling"];result=f"{TEAMS[winner]['name']} won by an innings and {sums[winner]-sums[i['batting']]} runs"
   elif n==4:
    if i["target"] is not None and i["runs"]>=i["target"]:winner=i["batting"];result=f"{TEAMS[winner]['name']} won by {10-i['wickets']} wickets"
    elif i["wickets"]==10:
     if sums[i["batting"]]==sums[i["bowling"]]:result="Match tied"
     else:winner=i["bowling"];result=f"{TEAMS[winner]['name']} won by {sums[winner]-sums[i['batting']]} runs"
    else:result="Match drawn — simulated time limit"
   elif total_balls>=2700:result="Match drawn — simulated time limit"
   if result:m.update(status="completed",winner=winner,result=result,player_of_match=player_of_match(m),completed=time.time())
  elif i["number"]%2==0:
   a=m["innings"][-2]; diff=i["runs"]-a["runs"]; m["status"]="completed" if diff else "live"
   if diff>0: m["winner"]=i["batting"]; m["result"]=f"{TEAMS[i['batting']]['name']} won the Super Over" if i.get("super_over") else f"{TEAMS[i['batting']]['name']} won by {10-i['wickets']} wickets"
   elif diff<0: m["winner"]=a["batting"]; m["result"]=f"{TEAMS[a['batting']]['name']} won the Super Over" if i.get("super_over") else f"{TEAMS[a['batting']]['name']} won by {-diff} runs"
   else:m["result"]="Scores tied · Super Over next"
   if diff:m["player_of_match"]=player_of_match(m);m["completed"]=time.time()
   else:m["player_of_match"]=None
  if i.get("super_over") and i["number"]%2==1:m["result"]="Super Over chase next"
  if m["status"]!="completed":m["break_until"]=time.time()+8;m["break_reason"]="Follow-on · innings break" if m.get("follow_on") and i["number"]==2 else "Declaration · innings break" if i.get("declared") else "Innings break"
  else:m["break_until"]=time.time()+6;m["break_reason"]="Next fixture"
 if fmt=="TEST" and completed_over and not i["ended"]:
  balls=sum(x["legal"] for x in m["innings"]);phase=balls%540
  if phase in (0,180,360) and balls>0:m["break_until"]=time.time()+7;m["break_reason"]={0:"Stumps",180:"Lunch",360:"Tea"}[phase]
 desc={"W":"WICKET! "+bs["dismissal"],"WD":"Wide ball.","NB":f"No-ball, {bat_runs} off the bat. Free hit next.","B":"One bye.","LB":"One leg-bye.","0":"Dot ball.","1":"One run.","2":"Two runs.","3":"Three runs.","4":"FOUR! Boundary.","6":"SIX! Over the boundary."}[d]
 if i.get("super_over"):settled=None
 if d=="NB" and fmt=="TEST":desc=f"No-ball, {bat_runs} off the bat."
 if review:desc+=" "+review["type"]+": "+review["decision"]+" ("+review["detail"]+")."
 if injury:desc+=" "+injury["player"]+" retired hurt (simulation)."
 if substitute:desc+=" Fielding substitute for "+substitute["player"]+"."
 if i.get("declared"):desc+=" Innings declared."

 if rain:desc+=" Rain interruption; both innings reduced to "+str(rain["revised_overs"])+" overs (demo)."
 telemetry=shot_telemetry(rng,symbol,bat_runs,wicket);telemetry.update(delivery_profile(rng,bowler,telemetry,bat_runs))
 b={"telemetry":telemetry,"review":review,"injury":injury,"substitute":substitute,"declared":i.get("declared",False),"rain":rain,"fatigue":round(fatigue*100),"fitness":fitness,"form":round(form*100,1),"milestones":milestones,"super_over":i.get("super_over",False),"dismissal":bs["dismissal"] if wicket else None,"type":"ball","matchId":"demo","match_no":m["match_no"],"innings":i["number"],"over":over,"legal":i["legal"],"runs":i["runs"],"wickets":i["wickets"],"overs":overs(i["legal"]),"run_rate":rate(i["runs"],i["legal"]),"delivery":symbol,"ball_runs":total,"bat_runs":bat_runs,"extras":extra,"legal_ball":legal,"wicket":wicket,"batter":batter,"bowler":bowler,"target":i["target"],"ended":i["ended"],"commentary":f"{bowler} to {batter}. {desc}","timestamp":time.time(),"state":m}
 return m,b,settled
def invariant(m):
 for i in m["innings"]:
  assert i["runs"]==sum(b["runs"] for b in i["batters"].values())+sum(i["extras"].values())
  assert i["legal"]==sum(b["balls"] for b in i["bowlers"].values())
  assert i["wickets"]==sum(b["wickets"] for b in i["bowlers"].values())+i.get("runouts",0)
  assert all(b["balls"]<=max(bowler_cap(i),i.get("original_bowler_cap",0)) for b in i["bowlers"].values())
  assert i["legal"]<=max_balls(i) and i["wickets"]<=max_wickets(i)
  if not i["ended"]: assert i["striker"]!=i["non_striker"] and i["striker"] and i["non_striker"]
