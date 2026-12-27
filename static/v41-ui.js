'use strict';
// The celebration takes only the existing fixed-size centre delivery area.
let centreEvent=null,centreTimer=null,centreQueue=[],seenCelebration=0;
function clearCentre(){clearTimeout(centreTimer);centreTimer=null;centreEvent=null;centreQueue=[];seenCelebration=0}
function nextCentre(){
 clearTimeout(centreTimer);centreEvent=centreQueue.shift()||null;if(!centreEvent)return;
 centreEvent.until=Date.now()+centreEvent.duration;
 centreTimer=setTimeout(()=>{centreEvent=null;nextCentre();if(match)renderHero()},centreEvent.duration);
}
function queueMilestone(b){
 if(b.seq<=seenCelebration||Date.now()-b.timestamp*1000>10000)return;seenCelebration=b.seq;
 const events=(b.milestones||[]).filter(m=>m.kind==='batting'&&[50,100,150,200].includes(m.value)||m.kind==='hat-trick');
 for(const m of events){
  const label=m.kind==='hat-trick'?'HAT-TRICK!':({50:'HALF CENTURY!',100:'CENTURY!',150:'150 RUNS!',200:'DOUBLE CENTURY!'})[m.value];
  centreQueue.push({channel:activeChannel,matchNo:b.match_no,player:m.player,value:m.kind==='hat-trick'?'3':String(m.value),label,duration:3000});
 }
 if(!events.length&&b.review&&!centreEvent)centreQueue.push({channel:activeChannel,matchNo:b.match_no,player:b.batter,value:b.wicket?'OUT':'NOT OUT',label:b.review.detail||b.review.decision,duration:1800,review:true});
 if(!centreEvent)nextCentre();
}
function centreCelebration(b){
 if(!centreEvent||centreEvent.channel!==activeChannel||centreEvent.matchNo!==match?.match_no||Date.now()>=centreEvent.until)return '';
 return '<div class="delivery-display centre-milestone '+(centreEvent.review?'centre-review':'')+'" data-delivery="'+esc(b?.delivery||'')+'" data-seq="'+esc(b?.seq||0)+'" role="status" aria-live="polite"><strong>'+esc(centreEvent.value)+'</strong><small>'+esc(centreEvent.label)+'</small><span>'+esc(centreEvent.player)+'</span></div>'
}
let liveCards41=[],pinChannel=localStorage.getItem('kb-final-pin')||'',alertList=[];
try{alertList=JSON.parse(localStorage.getItem('kb-final-notices')||'[]');if(!Array.isArray(alertList))alertList=[]}catch{}
function compactChannel(m){
 const i=current(m);return {id:m.id||activeChannel,match_no:m.match_no,teams:m.teams,title:m.title,format:m.format,status:m.status,runs:i.runs,wickets:i.wickets,overs:fmtOvers(i.legal),batting:i.batting,result:m.result,venue:m.venue,seq:m.seq||0};
}
function channelRows(){
 const data=liveCards41.length?liveCards41:(matchesData?.matches||[]).map(compactChannel);
 const map=new Map(data.map(m=>[m.id,m]));if(match)map.set(activeChannel,compactChannel(match));return [...map.values()]
}
const oldStrip41=renderStrip;
renderStrip=function(){
 if(!match)return;
 const list=channelRows();if(!list.length)return oldStrip41();
 $('match-strip').innerHTML=list.map(m=>'<button class="fixture-card channel-card '+(m.id===activeChannel?'current':'')+'" data-channel="'+esc(m.id)+'" aria-pressed="'+(m.id===activeChannel)+'"><div class="fixture-label"><span class="'+(m.status==='live'?'live-label':'')+'">'+(m.status==='live'?'● LIVE':'COMPLETED')+' · '+(m.id==='demo'?'MATCH CENTRE 1':'MATCH CENTRE 2')+'</span><span>'+esc(m.format==='TEST'?'Test':m.format)+'</span></div><div class="fixture-teams">'+mark(m.teams[0],'small')+esc(teamName(m.teams[0]))+' <span class="vs">vs</span> '+mark(m.teams[1],'small')+esc(teamName(m.teams[1]))+'</div><div class="fixture-foot channel-score">'+esc(teamName(m.batting))+' <b>'+m.runs+'/'+m.wickets+'</b> ('+esc(m.overs)+') <span>'+(m.id===activeChannel?'Viewing':'Open →')+'</span></div></button>').join('')+(matchesData?.upcoming||[]).slice(0,1).map(f=>fixtureCard(f)).join('');
 renderPinned()
}
async function refreshChannels(){
 try{const d=await api('/api/v41/live');const prior=liveCards41;liveCards41=d.matches;
  for(const m of liveCards41){const before=prior.find(x=>x.id===m.id);if(before&&before.match_no!==m.match_no)addAlert('Match started',m.title+' · '+m.format,m.id)}
  renderStrip();renderPinned()
 }catch{}
}
async function switchChannel(id,archiveNo=null){
 if(!['demo','arena-2'].includes(id))return;
 if(id===activeChannel&&match&&!archiveNo){setView('live');return}
 switchEpoch++;clearTimeout(retryTimer);const old=socket;socket=null;if(old)old.close();clearCentre();
 activeChannel=id;API='/api/matches/'+id;match=null;feed=[];seq=0;selectedInn=null;lastAnimatedSeq=-1;picks=[];pickStats=null;chatIds.clear();labData=null;labRequest++;fanBusy=false;tourData=null;tourSeason='';seriesName='';askLog=[];asking=false;archived=null;
 setConnection(false);$('hero-teams').innerHTML='<div class="skeleton"></div><div class="skeleton"></div>'; $('hero-over').innerHTML='';$('rr-group').innerHTML='';$('milestone-strip').textContent='';$('tab-content').innerHTML='<div class="loading">Switching match…</div>';
 $('chat-history').innerHTML='<div class="empty">Loading match chat…</div>';$('ask-history').innerHTML='<div class="bubble ai">Ask about this simulated match.</div>';$('leaderboard').innerHTML='<div class="empty">Loading…</div>';
 try{history.replaceState(null,'','/?matchId='+encodeURIComponent(id))}catch{}
 tab='live';setView('live');restoreAsk();await bootstrap();refreshChannels();
 if(archiveNo){try{const d=await api('/api/v41/archive/'+encodeURIComponent(id)+'/'+archiveNo);setView('completed');archived=d.match;selectedInn=null;renderOther()}catch(e){toast(e.message)}}
}
function renderPinned(){
 const el=$('pinned-score'),pin=$('pin-match');if(!el||!pin)return;
 const pdf=$('live-pdf');if(pdf&&match)pdf.href='/api/v41/scorecard/'+encodeURIComponent(activeChannel)+'/'+match.match_no+'.pdf';
 pin.textContent=pinChannel===activeChannel?'Unpin score':'Pin score';
 const m=channelRows().find(x=>x.id===pinChannel);el.hidden=!m||view==='live'&&pinChannel===activeChannel;
 if(m)el.innerHTML='<button data-channel="'+esc(m.id)+'"><small>● PINNED · '+esc(m.format)+'</small><b>'+esc(teamName(m.batting))+' '+m.runs+'/'+m.wickets+' ('+esc(m.overs)+')</b><span>'+esc(m.title)+'</span></button><button id="unpin-score" aria-label="Unpin score">×</button>';
 if($('unpin-score'))$('unpin-score').onclick=()=>{pinChannel='';localStorage.removeItem('kb-final-pin');renderPinned()}
}
$('pin-match').onclick=()=>{pinChannel=pinChannel===activeChannel?'':activeChannel;localStorage.setItem('kb-final-pin',pinChannel);renderPinned()};
$('full-score').onclick=async()=>{const el=document.querySelector('.score-hero');try{if(document.fullscreenElement)await document.exitFullscreen();else if(el.requestFullscreen)await el.requestFullscreen();else toast('Full-screen unavailable in this browser.')}catch(e){toast('Full-screen unavailable')}};
document.addEventListener('click',e=>{const el=e.target.closest?.('[data-channel]');if(el)switchChannel(el.dataset.channel,el.dataset.archive?Number(el.dataset.archive):null)});
const priorSetView41=setView;setView=function(v){priorSetView41(v);renderPinned()};
function addAlert(title,body,channel){alertList.unshift({title,body,channel,time:Date.now()});alertList=alertList.slice(0,40);try{localStorage.setItem('kb-final-notices',JSON.stringify(alertList))}catch{}renderAlerts()}
function renderAlerts(){const el=$('alert-list');if(!el)return;el.innerHTML=alertList.length?alertList.map(x=>'<button class="notice-row" data-channel="'+esc(x.channel)+'"><b>'+esc(x.title)+'</b><span>'+esc(x.body)+'</span><small>'+new Date(x.time).toLocaleTimeString()+'</small></button>').join(''):'<div class="empty">No match alerts yet.</div>';if($('alerts-open'))$('alerts-open').textContent='Alerts'+(alertList.length?' ('+alertList.length+')':'')}
$('alerts-open').onclick=()=>{renderAlerts();$('alerts-dialog').showModal()};$('close-alerts').onclick=()=>$('alerts-dialog').close();$('clear-alerts').onclick=()=>{alertList=[];localStorage.removeItem('kb-final-notices');renderAlerts()};
const priorReceive41=receive;receive=function(b){const valid=b.type==='ball'&&(!b.matchId||b.matchId===activeChannel)&&b.seq>seq;priorReceive41(b);if(valid){if(Date.now()-b.timestamp*1000<10000){for(const m of b.milestones||[])if(m.kind==='batting'||m.kind==='hat-trick')addAlert(m.label,m.player+' · '+b.state.title,activeChannel);if(b.wicket&&v4Notify(b))addAlert('Wicket',b.commentary,activeChannel)}renderPinned()}};
let searchTimer;
$('global-search').oninput=()=>{clearTimeout(searchTimer);const q=$('global-search').value.trim();if(!q){$('global-results').hidden=true;return}searchTimer=setTimeout(async()=>{try{const d=await api('/api/v41/search?q='+encodeURIComponent(q));if(q!==$('global-search').value.trim())return;const el=$('global-results');el.hidden=false;el.innerHTML=d.results.length?d.results.map(r=>'<button class="search-result" '+(r.kind==='match'?'data-channel="'+esc(r.channel)+'" '+(r.archive?'data-archive="'+r.archive+'"':''):r.kind==='player'?'data-player="'+esc(r.name)+'"':'data-search-team="'+esc(r.code)+'"')+'><b>'+esc(r.name)+'</b><small>'+esc(r.description)+'</small></button>').join(''):'<div class="empty">No matches found.</div>'}catch{}},200)};
document.addEventListener('click',e=>{if(e.target.closest?.('.search-result')){$('global-results').hidden=true;$('global-search').value=''}const t=e.target.closest?.('[data-search-team]');if(t){playerFilter=t.dataset.searchTeam;searchText='';setView('players')}});
const priorOther41=renderOther;renderOther=function(){
 if(view==='profile'){pageTitle('Your profile','Virtual achievements, prediction history and match preferences','ACCOUNT');$('other-view').innerHTML=panel('Fan profile',user?'<div id="profile-details">Loading profile…</div>':'<button class="primary-btn" id="profile-signin">Sign in</button>');if(user)loadProfile41();else $('profile-signin').onclick=()=>authDialog();return}
 priorOther41();
 if(view==='live')renderPinned();
 if(view==='home')$('other-view').insertAdjacentHTML('afterbegin',panel('Live channels',channelRows().map(m=>'<button class="fixture-card channel-card" data-channel="'+esc(m.id)+'"><b>'+esc(m.title)+'</b><span class="fixture-foot">'+esc(m.format)+' · '+esc(teamName(m.batting))+' '+m.runs+'/'+m.wickets+' ('+esc(m.overs)+')</span></button>').join('')));
 if(view==='teams')loadRecords41();
 if(view==='players')loadForm41();
 if(view==='completed'&&archived&&$('archive-report')){$('other-view').insertAdjacentHTML('beforeend',panel('Download scorecard','<a class="primary-btn" href="/api/v41/scorecard/'+encodeURIComponent(archived.id||activeChannel)+'/'+archived.match_no+'.pdf" download>Download PDF scorecard</a>'))}
};
const beforeAccount41=updateAccount;updateAccount=function(){beforeAccount41();if(view==='profile')renderOther()};
async function loadProfile41(){try{const d=await api('/api/v41/profile');if(!$('profile-details'))return;$('profile-details').innerHTML='<h3>'+esc(d.user.name)+'</h3><p class="small-text">'+esc(d.user.email)+'</p>'+mini([['Prediction points',d.points],['Correct predictions',d.exact],['Settled',d.settled]])+'<div class="achievement-list">'+d.achievements.map(a=>'<span class="tag">'+esc(a)+'</span>').join('')+'</div>'+table(['Channel','Match','Over','Prediction','Points'],d.predictions.map(r=>({cells:[esc(r.mid),r.match_no,r.over,esc(r.bucket),r.points??'Pending']})))+'<p><button class="primary-btn" data-view="fan">Manage favourites</button></p>'}catch(e){if($('profile-details'))$('profile-details').textContent=e.message}}
setInterval(refreshChannels,2500);
setTimeout(()=>{refreshChannels();renderAlerts();try{const q=new URLSearchParams(location.search);const n=Number(q.get('match_no'));if(n>0)switchChannel(activeChannel,n)}catch{}},1200);

