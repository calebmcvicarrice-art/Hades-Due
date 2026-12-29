(function(){
const $=id=>document.getElementById(id);
const INK='#17120f',CLAY='#c96a32',LIGHT='#e08a4c';
const store={get(k){try{return JSON.parse(localStorage.getItem(k))}catch(e){return null}},set(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};
let S=L.newState();L.stock(S);
let busy=false,view='machine';
const fmt=n=>Math.round(n).toLocaleString('en-US');
const wait=ms=>new Promise(r=>setTimeout(r,ms));

// ---------- sound (all synthesised) ----------
let AC;
function audio(){if(!AC){try{AC=new (window.AudioContext||window.webkitAudioContext)()}catch(e){}}if(AC&&AC.state==='suspended')AC.resume()}
function tone(f,d,type,v,slide,when){if(!AC)return;const t=AC.currentTime+(when||0),o=AC.createOscillator(),g=AC.createGain();o.type=type||'sine';o.frequency.setValueAtTime(f,t);if(slide)o.frequency.exponentialRampToValueAtTime(slide,t+d);g.gain.setValueAtTime(v||.12,t);g.gain.exponentialRampToValueAtTime(.001,t+d);o.connect(g);g.connect(AC.destination);o.start(t);o.stop(t+d)}
const coin=p=>{tone(880*p,.16,'triangle',.12);tone(1320*p,.2,'sine',.08,0,.04)};
const tap=()=>tone(190,.06,'square',.14,60);
const clang=()=>[180,263,421,617].forEach(f=>tone(f,.7,'square',.05,f*.96));
const choke=()=>{for(let i=0;i<14;i++)tone(150-i*7,.16,'sawtooth',.13,60,i*.17)};

// ---------- renderer ----------
const R=new THREE.WebGLRenderer({antialias:true,powerPreference:'high-performance'});
R.setPixelRatio(Math.min(devicePixelRatio,1.75));R.setSize(innerWidth,innerHeight);document.body.prepend(R.domElement);
const W=new THREE.Scene();W.background=new THREE.Color(0x0b0807);W.fog=new THREE.Fog(0x0b0807,8,20);
const C=new THREE.PerspectiveCamera(58,innerWidth/innerHeight,.05,60);C.rotation.order='YXZ';
function fit(){C.aspect=innerWidth/innerHeight;C.fov=C.aspect<1?82:58;C.updateProjectionMatrix();R.setSize(innerWidth,innerHeight)}
addEventListener('resize',fit);fit();

function canvas(w,h,draw){const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');if(draw)draw(g,w,h);const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.userData={c,g};return t}
const mat=o=>new THREE.MeshLambertMaterial(o),basic=o=>new THREE.MeshBasicMaterial(o);
const clay=mat({color:0xc96a32}),ink=mat({color:0x1d1612}),bronze=mat({color:0xa87a2c}),rust=mat({color:0x6e3a20}),stone=mat({color:0x4a4240}),bone=mat({color:0xd8ccb0}),skin=mat({color:0x6d6a78});
function M(geo,m,x,y,z,p){const o=new THREE.Mesh(geo,m);o.position.set(x,y,z);(p||W).add(o);return o}
const box=(a,b,c)=>new THREE.BoxGeometry(a,b,c),cyl=(a,b,h,n)=>new THREE.CylinderGeometry(a,b,h,n||12),ball=r=>new THREE.SphereGeometry(r,14,10),cone=(r,h,n)=>new THREE.ConeGeometry(r,h,n||10),ring=(r,t)=>new THREE.TorusGeometry(r,t,8,20),plane=(a,b)=>new THREE.PlaneGeometry(a,b);
function group(x,y,z,p){const g=new THREE.Group();g.position.set(x,y,z);(p||W).add(g);return g}

// ---------- room ----------
function meander(g,y,w){g.strokeStyle=INK;g.lineWidth=7;for(let x=0;x<w;x+=64){g.beginPath();[[0,48],[54,48],[54,0],[10,0],[10,32],[38,32],[38,16],[24,16]].forEach(p=>g.lineTo(x+p[0],y+p[1]));g.stroke()}}
function warrior(g,x,y){g.fillStyle=g.strokeStyle=INK;g.beginPath();g.arc(x,y,20,0,7);g.fill();g.fillRect(x-4,y-36,30,10);g.beginPath();[[-22,22],[22,22],[10,100],[-10,100]].forEach(p=>g.lineTo(x+p[0],y+p[1]));g.fill();g.lineWidth=11;g.beginPath();g.moveTo(x-6,y+95);g.lineTo(x-30,y+160);g.moveTo(x+6,y+95);g.lineTo(x+32,y+160);g.moveTo(x+40,y-40);g.lineTo(x+40,y+160);g.stroke();g.beginPath();g.arc(x-30,y+55,32,0,7);g.fill();g.strokeStyle=CLAY;g.lineWidth=4;g.beginPath();g.arc(x-30,y+55,20,0,7);g.stroke()}
const speckle=(g,w,h,n,a)=>{for(let i=0;i<n;i++){g.fillStyle=Math.random()<.5?'rgba(0,0,0,'+a+')':'rgba(255,200,150,'+a/3+')';g.fillRect(Math.random()*w,Math.random()*h,2+Math.random()*3,2+Math.random()*3)}};
const wallT=canvas(512,384,(g,w,h)=>{g.fillStyle='#96491f';g.fillRect(0,0,w,h);meander(g,14,w);meander(g,316,w);warrior(g,140,110);warrior(g,390,110);speckle(g,w,h,1400,.3)});wallT.repeat.set(3,1);
const floorT=canvas(512,512,(g,w,h)=>{g.fillStyle='#24170f';g.fillRect(0,0,w,h);speckle(g,w,h,2600,.35);
 for(let row=0;row<8;row++)for(let x=-(row%2)*48;x<w;x+=96){if(Math.random()<.16)continue;const v=36+Math.random()*24|0;g.fillStyle=`rgb(${v+5},${v},${v-3})`;g.fillRect(x+3,row*64+3,88+Math.random()*3,56+Math.random()*3)}
 speckle(g,w,h,2200,.4);for(let i=0;i<14;i++){g.fillStyle='rgba(58,34,18,.75)';g.beginPath();g.ellipse(Math.random()*w,Math.random()*h,12+Math.random()*36,8+Math.random()*22,Math.random()*3,0,7);g.fill()}});floorT.repeat.set(3,3);
const wm=mat({map:wallT});
M(plane(14,4.4),wm,0,2.2,-5);M(plane(14,4.4),wm,0,2.2,6).rotation.y=Math.PI;
M(plane(11,4.4),wm,-5.5,2.2,.5).rotation.y=Math.PI/2;M(plane(11,4.4),wm,7,2.2,.5).rotation.y=-Math.PI/2;
M(plane(14,11),mat({map:floorT}),0,0,.5).rotation.x=-Math.PI/2;
M(plane(14,11),mat({color:0x140e0b}),0,4.4,.5).rotation.x=Math.PI/2;
W.add(new THREE.AmbientLight(0xffe0c0,.5));
const torches=[[-2.6,-4.8],[2.6,-4.8],[6.6,1.5]].map(([x,z])=>{M(cyl(.05,.03,.5),bronze,x,2.3,z);const f=M(cone(.11,.34),basic({color:0xff8a1f}),x,2.7,z);const l=new THREE.PointLight(0xff8a3d,.8,10);l.position.set(x*.93,2.8,z*.9);W.add(l);return{f,l}});

// ---------- slot machine ----------
const mc=group(0,0,-1.2);
M(box(2,.55,.8),ink,0,.28,0,mc);M(box(2.1,1.5,.7),clay,0,1.3,0,mc);M(box(2.2,.1,.85),bronze,0,.58,0,mc);M(box(2.2,.14,.85),ink,0,2.1,0,mc);M(box(1.6,.07,.3),bronze,0,.62,.5,mc);
[-1.07,1.07].forEach(x=>M(cyl(.07,.07,1.5),bronze,x,1.33,.33,mc));
const signT=canvas(512,96,g=>{g.fillStyle=CLAY;g.fillRect(0,0,512,96);g.fillStyle=INK;g.font='bold 56px Georgia';g.textAlign='center';g.fillText("HADES' DUE",256,68)});
M(plane(1.4,.26),basic({map:signT}),0,2.29,.2,mc);
const gridT=canvas(500,400);
M(plane(1.75,1.4),basic({map:gridT}),0,1.34,.356,mc);
const lever=group(1.17,1.2,.1,mc);M(cyl(.035,.035,.7),bronze,0,.35,0,lever);M(ball(.11),mat({color:0x9c2a18}),0,.72,0,lever);

// pottery icons, drawn once
function drawIcon(g,i){g.fillStyle=g.strokeStyle=INK;g.lineCap='round';g.lineJoin='round';g.lineWidth=7;
 const P=(pts)=>{g.beginPath();pts.forEach(p=>g.lineTo(p[0],p[1]));g.fill()},O=(x,y,r)=>{g.beginPath();g.arc(x,y,r,0,7);g.fill()},S_=(pts)=>{g.beginPath();pts.forEach(p=>g.lineTo(p[0],p[1]));g.stroke()};
 if(i===0){P([[34,22],[56,22],[58,58],[82,66],[82,80],[34,80]]);S_([[34,30],[12,18]]);S_([[34,42],[12,34]]);S_([[34,54],[16,50]])}
 if(i===1){[[34,38],[50,38],[66,38],[42,54],[58,54],[50,70]].forEach(p=>O(p[0],p[1],10));S_([[50,26],[56,12],[72,14]])}
 if(i===2){g.beginPath();g.ellipse(50,55,28,34,0,0,7);g.fill();P([[24,30],[26,8],[44,24]]);P([[76,30],[74,8],[56,24]]);g.fillStyle=LIGHT;O(39,42,11);O(61,42,11);g.fillStyle=INK;O(39,42,5);O(61,42,5)}
 if(i===3){g.beginPath();g.arc(30,50,40,-1.2,1.2);g.stroke();g.lineWidth=3;S_([[44,13],[44,87]]);g.lineWidth=6;S_([[14,50],[88,50]]);P([[94,50],[76,40],[76,60]])}
 if(i===4){g.beginPath();g.arc(50,48,28,Math.PI,0);g.fill();P([[22,48],[78,48],[76,86],[60,86],[56,62],[44,62],[40,86],[24,86]]);g.lineWidth=10;g.beginPath();g.arc(50,34,28,3.6,5.8);g.stroke()}
 if(i===5){S_([[50,90],[50,12]]);S_([[24,16],[26,42],[74,42],[76,16]]);P([[50,4],[42,18],[58,18]]);P([[24,8],[16,22],[32,22]]);P([[76,8],[68,22],[84,22]])}
 if(i===6)P([[62,6],[24,56],[46,56],[34,94],[80,40],[56,40]]);
 if(i===7){g.lineWidth=9;S_([[50,92],[50,46]]);S_([[28,8],[30,40],[50,48],[70,40],[72,8]]);P([[28,2],[20,20],[36,20]]);P([[72,2],[64,20],[80,20]]);O(50,92,7)}
}
const SIG={echo:['#2a6cff','E'],gold:['#ffd23d','G'],tooth:['#f4ecd8','T'],ember:['#ff4a1f','+']};
const tiles=[];for(let i=0;i<8;i++){const c=document.createElement('canvas');c.width=c.height=100;const g=c.getContext('2d');g.fillStyle=i===7?'#f0b45a':LIGHT;g.fillRect(0,0,100,100);drawIcon(g,i);tiles.push(c)}
function paint(grid,hi,blur){const g=gridT.userData.g;g.fillStyle=INK;g.fillRect(0,0,500,400);
 for(let k=0;k<20;k++){const x=k%5*100,y=(k/5|0)*100,c=grid[k],spinning=blur&&k%5>=blur.done;
  g.globalAlpha=hi&&!hi.includes(k)?.35:1;
  g.drawImage(tiles[spinning?(Math.random()*8|0):c.i],x+4,y+4+(spinning?Math.random()*14-7:0),92,92);
  if(!spinning&&c.s){const[col,ch]=SIG[c.s];g.strokeStyle=col;g.lineWidth=7;g.strokeRect(x+7,y+7,86,86);g.fillStyle=col;g.beginPath();g.arc(x+80,y+80,15,0,7);g.fill();g.fillStyle=INK;g.font='bold 22px Georgia';g.textAlign='center';g.fillText(ch,x+80,y+88)}
  if(hi&&hi.includes(k)){g.strokeStyle='#fff3b0';g.lineWidth=6;g.strokeRect(x+3,y+3,94,94)}
  g.globalAlpha=1}
 gridT.needsUpdate=true}

// ---------- Hades' window (left wall) ----------
const win=group(-5.45,0,-.6);win.rotation.y=Math.PI/2;
M(plane(1.7,1.5),basic({color:0x050303}),0,1.85,.01,win);
[[0,2.66,2,.14],[0,1.04,2,.14],[-.92,1.85,.14,1.76],[.92,1.85,.14,1.76]].forEach(a=>M(box(a[2],a[3],.55),stone,a[0],a[1],.1,win));
const hades=group(0,0,.03,win);
const head=M(ball(.34),skin,.12,2.02,0,hades);head.scale.set(1,1.15,.5);
M(box(.5,.09,.14),ink,.12,2.14,.14,hades);
const eye=basic({color:0xffc43d});[-.01,.25].forEach(x=>M(ball(.035),eye,x,2.07,.19,hades));
M(cone(.06,.2,4),skin,.12,1.95,.2,hades);
M(cone(.24,.55),ink,.12,1.67,.08,hades).rotation.x=Math.PI;
[-.13,0,.13,.26,.38].forEach((x,i)=>M(cone(.05,i%2?.22:.32,6),bronze,x,2.45,.05,hades));
M(box(1.3,.5,.1),ink,.12,1.32,-.01,hades);
for(let x=-.7;x<=.75;x+=.28)M(cyl(.028,.028,1.5,8),rust,x,1.85,.36,win);
M(cyl(.03,.03,1.7,8),rust,0,2.3,.36,win).rotation.z=Math.PI/2;
const hl=new THREE.PointLight(0x55ffd8,.55,3.2);hl.position.set(.5,1.6,.7);win.add(hl);
// arm: a forearm with a hand, parked behind the bars
const arm=group(.05,1.35,-1.1,win);
M(cyl(.09,.12,1.1),skin,0,0,-.45,arm).rotation.x=Math.PI/2;
const hand=group(0,0,.15,arm);M(box(.26,.07,.24),skin,0,0,0,hand);
const fingers=[-.1,-.035,.035,.1].map(x=>{const f=group(x,0,.11,hand);M(box(.05,.055,.22),skin,0,0,.1,f);return f});
M(box(.06,.055,.18),skin,.17,0,.02,hand).rotation.y=.7;
arm.visible=false;

// ---------- pillars (right side) ----------
const tip=group(5.2,0,3.1);
M(cyl(.16,.22,.7),stone,0,.35,0,tip);M(cyl(.2,.14,.4),clay,0,.9,0,tip);for(let i=0;i<9;i++)M(cone(.04,.11,5),bone,(Math.random()-.5)*.24,1.12+Math.random()*.05,(Math.random()-.5)*.24,tip).rotation.set(Math.random()*3,0,Math.random()*3);
const lid=M(cyl(.22,.22,.06),ink,0,1.2,0,tip);tip.userData={kind:'jar'};
// little god decorations, also used for relic trinkets on the machine
function emblem(g,p,x,y,z,sc){const e=group(x,y,z,p);e.scale.setScalar(sc||1);const m=g<8?mat({color:L.GODS[g].c}):mat({color:g===8?0x5a7a18:0xc9962f});
 if(g===0){M(cyl(.02,.02,.34),bronze,0,0,0,e);[-1,1].forEach(s=>M(box(.16,.05,.02),m,s*.1,.1,0,e).rotation.z=s*.5);M(ring(.06,.012),m,0,-.02,0,e)}
 if(g===1){[[-.07,.04],[0,.05],[.07,.04],[-.035,-.04],[.035,-.04],[0,-.11]].forEach(q=>M(ball(.045),m,q[0],q[1],0,e));M(box(.12,.04,.02),mat({color:0x3f7a2a}),.04,.12,0,e)}
 if(g===2){M(ball(.1),m,0,0,0,e);[-.05,.05].forEach(s=>{M(ball(.03),basic({color:0xffc43d}),s,.02,.09,e);M(cone(.025,.07,4),m,s,.11,0,e)})}
 if(g===3){[-1,1].forEach(s=>{M(cyl(.012,.02,.22),m,s*.07,.06,0,e).rotation.z=-s*.6;M(cyl(.008,.012,.1),m,s*.14,.09,0,e).rotation.z=s*.3});M(ball(.05),bone,0,-.04,0,e)}
 if(g===4){M(cyl(.13,.13,.03),m,0,0,0,e).rotation.x=Math.PI/2;M(cyl(.012,.012,.42),bronze,0,0,.03,e).rotation.z=.6;M(cone(.03,.09,4),bone,-.14,.2,.03,e).rotation.z=.6}
 if(g===5){M(cyl(.016,.016,.36),m,0,-.03,0,e);M(box(.2,.025,.025),m,0,.1,0,e);[-.09,0,.09].forEach(s=>M(cone(.025,.12,4),m,s,.17,0,e))}
 if(g===6){[[.04,.1,-.6],[0,0,1.2],[-.04,-.1,-.6]].forEach(q=>M(box(.05,.15,.03),basic({color:0xffe21f}),q[0],q[1],0,e).rotation.z=q[2])}
 if(g===7){M(cyl(.04,.05,.18),ink,0,-.03,0,e);M(cone(.03,.09),basic({color:0x2fe0c8}),0,.11,0,e);M(ring(.07,.014),stone,.07,-.1,0,e)}
 if(g===8){M(new THREE.OctahedronGeometry(.11),m,0,0,0,e);M(ring(.14,.01),basic({color:0x9aff3a}),0,0,0,e)}
 if(g===9){M(new THREE.DodecahedronGeometry(.09),m,0,0,0,e);M(ring(.12,.012),basic({color:0xfff0a0}),0,0,0,e).rotation.x=1.2}
 return e}
const pillars=[0,1,2,3,4].map(i=>{const a=(i-2)*.82,p=group(5.3+Math.cos(a)*.5,0,a*1.35-.1);p.rotation.y=-Math.PI/2;
 M(box(.62,.12,.62),stone,0,.06,0,p);M(cyl(.19,.23,1),stone,0,.62,0,p);M(box(.56,.1,.56),stone,0,1.17,0,p);
 const glow=basic({color:0xffffff,transparent:true,opacity:.75});const r1=M(ring(.25,.028),glow,0,.2,0,p),r2=M(ring(.23,.028),glow,0,1.09,0,p);r1.rotation.x=r2.rotation.x=Math.PI/2;
 const cracks=group(0,0,0,p);[[0,.5,.22,.5],[.08,.8,.2,-.7],[-.09,.3,.23,-.4]].forEach(q=>M(box(.025,.34,.01),basic({color:0x6ccf20}),q[0],q[1],q[2],cracks).rotation.z=q[3]);
 p.userData={kind:'pillar',i,glow,cracks,top:null,item:null};return p});
function dressShop(){S.shop.forEach((it,i)=>{const u=pillars[i].userData;if(u.top)pillars[i].remove(u.top);if(u.deco)pillars[i].remove(u.deco);
 const r=L.RELICS[it.id],cursed=r&&r.g===8;
 u.glow.color.setHex(cursed?0x4f8f14:L.GODS[it.god].c);u.cracks.visible=!!cursed;
 u.deco=group(0,0,0,pillars[i]);emblem(it.god,u.deco,-.27,.34,.2,.9);emblem(it.god,u.deco,.27,.34,.2,.9);
 u.top=r?emblem(r.g,pillars[i],0,1.5,0,1.5):null});lid.visible=S.refreshed}

// ---------- relics on the machine ----------
const SPOTS=[[-.75,2.38,0],[.75,2.38,0],[-.35,2.55,-.15],[.35,2.55,-.15],[-1.3,1.75,.2],[-1.3,1.25,.2],[-1.3,.8,.2],[1.3,.85,.2],[-.55,.76,.55],[0,.76,.55],[.55,.76,.55],[1.34,1.6,.3]];
let trinkets=[];
function dressMachine(){trinkets.forEach(t=>mc.remove(t));trinkets=S.relics.map((id,i)=>{const p=SPOTS[i%12],e=emblem(L.RELICS[id].g,mc,p[0],p[1],p[2],1);e.userData={kind:'relic',k:i};return e})}

// ---------- camera ----------
const VIEWS={machine:{p:[0,1.62,1.75],yaw:0,pitch:-.09},window:{p:[-3.35,1.7,-.6],yaw:Math.PI/2,pitch:0},shop:{p:[2.3,1.9,0],yaw:-Math.PI/2,pitch:-.2}};
const look={yaw:0,pitch:0};
function go(v){view=v;look.yaw=look.pitch=0;$('card').style.display='none';if(v!=='machine')$('win').textContent='';hud()}
C.position.set(...VIEWS.machine.p);
let down=null;
R.domElement.addEventListener('pointerdown',e=>{audio();down={x:e.clientX,y:e.clientY,lx:e.clientX,ly:e.clientY}});
addEventListener('pointermove',e=>{if(!down)return;look.yaw+=(e.clientX-down.lx)*.004;look.pitch=Math.max(-.6,Math.min(.6,look.pitch+(e.clientY-down.ly)*.003));down.lx=e.clientX;down.ly=e.clientY});
const ray=new THREE.Raycaster();
addEventListener('pointerup',e=>{const d=down;down=null;if(!d||Math.hypot(e.clientX-d.x,e.clientY-d.y)>10||busy)return;
 ray.setFromCamera({x:e.clientX/innerWidth*2-1,y:-e.clientY/innerHeight*2+1},C);
 const hit=ray.intersectObjects([...pillars,tip,lever,...trinkets],true)[0];$('card').style.display='none';if(!hit)return;
 let o=hit.object;while(o&&!o.userData.kind&&o!==lever)o=o.parent;if(!o)return;
 if(o===lever)return pull();
 if(o.userData.kind==='pillar')showPillar(o.userData.i);
 if(o.userData.kind==='jar')showJar();
 if(o.userData.kind==='relic')showRelic(o.userData.k)});
function card(html,buttons){const c=$('card');c.innerHTML=html;(buttons||[]).forEach(([t,fn,off])=>{const b=document.createElement('button');b.textContent=t;b.disabled=!!off;b.style.margin='8px 4px 0';b.onclick=fn;c.appendChild(b)});c.style.display='block'}
const gname=g=>g<8?L.GODS[g].n:g===8?'Cursed':'Sigil';
function showPillar(i){const it=S.shop[i],r=L.RELICS[it.id];if(!r)return card('This pillar is empty until the next round.');
 const full=S.relics.length>=S.slots;
 card(`<b>${r.n}</b> <small>(${gname(r.g)})</small><br>${r.t}`,[[`Buy: ${r.p} teeth`,()=>{if(L.buy(S,i)){coin(1.4);dressShop();dressMachine();save();hud();card(`<b>${r.n}</b> is strapped to your machine.`)}},full||S.teeth<r.p],...(full?[['Slots full: open Relics',openRelics]]:[])])}
function showJar(){card('<b>Tip jar</b><br>Drop 2 teeth to refresh the pillars. Once a round.',[['Refresh: 2 teeth',()=>{if(L.refresh(S)){clang();dressShop();save();hud();card('The pillars grind and change.')}},S.refreshed||S.teeth<2]])}
function showRelic(k){const r=L.RELICS[S.relics[k]];card(`<b>${r.n}</b><br>${r.t}`,[[`Feed to Hades: +${Math.max(1,r.p/2|0)} teeth`,()=>{L.feed(S,k);tap();dressMachine();save();hud();$('card').style.display='none'}]])}
function openRelics(){if(busy)return;$('card').style.display='none';const p=$('panel');p.innerHTML=`<b>Relics ${S.relics.length}/${S.slots}</b><div>Tap one to feed it to Hades for teeth.</div><div id="list"></div>`;
 const l=p.querySelector('#list');S.relics.forEach((id,k)=>{const r=L.RELICS[id],b=document.createElement('button');b.innerHTML=`<b>${r.n}</b><br>${r.t}`;b.onclick=()=>{if(b.dataset.sure){L.feed(S,k);dressMachine();save();hud();openRelics()}else{b.dataset.sure=1;b.innerHTML='Tap again to feed<br><b>'+r.n+'</b>'}};l.appendChild(b)});
 const add=(t,fn,off)=>{const b=document.createElement('button');b.textContent=t;b.disabled=!!off;b.onclick=fn;p.appendChild(b)};
 if(S.slots<12)add(`Buy a slot: ${L.slotPrice(S)} teeth`,()=>{L.buySlot(S);save();hud();openRelics()},S.teeth<L.slotPrice(S));
 const h=document.createElement('div');h.style.fontSize='12px';h.innerHTML='Pays for 3 in a row: '+L.ICONS.map((n,i)=>n+' '+L.PAY[i]).join(', ')+'<br>4 pays 3x, 5 pays 10x. Also V shapes and 2x2 blocks.<br>Sigils: E pays again, G doubles, T drops a tooth, + adds 1x for the round.';p.appendChild(h);
 add('Close',()=>p.style.display='none');p.style.display='flex'}
$('inv').onclick=openRelics;
document.querySelectorAll('#nav [data-v]').forEach(b=>b.onclick=()=>{if(!busy){audio();go(b.dataset.v)}});

// ---------- HUD ----------
function hud(){const d=L.debtOf(S);$('hud').innerHTML=`<span>Debt ${S.debt+1}${S.endless?'':'/15'}: <b>${fmt(d)}</b></span><span>Coins <b>${fmt(S.coins)}</b></span><span>Teeth <b>${S.teeth}</b></span><span>Round <b>${S.round}/3</b></span><span>Spins <b>${S.spins}</b></span>`;
 $('spin').disabled=busy||S.spins<1;$('spin').textContent=view==='machine'?'SPIN':'BACK';if(view!=='machine')$('spin').disabled=busy;
 const t=L.teethFor(S);$('pay').textContent=`Pay Hades (+${t.teeth} teeth)`;$('pay').style.display=S.coins>=d&&!S.dead?'':'none';$('pay').disabled=busy}
const say=t=>{$('msg').textContent=t};
function save(){store.set('hades-run',S.dead?null:S);const best=Math.max(store.get('hades-best')||0,S.debt);store.set('hades-best',best)}

// ---------- tapping fingers when you're in trouble ----------
let nextTap=0,tapStep=0;
function tapping(n){const d=L.debtOf(S);if(busy||S.dead||S.round!==3||S.spins>2||S.coins>=d){return}
 if(n>nextTap){tap();tapStep++;const short=1-S.coins/d;nextTap=n+(tapStep%4===0?900-short*600:240-short*130)}}

// ---------- spinning ----------
async function animate(res){
 const first=res.steps[0];lever.userData.t=performance.now();tone(120,.25,'sawtooth',.08,50);
 for(let f=0;f<=20;f++){const done=Math.max(0,Math.floor((f-8)/2.4));paint(first.grid,null,{done});if(f%3===0)tone(300+f*8,.03,'square',.04);await wait(48)}
 let shown=0,pitch=1;
 for(const step of res.steps){paint(step.grid);if(step.label){say(step.label);await wait(450)}
  const big=step.wins.length>8;
  for(const w of step.wins){for(let k=0;k<Math.min(w.times,6);k++){paint(step.grid,w.c);shown+=w.v*(k===0?1:1)*step.mult;$('win').textContent='+'+fmt(shown);coin(pitch);pitch=Math.min(3,pitch*1.07);if(k)say('AGAIN!');await wait(big?90:260)}}
  if(step.wins.length){paint(step.grid,step.wins.flatMap(w=>w.c));if(step.mult>1)say('x'+(+step.mult.toFixed(1))+' multiplier');await wait(350)}}
 paint(S.grid,res.total?res.steps.flatMap(s=>s.grid===S.grid?s.wins.flatMap(w=>w.c):[]):null);if(!res.total)paint(S.grid);
 else{const last=res.steps.filter(s=>s.wins.length).pop();paint(last.grid,last.wins.flatMap(w=>w.c))}
 $('win').textContent=res.total?'+'+fmt(res.total):'';
 if(res.teeth)say(`+${res.teeth} teeth`);if(res.extra)say('Cerberus: +3 spins')}
async function pull(){
 if(busy)return;audio();if(view!=='machine')return go('machine');if(S.spins<1)return;
 busy=true;$('card').style.display='none';say('');$('win').textContent='';
 const res=L.spin(S);hud();save();
 await animate(res);
 busy=false;hud();
 if(S.spins===0)await finishRound()}
async function finishRound(){
 busy=true;hud();await wait(700);
 if(Math.random()<L.donChance(S)&&S.roundWin>0)await don();
 const r=L.endRound(S);
 if(r==='round'){say(`Round ${S.round}. The pillars shift.`);dressShop();save();busy=false;hud();return}
 busy=false;save();hud();await deadline()}
async function don(){
 go('window');clang();torches.forEach(t=>t.off=true);say('HADES SLAMS THE BARS. DOUBLE OR NOTHING.');await wait(2200);
 trinkets.forEach(t=>t.visible=false);go('machine');say('Your relics go dead...');await wait(1200);
 const r=L.doubleOrNothing(S);save();for(let f=0;f<=24;f++){paint(r.grid,null,{done:Math.max(0,f-18)});tone(90,.08,'square',.1);await wait(85)}
 paint(r.grid,r.win?r.wins.flatMap(w=>w.c):null);say(r.win?`Doubled. +${fmt(r.stake)}`:r.saved?'Aegis saves your winnings.':`Nothing. Hades takes ${fmt(r.stake)}.`);r.win?coin(2):clang();
 await wait(2200);torches.forEach(t=>t.off=false);trinkets.forEach(t=>t.visible=true);hud()}
async function deadline(){
 busy=true;go('window');hud();say('Payment is due.');await wait(1400);
 if(S.coins>=L.debtOf(S)){busy=false;hud();say('Payment is due. Hand it over.');return}
 await death()}
async function armTo(z,ms){const from=arm.position.z,t0=performance.now();arm.visible=true;let k=0;while(k<1){await wait(16);k=Math.min(1,(performance.now()-t0)/ms);arm.position.z=from+(z-from)*k*k*(3-2*k)}}
async function death(){
 busy=true;go('window');hud();say('You came up short.');for(let i=0;i<5;i++){tap();await wait(220-i*30)}
 if(L.miss(S)==='phoenix'){say('Phoenix Ash burns. He lets you off. Once.');dressMachine();dressShop();save();busy=false;hud();return}
 store.set('hades-run',null);store.set('hades-best',Math.max(store.get('hades-best')||0,S.debt));
 hand.rotation.z=Math.PI/2;arm.position.set(.02,1.5,-1.1);look.pitch=-.12;fingers.forEach(f=>f.rotation.x=-.5);
 await armTo(1.6,220);clang();choke();fingers.forEach(f=>f.rotation.x=.2);
 const t0=performance.now();while(performance.now()-t0<2600){const k=(performance.now()-t0)/2600;$('fx').style.opacity=Math.min(1,k*1.3);R.domElement.style.transform=`translate(${(Math.random()-.5)*14*(1-k)}px,${(Math.random()-.5)*14*(1-k)}px)`;await wait(30)}
 const b=$('black');b.style.display='flex';b.innerHTML='';await wait(900);
 b.innerHTML=`<div>WELCOME TO TARTARUS</div><div style="font-size:14px;color:#f0c08a">Debts paid: ${S.debt}</div><button>Try again</button>`;
 b.querySelector('button').onclick=()=>{start(null)}}
async function payNow(){
 if(busy)return;audio();busy=true;$('card').style.display='none';go('window');hud();await wait(900);
 hand.rotation.z=0;fingers.forEach(f=>f.rotation.x=0);arm.position.set(.05,1.45,-1.1);await armTo(.85,800);say('Drop it in.');
 const drops=[];for(let i=0;i<8;i++){const c=M(cyl(.045,.045,.012),mat({color:0xffd23d,emissive:0x553300}),.05+(Math.random()-.5)*.16,2,1+Math.random()*.1,win);drops.push(c);
  for(let f=0;f<7;f++){c.position.y=2-.5*(f/6)*(f/6);await wait(16)}coin(1+i*.08)}
 await wait(300);fingers.forEach(f=>f.rotation.x=-1.2);drops.forEach(c=>win.remove(c));await armTo(-1.1,600);arm.visible=false;
 const r=L.pay(S);if(!r){busy=false;return hud()}
 say(`Paid ${fmt(r.paid)}. He tosses you ${r.teeth} teeth.`+(r.carry?` ${r.carry} spins carried over.`:''));dressShop();save();busy=false;hud();
 if(r.escaped)elysium()}
function elysium(){const p=$('panel');p.innerHTML='<h1 style="color:#ffd23d">ELYSIUM</h1><div>Fifteen debts cleared. Hades releases you.</div><button>Go back for endless mode</button>';p.style.background='radial-gradient(#7a5a10,#0b0807)';p.style.display='flex';[1,1.25,1.5,2].forEach((f,i)=>setTimeout(()=>coin(f),i*200));
 p.querySelector('button').onclick=()=>{S.endless=true;store.set('hades-won',true);save();p.style.display='none';p.style.background='';go('machine')}}
$('spin').onclick=pull;$('pay').onclick=payNow;

// ---------- start ----------
function start(saved){audio();S=saved||L.newState();if(!saved)L.stock(S);busy=false;
 $('title').style.display=$('black').style.display='none';$('fx').style.opacity=0;R.domElement.style.transform='';arm.visible=false;arm.position.z=-1.1;torches.forEach(t=>t.off=false);
 dressShop();dressMachine();paint(S.grid);$('win').textContent='';go('machine');say('Tap the lever or SPIN. Drag to look around.');save();
 if(S.spins===0){if(S.round===3)deadline();else finishRound()}}
const saved=store.get('hades-run'),best=store.get('hades-best')||0;
$('cont').style.display=saved?'':'none';$('cont').onclick=()=>start(saved);$('new').onclick=()=>start(null);
if(best)$('best').textContent='Best: '+best+' debts paid'+(store.get('hades-won')?' · Elysium reached':'');
$('anyway').onclick=()=>$('rot').classList.add('off');
paint(S.grid);dressShop();hud();

(function loop(n){requestAnimationFrame(loop);n=n||0;
 const v=VIEWS[view],p=v.p;C.position.x+=(p[0]-C.position.x)*.09;C.position.y+=(p[1]-C.position.y)*.09;C.position.z+=(p[2]-C.position.z)*.09;
 let dy=v.yaw+look.yaw-C.rotation.y;C.rotation.y+=Math.atan2(Math.sin(dy),Math.cos(dy))*.1;C.rotation.x+=(v.pitch+look.pitch-C.rotation.x)*.1;
 torches.forEach((o,i)=>{const k=Math.sin(n/90+i*2)*.5+Math.sin(n/37+i)*.5;o.f.visible=!o.off;o.f.scale.y=1+k*.18;o.l.intensity=o.off?.08:.8+k*.12});
 hades.position.y=Math.sin(n/900)*.02;
 pillars.forEach((pl,i)=>{const u=pl.userData;u.glow.opacity=.6+Math.sin(n/300+i)*.3;if(u.top){u.top.rotation.y=n/900;u.top.position.y=1.5+Math.sin(n/500+i)*.04}});
 const t=n-(lever.userData.t||-9e9);lever.rotation.x=t<500?Math.sin(t/500*Math.PI)*1.4:0;
 tapping(n);R.render(W,C)})();
window.__t={get S(){return S},go,payNow,death,don,dressShop,dressMachine,hud};
})();
