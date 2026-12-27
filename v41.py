"""Multi-match additions: international bracket scenario tables and PDF scorecards."""
import io,itertools
def group_table(group,results):
 rows={t:{'team':t,'played':0,'won':0,'points':0,'margin':0} for t in group}
 for m in results:
  a,b=m['teams']
  if a not in rows or b not in rows:continue
  win=m.get('winner');runs={t:sum(i['runs'] for i in m.get('innings',[]) if i['batting']==t and not i.get('super_over')) for t in (a,b)}
  for t,other in ((a,b),(b,a)):
   r=rows[t];r['played']+=1;r['won']+=int(win==t);r['points']+=2 if win==t else 1 if not win else 0;r['margin']+=runs[t]-runs[other]
 return sorted(rows.values(),key=lambda r:(-r['points'],-r['margin'],r['team']))
def scenario_table(group,results,qualifiers=2):
 # Enumerate every remaining W/D/L combination equally; not statistical odds.
 known={frozenset(m['teams']) for m in results}
 rest=[p for p in itertools.combinations(group,2) if frozenset(p) not in known]
 rows=group_table(group,results);hits={t:0 for t in group};total=0
 for outcomes in itertools.product((0,1,2),repeat=len(rest)):
  p={r['team']:r['points'] for r in rows};margin={r['team']:r['margin'] for r in rows}
  for (a,b),winner in zip(rest,outcomes):
   p[a]+=2 if winner==0 else 1 if winner==2 else 0;p[b]+=2 if winner==1 else 1 if winner==2 else 0
  for t in sorted(group,key=lambda t:(-p[t],-margin[t],t))[:qualifiers]:hits[t]+=1
  total+=1
 return [{**r,'qualifying_scenario_share':round(100*hits[r['team']]/max(1,total),1),'scenarios':total} for r in rows]
def pdf_scorecard(m,teams):
 from reportlab.lib import colors
 from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
 from reportlab.lib.enums import TA_LEFT
 from reportlab.lib.pagesizes import A4
 from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether
 from xml.sax.saxutils import escape
 buffer=io.BytesIO();styles=getSampleStyleSheet();styles['Title'].textColor=colors.HexColor('#15263c')
 doc=SimpleDocTemplate(buffer,pagesize=A4,title='Krikbuzz simulated scorecard',rightMargin=34,leftMargin=34,topMargin=34,bottomMargin=34)
 def para(t,style='BodyText'):return Paragraph(escape(str(t)),styles[style])
 def tab(headers,data,widths):
  t=Table([headers]+data,colWidths=widths,repeatRows=1)
  t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#193450')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTNAME',(0,1),(-1,-1),'Helvetica'),('FONTSIZE',(0,0),(-1,-1),8.5),('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),6),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#f1f4f8'),colors.white]),('LINEBELOW',(0,0),(-1,-1),.3,colors.HexColor('#d6dee8'))]))
  return t
 def fmt(n):return f'{n//6}.{n%6}'
 story=[para('Krikbuzz Live | Scorecard','Title'),para('SIMULATED MATCH — not a real cricket feed'),para(f"{m.get('title')} · {m.get('format')} · {m.get('venue')}",'Heading2'),para(m.get('result') or 'Live snapshot'),Spacer(1,12)]
 for i in m['innings']:
  story.extend([para(f"{teams[i['batting']]['name']} • Innings {i['number']} — {i['runs']}/{i['wickets']} ({fmt(i['legal'])} overs)",'Heading2')])
  data=[]
  for p,b in i['batters'].items():
   if b['status']=='not bat':continue
   data.append([para(p),para(b.get('dismissal') or b['status']),b['runs'],b['balls'],b['fours'],b['sixes']])
  story.append(tab(['Batter','Dismissal','R','B','4s','6s'],data,[115,197,42,42,42,42]))
  story.append(Spacer(1,8));story.append(para('Extras: '+str(sum(i['extras'].values()))+'  |  Bowling','Heading3'))
  data=[[para(p),fmt(b['balls']),b['maidens'],b['runs'],b['wickets']] for p,b in i['bowlers'].items() if b['balls'] or b['runs']]
  story.append(tab(['Bowler','O','M','R','W'],data,[260,55,55,55,55]));story.append(Spacer(1,12))
 doc.build(story);return buffer.getvalue()
