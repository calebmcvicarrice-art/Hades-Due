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
// ---------- light shapes ----------
// A turning camera needs the whole room again every frame, and then a phone drowns in triangles, not in pixels. So while the camera moves every shape is drawn with about a fifth of them.
// tools/phone.py makes them (models/lite_*.js, boot.js hangs each one on its shape as lite). Shadows are always drawn with the light shapes
// balls and rings that game.js made itself: the same with half the steps, if nobody bent them
const half2=(n,least)=>Math.max(least,Math.round(n/2)),plain=g=>{const p=g.parameters;if(!p||!g.index||g.index.count<1500)return null;const q=g.type==='SphereGeometry'?new THREE.SphereGeometry(p.radius,half2(p.widthSegments,10),half2(p.heightSegments,7),p.phiStart,p.phiLength,p.thetaStart,p.thetaLength):g.type==='TorusGeometry'?new THREE.TorusGeometry(p.radius,p.tube,half2(p.radialSegments,5),half2(p.tubularSegments,16),p.arc):null;if(!q)return null;
 g.computeBoundingBox();q.computeBoundingBox();const e=g.boundingBox.max.distanceTo(q.boundingBox.max)+g.boundingBox.min.distanceTo(q.boundingBox.min);if(e>.08*p.radius||Object.keys(g.attributes).some(k=>!q.attributes[k]&&k!=='uv2'))return null;if(g.attributes.uv2)q.setAttribute('uv2',q.attributes.uv);return q};
function light(g){if(g.lite!==undefined)return g.lite;const q=plain(g);if(q){if(!g.boundingSphere)g.computeBoundingSphere();q.boundingSphere=g.boundingSphere;q.full=g}return g.lite=q}
const dress=(o,few)=>{const g=o.geometry,f=g.full||g,w=few&&light(f)||f;if(w!==g)o.geometry=w};
{const old=R.shadowMap.render;R.shadowMap.render=function(l,s,c){if(!l.some(x=>x.shadow.needsUpdate))return old.call(this,l,s,c);const back=[];s.traverseVisible(o=>{if(o.isMesh&&o.castShadow&&!o.geometry.full){back.push(o);dress(o,true)}});old.call(this,l,s,c);back.forEach(o=>dress(o,false))}}
// the same kind of material in a row, and near things first within that: the processor has less to tell the graphics card
const kinds=new WeakMap(),names=new Map(),kind=(m,o)=>{let k=kinds.get(m);if(k===undefined){const n=[m.type,!!m.skinning,!!m.emissiveMap,!!m.map,!!m.aoMap,!!m.normalMap,!!m.vertexColors,!!m.alphaTest,m.side,m.customProgramCacheKey(),o.receiveShadow].join();if(!names.has(n))names.set(n,names.size);kinds.set(m,k=names.get(n))}return k};
R.setOpaqueSort((a,b)=>a.renderOrder-b.renderOrder||(swinging?kind(a.material,a.object)-kind(b.material,b.object):0)||a.z-b.z);let swinging=false;

// ---------- flames and glows ----------
// There are about sixty flames and fifty glows in the room. Drawn one by one they took a phone longer than everything else that moves together, so all flames go in one draw and all glows in another.
// game.js marks them with userData.crowd. They stay where they are in the scene, only their numbers are collected every frame
const plate=new THREE.PlaneGeometry(1,1),crowd=(n,wide,parts,m)=>{const g=new THREE.InstancedBufferGeometry(),data=new THREE.InstancedInterleavedBuffer(new Float32Array(n*wide),wide,1).setUsage(THREE.DynamicDrawUsage);g.index=plate.index;g.setAttribute('position',plate.attributes.position);g.setAttribute('uv',plate.attributes.uv);
 parts.forEach(([name,size,from])=>g.setAttribute(name,new THREE.InterleavedBufferAttribute(data,size,from)));g.instanceCount=0;Object.assign(m,{transparent:true,depthTest:true,depthWrite:false,blending:THREE.AdditiveBlending});const o=new THREE.Mesh(g,m);o.frustumCulled=false;o.renderOrder=-1;W.add(o);return{o,g,data,a:data.array,n:0,max:n,wide}};
