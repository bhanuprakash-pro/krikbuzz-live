'use strict';
// V4 extension layered over the V3.1 compact match centre.
let labData=null,labRequest=0,labBatter='',labBowler='',fanPrefs={teams:[],players:[]},fanLoaded=false,seriesName='',fanBusy=false;
const v4Formats=['T20','ODI','TEST'],v4Pitch=['Balanced','Green','Dry','Flat'],v4Weather=['Clear','Overcast','Rain'];
const options=(xs,selected='')=>xs.map(x=>'<option value="'+esc(x)+'" '+(x===selected?'selected':'')+'>'+esc(x==='TEST'?'Test':teamName(x))+'</option>').join('');
function v4Conditions(){
 if(!match||!$('v4-conditions'))return;
 const left=match.break_until?Math.max(0,Math.ceil(match.break_until-Date.now()/1000)):0;
 const pause=match.simulation?.paused?' · Simulator paused':left?' · '+(match.break_reason||'Break')+' '+left+'s':'';
 $('v4-conditions').textContent=(match.pitch||'Balanced')+' pitch · '+(match.weather||'Clear')+' (simulated)'+(match.day_night?' · Day/night':'')+(match.stage?' · '+match.stage:'')+(match.rain?' · Reduced to '+match.rain.revised_overs+' overs':'')+pause;
 if(online&&match.simulation?.paused)$('simulation-chip').textContent='Simulation paused';else if(online)$('simulation-chip').textContent=left?'Play resumes in '+left+'s':'● Simulation running';
}
const oldHero=renderHero;renderHero=function(){oldHero();v4Conditions()};
setInterval(v4Conditions,500);
function v4Notify(b){return !fanPrefs.teams.length&&!fanPrefs.players.length||fanPrefs.teams.some(c=>b.state.teams.includes(c))||fanPrefs.players.includes(b.batter)||fanPrefs.players.includes(b.bowler)}
async function loadPrefs(){if(!token){fanPrefs={teams:[],players:[]};return}try{fanPrefs=await api('/api/v4/favourites')}catch{}}
const oldAccount=updateAccount;updateAccount=function(){oldAccount();loadPrefs()};
const oldRenderTab=renderTab;
renderTab=function(){
 if(tab==='lab'){if(!$('lab-pitch')||!$('tab-content').contains(document.activeElement))renderLab();else showLabGraphs();return}
 oldRenderTab();
 if(tab==='live'&&match){
  const target=$('tab-content').querySelector('.panel');
  const b=feed[0];if(target&&b?.telemetry){
   const el=document.createElement('div');el.className='delivery-mini';el.innerHTML='<div><span class="small-text">LAST DELIVERY · SYNTHETIC TRACKING</span><b>'+esc(b.telemetry.length_name)+' · '+esc(b.delivery)+'</b><span class="small-text">'+esc(b.review?.decision||b.commentary)+'</span><span class="small-text">Bowler fitness '+(b.fitness??'—')+'% · fatigue '+(b.fatigue??'—')+'%</span></div><canvas id="mini-pitch" width="130" height="78" aria-label="Last ball pitch and direction"></canvas>';
   target.append(el);drawPitch($('mini-pitch'),[b],true);animatePitch($('mini-pitch'),b)
  }
 }
};
function drawPitch(canvas,balls,mini=false){
 if(!canvas)return;const c=canvas.getContext('2d'),w=canvas.width,h=canvas.height;
 c.clearRect(0,0,w,h);c.fillStyle='#1b674e';c.fillRect(0,0,w,h);c.fillStyle='#d6c6a0';
 const x=w*.29,y=h*.12,pw=w*.42,ph=h*.76;c.fillRect(x,y,pw,ph);
 c.strokeStyle='#faf5d7';c.lineWidth=1.5;[.16,.84].forEach(t=>{c.beginPath();c.moveTo(x,y+ph*t);c.lineTo(x+pw,y+ph*t);c.stroke()});
 c.strokeStyle='#4d3f2b';c.lineWidth=1.5;[.11,.89].forEach(t=>{for(let k=-1;k<2;k++){c.beginPath();c.moveTo(w/2+k*4,y+ph*t-6);c.lineTo(w/2+k*4,y+ph*t+3);c.stroke()}});
 const list=balls.filter(b=>b.telemetry).slice(0,mini?1:100).reverse();
 list.forEach((b,k)=>{const d=b.telemetry,px=x+pw*d.line,py=y+ph*d.length;const latest=k===list.length-1;
  c.fillStyle=d.wicket?'#ec5061':d.runs>=4?'#ffd273':'#e9f7f3';c.globalAlpha=latest?1:.5;c.beginPath();c.arc(px,py,latest?4:3,0,Math.PI*2);c.fill();c.globalAlpha=1;
  if(latest){c.strokeStyle='#fff';c.setLineDash([3,3]);c.beginPath();c.moveTo(w/2,y+ph*.1);c.lineTo(px,py);c.lineTo(w/2,y+ph*.9);c.stroke();c.setLineDash([])}
 });
}
function animatePitch(canvas,b){
 if(!canvas||!b.telemetry||document.documentElement.dataset.motion==='off'||window.matchMedia('(prefers-reduced-motion: reduce)').matches)return;
 const copy=document.createElement('canvas');copy.width=canvas.width;copy.height=canvas.height;copy.getContext('2d').drawImage(canvas,0,0);
 const c=canvas.getContext('2d'),w=canvas.width,h=canvas.height,t=b.telemetry,px=w*.29+w*.42*t.line,py=h*.12+h*.76*t.length,start=performance.now();
 function frame(now){if(!canvas.isConnected)return;const f=Math.min(1,(now-start)/600);c.clearRect(0,0,w,h);c.drawImage(copy,0,0);if(f<1){const k=f<.58?f/.58:(f-.58)/.42;const x=f<.58?w/2+(px-w/2)*k:px+(w/2-px)*k;const y=f<.58?h*.2+(py-h*.2)*k:py+(h*.8-py)*k;c.fillStyle='#fff2c8';c.beginPath();c.arc(x,y,3.4,0,Math.PI*2);c.fill();requestAnimationFrame(frame)}}
 requestAnimationFrame(frame)
}
function drawWagon(canvas,balls){
 if(!canvas)return;const c=canvas.getContext('2d'),w=canvas.width,h=canvas.height,r=Math.min(w,h)*.44,x=w/2,y=h/2;c.clearRect(0,0,w,h);
 c.fillStyle='#1c6a50';c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fill();c.strokeStyle='#e2efd990';c.lineWidth=1;c.stroke();
 c.beginPath();c.arc(x,y,r*.56,0,Math.PI*2);c.setLineDash([4,5]);c.stroke();c.setLineDash([]);c.fillStyle='#d4c5a0';c.fillRect(x-9,y-17,18,34);
 balls.filter(b=>b.telemetry?.angle!=null).slice(0,180).reverse().forEach(b=>{const d=b.telemetry,a=d.angle*Math.PI/180;c.strokeStyle=d.runs===6?'#71eabc':d.runs===4?'#ffd273':'#eff5e7a0';c.lineWidth=d.runs>=4?2:1;c.beginPath();c.moveTo(x,y);c.lineTo(x+r*d.radius*Math.cos(a),y+r*d.radius*Math.sin(a));c.stroke()});
}
function labBalls(){const map=new Map();(labData?.matchId===activeChannel&&labData?.match_no===match?.match_no?labData.deliveries:[]).forEach(b=>map.set(b.seq,b));feed.forEach(b=>map.set(b.seq,b));return [...map.values()].sort((a,b)=>b.seq-a.seq)}
function showLabGraphs(){if(!match||tab!=='lab')return;
 const balls=labBalls().filter(b=>b.innings===current().number);
 drawPitch($('lab-pitch'),balls.filter(b=>!labBowler||b.bowler===labBowler));drawWagon($('lab-wagon'),balls.filter(b=>!labBatter||b.batter===labBatter));
 const x=$('lab-sample');if(x)x.textContent=balls.length+' recent deliveries in this innings · synthetic tracking · latest 240 indexed deliveries per match.';
 const shots={};balls.filter(b=>!labBatter||b.batter===labBatter).forEach(b=>{const t=b.telemetry?.shot;if(t&&t!=='No scoring shot')shots[t]=(shots[t]||0)+1});if($('shot-breakdown'))$('shot-breakdown').textContent=Object.entries(shots).map(([k,v])=>k+' '+v).join(' · ')||'Waiting for scoring shots';const latest=balls[0];if($('lab-latest'))$('lab-latest').textContent=latest?latest.bowler+' → '+latest.batter+' · '+(latest.telemetry?.length_name||'')+' · '+(latest.telemetry?.delivery_type||'')+' · '+(latest.telemetry?.speed_kph||'—')+' km/h · '+(latest.telemetry?.shot||'')+' · '+latest.delivery:'Waiting for deliveries';
}
function renderLab(){
 if(!match)return;document.querySelectorAll('[data-tab]').forEach(x=>x.classList.toggle('active',x.dataset.tab===tab));const i=current(),d=labData?.matchId===activeChannel&&labData?.match_no===match.match_no?labData:null;
 const batters=Object.keys(i.batters),bowlers=Object.keys(i.bowlers);if(!batters.includes(labBatter))labBatter='';if(!bowlers.includes(labBowler))labBowler='';
 const content=$('tab-content'),rainValues=['rain-score','rain-first','rain-chase'].map(id=>$(id)?.value),rainText=$('rain-output')?.textContent;
 const highlights=labBalls().filter(b=>b.wicket||b.bat_runs>=4||b.review||b.rain).slice(0,16);
 const impact=d?.impact||[];
 content.innerHTML=panel('Match lab · ball tracking','<div class="lab-grid"><div class="lab-visual"><div class="lab-heading"><b>Pitch map</b><select id="lab-bowler" aria-label="Filter bowler"><option value="">All bowlers</option>'+options(bowlers,labBowler)+'</select></div><canvas id="lab-pitch" width="300" height="250" aria-label="Synthetic pitching map"></canvas><p class="small-text">White · other balls, gold · boundaries, red · wicket</p></div><div class="lab-visual"><div class="lab-heading"><b>Wagon wheel</b><select id="lab-batter" aria-label="Filter batter"><option value="">All batters</option>'+options(batters,labBatter)+'</select></div><canvas id="lab-wagon" width="300" height="250" aria-label="Synthetic batter shot map"></canvas><p class="small-text">Gold · four, green · six, white · other runs</p></div></div><p class="small-text" id="lab-sample"></p><p class="small-text" id="lab-latest"></p><p class="small-text" id="shot-breakdown"></p>')+
 panel('Manhattan · runs by completed over','<div class="manhattan" id="manhattan"></div><p class="small-text">Current innings · '+esc(teamName(i.batting))+'</p>')+
 panel('Worm · cumulative progression','<canvas id="progress-chart" width="820" height="280" role="img" aria-label="Cumulative score by over"></canvas><div class="chart-legend">'+match.innings.filter(x=>!x.super_over).map(x=>'<span><i style="background:'+esc(teams[x.batting]?.color)+'"></i>'+esc(teamName(x.batting))+' · Inn '+x.number+'</span>').join('')+'</div>')+
 panel('Highlights timeline',highlights.length?highlights.map(b=>'<div class="timeline-row">'+ballSymbol(b.delivery)+'<span>'+esc(b.overs)+' · Inn '+b.innings+'</span><p>'+esc(b.commentary||b.review?.decision||'')+'</p></div>').join(''):'<p class="small-text">Highlights will appear here.</p>')+
 panel('Player of the match · live impact',impact.length?table(['Player','Impact points'],impact.slice(0,6).map(p=>({cells:[playerPhoto(p.name)+' '+esc(p.name),p.impact]})))+'<p class="small-text">Synthetic rating: 1 per run, 24 per wicket, 3 per maiden.</p>':'<div class="empty">Loading impact statistics…</div>')+
 panel('Match preview & report','<div class="lab-grid"><div><h3>Pre-match context</h3><ul class="summary-list">'+(d?.preview||[]).map(x=>'<li>'+esc(x)+'</li>').join('')+'</ul></div><div><h3>Match analysis</h3><ul class="summary-list">'+(d?.report||match.analysis_summary||[]).map(x=>'<li>'+esc(x)+'</li>').join('')+'</ul></div></div><button class="primary-btn" id="ai-report">Ask Gemini for verified report</button><button class="link-button" id="share-score">Share scorecard</button>')+
 panel('Rain target calculator','<p class="small-text">Educational proportional-overs example, NOT official DLS. Actual simulated rain interruptions shorten both innings equally.</p><form id="rain-form" class="form-grid"><label>First innings runs<input type="number" id="rain-score" min="0" max="2000" value="150" required></label><label>First innings overs<input type="number" id="rain-first" min="1" max="50" value="20" required></label><label>Reduced chase overs<input type="number" id="rain-chase" min="1" max="50" value="15" required></label><button class="primary-btn">Calculate</button></form><p id="rain-output" role="status"></p>');
 ['rain-score','rain-first','rain-chase'].forEach((id,k)=>{if(rainValues[k]!=null)$(id).value=rainValues[k]});if(rainText)$('rain-output').textContent=rainText;
 $('lab-batter').onchange=e=>{labBatter=e.target.value;showLabGraphs()};$('lab-bowler').onchange=e=>{labBowler=e.target.value;showLabGraphs()};
 const vals=i.overs_runs,max=Math.max(1,...vals);$('manhattan').innerHTML=vals.length?vals.map((v,k)=>'<div class="mh-col" title="Over '+(k+1)+': '+v+' runs"><b>'+v+'</b><i style="height:'+Math.max(1,v/max*100)+'%"></i><small>'+(k+1)+'</small></div>').join(''):'<div class="empty">Waiting for the first over.</div>';
 drawLine();showLabGraphs();
 $('ai-report').onclick=()=>{setView('live');tab='live';renderTab();ask('Match analysis and summary');$('ask-history').scrollIntoView({behavior:'smooth'})};
 $('share-score').onclick=shareScore;
 $('rain-form').onsubmit=async e=>{e.preventDefault();try{const r=await api('/api/v4/rain-estimate?score='+$('rain-score').value+'&first_overs='+$('rain-first').value+'&chase_overs='+$('rain-chase').value);$('rain-output').textContent='Illustrative target: '+r.target+' runs. '+r.method}catch(err){$('rain-output').textContent=err.message}};
}
async function loadLab(){if(!match)return;const req=++labRequest;try{const d=await api('/api/v4/insights?match_no='+match.match_no);if(req===labRequest&&d.matchId===activeChannel&&d.match_no===match?.match_no){labData=d;if(view==='live'&&tab==='lab'&&!$('tab-content').contains(document.activeElement))renderLab()}}catch(e){if(tab==='lab')toast(e.message)}}
async function shareScore(m=match){
 if(!m?.innings)m=match;if(!m)return;const txt='Krikbuzz Live | SIMULATED '+(m.format||'T20')+'\n'+m.innings.map(i=>teamName(i.batting)+' '+i.runs+'/'+i.wickets+' ('+fmtOvers(i.legal)+')').join('\n')+'\n'+(m.result||'Live match')+'\n'+location.origin+'/?matchId='+encodeURIComponent(m.id||activeChannel)+(m.status==='completed'?'&match_no='+m.match_no:'');
 try{if(navigator.share)await navigator.share({title:'Krikbuzz scorecard',text:txt});else{await navigator.clipboard.writeText(txt);toast('Scorecard copied')}}catch(e){if(e.name!=='AbortError'){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([txt],{type:'text/plain'}));a.download='krikbuzz-scorecard.txt';a.click();URL.revokeObjectURL(a.href)}}
}
const oldReceive=receive;
receive=function(b){const previous=match?.match_no;oldReceive(b);if(b.type==='ball'){
 if(previous!==match?.match_no)labData=null;
 if(view==='live'&&tab==='lab'&&(b.legal%6===0||b.ended||!labData))loadLab();
 if(view==='fan'&&(previous!==match?.match_no||b.ended)&&!$('fan-content')?.contains(document.activeElement))loadFan();
 }};