async function loadRecords41(){
 $('other-view').insertAdjacentHTML('beforeend','<div id="records-41"></div>');try{const d=await api('/api/v41/records');if(!$('records-41'))return;$('records-41').innerHTML=panel('Simulated team rankings',table(['Team','P','W','Rating'],d.rankings.map(r=>({cells:[mark(r.team,'small')+' '+esc(teamName(r.team)),r.played,r.wins,r.rating+'%']})))+'<p class="small-text">'+esc(d.method)+'</p>')+panel('Venue performance',d.venues.length?table(['Venue','Team','P','Wins','Runs'],d.venues.map(r=>({cells:[esc(r.venue),esc(teamName(r.team)),r.played,r.wins,r.runs]}))):'<p class="small-text">Complete matches to populate venue records.</p>')}catch(e){if($('records-41'))$('records-41').textContent=e.message}
}
function loadForm41(){
 $('other-view').insertAdjacentHTML('beforeend',panel('Player recent form','<form id="form41-form" class="form-grid"><label>Player<select id="form41-player">'+options(Object.values(teams).flatMap(t=>t.players||[]))+'</select></label><button class="primary-btn">View form</button></form><div id="form41-result"></div>'));
 $('form41-form').onsubmit=async e=>{e.preventDefault();try{const d=await api('/api/v41/player-form?name='+encodeURIComponent($('form41-player').value));if(!$('form41-result'))return;const max=Math.max(1,...d.form.map(x=>x.runs));$('form41-result').innerHTML=d.form.length?'<div class="form-bars">'+d.form.map(x=>'<div><span>'+esc(x.format)+' #'+x.match+'</span><i style="width:'+x.runs/max*100+'%"></i><b>'+x.runs+' R · '+x.wickets+' W</b></div>').join('')+'</div>':'<p class="small-text">No completed matches for this player yet.</p>'}catch(e){toast(e.message)}}
}