const glows=crowd(200,9,[['at',4,0],['tint',4,4],['tall',1,8]],new THREE.ShaderMaterial({uniforms:{t:{value:null}},vertexShader:'attribute vec4 at,tint;attribute float tall;varying vec2 v;varying vec4 k;void main(){v=uv;k=tint;vec4 p=viewMatrix*vec4(at.xyz,1.);p.xy+=position.xy*vec2(at.w,tall);gl_Position=projectionMatrix*p;}',fragmentShader:'uniform sampler2D t;varying vec2 v;varying vec4 k;void main(){vec4 c=texture2D(t,v);gl_FragColor=vec4(k.rgb*c.rgb,k.a*c.a);}'}));
let flames=null;const fireplace=m=>{const q=m.fragmentShader,own='uniform float time,seed,wide,gain,speed,soft;uniform vec3 a,b,c;';if(!q.includes(own))console.warn('the fire in game.js changed');
 return crowd(120,24,[['f0',4,0],['f1',4,4],['f2',4,8],['f3',4,12],['f4',4,16],['f5',4,20]],new THREE.ShaderMaterial({uniforms:{time:{value:0}},vertexShader:'attribute vec4 f0,f1,f2,f3,f4,f5;varying vec2 v;varying vec4 ga,gb,gc;varying vec2 gd;void main(){v=uv;ga=f3;gb=f4;gc=f5;gd=vec2(f0.w,f1.w);gl_Position=projectionMatrix*viewMatrix*vec4(f0.xyz*position.x+f1.xyz*position.y+f2.xyz,1.);}',
  fragmentShader:q.replace(own,'uniform float time;varying vec4 ga,gb,gc;varying vec2 gd;\n#define seed gd.y\n#define soft gd.x\n#define wide gc.w\n#define gain ga.w\n#define speed gb.w\n#define a ga.xyz\n#define b gb.xyz\n#define c gc.xyz\n')}))};
const long=(e,i)=>Math.sqrt(e[i]*e[i]+e[i+1]*e[i+1]+e[i+2]*e[i+2]);
// false: draw this one the ordinary way. Whatever is nearer than the dark veil behind a relic you hold up has to come after it
function join(o){const e=o.matrixWorld.elements,m=o.material,q=C.matrixWorldInverse.elements;if(RENDER.life.veil&&-(q[2]*e[12]+q[6]*e[13]+q[10]*e[14]+q[14])<1.5)return false;
 if(o.userData.crowd==='glow'){if(m.blending!==THREE.AdditiveBlending||glows.n>=glows.max)return false;if(m.opacity<.003)return true;if(!glows.o.material.uniforms.t.value)glows.o.material.uniforms.t.value=m.map;const c=m.color;glows.a.set([e[12],e[13],e[14],long(e,0),c.r,c.g,c.b,m.opacity,long(e,4)],glows.n++*9);return true}
 if(!flames)flames=fireplace(m);if(flames.n>=flames.max)return false;const u=m.uniforms,a=u.a.value,b=u.b.value,c=u.c.value,s=o.geometry.parameters,w=s.width,h=s.height;flames.o.material.uniforms.time.value=u.time.value;
 flames.a.set([e[0]*w,e[1]*w,e[2]*w,u.soft.value,e[4]*h,e[5]*h,e[6]*h,u.seed.value,e[12],e[13],e[14],0,a.r,a.g,a.b,u.gain.value,b.r,b.g,b.b,u.speed.value,c.r,c.g,c.b,u.wide.value],flames.n++*24);return true}
const gather=()=>[glows,flames].forEach(q=>{if(!q)return;q.g.instanceCount=q.n;q.data.updateRange.offset=0;q.data.updateRange.count=Math.max(1,q.n)*q.wide;q.data.needsUpdate=true;q.o.visible=q.n>0;q.n=0});

