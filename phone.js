// Drawing for phones (window.PHONE, set by the light copy that tools/phone.py makes). On a PC this file does nothing.
// The room stands still most of the time, so it is lit and drawn once, kept as a picture with its depth, and every frame only what moves is drawn on top.
// Hades gets a picture of his own: he breathes by sliding it up and down a little.
// Whatever starts to move leaves the picture by itself (walk). Things that change without moving need userData.live=true in game.js.
(function(){
if(!window.PHONE)return;
const {R,W,C,speed,kit}=RENDER,{main,pass,shader,post,half,sizes}=kit,KEPT=3,MOVES=4,HIM=5,HIS_BODY=6,HIS_HAIR=7;
const keep=()=>{const t=new THREE.WebGLMultisampleRenderTarget(16,16,half);t.depthTexture=new THREE.DepthTexture(16,16,THREE.UnsignedIntType);sizes.push([t,1]);return t};
const room=keep(),him=keep(),fast=new THREE.WebGLRenderTarget(16,16,half);let rough=1;
const lay=shader({t:{value:room.texture},d:{value:room.depthTexture},h:{value:him.texture},e:{value:him.depthTexture},gain:{value:1},lift:{value:0},glow:{value:0},own:{value:0},px:{value:new THREE.Vector2()}},`uniform sampler2D t,d,h,e;uniform float gain,lift,glow,own;uniform vec2 px;
 void main(){vec3 c=texture2D(t,v).rgb*gain;float z=texture2D(d,v).r;
  if(own>.5){vec2 p=vec2(v.x,v.y-lift*smoothstep(.02,.42,v.y));vec4 a=texture2D(h,p);if(a.a<.996){float y=texture2D(e,p).r;y=min(y,min(min(texture2D(e,p+px).r,texture2D(e,p-px).r),min(texture2D(e,p+vec2(px.x,-px.y)).r,texture2D(e,p+vec2(-px.x,px.y)).r)));
   if(y<z){a.rgb*=1.+glow*step(1.7,min(a.r,a.g));c=a.rgb+c*a.a;if(a.a<.5)z=y;}}}
  gl_FragColor=vec4(c,1.);gl_FragDepthEXT=z;}`);
lay.depthTest=lay.depthWrite=true;lay.depthFunc=THREE.AlwaysDepth;
const grow=shader({t:{value:fast.texture}},'uniform sampler2D t;void main(){gl_FragColor=vec4(texture2D(t,v).rgb,1.);}');
// near things first, so what they hide never gets lit
R.setOpaqueSort((a,b)=>a.renderOrder-b.renderOrder||a.z-b.z);

// ---------- who moves ----------
const known=new WeakMap(),lamps=[];let sum=0,was=-1,dirty=true,noted=false,redo=false;
const sign=o=>{const e=o.matrixWorld.elements,m=o.material,c=m.color;return e[0]*1.13+e[1]*2.31+e[2]*3.77+e[4]*5.39+e[5]*7.93+e[6]*11.3+e[8]*13.7+e[9]*17.1+e[10]*19.9+e[12]*23.3+e[13]*29.1+e[14]*31.7+m.id*37+o.geometry.id*41+(m.emissiveIntensity||0)*43+(c?c.r*47+c.g*53+c.b*59:0)};
const always=o=>!!(o.isSprite||o.material.transparent||o.material.isShaderMaterial||o.userData.live);
const at=new THREE.Vector3(),lp=new THREE.Vector3();
// a shadow is only drawn again when something near its lamp was added, taken away or put somewhere else
const stale=o=>{at.setFromMatrixPosition(o.matrixWorld);lamps.forEach(l=>{if(lp.setFromMatrixPosition(l.matrixWorld).distanceTo(at)<l.distance*.7)l.userData.stale=true})};
// his edges are kept as "how much shines through", whatever the hair does with its own alpha
const cut=m=>{if(m.blending===THREE.CustomBlending)return;m.blending=THREE.CustomBlending;m.blendSrc=THREE.OneFactor;m.blendDst=THREE.ZeroFactor;m.blendSrcAlpha=m.blendDstAlpha=THREE.ZeroFactor;m.needsUpdate=true};
function walk(o,his,moving){if(!o.visible)return;his=his||!!o.userData.him;
 if(o.isMesh||o.isSprite){const s=sign(o);let r=known.get(o);
  if(!r){known.set(o,r={s,live:always(o),moved:false,o});if(his&&!o.isSprite&&!o.material.transparent)cut(o.material);if(!r.live){dirty=noted=true;if(o.castShadow)stale(o)}}
  else if(r.s!==s&&his&&RENDER.turning&&!r.live){r.s=s;redo=true}
  else if(r.s!==s){r.s=s;if(!r.live){r.live=true;dirty=noted=true}r.moved=true}
  else if(moving&&r.moved){r.moved=false;r.live=always(o);if(!r.live){noted=true;if(o.castShadow)stale(o)}}
  if(!r.live)sum+=o.id;o.layers.mask=o.layers.mask&7|1<<(r.live?MOVES:his?HIM:KEPT)|(his&&!r.live&&(!o.isSkinnedMesh||o.material===SKIN.hair)?1<<(o.layers.mask&4?HIS_HAIR:HIS_BODY):0)}
 const c=o.children;for(let i=0;i<c.length;i++)walk(c[i],his,moving)}
// game.js says when something that bends (his arm) starts and stops moving. At rest it lies in the kept picture, shadow and all
RENDER.wake=(o,live)=>{o.userData.live=live;o.castShadow=!live;const r=known.get(o);if(r&&r.live!==live){r.live=live;dirty=noted=true;stale(o)}};
// his head turns or he leans: only his own picture is drawn again. settle: done, now the shadows and the room catch up
RENDER.turning=false;RENDER.settle=o=>{stale(o);dirty=true};
// lamps of the view you are in, always three with shadows and three without, or every material would be rebuilt
let set=null;const shine=[];
function use(list){if(set===list)return;(set||[]).forEach(l=>l.visible=false);set=list;set.forEach(l=>l.visible=true);dirty=true}
// both sides of a strand look the same, and one is half the work
RENDER.lamps=all=>{if(SKIN.hair)SKIN.hair.side=THREE.FrontSide;all.forEach(l=>{l.visible=false;if(l.castShadow){lamps.push(l);l.userData.stale=true}})};RENDER.use=use;
const relit=()=>{let far=false;set.forEach((l,i)=>{const a=shine[i];if(a===undefined||Math.abs(l.intensity-a)>.45*Math.max(a,.3))far=true});return far};

// ---------- a frame ----------
// life is set by game.js: near his window, breath, eyes, how bright the lamp burns, and how far a hit shakes the picture
RENDER.life={near:0,breath:0,eyes:0,lamp:null,x:0,y:0};
const last=new Float32Array(16);let quiet=0,woke=0,lamp0=1,width=0;
// first: layers whose shapes are drawn before the light, so that hidden hair and stone never get lit
function render(to,layers,bg,clear,first){const b=W.background,sm=R.shadowMap;R.setRenderTarget(to);
 if(first){sm.autoUpdate=false;W.background=bg?b:null;first.forEach(([n,m])=>{C.layers.mask=1<<n;W.overrideMaterial=m;R.render(W,C);W.background=null;R.autoClear=false});W.overrideMaterial=null;sm.autoUpdate=true}else{W.background=bg?b:null;R.autoClear=clear}
 C.layers.mask=layers;R.render(W,C);W.background=b;R.autoClear=true;C.layers.mask=1}
let shapes=null,his=null;
let mine=false;
RENDER.draw=time=>{const now=performance.now(),life=RENDER.life;W.updateMatrixWorld();W.autoUpdate=false;
 const e=C.matrixWorld.elements;let moving=false;for(let i=0;i<16;i++){if(Math.abs(e[i]-last[i])>1e-5)moving=true;last[i]=e[i]}
 if(width!==main.width){width=main.width;dirty=true;lay.uniforms.px.value.set(1/main.width,1/main.height);fast.setSize(Math.ceil(main.width*rough),Math.ceil(main.height*rough))}
 quiet=moving?0:quiet+1;sum=0;noted=false;walk(W,false,moving);
 if(sum!==was){was=sum;dirty=true;if(!noted)set.forEach(l=>{if(l.castShadow)l.userData.stale=true})} // something was hidden or taken away: its shadow goes too
 const next=set.find(l=>l.castShadow&&l.userData.stale);if(next){next.userData.stale=false;next.shadow.needsUpdate=true}
 const whole=moving||next||quiet<2;
 if(!shapes){shapes=[[1,kit.solid],[2,kit.hairShape()]];his=[[HIS_BODY,kit.solid],[HIS_HAIR,kit.hairShape()]]}
 speed.whole=(speed.whole||0)+(whole?1:0);speed.all=(speed.all||0)+1;
 if(whole){dirty=true;woke=now;const first=life.near>.02?shapes:null;if(rough<1){render(fast,1,true,true,first);grow.uniforms.t.value=fast.texture;pass(grow,main)}else render(main,1,true,true,first)}
 else{if(dirty||relit()){dirty=false;mine=life.near>.5;render(room,1<<KEPT|(mine?0:1<<HIM),true,true);if(mine)render(him,1<<HIM,false,true,his);set.forEach((l,i)=>shine[i]=l.intensity);lamp0=life.lamp?life.lamp.intensity:1;speed.kept=(speed.kept||0)+1}
  else if(mine&&(redo||RENDER.turning))render(him,1<<HIM,false,true,his);redo=false;
  const u=lay.uniforms,k=Math.min(1,(now-woke)/1200);u.own.value=mine?1:0;life.rise=life.breath*k*.0085;u.lift.value=life.rise;u.glow.value=life.eyes*k;u.gain.value=life.lamp?1+.5*(life.lamp.intensity/lamp0-1):1;
  pass(lay,main);render(main,1<<MOVES,false,false)}
 W.autoUpdate=true;kit.nudge.set(life.x,life.y);post(time);pace(whole)};

// ---------- speed: a picture as sharp as the phone can keep up with ----------
let seen=0,goodFor=0,fell=false;const slow={ms:0,n:0},calm={ms:0,n:0};
function pace(whole){const n=performance.now(),d=n-seen;seen=n;if(d>400)return;const q=whole?slow:calm;q.ms+=d;q.n++;speed.sum=(speed.sum||0)+d;speed.n=(speed.n||0)+1;if(speed.sum>1000){speed.fps=Math.round(1000*speed.n/speed.sum);speed.sum=speed.n=0}
 if(slow.n>=24){const ms=slow.ms/slow.n;slow.ms=slow.n=0;speed.moving=Math.round(1000/ms);const to=ms>40?Math.max(.6,rough-.2):ms<19?Math.min(1,rough+.1):rough;if(Math.abs(to-rough)>.01){rough=to;width=0}}
 if(calm.n>=60){const ms=calm.ms/calm.n;calm.ms=calm.n=0;goodFor++;if(ms>30&&goodFor>1){fell=true;goodFor=0;speed.set(Math.max(360,speed.lines()-90))}else if(ms<18.5&&!fell&&rough===1&&goodFor>5){goodFor=0;speed.set(Math.min(720,speed.lines()+90))}}}
speed.rough=()=>rough;RENDER.fit();
})();