const oldSetView=setView;
setView=function(v){oldSetView(v);if(v==='fan')loadFan();if(v==='players')requestAnimationFrame(addPlayerTools);if(v==='teams')loadTeamForm();if(v==='tournament')loadSeries()};
document.addEventListener('click',e=>{if(e.target.closest('[data-tab="lab"]'))loadLab()});
const oldOther=renderOther;
renderOther=function(){
 if(view==='fan'){pageTitle('Fan hub','Make predictions, follow players and build a virtual squad','FAN ZONE');$('other-view').innerHTML='<div id="fan-content">'+panel('Fan hub','<div class="loading">Loading fan activity…</div>')+'</div>';return}
 if(view==='admin'&&user?.role==='admin'){renderAdmin();return}
 oldOther();
 if(view==='players')addPlayerTools();
 if(view==='completed'&&archived){
  const n=archived.match_no;$('other-view').insertAdjacentHTML('beforeend',panel('Post-match report','<div id="archive-report"><p class="small-text">Loading verified report…</p></div><button class="primary-btn" id="archive-ai">Gemini-assisted report</button><button class="link-button" id="archive-share">Share scorecard</button>'));
  const renderReport=d=>{if($('archive-report')&&archived?.match_no===n)$('archive-report').innerHTML='<ul class="summary-list">'+d.lines.map(x=>'<li>'+esc(x)+'</li>').join('')+'</ul><p class="small-text">'+(d.ai?'Gemini selected verified report order':'Verified data report')+'</p>'};
  api('/api/v4/insights?match_no='+n).then(d=>renderReport({lines:d.report,ai:false})).catch(e=>{if($('archive-report'))$('archive-report').textContent=e.message});
  $('archive-ai').onclick=async()=>{try{renderReport(await api('/api/v4/report?match_no='+n))}catch(e){toast(e.message)}};
  $('archive-share').onclick=()=>shareScore(archived);
 }
 if(view==='upcoming'){
  [...$('other-view').querySelectorAll('.result-card')].forEach((el,k)=>{const f=matchesData?.upcoming?.[k];if(!f)return;const block=document.createElement('div');block.innerHTML='<p class="small-text">'+esc(f.pitch||'Balanced')+' · '+esc(f.weather||'Clear')+'</p><button class="link-button">Pre-match analysis</button><div class="preview-response"></div>';el.append(block);block.querySelector('button').onclick=async()=>{try{const d=await api('/api/v4/report?kind=preview&match_no='+f.match_no);block.querySelector('.preview-response').innerHTML='<ul class="summary-list">'+d.lines.map(x=>'<li>'+esc(x)+'</li>').join('')+'</ul><p class="small-text">'+(d.ai?'Gemini selected verified context':'Verified simulation context')+'</p>'}catch(e){toast(e.message)}}});
 }
 if(view==='teams'&&!$('team-form'))$('other-view').insertAdjacentHTML('afterbegin','<div id="team-form"></div>');
 if(view==='tournament'&&!$('custom-series'))$('other-view').insertAdjacentHTML('beforeend','<div id="custom-series"></div>');
};
async function loadTeamForm(){
 try{const d=await api('/api/v4/team-form');if($('team-form'))$('team-form').innerHTML=panel('Team form · simulated results',table(['Team','Played','Wins','Last five','Win streak'],d.teams.map(r=>({cells:[mark(r.team,'small')+' '+esc(teamName(r.team)),r.played,r.wins,r.recent.length?r.recent.map(x=>'<span class="form-letter '+(x==='W'?'won':x==='L'?'lost':'')+'">'+x+'</span>').join(''):'—',r.win_streak]}))))}catch(e){if($('team-form'))$('team-form').textContent=e.message}
}
function addPlayerTools(){
 if(view!=='players'||$('h2h-box'))return;
 const names=Object.values(teams).flatMap(t=>t.players||[]);
 $('other-view').insertAdjacentHTML('afterbegin','<div id="h2h-box">'+panel('Batter vs bowler · head-to-head','<form id="h2h-form" class="form-grid"><label>Batter<select id="h2h-bat">'+options(names)+'</select></label><label>Bowler<select id="h2h-bowl">'+options(names,names.at(-1))+'</select></label><label>Format<select id="h2h-format"><option value="all">All formats</option>'+options(v4Formats)+'</select></label><button class="primary-btn">Compare</button></form><div id="h2h-output" aria-live="polite"></div>')+'<div id="career-ranking"></div></div>');
 $('h2h-form').onsubmit=async e=>{e.preventDefault();try{const d=await api('/api/v4/head-to-head?batter='+encodeURIComponent($('h2h-bat').value)+'&bowler='+encodeURIComponent($('h2h-bowl').value)+'&format='+$('h2h-format').value);$('h2h-output').innerHTML=mini([['Runs',d.runs],['Legal balls',d.legal_balls],['Dismissals',d.dismissals],['Fours',d.fours],['Sixes',d.sixes],['Deliveries',d.deliveries]])}catch(err){$('h2h-output').textContent=err.message}};
 api('/api/players').then(({players:p})=>{if(!$('career-ranking'))return;const bats=[...p].sort((a,b)=>b.runs-a.runs).filter(x=>x.runs).slice(0,5),bowls=[...p].sort((a,b)=>b.wickets-a.wickets).filter(x=>x.wickets).slice(0,5);$('career-ranking').innerHTML='<div class="other-grid">'+panel('Career batting rankings',capRows(bats,'runs'))+panel('Career bowling rankings',capRows(bowls,'wickets'))+'</div>'}).catch(()=>{});
}
async function loadSeries(){
 try{const d=await api('/api/v4/series'+(seriesName?'?name='+encodeURIComponent(seriesName):''));if(!$('custom-series'))return;const customNames=d.names.filter(n=>n!=='Demo series');if(!customNames.length){$('custom-series').innerHTML='';return}if(!customNames.includes(d.name)){seriesName=customNames[0];return loadSeries()}$('custom-series').innerHTML=panel('Custom tournament standings','<label class="small-text">Tournament<select id="custom-series-select">'+options(customNames,d.name)+'</select></label>'+table(['Team','P','W','L','D','Pts'],d.standings.map(r=>({cells:[mark(r.team,'small')+' '+esc(teamName(r.team)),r.played,r.won,r.lost,r.drawn,r.points]})))+'<p class="small-text">'+d.queued+' queued fixtures · grouped by tournament name.</p>');$('custom-series-select').onchange=e=>{seriesName=e.target.value;loadSeries()}}catch(e){if($('custom-series'))$('custom-series').textContent=e.message}
}
async function loadFan(){
 if(fanBusy)return;fanBusy=true;const fanEpoch=switchEpoch;
 try{
  const pollData=await api('/api/v4/poll');
  const f=token?await api('/api/v4/fantasy'):null;
  if(token)await loadPrefs();
  if(fanEpoch!==switchEpoch||view!=='fan'||!$('fan-content'))return;
  const sum=Object.values(pollData.votes).reduce((a,b)=>a+b,0);
  const pollHtml=Object.entries(pollData.votes).map(([t,n])=>'<button class="poll-choice" data-vote="'+esc(t)+'" '+(pollData.closed?'disabled':'')+'>'+mark(t,'small')+'<span>'+esc(teamName(t))+'</span><b>'+n+' vote'+(n===1?'':'s')+'</b><i style="width:'+(sum?n/sum*100:0)+'%"></i></button>').join('');
  const pref=token?'<form id="pref-form"><div class="pref-grid">'+Object.keys(teams).map(t=>'<label><input type="checkbox" name="team" value="'+esc(t)+'" '+(fanPrefs.teams.includes(t)?'checked':'')+'> '+esc(teamName(t))+'</label>').join('')+'</div><label class="small-text">Favourite players (Ctrl+click to select several)<select id="fav-players" multiple size="6">'+Object.values(teams).flatMap(t=>t.players||[]).map(p=>'<option '+(fanPrefs.players.includes(p)?'selected':'')+'>'+esc(p)+'</option>').join('')+'</select></label><button class="primary-btn">Save preferences</button></form><p class="small-text">When wicket alerts are enabled, favourites filter match alerts. No favourites means all alerts.</p>':'<button class="primary-btn" id="fan-login">Sign in to save preferences</button>';
  let fantasyHtml='<p>Sign in to pick a virtual squad before the next match starts.</p><button class="link-button" id="fantasy-login">Sign in</button>';
  if(f){
   const pool=f.next.teams.flatMap(t=>f.next.lineups?.[t]||teams[t].players);
   const existing=f.records.find(x=>x.match_no===f.next.match_no),chosen=existing?.players||pool.slice(0,3);
   fantasyHtml='<p><b>Match '+f.next.match_no+' · '+esc(f.next.title)+' · '+esc(f.next.format)+'</b></p><p class="small-text">'+esc(f.scoring)+'</p><form id="fantasy-form" class="form-grid"><label>Player 1<select id="fantasy-1">'+options(pool,chosen[0])+'</select></label><label>Player 2<select id="fantasy-2">'+options(pool,chosen[1])+'</select></label><label>Player 3<select id="fantasy-3">'+options(pool,chosen[2])+'</select></label><label>Captain<select id="fantasy-captain">'+options(chosen,existing?.captain||chosen[0])+'</select></label><button class="primary-btn">Save virtual squad</button><button class="link-button" type="button" id="suggest-fantasy">Suggest virtual team</button></form>'+table(['Match','Squad','Points','Status'],f.records.map(r=>({cells:[r.match_no,esc(r.players.map(p=>p+(p===r.captain?' (C)':'')).join(', ')),r.points,esc(r.status)]})));
  }
  $('fan-content').innerHTML='<div class="other-grid">'+panel('Who will win? · Match '+pollData.match_no,pollHtml+'<p class="small-text">'+sum+' votes · sign in to vote or change your choice.</p>')+panel('Your favourites',pref)+'</div>'+panel('Fantasy cricket · virtual points',fantasyHtml)+panel('Share match','<button class="primary-btn" id="fan-share">Share or copy current scorecard</button>');
  $('fan-share').onclick=shareScore;
  document.querySelectorAll('[data-vote]').forEach(el=>el.onclick=async()=>{if(!user)return authDialog();try{await api('/api/v4/poll',{team:el.dataset.vote});await loadFan()}catch(e){toast(e.message)}});
  ['fan-login','fantasy-login'].forEach(id=>{if($(id))$(id).onclick=()=>authDialog()});
  if($('pref-form'))$('pref-form').onsubmit=async e=>{e.preventDefault();try{fanPrefs=await api('/api/v4/favourites',{teams:[...e.currentTarget.querySelectorAll('input:checked')].map(x=>x.value),players:[...$('fav-players').selectedOptions].map(x=>x.value)});toast('Preferences saved')}catch(err){toast(err.message)}};
  if($('fantasy-form')){
   $('suggest-fantasy').onclick=async()=>{try{const d=await api('/api/v41/fantasy-suggestion');d.players.forEach((p,k)=>$('fantasy-'+(k+1)).value=p);setCaptain();$('fantasy-captain').value=d.captain;toast(d.method)}catch(e){toast(e.message)}};
   const currentChoices=()=>[1,2,3].map(i=>$('fantasy-'+i).value);
   const setCaptain=()=>{const selected=$('fantasy-captain').value;$('fantasy-captain').innerHTML=options([...new Set(currentChoices())],selected)};
   [1,2,3].forEach(k=>$('fantasy-'+k).onchange=setCaptain);
   $('fantasy-form').onsubmit=async e=>{e.preventDefault();try{await api('/api/v4/fantasy',{match_no:f.next.match_no,players:currentChoices(),captain:$('fantasy-captain').value});toast('Virtual squad saved');loadFan()}catch(err){toast(err.message)}};
  }
 }catch(e){if(fanEpoch===switchEpoch&&$('fan-content'))$('fan-content').innerHTML=panel('Fan hub','<p>'+esc(e.message)+'</p>')}finally{if(fanEpoch===switchEpoch)fanBusy=false}
}
const priorAccount=updateAccount;updateAccount=function(){priorAccount();if(view==='fan')loadFan()};
function renderAdmin(){
 pageTitle('Administration','Control the selected match channel and queue custom fixtures','ADMIN');
 const codes=Object.keys(teams);
 $('other-view').innerHTML=panel('Simulation control','<div id="admin-status" class="small-text">Loading server status…</div><form id="control-form" class="form-grid"><label>Seconds per delivery<input type="number" min=".25" max="30" step="any" id="control-speed" value="2.8" required></label><label>Playback<select id="control-paused"><option value="0">Running</option><option value="1">Paused</option></select></label><button class="primary-btn">Apply controls</button></form><div class="admin-actions"><button id="simulate" class="primary-btn">Simulate next ball</button><button id="backup-btn" class="link-button">Download database backup</button></div>')+
 panel('Schedule custom match','<form id="fixture-form" class="form-grid"><label>Team A<select id="team-a">'+options(codes,codes[0])+'</select></label><label>Team B<select id="team-b">'+options(codes,codes[1])+'</select></label><label>Match format<select id="fixture-format">'+options(v4Formats)+'</select></label><label>Pitch<select id="fixture-pitch">'+options(v4Pitch)+'</select></label><label>Lighting<select id="fixture-light"><option value="0">Day match</option><option value="1">Day/night match</option></select></label><label>Weather<select id="fixture-weather">'+options(v4Weather)+'</select></label><label>Venue<input id="fixture-venue" value="Krikbuzz Cricket Ground" maxlength="100" required></label><label>Tournament name<input id="fixture-series" value="Custom series" maxlength="80" required></label><details class="full-span"><summary>Playing XI order & simulated abilities</summary><p class="small-text">Reorder the supplied 11 players for each team, separated by commas. Optional rating override applies to the chosen player for this fixture only.</p><label>Team A batting order<textarea id="xi-a" rows="3"></textarea></label><label>Team B batting order<textarea id="xi-b" rows="3"></textarea></label><label>Override player<select id="rating-player"><option value="">No override</option></select></label><div class="form-grid"><label>Batting<input id="rating-bat" type="number" min="20" max="95" value="75"></label><label>Bowling<input id="rating-bowl" type="number" min="20" max="95" value="70"></label><label>Aggression<input id="rating-agg" type="number" min="20" max="95" value="65"></label></div></details><button class="primary-btn">Queue fixture</button></form><p class="small-text">Queued fixtures start after the current match. A Test uses a 120-over per innings / 450-over match demonstration time cap.</p>')+
 panel('Create international round-robin tournament','<form id="series-form" class="form-grid"><label>Tournament name<input id="series-title" maxlength="80" required value="International Challenge"></label><label>Format<select id="series-format">'+options(v4Formats)+'</select></label><label>Pitch<select id="series-pitch">'+options(v4Pitch)+'</select></label><label>Weather<select id="series-weather">'+options(v4Weather)+'</select></label><div class="pref-grid full-span">'+codes.map(c=>'<label><input type="checkbox" name="series-team" value="'+c+'" '+'checked'+'> '+esc(teamName(c))+'</label>').join('')+'</div><button class="primary-btn">Queue all fixtures</button></form>')+
 panel('Upcoming custom queue','<div id="admin-queue"></div>')+
 panel('Recovery','<p class="small-text">The backup contains account and both match channels data. Keep it private. Stop the server before using restore_backup.py; instructions in README.</p>');
 const resetXI=()=>{const a=$('team-a').value,b=$('team-b').value;$('xi-a').value=teams[a].players.join(', ');$('xi-b').value=teams[b].players.join(', ');$('rating-player').innerHTML='<option value="">No override</option>'+options([...new Set([...teams[a].players,...teams[b].players])])};
 $('team-a').onchange=resetXI;$('team-b').onchange=resetXI;resetXI();
 $('control-form').onsubmit=async e=>{e.preventDefault();try{const d=await api('/api/v4/admin/control',{paused:$('control-paused').value==='1',interval:Number($('control-speed').value)});if(match)match.simulation=d;toast('Controls updated');v4Conditions()}catch(err){toast(err.message)}};
 $('simulate').onclick=async()=>{try{await api(API+'/simulate',{});toast('Delivery generated');loadAdmin()}catch(e){toast(e.message)}};
 $('fixture-form').onsubmit=async e=>{e.preventDefault();const a=$('team-a').value,b=$('team-b').value,p=$('rating-player').value;try{await api('/api/v4/admin/queue',{teams:[a,b],format:$('fixture-format').value,day_night:$('fixture-light').value==='1',pitch:$('fixture-pitch').value,weather:$('fixture-weather').value,venue:$('fixture-venue').value,tournament_name:$('fixture-series').value,lineups:{[a]:$('xi-a').value.split(',').map(x=>x.trim()),[b]:$('xi-b').value.split(',').map(x=>x.trim())},ratings:p?{[p]:{batting:Number($('rating-bat').value),bowling:Number($('rating-bowl').value),aggression:Number($('rating-agg').value)}}:{}});toast('Fixture queued');loadAdminQueue();refreshMatches()}catch(err){toast(err.message)}};
 $('series-form').onsubmit=async e=>{e.preventDefault();try{const d=await api('/api/v4/admin/series',{teams:[...e.currentTarget.querySelectorAll('input[name=series-team]:checked')].map(x=>x.value),knockout:false,format:$('series-format').value,pitch:$('series-pitch').value,weather:$('series-weather').value,tournament_name:$('series-title').value});toast(d.scheduled+' fixtures queued');loadAdminQueue();refreshMatches()}catch(err){toast(err.message)}};
 $('backup-btn').onclick=async()=>{try{const r=await fetch('/api/v4/admin/backup',{headers:{Authorization:'Bearer '+token}});if(!r.ok)throw Error('Backup failed');const a=document.createElement('a');a.href=URL.createObjectURL(await r.blob());a.download='krikbuzz_v4_backup.db';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000);toast('Database backup downloaded')}catch(err){toast(err.message)}};
}
async function loadAdminQueue(){try{const d=await api('/api/v4/admin/queue');if(!$('admin-queue'))return;$('admin-queue').innerHTML=d.queue.length?d.queue.map(f=>'<div class="queue-row"><div><b>'+esc(f.title)+' · '+esc(f.format)+'</b><p class="small-text">'+esc(f.venue)+' · '+esc(f.pitch)+' · '+esc(f.weather)+' · '+esc(f.tournament_name)+'</p></div><button class="link-button" data-remove-fixture="'+f.id+'">Remove</button></div>').join(''):'<p class="small-text">No custom fixtures. Default T20 rotation continues.</p>';document.querySelectorAll('[data-remove-fixture]').forEach(el=>el.onclick=async()=>{try{await api('/api/v4/admin/queue/'+el.dataset.removeFixture,undefined,{method:'DELETE'});loadAdminQueue();refreshMatches()}catch(e){toast(e.message)}})}catch(e){if($('admin-queue'))$('admin-queue').textContent=e.message}}
const baseLoadAdmin=loadAdmin;loadAdmin=async function(){await baseLoadAdmin();try{const c=await api('/api/v4/control');if($('control-speed'))$('control-speed').value=c.interval;if($('control-paused'))$('control-paused').value=c.paused?'1':'0';loadAdminQueue()}catch(e){toast(e.message)}};