// ---------- who moves ----------
const known=new WeakMap(),lamps=[];let sum=0,was=-1,dirty=true,noted=false,redo=false;
const sign=o=>{const e=o.matrixWorld.elements,m=o.material,c=m.color;return e[0]*1.13+e[1]*2.31+e[2]*3.77+e[4]*5.39+e[5]*7.93+e[6]*11.3+e[8]*13.7+e[9]*17.1+e[10]*19.9+e[12]*23.3+e[13]*29.1+e[14]*31.7+m.id*37+(o.geometry.full||o.geometry).id*41+(m.emissiveIntensity||0)*43+(c?c.r*47+c.g*53+c.b*59:0)};
const always=o=>!!(o.isSprite||o.material.transparent||o.material.isShaderMaterial||o.userData.live);
const at=new THREE.Vector3(),lp=new THREE.Vector3();
// a shadow is only drawn again when something near its lamp was added, taken away or put somewhere else
const stale=o=>{at.setFromMatrixPosition(o.matrixWorld);lamps.forEach(l=>{if(lp.setFromMatrixPosition(l.matrixWorld).distanceTo(at)<l.distance*.7)l.userData.stale=true})};
// his edges are kept as "how much shines through", whatever the hair does with its own alpha
const cut=m=>{if(m.blending===THREE.CustomBlending)return;m.blending=THREE.CustomBlending;m.blendSrc=THREE.OneFactor;m.blendDst=THREE.ZeroFactor;m.blendSrcAlpha=m.blendDstAlpha=THREE.ZeroFactor;m.needsUpdate=true};
function walk(o,his,moving,few){if(!o.visible)return;his=his||!!o.userData.him;const many=o.userData.crowd;
 if(many&&join(o))o.layers.mask=0;else if(o.isMesh||o.isSprite){if(many)o.layers.mask=1;if(o.isMesh)dress(o,few);const s=sign(o);let r=known.get(o);
  if(!r){known.set(o,r={s,live:always(o),moved:false,o});if(his&&!o.isSprite&&!o.material.transparent)cut(o.material);if(!r.live){dirty=noted=true;if(o.castShadow)stale(o)}}
  else if(r.s!==s&&his&&RENDER.turning&&!r.live){r.s=s;redo=true}
  else if(r.s!==s){r.s=s;if(!r.live){r.live=true;dirty=noted=true}r.moved=true}
  else if(moving&&r.moved){r.moved=false;r.live=always(o);if(!r.live){noted=true;if(o.castShadow)stale(o)}}
  if(!r.live)sum+=o.id;o.layers.mask=o.layers.mask&7|1<<(r.live?MOVES:his?HIM:KEPT)|(his&&!r.live&&(!o.isSkinnedMesh||o.material===SKIN.hair)?1<<(o.layers.mask&4?HIS_HAIR:HIS_BODY):0)}
 const c=o.children;for(let i=0;i<c.length;i++)walk(c[i],his,moving,few)}
// game.js says when something that bends (his arm) starts and stops moving. At rest it lies in the kept picture, shadow and all
RENDER.wake=(o,live)=>{o.userData.live=live;o.castShadow=!live;const r=known.get(o);if(r&&r.live!==live){r.live=live;dirty=noted=true;stale(o)}};
// his head turns or he leans: only his own picture is drawn again. settle: done, now the room catches up, and his shadow as soon as you are near enough to see it
RENDER.turning=false;let owed=null;RENDER.settle=o=>{owed=o;dirty=true};
// lamps of the view you are in, always three with shadows and three without, or every material would be rebuilt
let set=null;const shine=[];
function use(list){if(set===list)return;(set||[]).forEach(l=>l.visible=false);set=list;set.forEach(l=>l.visible=true);dirty=true}
// both sides of a strand look the same, and one is half the work
RENDER.lamps=all=>{if(SKIN.hair)SKIN.hair.side=THREE.FrontSide;all.forEach(l=>{l.visible=false;if(l.castShadow){lamps.push(l);l.userData.stale=true}})};RENDER.use=use;
const relit=()=>{let far=false;set.forEach((l,i)=>{const a=shine[i];if(a===undefined||Math.abs(l.intensity-a)>.45*Math.max(a,.3))far=true});return far};

// ---------- a frame ----------
// life is set by game.js: near his window, breath, eyes, how bright the lamp burns, and how far a hit shakes the picture
RENDER.life={veil:false,near:0,breath:0,eyes:0,lamp:null,x:0,y:0};
const last=new Float32Array(16);let quiet=0,woke=0,lamp0=1,width=0;
// first: layers whose shapes are drawn before the light, so that hidden hair and stone never get lit
function render(to,layers,bg,clear,first){const b=W.background,sm=R.shadowMap;R.setRenderTarget(to);
 if(first){sm.autoUpdate=false;W.background=bg?b:null;first.forEach(([n,m])=>{C.layers.mask=1<<n;W.overrideMaterial=m;R.render(W,C);W.background=null;R.autoClear=false});W.overrideMaterial=null;sm.autoUpdate=true}else{W.background=bg?b:null;R.autoClear=clear}
 C.layers.mask=layers;R.render(W,C);W.background=b;R.autoClear=true;C.layers.mask=1}
let shapes=null,his=null;
let mine=false;
RENDER.draw=time=>{const now=performance.now(),life=RENDER.life;W.updateMatrixWorld();W.autoUpdate=false;
 const e=C.matrixWorld.elements;let moving=false;for(let i=0;i<16;i++){if(Math.abs(e[i]-last[i])>1e-5)moving=true;last[i]=e[i]}
 if(width!==main.width){width=main.width;dirty=true;lay.uniforms.px.value.set(1/main.width,1/main.height);fast.setSize(Math.ceil(main.width*rough),main.height)}
 swinging=moving;quiet=moving?0:quiet+1;sum=0;noted=false;C.matrixWorldInverse.copy(C.matrixWorld).invert();
 if(owed&&life.near>.02&&!moving){stale(owed);owed=null}
 // just after a turn the shadows that waited are drawn, still with the light shapes: the full ones only have to be drawn once, for the kept picture
 walk(W,false,moving,moving||quiet<2||quiet<8&&set.some(l=>l.castShadow&&l.userData.stale));gather();
 if(sum!==was){was=sum;dirty=true;if(!noted)set.forEach(l=>{if(l.castShadow)l.userData.stale=true})} // something was hidden or taken away: its shadow goes too
 // a lamp's shadow is the whole room six times over, so it waits until the camera stands still
 const next=set.find(l=>l.castShadow&&l.userData.stale&&(!moving||!l.userData.drawn));if(next){next.userData.stale=false;next.userData.drawn=true;next.shadow.needsUpdate=true}
 const whole=moving||next||quiet<2;
 if(!shapes){shapes=[[1,kit.solid],[2,kit.hairShape()]];his=[[HIS_BODY,kit.solid],[HIS_HAIR,kit.hairShape()]]}
 speed.whole=(speed.whole||0)+(whole?1:0);speed.all=(speed.all||0)+1;
 if(whole){dirty=true;woke=now;const first=life.near>.02?shapes:null;if(rough<1){render(fast,1,true,true,first);grow.uniforms.t.value=fast.texture;pass(grow,main)}else render(main,1,true,true,first)}
 else{if(dirty||relit()){dirty=false;mine=life.near>.5;render(room,1<<KEPT|(mine?0:1<<HIM),true,true);if(mine)render(him,1<<HIM,false,true,his);set.forEach((l,i)=>shine[i]=l.intensity);lamp0=life.lamp?life.lamp.intensity:1;speed.kept=(speed.kept||0)+1}
  else if(mine&&(redo||RENDER.turning))render(him,1<<HIM,false,true,his);redo=false;
  const u=lay.uniforms,k=Math.min(1,(now-woke)/1200);u.own.value=mine?1:0;life.rise=life.breath*k*.0085;u.lift.value=life.rise;u.glow.value=life.eyes*k;u.gain.value=life.lamp?1+.5*(life.lamp.intensity/lamp0-1):1;
  pass(lay,main);render(main,1<<MOVES,false,false)}
 // nobody reads how far away things are after this, so the phone need not write it down
 R.getContext().invalidateFramebuffer&&R.getContext().invalidateFramebuffer(36160,[36096]);
 W.autoUpdate=true;kit.nudge.set(life.x,life.y);post(time,whole);pace(whole)};

// ---------- speed: 720 lines at least, the user asked for that, and up to 900 if the phone is bored ----------
let seen=0,goodFor=0;const slow={ms:0,n:0},calm={ms:0,n:0},LEAST=720,MOST=900;
function pace(whole){const n=performance.now(),d=n-seen;seen=n;if(d>400||speed.hold)return;const q=whole?slow:calm;q.ms+=d;q.n++;speed.sum=(speed.sum||0)+d;speed.n=(speed.n||0)+1;if(speed.sum>1000){speed.fps=Math.round(1000*speed.n/speed.sum);speed.sum=speed.n=0}
 if(slow.n>=24){const ms=slow.ms/slow.n;slow.ms=slow.n=0;speed.moving=Math.round(1000/ms);
  // while the camera swings the whole room is drawn again. A phone that cannot keep up gets fewer columns for that moment, never fewer lines
  // If that did not make it faster the pixels were not the trouble, and it gets its sharp picture back
  if(tried&&ms>tried*.88){vain=true;rough=1;width=0}tried=0;if(vain)return;
  const to=ms>34?Math.max(.5,rough-.17):ms<20?Math.min(1,rough+.17):rough;if(Math.abs(to-rough)>.01){if(to<rough)tried=ms;rough=to;width=0}}
 if(calm.n>=60){const ms=calm.ms/calm.n;calm.ms=calm.n=0;goodFor=ms<17.5?goodFor+1:0;if(ms>21&&speed.lines()>LEAST){MAY=false;speed.set(LEAST)}else if(goodFor>8&&MAY&&speed.lines()<MOST){goodFor=0;speed.set(speed.lines()+90)}}}let MAY=true,tried=0,vain=false;
speed.rough=()=>rough;RENDER.fit();
})();
