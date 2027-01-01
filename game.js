(function(){
const $=id=>document.getElementById(id);
const INK='#17120f',CLAY='#c96a32',LIGHT='#e08a4c';
const store={get(k){try{return JSON.parse(localStorage.getItem(k))}catch(e){return null}},set(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};
const won=()=>!!store.get('hades-won');
// what you have unlocked so far, kept between runs. Somebody who played before there was anything to unlock starts with what they had reached by then
const book=L.openBook(store.get('hades-book'));{const b=store.get('hades-best')||0;['debts3','debts5','debts7','debts8'].forEach(k=>book.n[k]=Math.max(book.n[k]||0,b));if(won())book.n.won=1}
const deal=o=>L.newState({key:won(),locked:L.lockedIn(book),...o});let S=deal({});L.stock(S);
let busy=false,view='machine',picking=false;
const fmt=n=>Math.round(n).toLocaleString('en-US');
// the same in little space: from a million on 1.24M, 12.4M, 124M, then B, T and Q. Never rounded up, or you would seem to have enough
const brief=n=>{let k=0;const u=['M','B','T','Q'],cut=(v,d)=>(Math.floor(v*10**d+1e-6)/10**d).toFixed(d);if(n<1e6)return fmt(n);n/=1e6;while(n>=1000&&k<3){n/=1000;k++}return(n<10?cut(n,2):n<100?cut(n,1):fmt(Math.floor(n)))+u[k]};
const wait=ms=>new Promise(r=>setTimeout(r,ms));
// a tap while wins are being counted hurries them along
let rush=1;const pace=ms=>wait(ms/rush);
// for people who get headaches from it, or a phone on a night train: hardly any shaking, no flashes
let calmer=!!store.get('hades-calm'),showFps=!!store.get('hades-fps');
// how fast the reels fall and the winning lines light up, picked in the settings
const TEMPOS=[.5,.75,1];let tempo=TEMPOS.includes(store.get('hades-speed'))?store.get('hades-speed'):.5;
// the next picture, never more than about 80 a second
const frame=async()=>{const t=performance.now();do await new Promise(requestAnimationFrame);while(performance.now()-t<12)};

// ---------- sound (the player is sound.js, the sounds come from tools/sounds.py) ----------
const sfx=SOUND.play,buzz=SOUND.buzz,audio=SOUND.start,rand=(a,b)=>a+Math.random()*(b-a);
document.addEventListener('pointerdown',audio,true);
// every button clicks, except SPIN: the lever is loud enough
document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('button');if(b&&!b.disabled&&!(b.id==='spin'&&view==='machine'))sfx('ui')},true);
// the room: torches, wind, drips and chains, and him breathing in time with his chest. near: 1 at his window, 0 far away
let room=null,breath=0;const later={pop:0,drip:4000,chain:9000,hound:5000};
function ambience(n,near){if(!SOUND.on||!SOUND.has('wind'))return;const close=near*near,due=(k,a,b)=>{if(n<later[k])return false;const first=!later[k];later[k]=n+rand(a,b);return !first};
 if(!room)room={fire:SOUND.loop('fire',.8),wind:SOUND.loop('wind',.6)};if(room.fire.g)room.fire.g.gain.setTargetAtTime(.09+close*.17,SOUND.ctx.currentTime,.3);
 const c=(n/1000+1.15)%4.6<2.3?1:2;if(c!==breath){breath=c;if(close>.05&&!S.dead)sfx(c===1?'inhale':'exhale',{v:close})}
 if(due('pop',40,near>.5?190:520))sfx('pop',{v:(.25+close*1.3)*Math.random(),pan:rand(.4,.9)*(Math.random()<.5?-1:1),rate:rand(.8,1.3)});
 if(near>.5&&GEO.cerberus&&due('hound',9000,22000))sfx('dog',{v:rand(.18,.34),pan:rand(-.7,.7),rate:rand(.72,.9)});if(due('drip',5000,14000))sfx('drip',{pan:rand(-.9,.9),rate:rand(.85,1.2)});if(due('chain',15000,38000))sfx('chain',{pan:rand(-.9,.9),v:rand(.5,1)})}
// the music follows where you stand and how much trouble you are in
let score='play',moodAt=0;
function mood(n){if(n<moodAt)return;moodAt=n+350;if(score==='off')return;if(score==='doom')return SOUND.music({base:0,tense:.55,tune:0,dull:1100,slow:.3});
 const owes=S.coins<L.debtOf(S),t=!owes||$('title').style.display!=='none'?0:S.round===L.rounds(S)?.25+.75*Math.pow(1-Math.min(1,S.spins/8),1.3):S.round===2?.12:0;
 SOUND.music(view==='window'?{base:.34,tense:t*.30,tune:.05,dull:750}:view==='shop'?{base:.50,tense:0,tune:.52}:view==='oracle'?{base:.36,tense:t*.3,tune:.34,dull:1600}:{base:.46,tense:t*.62,tune:.42-t*.24})}

// ---------- renderer (see render.js) ----------
const {R,W,C,mat,basic,hex,reflect}=RENDER;
W.background=new THREE.Color(0x010101);W.fog=new THREE.Fog(0x020201,4,15);
function canvas(w,h,draw){const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');if(draw)draw(g,w,h);const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.userData={c,g};t.encoding=THREE.sRGBEncoding;t.anisotropy=8;return t}
function M(geo,m,x,y,z,p){const o=new THREE.Mesh(geo,m);if(m.isMeshStandardMaterial){o.castShadow=o.receiveShadow=true;if(m===SKIN.hair)o.layers.enable(2);else if(!m.transparent&&!m.alphaTest)o.layers.enable(1)}o.position.set(x,y,z);(p||W).add(o);return o}
const box=(a,b,c)=>new THREE.BoxGeometry(a,b,c),cyl=(a,b,h,n)=>new THREE.CylinderGeometry(a,b,h,n>4?Math.max(24,n*3):n||32),ball=r=>new THREE.SphereGeometry(r,28,20),cone=(r,h,n)=>new THREE.ConeGeometry(r,h,n||10),ring=(r,t)=>new THREE.TorusGeometry(r,t,14,48),plane=(a,b)=>new THREE.PlaneGeometry(a,b);
function group(x,y,z,p){const g=new THREE.Group();g.position.set(x,y,z);(p||W).add(g);return g}
// models built in Blender (tools/bake.py) bring their own materials (SKIN); a part called <name>__glow is drawn unlit on top
const P3=(name,x,y,z,p)=>{const o=M(GEO[name],SKIN[name],x||0,y||0,z||0,p);if(GEO[name+'__glow'])M(GEO[name+'__glow'],SKIN[name+'__glow'],0,0,0,o);return o};
// animated fire on a flat card: a body that narrows upwards, torn apart by rising noise
const fires=[];
function fire(w,h,dark,mid,hot,seed,o){o=o||{};const m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,
  uniforms:{time:{value:0},a:{value:hex(new THREE.Color(),dark)},b:{value:hex(new THREE.Color(),mid)},c:{value:hex(new THREE.Color(),hot)},seed:{value:seed},wide:{value:w/h},gain:{value:o.gain||2.2},speed:{value:o.speed||1},soft:{value:o.soft||.001}},
  vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:`uniform float time,seed,wide,gain,speed,soft;uniform vec3 a,b,c;varying vec2 v;
  float h(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
  float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
  float fb(vec2 p){float s=0.,k=.5;for(int i=0;i<4;i++){s+=k*n(p);p=p*2.07+vec2(17.3,9.1);k*=.5;}return s;}
  void main(){float t=time*speed+seed*3.7,y=v.y;vec2 p=vec2((v.x-.5)*wide,y);
   p.x+=(fb(vec2(p.x*2.2+seed,y*2.-t*1.5))-.47)*.55*y+sin(t*1.9+y*3.)*.035*y;
   float lick=fb(vec2(p.x*7.,y*3.4-t*2.6)+fb(vec2(p.x*4.,y*2.2-t*1.7))*1.5);
   float w=wide*.5*mix(.86,.10,pow(y,.72))*smoothstep(-.06,.10,y+.02),d=abs(p.x)/max(w,.001);
   float body=1.-d*d,k=body*(1.12-y*.62)+(lick-.5)*mix(.9,2.5,y)-y*.36;k*=smoothstep(0.,soft,y)*smoothstep(1.,.80,y)*smoothstep(0.,.05,v.x)*smoothstep(0.,.05,1.-v.x);
   float al=smoothstep(.05,.42,k);vec3 col=mix(a,b,smoothstep(.10,.50,k));col=mix(col,c,smoothstep(.45,1.02,k));
   gl_FragColor=vec4(col*gain*(.35+k*1.1),al);}`});
 fires.push(m);const q=new THREE.Mesh(new THREE.PlaneGeometry(w,h),m);q.userData.crowd='fire';return q} // crowd: phone.js draws all of them in one go
// soft round glow for the air around a flame
const haloT=canvas(64,64,g=>{const r=g.createRadialGradient(32,32,0,32,32,32);r.addColorStop(0,'rgba(255,255,255,1)');r.addColorStop(.35,'rgba(255,255,255,.32)');r.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=r;g.fillRect(0,0,64,64)});
const halo=(size,color,k)=>{const o=new THREE.Sprite(new THREE.SpriteMaterial({map:haloT,color:hex(new THREE.Color(),color),opacity:k,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,fog:false}));o.scale.set(size,size,1);o.userData.crowd='glow';return o};

// ---------- room ----------
const SHOPZ=.5; // how far the whole shop stands from the middle: any less and the widest relics on the first pillar turn into the wall
const px=(g,c,x,y,w,h)=>{g.fillStyle=c;g.fillRect(x|0,y|0,w|0,h|0)};
// carved stone from tools/surfaces.py; one repeat covers 8.8 x 4.4 m of wall, 4.4 x 4.4 m of floor
const wallM=SKIN.wall,floorM=SKIN.floor;wallM.normalScale.set(1.15,-1.15);floorM.normalScale.set(1.1,-1.1);
const tiled=(g,sx,sy,ox)=>{const p=g.attributes.position,u=g.attributes.uv;for(let i=0;i<p.count;i++)u.setXY(i,(p.getX(i)+ox)/sx,-p.getY(i)/sy);g.setAttribute('uv2',u);return g};
const wallAt=(w,x,z,turn,ox)=>{const g=new THREE.PlaneGeometry(w,4.4,8,4);g.translate(0,2.2,0);M(tiled(g,8.8,4.4,ox),wallM,x,0,z).rotation.y=turn};
wallAt(14,0,-2.6,0,1.3);wallAt(14,0,6,Math.PI,3.1);wallAt(11,7,.5,-Math.PI/2,5.2);
M(tiled(new THREE.PlaneGeometry(14,11,4,4),4.4,4.4,.6),floorM,0,0,.5).rotation.x=-Math.PI/2;
const roofM=wallM.clone();roofM.color.setScalar(.35);M(tiled(new THREE.PlaneGeometry(14,11,4,4),4.4,4.4,0),roofM,0,4.4,.5).rotation.x=Math.PI/2;
[[-2.2,0],[2.2,1]].forEach(([x,n])=>P3('plaque'+n,x,1.66,-2.565));
// chains, columns, bones, pots, candles and beams
[[-1.75,-1.75,.3],[1.85,-1.95,-.5]].forEach(([x,z,r])=>P3('chain',x,0,z).rotation.y=r);
[[-3.45,-2.3],[3.45,-2.3],[6.3,-2.3],[-4.9,5.6],[6.4,5.6]].forEach(([x,z],i)=>['column','column_ends'].forEach(n=>P3(n,x,0,z).rotation.y=n==='column'?i*2.1:0));
[[-2.45,-2.12,.3,1],[2.55,-2.1,-.5,.85],[-4.85,-2.0,.8,1.15],[4.4,-2.15,2.4,.9],[-4.9,1.1,1.6,.9]].forEach(([x,z,r,k])=>{const b=P3('bones',x,0,z);b.rotation.y=r;b.scale.setScalar(k)});
P3('pots',2.75,0,-2.15);P3('pots',-3.0,0,-1.75).rotation.y=2.6;
// behind you: the way out, locked, and whoever tried it before
if(GEO.door){P3('door',.5,0,5.97).rotation.y=Math.PI;const e=halo(.9,0xff8a30,.30);e.position.set(.5,1.42,5.7);W.add(e)}P3('pots',4.45,0,5.2).rotation.y=2.6;P3('bones',-1.55,0,5.35).rotation.y=3.4;P3('chain',2.35,0,5.55).rotation.y=.8;
[-4.1,4.1].forEach(x=>P3('beam',x,4.2,1.7));
// wax candles: x, z and height match CANDLES in tools/room.py
const WICKS=[[0,0,.13],[.075,.02,.085],[-.066,.03,.10],[.03,.075,.05],[-.03,-.062,.16]];
const candles=[[-.70,-.56,1.05,.4,.145],[.72,-.58,.95,2.2,.145],[-2.62,-1.35,1.25,.4],[2.5,-1.3,1.1,2.2],[-4.75,.42,1.3,1.1],[-4.95,-1.55,1.15,2.8],[4.75,-1.95+SHOPZ,1.4,.2],[4.55,2.6+SHOPZ,1.4,4]].map(([x,z,k,r,y],j)=>{const g=group(x,y||0,z);g.scale.setScalar(k);const body=P3('candles',0,0,0,g);body.rotation.y=r;
 WICKS.forEach(([a,b,h],i)=>{const q=fire(.036,.075,0x7a2204,0xff8a1c,0xfff0b8,j*5+i,{gain:3.2,speed:.8}),c=Math.cos(r),d=Math.sin(r);q.position.set(a*c+b*d,h+.040,-a*d+b*c);q.userData.face=true;g.add(q)});
 const e=halo(.55,0xff8a30,.20);e.position.set(0,.17,.05);g.add(e);return g});
W.add(new THREE.HemisphereLight(0x6a7480,0x4a3420,.16));
// Greek torches: sculpted holder and living flame
const torches=[[-2.12,-2.48,0],[2.12,-2.48,0],[6.88,1.5+SHOPZ,-Math.PI/2]].map(([x,z,turn],i)=>{
 const g=group(x,2.58,z);g.rotation.y=turn;P3('torch',0,0,0,g);
 const f=group(0,.32,0,g);[[.40,.78,0,0,1],[.26,.52,-.045,.03,1.25],[.24,.46,.05,.045,1.15]].forEach(([w,h,dx,dz,sp],k)=>{const q=fire(w,h,0x6e1402,0xff6410,0xffd878,i*7+k*3,{speed:sp,gain:k?1.5:2.0});q.position.set(dx,h/2-.03,dz);f.add(q)});
 const e=halo(1.7,0xff7020,.20);e.position.set(0,.25,.1);f.add(e);
 const l=new THREE.PointLight(0xff8a3c,1,7.5,1.6);l.position.set(x*.93,3.0,z+.5);W.add(l);return{f,l}});
// firelight on the machine, as if from a torch above the player
const lamp=new THREE.PointLight(0xffb870,1.1,6.5,1.5);lamp.position.set(0,2.75,.45);W.add(lamp);

// ---------- slot machine (tools/machine.py) ----------
const mc=group(0,0,-1.2);
['machine_body','machine_trim','machine_spine','machine_gorgon','machine_snakes','machine_jaw','machine_teeth','machine_gear'].forEach(n=>P3(n,0,0,0,mc));
[-1,1].forEach(d=>['machine_paw','machine_claws'].forEach(n=>{const o=P3(n,d*.93,.145,.34,mc);o.scale.set(d*.8,.8,.8)}));
M(plane(2.3,1.7),mat({color:0x0b090a}),0,1.36,-.02,mc); // darkness behind the reels
// five curved drums, each showing one column of the reel canvas (drawn in units of 100 per symbol)
const TILE=window.PHONE?1:1.6,gridT=canvas(500*TILE,432*TILE);gridT.anisotropy=8;
const drumMat=mat({map:gridT,vertexColors:true,emissive:0xffffff,emissiveMap:gridT,emissiveIntensity:.62,color:0x9a9a9a,roughness:.92});
const drums=[];
for(let c=0;c<5;c++){const geo=new THREE.PlaneGeometry(.332,1.42,1,24),p=geo.attributes.position,uv=geo.attributes.uv,col=[];
 for(let k=0;k<p.count;k++){const t=p.getY(k)/.71;p.setZ(k,Math.cos(t*1.25)*.2);uv.setX(k,(c+uv.getX(k))/5);const l=1-Math.pow(Math.abs(t),3)*.72;col.push(l,l,l)}
 geo.setAttribute('color',new THREE.Float32BufferAttribute(col,3));geo.computeVertexNormals();const o=M(geo,drumMat,(c-2)*.35,1.36,.06,mc);o.userData.col=c;o.userData.live=true;o.castShadow=false;drums.push(o)}
drumMat.onBeforeCompile=q=>{q.fragmentShader=q.fragmentShader.replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance*=vColor;')};
// glass over the reels: only its reflections are drawn
const glass=M(plane(1.8,1.42),new THREE.MeshStandardMaterial({color:0x000000,roughness:.07,metalness:0,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,envMapIntensity:.9}),0,1.36,.345,mc);glass.castShadow=glass.receiveShadow=false;
// lights in their gold settings, chasing round the window
// glass: bright where you look into it, deep at the rim, with a little window shining in it
const glassy=(o,name,code,time)=>{const m=mat(o);m.envMapIntensity=1.6;m.onBeforeCompile=q=>{if(time)q.uniforms.time=time;
  q.vertexShader=q.vertexShader.replace('void main() {','varying vec3 vO;void main() {vO=position;');
  q.fragmentShader=q.fragmentShader.replace('void main() {',`varying vec3 vO;uniform float time;
  float gh(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.x+p.y)*p.z);}
  float gn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);vec2 e=vec2(0,1);return mix(mix(mix(gh(i),gh(i+e.yxx),f.x),mix(gh(i+e.xyx),gh(i+e.yyx),f.x),f.y),mix(mix(gh(i+e.xxy),gh(i+e.yxy),f.x),mix(gh(i+e.xyy),gh(i+1.),f.x),f.y),f.z);}
  void main() {`).replace('#include <emissivemap_fragment>','{float f=clamp(dot(normal,normalize(vViewPosition)),0.,1.);'+code+'}')};m.customProgramCacheKey=()=>name;return m};
const BULBLIT='totalEmissiveRadiance*=.20+pow(f,4.)*2.7;totalEmissiveRadiance*=mix(vec3(1.,.5,.2),vec3(1.),f);totalEmissiveRadiance+=vec3(.55,.22,.07)*pow(1.-f,3.)*.30+vec3(1.,.82,.6)*pow(max(dot(normal,normalize(vec3(-.35,.62,.70))),0.),90.)*.9;',BULB={color:0x3c1406,emissive:0xff9a30,roughness:.08};
// phones draw all fourteen in one go. How bright each one burns goes along as a number
const bulbs=window.PHONE&&(()=>{const m=glassy(BULB,'bulbs','totalEmissiveRadiance*=vLit;'+BULBLIT),old=m.onBeforeCompile;m.onBeforeCompile=q=>{old(q);q.vertexShader='attribute float lit;varying float vLit;\n'+q.vertexShader.replace('void main() {','void main() {vLit=lit;');q.fragmentShader='varying float vLit;\n'+q.fragmentShader};
 const g=ball(.0315),lit=new THREE.InstancedBufferAttribute(new Float32Array(14),1).setUsage(THREE.DynamicDrawUsage);g.setAttribute('lit',lit);const o=new THREE.InstancedMesh(g,m,14);o.frustumCulled=false;o.receiveShadow=true;o.layers.enable(1);o.userData.live=true;o.userData.lit=lit;mc.add(o);return o})();
const lights=[];[-1.018,1.018].forEach(x=>{for(let i=0;i<7;i++){const b=bulbs?{material:{emissiveIntensity:0}}:M(ball(.0315),glassy(BULB,'bulb',BULBLIT),x,.745+i*.205,.405,mc);if(bulbs)bulbs.setMatrixAt(lights.length,new THREE.Matrix4().makeScale(1,1,.7).setPosition(x,.745+i*.205,.405));else{b.scale.z=.7;b.userData.live=true}
 b.glow=halo(.20,0xff8424,.42);b.glow.position.set(x,.745+i*.205,.445);mc.add(b.glow);lights.push(b)}});
// the sign: what you owe, in glowing letters
const signT=canvas(1130,270);{const m=M(plane(1.13,.27),basic({map:signT}),0,2.437,.408,mc);m.castShadow=false;m.userData.live=true}
function marquee(n,label){const g=signT.userData.g;px(g,'#0b0504',0,0,1130,270);const e=g.createRadialGradient(565,150,40,565,150,560);e.addColorStop(0,'rgba(160,66,14,.36)');e.addColorStop(1,'rgba(160,66,14,0)');g.fillStyle=e;g.fillRect(0,0,1130,270);
 g.shadowColor='#ff7a1a';g.shadowBlur=20;LETTER(g,label,565,82,80,'#e8944a');g.shadowBlur=34;LETTER(g,String(n),565,234,Math.min(230,1040/EMS(n)),'#ffcb62',{thick:.03});g.shadowBlur=0;signT.needsUpdate=true}
// winnings lie on the tongue
const TONGUE=(x,z)=>{const q=(z-.06)/.56;return .205+.028*Math.sin(q*3)-.575*Math.pow(Math.max(0,q-.72),1.5)+.030+.018*Math.pow(Math.abs(x)/.25,2)};
{let k=7;const rnd=()=>(k=(k*16807)%2147483647)/2147483647,n=74,pile=new THREE.InstancedMesh(GEO.coin,SKIN.coin,n),o=new THREE.Object3D();
 for(let i=0;i<n;i++){const a=rnd()*6.283,r=Math.sqrt(rnd()),x=Math.cos(a)*r*.185,z=.43+Math.sin(a)*r*.135,h=(1-r*r)*.085*(i/n);o.position.set(x,TONGUE(x,z)+.006+h,z);o.rotation.set(-Math.PI/2+(rnd()-.5)*(.25+h*6),(rnd()-.5)*(.25+h*6),rnd()*6.283,'YXZ');o.scale.setScalar(.92);o.updateMatrix();pile.setMatrixAt(i,o.matrix)}
 pile.castShadow=pile.receiveShadow=true;mc.add(pile)}
// the lever: a skeleton's arm holding a red glass orb
// a win throws real coins out of the mouth
const LOOT=170,lootSkin=SKIN.coin.clone();lootSkin.emissive.set('#ffc766');lootSkin.emissiveMap=lootSkin.map;lootSkin.emissiveIntensity=.2;lootSkin.envMapIntensity=2.6;
const loot=new THREE.InstancedMesh(GEO.coin,lootSkin,LOOT),bits=[],bitO=new THREE.Object3D();loot.count=0;loot.frustumCulled=false;loot.castShadow=false;loot.receiveShadow=true;loot.layers.enable(1);loot.userData.live=true;mc.add(loot);let lootAt=0;
const spill=(n,power)=>{for(let i=0;i<n&&bits.length<LOOT;i++)bits.push({p:[rand(-.17,.17),.27,rand(.44,.58)],v:[rand(-.62,.62),(1.25+power*1.25)*rand(.75,1.1),rand(.25,.85)],r:[rand(0,6),rand(0,6),rand(0,6)],w:[rand(-14,14),rand(-9,9),rand(-9,9)],hop:Math.random()<.7,s:rand(1.1,1.5)})};
const rain=(n,ms,power)=>{for(let i=0;i<n;i++)setTimeout(()=>spill(1,power*rand(.7,1)),ms*Math.pow(i/n,1.35))};
// double or nothing: everything you hold flies back into it
const swallow=(n,ms)=>{for(let i=0;i<n;i++)setTimeout(()=>{if(bits.length>=LOOT)return;const d=i%2?1:-1;bits.push({to:[rand(-.10,.10),.26,rand(.30,.42)],from:[d*rand(.5,1.15),rand(.35,1.9),rand(1.5,2.1)],t0:performance.now(),ms:rand(480,760),p:[9,9,9],v:[0,0,0],r:[rand(0,6),rand(0,6),rand(0,6)],w:[rand(-14,14),rand(-9,9),rand(-9,9)],s:rand(1.1,1.5)})},ms*i/n)};
// a jackpot keeps pouring for as long as its sound lasts. A tap or the next spin shuts it off
let gush=null;const pourOn=(ms,rate,power,voice)=>gush={t0:performance.now(),ms,rate,power,owed:0,voice},shutOff=()=>{if(!gush)return;if(gush.voice)gush.voice.stop(.35);gush=null;party=0;SOUND.lower(1,0)};
function looting(n){const dt=Math.min(.05,(n-lootAt)/1000);lootAt=n;if(gush){const u=(performance.now()-gush.t0)/gush.ms;if(u>=1)gush=null;else for(gush.owed+=dt*gush.rate*(u<.12?1.5:1.15-.75*u);gush.owed>=1;gush.owed--)spill(1,gush.power*rand(.7,1))}if(!bits.length){loot.count=0;return}for(let i=bits.length-1;i>=0;i--){const b=bits[i];if(b.to){const u=(performance.now()-b.t0)/b.ms,e=u*u*(1.6-.6*u);if(u>=1){bits.splice(i,1);continue}for(let k=0;k<3;k++){b.p[k]=b.from[k]+(b.to[k]-b.from[k])*e+(k===1?Math.sin(Math.PI*u)*.22:0);b.r[k]+=b.w[k]*dt}continue}b.v[1]-=5.4*dt;for(let k=0;k<3;k++){b.p[k]+=b.v[k]*dt;b.r[k]+=b.w[k]*dt}if(b.p[1]<.03&&b.v[1]<0){if(!b.hop){bits.splice(i,1);continue}b.hop=false;b.p[1]=.03;b.v[1]*=-.34;b.w=b.w.map(x=>x*.5)}}
 bits.forEach((b,i)=>{bitO.position.set(...b.p);bitO.rotation.set(...b.r);bitO.scale.setScalar(b.s);bitO.updateMatrix();loot.setMatrixAt(i,bitO.matrix)});loot.count=bits.length;loot.instanceMatrix.needsUpdate=true}
const lever=group(1.47,1.10,.15,mc);P3('machine_lever',0,0,0,lever);const orbT={value:0},orb=M(new THREE.SphereGeometry(.128,56,40),glassy({color:0x2a0302,emissive:0xffffff,roughness:.04},'orb',`vec3 q=vO*17.;q.y-=time*.35;q+=(vec3(gn(q*.6+time*.12),gn(q*.6+7.),gn(q*.6-time*.10+3.))-.5)*2.6;float s=gn(q)*.6+gn(q*2.1)*.3+gn(q*4.3)*.15;
 totalEmissiveRadiance=vec3(.10,.0025,.002)*(.35+f)+vec3(1.25,.10,.022)*(pow(clamp(dot(normal,normalize(vec3(.20,-.66,.50))),0.,1.),2.4)*.42+smoothstep(.50,.86,s)*pow(f,1.5)*.75)+vec3(.70,.07,.04)*pow(1.-f,3.2)*.40+vec3(1.,.80,.58)*(pow(max(dot(normal,normalize(vec3(-.46,.60,.66))),0.),240.)*2.6+pow(max(dot(normal,normalize(vec3(.62,.44,.62))),0.),420.)*1.2);`,orbT),0,.905,0,lever);orb.userData.live=true;

// reel symbols: rendered in Blender (tools/symbols.py, tools/sprites.py), given a soft shadow and a glow in their god's colour
// Hermes, Dionysus, Athena, Artemis, Ares, Poseidon, Zeus, Hades
const HUE=['#ffbe1a','#c45cff','#fff6e0','#5ee88a','#ff3b2a','#3d8bff','#fbff4a','#2ff0d0','#ff2a1c','#ff4a10'],SKULL=9,BURNING={i:SKULL,s:'ember'}; // the last two are not symbols: the Minotaur, who walks the board, and the skull that means double or nothing
const sheet=(n=100*TILE)=>{const c=document.createElement('canvas');c.width=c.height=n;const g=c.getContext('2d');g.imageSmoothingQuality='high';return[c,g]};
const bare=HUE.map(hue=>{const[c,g]=sheet();g.scale(TILE,TILE);
 const bg=g.createLinearGradient(0,0,100,0);[[0,'#0d0805'],[.16,'#2a1c13'],[.5,'#4a3524'],[.84,'#2a1c13'],[1,'#0d0805']].forEach(q=>bg.addColorStop(...q));g.fillStyle=bg;g.fillRect(0,0,100,100);
 for(let k=0;k<70;k++){g.fillStyle=k%2?'rgba(255,214,160,.035)':'rgba(0,0,0,.10)';g.fillRect((k*37.7)%100,(k*61.3)%100,.7,14+(k*13)%30)}
 const glow=g.createRadialGradient(50,50,4,50,50,50);glow.addColorStop(0,hue);glow.addColorStop(1,'rgba(0,0,0,0)');g.globalAlpha=.30;g.fillStyle=glow;g.fillRect(0,0,100,100);g.globalAlpha=1;
 g.fillStyle='rgba(0,0,0,.55)';g.fillRect(0,98.6,100,1.4);g.fillStyle='rgba(222,166,84,.42)';g.fillRect(0,97.7,100,.9);g.fillStyle='rgba(255,226,170,.10)';g.fillRect(0,0,100,.8);return c});
const tiles=HUE.map((_,i)=>{const[c,g]=sheet(),im=SPRITES['s'+i];g.drawImage(bare[i],0,0);g.scale(TILE,TILE);
  g.shadowColor='rgba(0,0,0,.95)';g.shadowBlur=2.2*TILE;g.drawImage(im,5.5,4.5,89,89);g.shadowBlur=9*TILE;g.shadowOffsetX=2*TILE;g.shadowOffsetY=4.5*TILE;g.drawImage(im,5.5,4.5,89,89);g.shadowColor='transparent';g.shadowBlur=g.shadowOffsetX=g.shadowOffsetY=0;g.drawImage(im,5.5,4.5,89,89);return c});
// Cerberus, lying on a whole column
const DOG=(()=>{const c=document.createElement('canvas');c.width=100*TILE;c.height=400*TILE;const g=c.getContext('2d');g.imageSmoothingQuality='high';g.scale(TILE,TILE);for(let y=0;y<4;y++)g.drawImage(bare[7],0,y*100,100,100);const e=g.createLinearGradient(0,0,100,0);[[0,'rgba(0,0,0,.9)'],[.5,'rgba(4,26,14,.55)'],[1,'rgba(0,0,0,.9)']].forEach(q=>e.addColorStop(...q));g.fillStyle=e;g.fillRect(0,0,100,400);g.drawImage(SPRITES.dog,0,0,100,400);
 const k=g.createLinearGradient(0,0,100,0);[[0,'rgba(0,0,0,.72)'],[.16,'rgba(0,0,0,0)'],[.84,'rgba(0,0,0,0)'],[1,'rgba(0,0,0,.72)']].forEach(q=>k.addColorStop(...q));g.fillStyle=k;g.fillRect(0,0,100,400);return c})();
// the same symbol carved in stone (Medusa) and washed out (pays nothing: Achilles' Heel, Pandora's curse)
const crossOut=g=>{g.lineCap='round';for(const[w,col,o]of[[13,'rgba(0,0,0,.75)',2],[8,'#6e150c',0],[2.5,'#d0452e',-1.6]]){g.strokeStyle=col;g.lineWidth=w*TILE*.62;[[[20,17],[47,44],[55,58],[82,81]],[[81,18],[58,42],[43,57],[17,83]]].forEach(q=>{g.beginPath();q.forEach(([x,y],k)=>g[k?'lineTo':'moveTo']((x+o)*TILE,(y+o)*TILE));g.stroke()})}};
const greyed=(i,rock)=>{const n=100*TILE,c=document.createElement('canvas');c.width=c.height=n;const g=c.getContext('2d');
 if(!rock){g.drawImage(tiles[i],0,0);const d=g.getImageData(0,0,n,n),p=d.data;for(let k=0;k<p.length;k+=4){const l=(p[k]*.3+p[k+1]*.59+p[k+2]*.11)*.52;p[k]=l*1.06;p[k+1]=l;p[k+2]=l*.95}g.putImageData(d,0,0);
  crossOut(g);return c}
 g.drawImage(SPRITES['s'+i],5.5*TILE,4.5*TILE,89*TILE,89*TILE);const d=g.getImageData(0,0,n,n),p=d.data,h=new Float32Array(n*n),q=new Float32Array(n*n);for(let k=0;k<n*n;k++){const a=p[k*4+3]/255;q[k]=a;h[k]=a*(.55+(p[k*4]*.3+p[k*4+1]*.59+p[k*4+2]*.11)/255*.75)}
 const v=(x,y)=>{const a=Math.sin(x*127.1+y*311.7+i*17)*43758.5453;return a-Math.floor(a)},soft=(x,y)=>{const a=Math.floor(x),b=Math.floor(y),u=x-a,w=y-b;return(v(a,b)*(1-u)+v(a+1,b)*u)*(1-w)+(v(a,b+1)*(1-u)+v(a+1,b+1)*u)*w},H=(x,y)=>h[Math.max(0,Math.min(n-1,y))*n+Math.max(0,Math.min(n-1,x))];
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){const k=y*n+x,e=H(x+2,y+2)-H(x-2,y-2),e2=H(x+5,y+5)-H(x-5,y-5),m=soft(x/22,y/22)*.5+soft(x/7,y/7)*.3+v(x,y)*.2,l=(.50+q[k]*.10+h[k]*.12+e*.62+e2*.22)*(.62+m*.62)*Math.min(1,.55+Math.min(x,n-1-x)/n*3.4);p[k*4]=l*196;p[k*4+1]=l*190;p[k*4+2]=l*172;p[k*4+3]=255}
 g.putImageData(d,0,0);g.lineCap='round';[['rgba(255,248,225,.28)',1.6,1.4],['rgba(18,14,10,.85)',1.9,0]].forEach(([col,w,o])=>{g.strokeStyle=col;g.lineWidth=w*TILE;let x=(18+i*37%60)*TILE,y=0;g.beginPath();g.moveTo(x+o,y);for(let k=1;k<=7;k++){x+=(v(k,i)-.5)*30*TILE*.7;y=k*n/7;g.lineTo(x+o,y+o);if(k===3||k===5){g.lineTo(x+o+(v(i,k)-.5)*46*TILE*.6,y+o+9*TILE);g.moveTo(x+o,y+o)}}g.stroke()});
 g.fillStyle='rgba(0,0,0,.6)';g.fillRect(0,98.4*TILE,n,1.6*TILE);return c};
const asked=f=>new Proxy([],{get:(a,i)=>a[i]||(a[i]=f(+i))}),barrenT=asked(i=>greyed(i)),stoneT=asked(i=>greyed(i,true)),crossT=document.createElement('canvas');crossT.width=crossT.height=100*TILE;crossOut(crossT.getContext('2d'));
// special tiles are things that happened to a symbol: cast in gold, ringing in blue, cut into stone, wrapped up as tribute, burning, or with a tooth stuck in it
const ramp=stops=>{const a=new Uint8ClampedArray(1024);for(let k=0;k<256;k++){const t=k/255;let j=1;while(j<stops.length-1&&stops[j][0]<t)j++;const p=stops[j-1],q=stops[j],u=Math.max(0,Math.min(1,(t-p[0])/(q[0]-p[0])));for(let c=0;c<4;c++)a[k*4+c]=p[c+1]+(q[c+1]-p[c+1])*u}return a};
const once=f=>{const a=[];return i=>a[i]||(a[i]=f(i))},DICE=Float32Array.from({length:4096},(_,k)=>{const a=Math.sin(k*127.1+3.7)*43758.5453;return a-Math.floor(a)}),fogAt=(x,y)=>{const a=Math.floor(x),b=Math.floor(y),r=(b&63)<<6,q=(b+1&63)<<6,l=a&63,m=a+1&63;let u=x-a,w=y-b;u*=u*(3-2*u);w*=w*(3-2*w);return(DICE[r+l]*(1-u)+DICE[r+m]*u)*(1-w)+(DICE[q+l]*(1-u)+DICE[q+m]*u)*w};
const GOLD=ramp([[0,22,8,1,255],[.22,92,46,6,255],[.45,184,116,18,255],[.66,246,192,58,255],[.85,255,236,150,255],[1,255,255,240,255]]),FIRE=ramp([[0,60,0,0,0],[.16,120,8,0,60],[.34,214,40,2,190],[.56,255,120,10,235],[.78,255,206,70,250],[1,255,250,210,255]]),GHOST=ramp([[0,6,22,70,70],[.3,26,92,214,150],[.65,104,186,255,215],[1,226,248,255,255]]);
const goldT=once(i=>{const[c,g]=sheet(),n=c.width;g.drawImage(SPRITES['s'+i],5.5*TILE,4.5*TILE,89*TILE,89*TILE);const d=g.getImageData(0,0,n,n),p=d.data,h=new Float32Array(n*n),q=new Float32Array(n*n);for(let k=0;k<n*n;k++){q[k]=p[k*4+3]/255;h[k]=(p[k*4]*.3+p[k*4+1]*.59+p[k*4+2]*.11)/255}
  const H=(x,y)=>{const k=Math.max(0,Math.min(n-1,y))*n+Math.max(0,Math.min(n-1,x));return q[k]*(.5+h[k]*.6)};
  for(let y=0;y<n;y++)for(let x=0;x<n;x++){const k=y*n+x,e=(H(x+2,y+2)-H(x-2,y-2))*.5+(H(x+5,y+5)-H(x-5,y-5))*.28,r=Math.min(x,n-1-x,y,n-1-y)/TILE,m=fogAt(x/9,y/9+i*7)*.6+fogAt(x/3,y/3)*.4,shine=Math.max(0,1-Math.abs((x+y*.55)/n-.52)*5);
   const plate=.17+m*.10+shine*.05-Math.min(.10,(H(x-6,y-7)+H(x-3,y-4))*.09),sym=.26+Math.pow(h[k],.72)*.66+shine*.10+(m-.5)*.05;let l=plate*(1-q[k])+sym*q[k]-e*.55;
   if(r<5.2)l=r<1?.08:.44+(x<y?.18:-.10)*(x+y<n?1:-1)*(x<y?1:-1)+(1-Math.abs(r-3)/2.2)*.30;const o=Math.max(0,Math.min(255,l*255|0))*4;p[k*4]=GOLD[o];p[k*4+1]=GOLD[o+1];p[k*4+2]=GOLD[o+2];p[k*4+3]=255}
  g.putImageData(d,0,0);g.globalCompositeOperation='lighter';[[23,20,7],[74,33,5],[34,76,4.5]].forEach(([x,y,r],j)=>{x=(x+i*13%17)*TILE;y=(y+i*7%11)*TILE;r*=TILE*1.7;const e=g.createRadialGradient(x,y,0,x,y,r);e.addColorStop(0,'rgba(255,250,215,.95)');e.addColorStop(.16,'rgba(255,226,130,.5)');e.addColorStop(1,'rgba(255,190,60,0)');g.fillStyle=e;for(const[a,b]of[[1,.13],[.13,1],[.34,.34]]){g.save();g.translate(x,y);g.scale(a,b);g.translate(-x,-y);g.beginPath();g.arc(x,y,r,0,7);g.fill();g.restore()}});return c});
const ghostT=once(i=>{const[c,g]=sheet(),n=c.width;g.drawImage(SPRITES['s'+i],5.5*TILE,4.5*TILE,89*TILE,89*TILE);const d=g.getImageData(0,0,n,n),p=d.data;for(let k=0;k<p.length;k+=4){const o=Math.min(255,Math.pow((p[k]*.3+p[k+1]*.59+p[k+2]*.11)/255,.8)*300|0)*4,a=p[k+3];p[k]=GHOST[o];p[k+1]=GHOST[o+1];p[k+2]=GHOST[o+2];p[k+3]=a*GHOST[o+3]/255}g.putImageData(d,0,0);return c});
// twelve frames of fire that starts at the symbol's own outline
const FIRES=12,kindling=function*(i){const n=100,[a,b]=sheet(n);b.drawImage(SPRITES['s'+i],5.5,4.5,89,89);const q=b.getImageData(0,0,n,n).data,A=(x,y)=>x<0||y<0||x>=n||y>=n?0:q[(y*n+x)*4+3]/255,src=new Float32Array(n*n),out=[];
  for(let y=0;y<n;y++)for(let x=0;x<n;x++){const near=(A(x-3,y)+A(x+3,y)+A(x,y-3)+A(x,y+3)+A(x-2,y-2)+A(x+2,y+2)+A(x-2,y+2)+A(x+2,y-2))/8;src[y*n+x]=Math.max(Math.max(0,1-Math.abs(near-.55)*2.2)*A(x,y)*(.72+.42*y/n),A(x,y)*.34*(y/n),y>n-3?.62:0)}
  let h=new Float32Array(n*n);for(let t=0;t<60+FIRES*2;t++){const w=new Float32Array(n*n);for(let y=0;y<n;y++)for(let x=0;x<n;x++){const o=x+Math.round((fogAt(x/11+40,(y+t*1.7)/13)-.5)*4.4),ox=o<1?1:o>n-2?n-2:o,r1=Math.min(n-1,y+1)*n+ox,r2=Math.min(n-1,y+2)*n+ox,r3=Math.min(n-1,y+3)*n+ox,v=(h[r2-1]+2*h[r2]+h[r2+1]+h[r1]*2+h[r3]*2)/8;w[y*n+x]=Math.max(src[y*n+x]*(.45+.95*fogAt(x/8+t*.31,y/8-t*.2)),v-.004-.074*fogAt(x/5.5,(y+t*2)/10))}h=w;
   if(t>=60&&t%2){const[c,g]=sheet(n),d=g.createImageData(n,n);for(let k=0;k<n*n;k++){const o=Math.max(0,Math.min(255,h[k]*255|0))*4;for(let j=0;j<4;j++)d.data[k*4+j]=FIRE[o+j]}g.putImageData(d,0,0);out.push(c)}if(t%8===7)yield}return out},flames=[],fireT=i=>{if(!flames[i]){const b=kindling(i);let q;do q=b.next();while(!q.done);flames[i]=q.value}return flames[i]};
const charT=once(i=>{const[c,g]=sheet(),n=c.width,k=5.5*TILE,z=89*TILE;g.drawImage(SPRITES['s'+i],k,4.5*TILE,z,z);const d=g.getImageData(0,0,n,n),p=d.data,A=(x,y)=>x<0||y<0||x>=n||y>=n?0:p[(y*n+x)*4+3],e=new Float32Array(n*n);for(let y=0;y<n;y++)for(let x=0;x<n;x++){let a=0;for(const[u,v]of[[-4,0],[4,0],[0,-4],[0,4],[-7,3],[7,3],[0,8],[-3,-6],[3,-6]])a+=A(x+u,y+v);e[y*n+x]=Math.max(0,1-a/9/255)}
  for(let y=0;y<n;y++)for(let x=0;x<n;x++){const q=y*n+x,m=fogAt(x/8,y/8+i*5),ch=Math.max(0,Math.min(1,(m-.55)*1.7+y/n*.62)),hot=Math.max(0,Math.min(1,e[q]*2.6))*(.35+.9*m)+Math.max(0,1-Math.abs(m-.62)*30)*.26,dark=1-.66*ch;p[q*4]=p[q*4]*dark+hot*255;p[q*4+1]=p[q*4+1]*dark*.90+hot*118;p[q*4+2]=p[q*4+2]*dark*.80+hot*18}g.putImageData(d,0,0);return c});
const biteT=once(i=>{const[c,g]=sheet();g.drawImage(tiles[i],0,0);g.scale(TILE,TILE);g.lineCap='round';g.lineJoin='round';for(const[col,w,o]of[['rgba(255,236,200,.35)',1.2,.9],['rgba(10,4,2,.92)',1.7,0]]){g.strokeStyle=col;g.lineWidth=w;[[[70,66],[60,60],[55,50],[47,47]],[[73,62],[71,50],[76,42]],[[64,72],[52,74],[45,82],[36,82]],[[88,62],[93,52],[91,44]]].forEach(q=>{g.beginPath();q.forEach(([x,y],k)=>g[k?'lineTo':'moveTo'](x+o,y+o));g.stroke()})}
  const e=g.createRadialGradient(75,76,3,75,76,25);e.addColorStop(0,'rgba(90,6,4,.95)');e.addColorStop(.55,'rgba(60,4,3,.6)');e.addColorStop(1,'rgba(20,0,0,0)');g.fillStyle=e;g.fillRect(45,46,55,54);g.shadowColor='rgba(0,0,0,.95)';g.shadowBlur=5*TILE;g.shadowOffsetX=1.5*TILE;g.shadowOffsetY=3*TILE;g.drawImage(SPRITES.tooth,51,49,48,48);return c});
// a small round seal in the corner says which one it is
const SEAL={repeat:['#0c2a66','#8fd0ff',g=>{g.lineWidth=3.1;for(const a of[.5,Math.PI+.5]){g.beginPath();g.arc(0,0,7.6,a,a+2.25);g.stroke();const e=a+2.45,x=Math.cos(e)*7.6,y=Math.sin(e)*7.6;g.save();g.translate(x,y);g.rotate(e+Math.PI/2);g.beginPath();g.moveTo(4.6,0);g.lineTo(-3.6,-5.2);g.lineTo(-3.6,5.2);g.fill();g.restore()}}],
 carved:['#4a4238','#f7efda',g=>{g.save();g.rotate(-.7);g.fillRect(-2.2,-11,4.4,10);g.beginPath();g.moveTo(-3.6,-1);g.lineTo(3.6,-1);g.lineTo(2.7,8);g.lineTo(0,11);g.lineTo(-2.7,8);g.fill();g.restore()}],
 tribute:['#6a1210','#ffd766',g=>{for(const[x,y]of[[-4,5],[4.2,5],[0,-1]]){g.beginPath();g.ellipse(x,y,6.2,4.4,0,0,7);g.fill();g.save();g.strokeStyle='#6a1210';g.lineWidth=1.4;g.stroke();g.restore()}}]};
const seal=(g,kind)=>{const[bg,fg,draw]=SEAL[kind];g.save();g.translate(81,81);g.shadowColor='rgba(0,0,0,.9)';g.shadowBlur=5*TILE;g.fillStyle=bg;g.beginPath();g.arc(0,0,15.5,0,7);g.fill();g.shadowColor='transparent';g.strokeStyle=fg;g.fillStyle=fg;g.lineWidth=1.8;g.beginPath();g.arc(0,0,14.2,0,7);g.stroke();g.lineCap='round';g.lineJoin='round';draw(g);g.restore()};
// Repeat: a bell just struck, everything around it still shivers blue
const ringT=once(i=>{const[c,g]=sheet();g.scale(TILE,TILE);g.drawImage(bare[i],0,0,100,100);const e=g.createRadialGradient(50,50,8,50,50,72);e.addColorStop(0,'rgba(70,150,255,.52)');e.addColorStop(.6,'rgba(24,74,190,.46)');e.addColorStop(1,'rgba(6,20,80,.72)');g.fillStyle=e;g.fillRect(0,0,100,100);g.strokeStyle='#7fc4ff';for(const[r,a]of[[27,.5],[37,.4],[46.5,.3]]){g.globalAlpha=a;g.lineWidth=1.7;g.beginPath();g.arc(50,50,r,0,7);g.stroke()}g.globalAlpha=.75;g.lineWidth=2.4;g.strokeRect(2.6,2.6,94.8,94.8);g.globalAlpha=1;return c});
// Carved: the symbol sunk into a slab of pale marble
const slabT=once(()=>{const[c,g]=sheet(),n=c.width,d=g.createImageData(n,n);for(let y=0;y<n;y++)for(let x=0;x<n;x++){const u=x/TILE,v=y/TILE,m=fogAt(u/15,v/15)*.55+fogAt(u/4,v/4)*.3+fogAt(u*1.3,v*1.3)*.15,vein=Math.max(0,1-Math.abs(fogAt(u/19+7,v/13+3)+fogAt(u/6,v/6)*.35-.68)*22),r=Math.min(u,100-u,v,100-v),lit=u<v===u+v<100?-1:1,up=v<u&&u+v<100||u<v&&u+v<100?1:-1;let l=.70+m*.30-vein*.22;if(r<7)l*=r<1.2?.35:1+up*.20*(1-r/9);else if(r<9)l*=.60;else l*=.80;const k=(y*n+x)*4;d.data[k]=232*l;d.data[k+1]=222*l;d.data[k+2]=202*l;d.data[k+3]=255}g.putImageData(d,0,0);return c});
const carvedT=once(i=>{const[c,g]=sheet(),im=SPRITES['s'+i],[t,h]=sheet();g.drawImage(slabT(0),0,0);g.scale(TILE,TILE);h.scale(TILE,TILE);
  // a hollow in its shape: light on the lower right lip, shadow inside the upper left one
  const dye=(col,dx,dy,grow)=>{h.globalCompositeOperation='source-over';h.clearRect(0,0,100,100);h.drawImage(im,10-grow+dx,9-grow+dy,80+grow*2,80+grow*2);h.globalCompositeOperation='source-in';h.fillStyle=col;h.fillRect(0,0,100,100);g.drawImage(t,0,0,100,100)};
  dye('rgba(255,252,238,.95)',1.7,1.9,2.4);dye('rgba(40,28,18,.92)',-.8,-1,2.6);g.drawImage(im,10,9,80,80);
  g.save();g.globalCompositeOperation='multiply';h.globalCompositeOperation='source-over';h.clearRect(0,0,100,100);h.drawImage(im,10,9,80,80);h.globalCompositeOperation='source-in';const e=h.createLinearGradient(20,15,70,80);e.addColorStop(0,'rgba(70,54,40,.85)');e.addColorStop(.4,'rgba(210,196,170,.35)');e.addColorStop(1,'rgba(255,250,235,.10)');h.fillStyle=e;h.fillRect(0,0,100,100);g.drawImage(t,0,0,100,100);g.restore();
  g.strokeStyle='rgba(66,50,34,.65)';g.lineCap='round';g.lineWidth=1.3;for(let k=0;k<13;k++){const x=11+fogAt(k*3.7,i)*78,y=11+fogAt(k*5.1,i+9)*78;if(Math.hypot(x-50,y-50)<33)continue;g.beginPath();g.moveTo(x,y);g.lineTo(x+4.5,y+5.5);g.stroke()}
  seal(g,'carved');return c});
// Tribute: laid out on red cloth with a gold border, coins and all
const tributeT=once(i=>{const[c,g]=sheet(),im=SPRITES['s'+i];g.scale(TILE,TILE);const e=g.createRadialGradient(50,42,6,50,50,74);e.addColorStop(0,'#b02a1c');e.addColorStop(.55,'#7a1510');e.addColorStop(1,'#380807');g.fillStyle=e;g.fillRect(0,0,100,100);for(let k=0;k<50;k++){g.fillStyle=k%2?'rgba(255,190,150,.05)':'rgba(0,0,0,.10)';g.fillRect(0,k*2,100,1)}
  g.strokeStyle='#2a0504';g.lineWidth=8.5;g.strokeRect(4,4,92,92);g.strokeStyle='#e8b23c';g.lineWidth=1.6;g.strokeRect(1.6,1.6,96.8,96.8);g.strokeRect(7.6,7.6,84.8,84.8);g.lineWidth=1.5;g.beginPath();for(let k=0;k<11;k++)for(const[a,b,p]of[[8.6+k*8.3,4.6,0],[8.6+k*8.3,95.4,0],[4.6,8.6+k*8.3,1],[95.4,8.6+k*8.3,1]]){g.moveTo(a-2.2,b-1.6);g.lineTo(a+2.2,b+1.6);g.moveTo(a+2.2,b-1.6);g.lineTo(a-2.2,b+1.6)}g.stroke();
  g.shadowColor='rgba(0,0,0,.95)';g.shadowBlur=7*TILE;g.shadowOffsetX=1.5*TILE;g.shadowOffsetY=3.5*TILE;g.drawImage(im,9,8,82,82);g.shadowColor='transparent';seal(g,'tribute');return c});
const STILL={golden:goldT,tooth:biteT,carved:carvedT,tribute:tributeT};
function mark(g,c,x,y){const t=performance.now(),k=c.i,still=STILL[c.s];if(still)return g.drawImage(still(k),x,y,100,100);g.save();g.beginPath();g.rect(x,y,100,100);g.clip();const al=g.globalAlpha;
  if(c.s==='ember'){g.drawImage(bare[k],x,y,100,100);const f=fireT(k),q=t/85+x+y|0;g.drawImage(f[q%FIRES],x-6,y-13,112,113);g.globalAlpha=al*.7;g.drawImage(f[(q+5)%FIRES],x-3,y-7,106,107);g.globalAlpha=al;g.drawImage(charT(k),x,y,100,100);g.globalCompositeOperation='lighter';g.globalAlpha=al*.20;g.drawImage(f[(q+8)%FIRES],x,y,100,100);g.globalAlpha=al*.5;g.drawImage(f[(q+3)%FIRES],0,70,100,27,x,y+73,100,27)}
  else{g.drawImage(ringT(k),x,y,100,100);for(let j=0;j<2;j++){const u=(t/1700+j/2)%1,z=92*(1+u*.55);g.globalAlpha=al*Math.sin(Math.PI*Math.min(1,u*1.15))*(1-u)*.95;g.drawImage(ghostT(k),x+50-z/2,y+50-z/2,z,z)}g.globalAlpha=al;const j=Math.sin(t/45+k)*1.1*Math.max(0,Math.sin(t/850+x));g.drawImage(SPRITES['s'+k],x+5.5+j,y+4.5,89,89);g.translate(x,y);seal(g,'repeat')}
  g.restore()}
let relicsDead=false,gazing=false,painted=null,flick=0,hot=null; // hot: the colour of the frames round winning tiles while the multiplier climbs
// drawn ahead of time, one by one, once the loading screen is gone and only while nothing moves
let drawAhead;{const todo=[goldT,ghostT,ringT,carvedT,tributeT,biteT,charT].flatMap(f=>tiles.slice(0,8).map((_,i)=>()=>f(i)));const fire=i=>{let b;return()=>{if(flames[i])return;b=b||kindling(i);const q=b.next();if(q.done)flames[i]=q.value;else return true}};todo.splice(8,0,fire(SKULL),()=>charT(SKULL));todo.push(...tiles.slice(0,8).map((_,i)=>fire(i)),...tiles.map((_,i)=>()=>stoneT[i]),...tiles.slice(0,8).map((_,i)=>()=>barrenT[i]));let was='';
 drawAhead=()=>{if(!todo.length)return;const now=[...C.position.toArray(),C.rotation.x,C.rotation.y].map(x=>x.toFixed(3)).join();if(!busy&&now===was&&!todo[0]())todo.shift();was=now;setTimeout(drawAhead,90)}}
// fire and repeats keep moving while the reels stand still
const flicker=n=>{if(!busy&&painted&&n-flick>85&&view==='machine'&&painted[0].some(c=>c.s==='ember'||c.s==='repeat')){flick=n;paint(...painted)}};
// Arachne's Web: what it looks like over a tile that stays put
const webT=(()=>{const[c,g]=sheet();g.scale(TILE,TILE);g.lineCap='round';const web=(x,y,a0,a1,n,far)=>{const p=(j,r)=>{const a=a0+(a1-a0)*j/n;return[x+Math.cos(a)*r,y+Math.sin(a)*r]};
  for(let j=0;j<=n;j++){g.beginPath();g.moveTo(x,y);g.lineTo(...p(j,far*(j%2?.94:1.06)));g.stroke()}
  for(let r=far*.26;r<far;r+=far*.215)for(let j=0;j<n;j++){const a=p(j,r*(j%2?.94:1.04)),b=p(j+1,r*(j%2?1.04:.94)),m=p(j+.5,r*.86);g.beginPath();g.moveTo(...a);g.quadraticCurveTo(...m,...b);g.stroke()}};
 for(const[col,w,o]of[['rgba(10,8,20,.55)',2.6,.9],['rgba(238,244,255,.95)',1.35,0]]){g.save();g.translate(o,o);g.strokeStyle=col;g.lineWidth=w;web(1,1,-.06,Math.PI/2+.06,4,47);web(99,99,Math.PI-.06,Math.PI*1.5+.06,4,40);web(99,1,Math.PI/2-.04,Math.PI+.04,3,22);g.restore()}
 g.save();g.translate(83,24);g.scale(.9,.9);g.strokeStyle='#0c0a14';g.lineWidth=1.7;for(const d of[-1,1])for(let j=0;j<4;j++){g.beginPath();g.moveTo(0,-2+j*1.6);g.quadraticCurveTo(d*7,-9+j*5,d*10.5,-5+j*5.6);g.stroke()}for(const[y,r,col]of[[4,5.6,'#6a34b0'],[-3.4,3.6,'#cdd4e6']]){g.fillStyle='#0c0a14';g.beginPath();g.arc(0,y,r+1.1,0,7);g.fill();g.fillStyle=col;g.beginPath();g.arc(0,y,r,0,7);g.fill()}g.restore();return c})();
let webs=[];const webbed=()=>{webs=L.has(S,'web')?(S.web||[]).map(q=>q.k):[];chained()};
// ---------- forks that stay, and what makes more of them ----------
// links: the tiles that are chained down, 1 if the Miasma made it. bud: where the Asphodel has a flower waiting
// just: what changed after the counting, never dimmed
let links=new Map(),bud=-1,just=[];
// a row of chain links, flat and on edge in turn
const linkRow=(g,x0,y0,x1,y1)=>{const l=Math.hypot(x1-x0,y1-y0),n=Math.max(2,Math.round(l/8.6)),d=l/n;g.save();g.translate(x0,y0);g.rotate(Math.atan2(y1-y0,x1-x0));g.lineCap='round';
  for(const edge of[0,1])for(let j=0;j<n;j++){if(j%2!==edge)continue;const x=(j+.5)*d;for(const[c,w,o]of[['#050407',6.4,0],['#4e5562',4,0],['#aeb7c6',1.3,-1]]){g.strokeStyle=c;g.lineWidth=w;g.beginPath();if(edge){g.moveTo(x-d*.62,o);g.lineTo(x+d*.62,o)}else g.ellipse(x,o*.6,d*.80,4.7,0,o?Math.PI*1.05:0,o?Math.PI*1.95:7);g.stroke()}}g.restore()};
// 0 the chain to the left, 1 the one to the right, 2 the iron cuff round the shaft
const ironT=once(i=>{const[c,g]=sheet();g.scale(TILE,TILE);if(i<2){g.shadowColor='rgba(0,0,0,.9)';g.shadowBlur=4*TILE;g.shadowOffsetY=2*TILE;i?linkRow(g,103,92,62,73):linkRow(g,-3,92,38,73);return c}
  g.shadowColor='rgba(0,0,0,.95)';g.shadowBlur=5*TILE;g.shadowOffsetY=2.5*TILE;const box_=(x,y,w,h,r)=>{g.beginPath();g.moveTo(x+r,y);g.arcTo(x+w,y,x+w,y+h,r);g.arcTo(x+w,y+h,x,y+h,r);g.arcTo(x,y+h,x,y,r);g.arcTo(x,y,x+w,y,r);g.closePath()};g.fillStyle='#050407';box_(33,61,34,24,5);g.fill();g.shadowColor='transparent';
  const e=g.createLinearGradient(33,0,67,0);[['#262a33',0],['#5a6270',.18],['#a9b3c4',.36],['#6a7280',.55],['#3a404c',.8],['#1c1f27',1]].forEach(([q,a])=>e.addColorStop(a,q));g.fillStyle=e;box_(35,63,30,20,3.6);g.fill();g.fillStyle='rgba(255,255,255,.22)';g.fillRect(37,64,26,1.6);g.fillStyle='rgba(0,0,0,.45)';g.fillRect(36,79.5,28,2.6);
  g.strokeStyle='rgba(24,226,184,.95)';g.shadowColor='rgb(24,226,184)';g.shadowBlur=5*TILE;g.lineWidth=1.7;g.lineCap='round';g.beginPath();for(const[x,q]of[[43,0],[50,1],[57,0]]){g.moveTo(x-2,q?77:69);g.lineTo(x,q?69:77);g.lineTo(x+2,q?77:69)}g.stroke();g.shadowColor='transparent';
  for(const x of[38,62])for(const y of[66.5,79]){g.fillStyle='#0c0d12';g.beginPath();g.arc(x,y+.5,1.9,0,7);g.fill();g.fillStyle='#ccd4e2';g.beginPath();g.arc(x-.3,y,1.2,0,7);g.fill()}return c});
// rot that has crept in from the edges of the tile
const rotT=once(()=>{const[c,g]=sheet(),n=c.width,d=g.createImageData(n,n),p=d.data;for(let y=0;y<n;y++)for(let x=0;x<n;x++){const u=x/TILE,v=y/TILE,r=Math.min(u,100-u,v*.9,100-v),m=fogAt(u/13+5,v/13)*.6+fogAt(u/5,v/5+9)*.4,w=r-(5+m*22),vein=Math.max(0,1-Math.abs(fogAt(u/8+3,v/8)-.5)*9),k=(y*n+x)*4;if(w>3)continue;const rim=Math.max(0,1-Math.abs(w)/2.4),a=w>0?rim*.8:1,l=.35+m*.5;p[k]=6+vein*10+rim*60;p[k+1]=44*l+vein*95+rim*190;p[k+2]=40*l+vein*80+rim*150;p[k+3]=a*240}g.putImageData(d,0,0);
  g.scale(TILE,TILE);for(const[x,y,r]of[[9,88,4.2],[90,84,3.4],[88,12,3.6],[12,16,2.8],[50,95,2.8],[95,48,2.4],[5,52,2.6]]){const e=g.createRadialGradient(x-r*.2,y-r*.2,.3,x,y,r);e.addColorStop(0,'#e6fff6');e.addColorStop(.45,'#2ae0b4');e.addColorStop(1,'#04352c');g.fillStyle=e;g.beginPath();g.arc(x,y,r,0,7);g.fill()}return c});
// white asphodel leaning over the corner of a tile
const petals=(g,x,y,r,a0)=>{for(let j=0;j<6;j++){g.save();g.translate(x,y);g.rotate(a0+j*Math.PI/3);g.beginPath();g.moveTo(0,0);g.quadraticCurveTo(r*.34,-r*.5,0,-r);g.quadraticCurveTo(-r*.34,-r*.5,0,0);g.fillStyle='#fbf7ff';g.strokeStyle='rgba(50,24,50,.8)';g.lineWidth=.9;g.fill();g.stroke();g.strokeStyle='rgba(158,84,108,.9)';g.lineWidth=.9;g.beginPath();g.moveTo(0,-r*.12);g.lineTo(0,-r*.82);g.stroke();g.restore()}g.fillStyle='#ff9a2e';for(let j=0;j<6;j++){const a=a0+j*Math.PI/3+.5;g.beginPath();g.arc(x+Math.sin(a)*r*.32,y-Math.cos(a)*r*.32,r*.085,0,7);g.fill()}g.fillStyle='#c4dc86';g.beginPath();g.arc(x,y,r*.12,0,7);g.fill()};
const flowerT=once(()=>{const[c,g]=sheet();g.scale(TILE,TILE);g.lineCap='round';g.shadowColor='rgba(0,0,0,.85)';g.shadowBlur=4*TILE;for(const[col,w]of[['#12200e',5],['#6f9a56',2.8]]){g.strokeStyle=col;g.lineWidth=w;g.beginPath();g.moveTo(88,101);g.quadraticCurveTo(90,66,78,30);g.moveTo(88.5,82);g.quadraticCurveTo(82,76,70,74);g.moveTo(88,70);g.quadraticCurveTo(91,62,92,54);g.stroke();g.shadowColor='transparent'}
  for(const[x,y]of[[76,22],[82,17],[71,27]]){g.fillStyle='#f0e6ec';g.strokeStyle='#7a5060';g.lineWidth=.9;g.beginPath();g.ellipse(x,y,2.6,4.4,-.3,0,7);g.fill();g.stroke()}g.shadowColor='rgba(0,0,0,.75)';g.shadowBlur=4*TILE;petals(g,80,41,14,.2);petals(g,68,73,12.5,.6);petals(g,91,56,10.5,0);return c});
// e: how far the chain is on, 0 to 1
function drawChain(g,x,y,ill,e=1){if(ill)g.drawImage(rotT(0),x,y,100,100);g.save();g.beginPath();g.rect(x,y,100,100);g.clip();const q=1-e,al=g.globalAlpha;g.drawImage(ironT(0),x-46*q,y+14*q,100,100);g.drawImage(ironT(1),x+46*q,y+14*q,100,100);if(e>.45){const k=1+(1-Math.min(1,(e-.45)/.55))*.9;g.globalAlpha=al*Math.min(1,(e-.45)*4);g.drawImage(ironT(2),x+50-50*k,y+73-73*k,100*k,100*k)}g.restore()}
const chained=()=>{links=new Map(L.cuffs(S)?(S.nailed||[]).map(q=>[q.k,q.x?1:0]):[]);bud=L.has(S,'asphodel')&&S.sprout>=0?S.sprout:-1};
const tileAt=k=>[k%5*100,(k/5|0)*100],overReels=async(ms,draw)=>{const g=gridT.userData.g,t0=performance.now();for(;;){const u=Math.min(1,(performance.now()-t0)/ms);g.save();draw(g,u);g.restore();gridT.needsUpdate=true;if(u===1)break;await frame()}};
// after the counting: chains that lost their fork snap, new ones close, the Miasma creeps on, a flower comes up
async function forkEnd(res){const freed=res.freed||[],shut_=res.nailed||[],ill=res.ill||[],up=res.bud>=0?res.bud:-1;if(!freed.length&&!shut_.length&&!ill.length&&up<0)return;const[grid,hi]=painted,inside=g=>{g.beginPath();g.rect(0,0,500,400);g.clip()};
 if(freed.length||shut_.length){const ms=340/tempo;freed.forEach(k=>links.delete(k));if(freed.length){sfx('snip',{v:.8});sfx('chain',{v:.9})}if(shut_.length){sfx('chain',{when:.03,v:.8});sfx('lock',{when:ms*.0007,v:.75});buzz(14)}
  await overReels(ms,(g,u)=>{paint(grid,hi);inside(g);for(const k of freed){const[x,y]=tileAt(k);for(let j=0;j<3;j++){g.save();g.globalAlpha=1-u*u;g.translate(x+50+(j-.9)*34*u*(j===2?.3:1),y+73+150*u*u-16*u);g.rotate((j-.8)*u*1.3);g.drawImage(ironT(j),-50,-73,100,100);g.restore()}}for(const k of shut_)drawChain(g,...tileAt(k),0,u*u*(3-2*u))});shut_.forEach(k=>links.set(k,0));just=[...just,...shut_]}
 if(ill.length){const ms=560/tempo;say(ill.length>1?'The Miasma spreads twice over.':'The Miasma spreads.',2600);sfx('drip');sfx('snare',{rate:.7,v:.7});sfx('candle',{v:.45,when:.05});buzz([10,40,20]);
  await overReels(ms,(g,u)=>{paint(grid,hi);inside(g);const e=1-(1-u)*(1-u);for(const[k,f]of ill){const[x,y]=tileAt(k),dx=f%5-k%5,dy=(f/5|0)-(k/5|0),cx=x+50+dx*52,cy=y+50+dy*52,r=150*e,edge=()=>{g.beginPath();for(let j=0;j<=40;j++){const a=j/40*Math.PI*2,q=r*(.74+.40*fogAt(Math.cos(a)*2.2+9+k,Math.sin(a)*2.2+9));g[j?'lineTo':'moveTo'](cx+Math.cos(a)*q,cy+Math.sin(a)*q)}g.closePath()};
    g.save();g.beginPath();g.rect(x,y,100,100);g.clip();edge();g.save();g.clip();g.drawImage(tiles[7],x,y,100,100);g.drawImage(rotT(0),x,y,100,100);g.restore();g.globalAlpha=1-u*.8;g.lineJoin='round';for(const[c,w]of[['rgba(4,40,34,.9)',15],['rgba(24,226,184,.55)',8],['#d8fff2',2.4]]){g.strokeStyle=c;g.lineWidth=w;edge();g.stroke()}g.restore();if(u>.6)drawChain(g,x,y,0,(u-.6)/.4)}});ill.forEach(([k])=>links.set(k,1));just=[...just,...ill.map(q=>q[0])]}
 if(up>=0){sfx('vine',{rate:1.3,v:.7,pan:(up%5-2)*.25});await overReels(380/tempo,(g,u)=>{paint(S.grid,hi);inside(g);const[x,y]=tileAt(up),k=Math.min(1.08,u*1.25)-Math.max(0,u-.8)*.4;g.drawImage(flowerT(0),x+88-88*k,y+100-100*k,100*k,100*k)});bud=up}
 paint(S.grid,hi)}
// Asphodel: the flower that was waiting lets go of its petals, and there is a fork behind it
async function bloomUp(k,grid){const[x,y]=tileAt(k);bud=-1;sfx('vine',{rate:1.5,v:.7,pan:(k%5-2)*.25});sfx('pearl',{v:.4});await overReels(420/tempo,(g,u)=>{paint(grid);g.beginPath();g.rect(0,0,500,400);g.clip();const e=1-(1-u)*(1-u);g.globalAlpha=(1-u)*.30;g.fillStyle='#fff';g.fillRect(x,y,100,100);g.globalAlpha=1-u*u;for(let j=0;j<3;j++)petals(g,x+50+Math.sin(j*2.1+.4)*22*e,y+50+Math.cos(j*2.1+.4)*22*e,(20+26*e)*(1-u*.35),u*1.6+j);for(let j=0;j<12;j++){const a=j*.5236+.2,r=20+78*e;g.save();g.translate(x+50+Math.cos(a)*r,y+50+Math.sin(a)*r+26*u*u);g.rotate(a+u*5);g.fillStyle=j%3?'#fbf7ff':'#e6d2ea';g.beginPath();g.ellipse(0,0,6.5,2.6,0,0,7);g.fill();g.restore()}});paint(grid)}
// Furies' Whip: it licks out of a fork and the tile it hits is one too
async function lash(k,after){const b=k.grid.map(c=>({...c})),n=k.to.length,ms=Math.max(190,Math.min(330,1000/n))/tempo;say(n>1?`The whip cracks: ${n} new forks!`:'The whip cracks: a new fork!',2600);
 for(const[c,f,i]of k.to){const[x,y]=tileAt(c),a=tileAt(f).map(v=>v+50),z=[x+50,y+50],dx=z[0]-a[0],dy=z[1]-a[1],l=Math.hypot(dx,dy)||1,nx=-dy/l,ny=dx/l;let hit=false;
  await overReels(ms,(g,u)=>{const e=Math.min(1,u/.42),late=Math.max(0,(u-.42)/.58);if(e===1&&!hit){hit=true;b[c]={...b[c],i};sfx('slap',{rate:1.9,v:.7,pan:(c%5-2)*.25});sfx('snip',{v:.8,rate:1.2});buzz(22);shake=Math.max(shake,.4)}paint(b);g.beginPath();g.rect(0,0,500,400);g.clip();
   if(hit){g.globalAlpha=(1-late)*.7;g.fillStyle=calmer?'#8a5a30':'#ffdca4';g.fillRect(x,y,100,100);g.globalAlpha=1-late;g.strokeStyle='#ffcf8a';g.lineCap='round';for(let j=0;j<9;j++){const q=j*.698+c,r0=16+40*late,r1=r0+22*(1-late)+4;g.lineWidth=5*(1-late)+1;g.beginPath();g.moveTo(z[0]+Math.cos(q)*r0,z[1]+Math.sin(q)*r0);g.lineTo(z[0]+Math.cos(q)*r1,z[1]+Math.sin(q)*r1);g.stroke()}}
   g.globalAlpha=1-late*late;g.lineCap='round';const at=t=>{const o=Math.sin(t*6.5-u*7)*(20-12*e)*Math.sin(Math.PI*Math.min(1,t*.85+.08))*(1+late*1.6),r=t*(1-late*.55);return[a[0]+dx*r+nx*o,a[1]+dy*r+ny*o]};for(const[col,w]of[['#080406',13],['#6b4a46',8.5],['#c8322e',3]])for(let q=0;q<16;q++){const t0=q/16*e,t1=(q+1)/16*e;if(w===3&&q%2)continue;g.strokeStyle=col;g.lineWidth=Math.max(1,w*(1-.72*t1));g.beginPath();g.moveTo(...at(t0));g.lineTo(...at(t1));g.stroke()}
   const tip=at(e);g.fillStyle='#e0a244';g.strokeStyle='#201008';g.lineWidth=1.5;g.beginPath();g.arc(...tip,4.6,0,7);g.fill();g.stroke()})}
 paint(after)}// falls: the columns still coming down, see roll(). move: tiles smashed by the War Hammer (gone) or on their way down (by, in pixels)
function paint(grid,hi,falls,move){painted=[grid,hi,falls];const stone=!relicsDead&&!gazing&&S.held?S.held.x:-1,g=gridT.userData.g,prey=!relicsDead&&L.has(S,'mark')?S.hunt:-1;g.fillStyle='#17100b';g.setTransform(TILE,0,0,TILE,0,0);g.fillRect(0,0,500,432);g.setTransform(TILE,0,0,TILE,0,16*TILE);
 const tile=(c,x,y,col,row)=>c.dog?g.drawImage(DOG,0,(row??c.dog-1)*100*TILE,100*TILE,100*TILE,x,y,100,100):c.i===SKULL?mark(g,c,x,y):c.s&&!relicsDead&&col!==stone&&!L.barren(S,c.i)?mark(g,c,x,y):g.drawImage((col===stone?stoneT:!relicsDead&&L.barren(S,c.i)?barrenT:tiles)[c.i],x,y,100,100);
 if(falls)for(let col=0;col<5;col++){const f=falls[col];if(!f||col===stone)continue;g.save();g.beginPath();g.rect(col*100,0,100,400);g.clip();for(let j=Math.floor(f.left);j<f.left+4;j++)tile(f.strip[j]||f.strip[4],col*100,(j-f.left)*100,col);g.restore()}
 if(move){g.save();g.beginPath();g.rect(0,0,500,400);g.clip()}
 for(let k=0;k<20;k++){const x=k%5*100,y=(k/5|0)*100+(move&&move.by&&move.by[k]||0),c=grid[k];if(falls&&falls[k%5]&&k%5!==stone&&!webs.includes(k)&&!links.has(k)||move&&move.gone&&move.gone.has(k))continue;
  g.globalAlpha=hi&&!hi.includes(k)&&!just.includes(k)&&(c.i!==L.MINO||!hi.length)?.35:1;
  tile(c,x,y,k%5,k/5|0);
   if(c.s&&!relicsDead&&k%5===stone&&!L.barren(S,c.i)){g.globalAlpha*=.55;g.drawImage((STILL[c.s]||(c.s==='ember'?charT:ringT))(c.i),x,y,100,100);if(c.s==='repeat'){g.save();g.translate(x,y);seal(g,'repeat');g.restore()}g.globalAlpha=hi&&!hi.includes(k)?.35:1}
  if(k%5===stone&&L.barren(S,c.i))g.drawImage(crossT,x,y,100,100);if(webs.includes(k)&&!relicsDead&&!c.dog)g.drawImage(webT,x,y,100,100);if(links.has(k)&&!relicsDead){const al=g.globalAlpha;g.globalAlpha=Math.max(.75,al);drawChain(g,x,y,links.get(k));g.globalAlpha=al}
  if(c.i===prey){g.strokeStyle='#7dffa0';g.lineWidth=5;[[12,12,1,1],[88,12,-1,1],[12,88,1,-1],[88,88,-1,-1]].forEach(([a,b,p,q])=>{g.beginPath();g.moveTo(x+a+p*17,y+b);g.lineTo(x+a,y+b);g.lineTo(x+a,y+b+q*17);g.stroke()})}
  if(hi&&hi.includes(k)){g.strokeStyle=hot||'#fff3b0';g.lineWidth=hot?9:6;g.strokeRect(x+3,y+3,94,94)}
  g.globalAlpha=1}
 if(bud>=0&&!relicsDead)g.drawImage(flowerT(0),bud%5*100,(bud/5|0)*100,100,100);
 if(move)g.restore();
 gridT.needsUpdate=true}

// ---------- Hades' window (left wall) ----------
const win=group(-5.45,0,-.6);win.rotation.y=Math.PI/2;
const hole=(s,r)=>{s.moveTo(-r,1.02);s.lineTo(r,1.02);s.lineTo(r,1.99);s.absellipse(0,1.99,r,r*.70,0,Math.PI,false,0);s.lineTo(-r,1.02);return s};
{const w=new THREE.Shape();w.moveTo(-6.6,0);w.lineTo(4.4,0);w.lineTo(4.4,4.4);w.lineTo(-6.6,4.4);w.lineTo(-6.6,0);w.holes.push(hole(new THREE.Path(),.97));
 M(tiled(new THREE.ShapeGeometry(w,24),8.8,4.4,2.2),wallM,0,0,-.05,win);
 const dark=wallM.clone();dark.color.setScalar(.55);dark.side=THREE.DoubleSide;const pts=hole(new THREE.Shape(),1.0).getPoints(24),pos=[],uv=[],id=[],deep=.62;let run=0;
 pts.forEach((p,i)=>{if(i)run+=p.distanceTo(pts[i-1]);for(let k=0;k<5;k++){const e=1+k*.05;pos.push(p.x*e,1.5+(p.y-1.5)*e,-.04-k/4*deep);uv.push(run/3.4,k/4*deep/3.4)}});
 for(let i=1;i<pts.length;i++)for(let k=0;k<4;k++){const a=(i-1)*5+k,b=i*5+k;id.push(a,b,a+1,b,b+1,a+1)}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setAttribute('uv2',g.attributes.uv);g.setIndex(id);g.computeVertexNormals();M(g,dark,0,0,0,win)} // behind the stone there is no wall, only the dark
P3('arch',0,0,0,win);
// green hellfire low behind him, and above it the dark
[[1.0,1.15,-.80,-1.02,0,.9],[1.1,1.25,.86,-1.10,11,.8],[1.5,1.0,.05,-1.5,23,.75],[1.2,1.2,-1.35,-2.1,5,1.1],[1.2,1.1,1.45,-2.0,31,1.05]].forEach(([w,h,x,z,seed,sp],i)=>{const q=fire(w,h,0x021c0c,0x0c8038,0x7df09a,seed,{speed:sp,gain:i<2?.85:.6,soft:.22});q.position.set(x,1.17+z*.383+h/2,z);win.add(q)});
{const e=halo(2.6,0x18a050,.10);e.position.set(0,1.5,-1.5);win.add(e)}
// the glow the fire throws on the stone he leans on
[[-.78,1.3,.55],[.84,1.4,.55],[.05,1.5,.30]].forEach(([x,w,k])=>{const q=new THREE.Mesh(new THREE.PlaneGeometry(w,1.15),new THREE.MeshBasicMaterial({map:haloT,color:hex(new THREE.Color(),0x1c9a50),opacity:k,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,fog:false}));q.position.set(x,.948,-.60);q.rotation.x=-Math.PI/2+.153;win.add(q)});
// Cerberus lies in wait behind him: tools/cerberus.py, one head used three times. Same numbers as EYE, EYE_R and K_ there
const HOUND_EYE=[4.25*.042,3.0*.042,3.05*.042],hounds=GEO.cerberus?[[-1.06,2.02,-1.75,.30,.05,.80],[1.16,2.10,-1.70,-.30,-.06,.80],[-.88,2.99,-2.55,.16,.08,.80]].map(([x,y,z,turn,tilt,k],i)=>{const g=group(x,y,z,win);g.rotation.set(.06,turn,tilt);g.scale.setScalar(k);P3('cerberus',0,0,0,g);P3('cerberus_gear',0,0,0,g);
 const look=basic({color:0x8dffb0,fog:false}),eyes=[-1,1].map(d=>{const q=M(ball(1.27*.042),look,d*HOUND_EYE[0],HOUND_EYE[1],HOUND_EYE[2],g);q.userData.live=true;const e=halo(.30,0x3cff80,.34);e.position.set(d*HOUND_EYE[0]*1.05,HOUND_EYE[1],HOUND_EYE[2]+.07);g.add(e);q.air=e;return q});return{g,y0:y,look,eyes,turn,tilt,shut:-9,next:3000+i*2300,seed:i*1.9}}):[];
// they blink one after the other, and their heads never quite hold still
function hounding(n,near){hounds.forEach((h,i)=>{if(n>h.next){h.shut=n;h.next=n+rand(3200,9000)}const u=(n-h.shut)/170,open=u>=0&&u<2?Math.abs(1-u):1,k=(1.5+.45*Math.sin(n/610+h.seed)+.25*Math.sin(n/143+h.seed*3));h.look.color.setRGB(.34*k,1.05*k,.50*k);h.eyes.forEach(q=>{q.scale.y=Math.max(.04,open);q.air.material.opacity=.32*open*k/1.5});
 if(!window.PHONE){h.g.rotation.y=h.turn+.07*Math.sin(n/2900+h.seed*2);h.g.rotation.x=.06+.045*Math.sin(n/2100+h.seed);h.g.position.y=h.y0+.022*Math.sin(n/1300+h.seed*2)}})}
const glowM=c=>basic({color:c,fog:false});
const embers=[];for(let i=0;i<14;i++){const e=halo(.022+Math.random()*.022,0xc8ff9a,1);e.position.set(Math.random()*1.5-.75,1.1+Math.random()*1.4,.05);win.add(e);embers.push(e)};
const hades=group(0,.10,-.33,win);hades.userData.him=true;
const head=new THREE.Group(); // it hangs on his neck bone, see skull below
P3('head_eyes',0,0,0,head);const crown=P3('head_crown',0,0,0,head); // the crown comes off when you own the Stolen Crown
const eyeGlow=SKIN['head_eyes__glow'];
// his eyes burn: small flames lick up over his brows, and what is near them is lit green. EYES is EYE_C in tools/king.py
const EYES=[-1,1].map(d=>[d*.1008,-.014,.208]),eyeFire=new THREE.Group();head.add(eyeFire);EYES.forEach(([x,y,z],i)=>{const d=i?1:-1,q=fire(.080,.185,0x01300f,0x12b045,0xd2ffcf,91+i*7,{speed:1.25,gain:1.15});q.position.set(x+d*.012,y+.066,z+.088);q.rotation.z=-d*.20;eyeFire.add(q);const e=halo(.17,0x46ff86,.40);e.position.set(x,y,z+.075);eyeFire.add(e)});
// the cracks in his skin are painted green, and green glows. heat: how hot he burns right now
const heat={value:1};['head_skin','chest_skin','arm_skin','grip_skin'].forEach(n=>{const m=SKIN[n],own=m.onBeforeCompile,face=n==='head_skin';m.onBeforeCompile=s=>{own(s);s.uniforms.heat=heat;if(face)s.vertexShader='varying vec3 vAt;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvAt=position;');
 const lit=face?EYES.map(([x,y,z])=>`{vec3 q=vAt-vec3(${x},${y},${z+.03});totalEmissiveRadiance+=(diffuseColor.rgb+.015)*vec3(.16,1.,.36)*exp(-dot(q,q)*190.)*1.9*heat;}`).join('\n'):'';
 s.fragmentShader='uniform float heat;'+(face?'varying vec3 vAt;':'')+'\n'+s.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>\n{float k=clamp(diffuseColor.g-1.5*max(diffuseColor.r,diffuseColor.b),0.,1.);totalEmissiveRadiance+=vec3(.20,1.,.42)*k*2.4*heat;}\n${lit}`)};m.customProgramCacheKey=()=>'RE_Skin heat '+face;m.needsUpdate=true});
// one bare shoulder, a black cloak pinned over the other, his bident at his side
const bident=P3('hades_fork',-.50,.50,-.74,win);bident.scale.setScalar(.82);bident.rotation.z=.02; 
// a torch high over the arch, so brow and crown leave his face in the dark. Hellfire from behind
const key=new THREE.PointLight(0xffb87c,2.2,3.6,1.5);key.position.set(-.95,2.75,.42);win.add(key);
[['head_skin',1.1,.60],['chest_skin',1.1,.80],['arm_skin',1.3,.86],['grip_skin',1,.86]].forEach(([n,b,k])=>{SKIN[n].normalScale.set(b,-b);SKIN[n].color.setScalar(k)}); // his face is the darkest part of him
const hl=new THREE.PointLight(0x7dffb4,.22,2.2,1.4);hl.position.set(.5,1.25,.95);win.add(hl);
const back=new THREE.PointLight(0x2cff78,5,2.6,1.4);back.position.set(-.80,2.25,-.29);win.add(back);
const back2=new THREE.PointLight(0x2cff78,5,2.6,1.4);back2.position.set(.88,2.2,-.29);win.add(back2);
// his body is one skeleton: chest, right shoulder, elbow, wrist and fingers. The cloak is one skin over all of it, sleeve included. Same numbers as ARM_ in tools/king.py
const V3=(x,y,z)=>new THREE.Vector3(x,y,z),ARM={S:V3(-.59,1.31,-.46),W:V3(-.01,1.195,.166),P:V3(-.18,-.095,1.0),one:1.035,two:.87},CHEST=V3(.06,.10,-.35),arm=group(0,-.10,.33,hades);
const elbowAt=(w,pole)=>{const d=w.clone().sub(ARM.S),D=Math.min(d.length(),ARM.one+ARM.two-.01);d.normalize();const a=(ARM.one**2-ARM.two**2+D*D)/(2*D),p=pole.clone().addScaledVector(d,-pole.dot(d)).normalize();return ARM.S.clone().addScaledVector(d,a).addScaledVector(p,Math.sqrt(Math.max(0,ARM.one**2-a*a)))};
const turned=(z,near)=>{const y=near.clone().addScaledVector(z,-near.dot(z)).normalize();return new THREE.Matrix4().makeBasis(y.clone().cross(z),y,z)};
// how the hand was made: the wrist at 0, the forearm along z. The cloak was made from his chest, with the arm at rest
const E0=V3(0,0,-ARM.two),S0=(()=>{const e=elbowAt(ARM.W,ARM.P),m=turned(ARM.W.clone().sub(e).normalize(),V3(0,1,0));return ARM.S.clone().sub(ARM.W).applyMatrix4(m.transpose())})(),U0=E0.clone().sub(S0).normalize(),N0=U0.clone().cross(V3(0,0,1)).normalize();
const bone=(x,y,z)=>{const q=new THREE.Bone();q.position.set(x,y,z);return q},upper=bone(S0.x,S0.y,S0.z),fore=bone(E0.x-S0.x,E0.y-S0.y,E0.z-S0.z),twist=bone(0,0,ARM.two),wrist=bone(0,0,0),bones=[twist];upper.add(fore);fore.add(twist);twist.add(wrist);wrist.rotation.order='YXZ';
// one skin over real finger bones: [knuckle x, y, z, turn, first two bone lengths], same numbers as DIGITS in tools/hades.py
const fingers=[[-.100,0,.235,-.13,.125,.092],[-.034,-.006,.252,-.045,.142,.108],[.032,-.006,.245,.04,.133,.1],[.092,.002,.216,.15,.106,.078],[-.088,.004,.085,-.82,.118,.098]].map(([x,y,z,yaw,l1,l2])=>{
 const a=bone(x,y,z),b=bone(0,0,l1),c=bone(0,0,l2);a.rotation.order='YXZ';a.rotation.y=yaw;wrist.add(a);a.add(b);b.add(c);bones.push(a,b,c);return[a,b,c]});bones.push(wrist,fore,upper);
const chest=new THREE.Bone(),fromChest=(()=>{const m=turned(ARM.W.clone().sub(elbowAt(ARM.W,ARM.P)).normalize(),V3(0,1,0));m.setPosition(ARM.W);return m.invert().multiply(new THREE.Matrix4().makeTranslation(CHEST.x,CHEST.y,CHEST.z))})();bones.push(chest);
// from his chest: where the neck starts and where the skull sits on it. HEAD: where the head model goes, HS and HY in tools/king.py
const neck=bone(0,1.40,-.13),skull=bone(0,.468,.065),HEAD=new THREE.Matrix4().compose(V3(0,1.985,-.02),new THREE.Quaternion().setFromEuler(new THREE.Euler(0,0,-.03)),V3(1.06,1.06,1.06));chest.add(neck);neck.add(skull);bones.push(neck,skull);
head.position.set(0,1.985-1.868,-.02+.065);head.rotation.z=-.03;head.scale.setScalar(1.06);skull.add(head);
fromChest.decompose(chest.position,chest.quaternion,chest.scale);chest.updateMatrixWorld(true);upper.updateMatrixWorld(true);const skeleton=new THREE.Skeleton(bones);chest.position.copy(CHEST);chest.quaternion.identity();chest.scale.set(1,1,1);arm.add(chest,upper);
SKIN.chest_robe.normalScale.set(1.6,-1.6);SKIN.chest_robe.color.setRGB(1.5,1.46,1.52); // black wool, but its folds still show in this light
const [cloak,...hand]=['chest_robe','arm_skin','arm_gear'].map((n,i)=>{const m=new THREE.SkinnedMesh(GEO[n],SKIN[n]);m.position.set(-.45,1.2,.35);m.castShadow=m.receiveShadow=true;m.frustumCulled=false;arm.add(m);m.updateMatrixWorld(true);m.bind(skeleton,i?new THREE.Matrix4():fromChest);return m});
// his neck turns with his head, and the hair on his shoulders stays behind while the beard comes along. 19 chest, 20 neck, 21 skull
const soft=k=>{k=Math.max(0,Math.min(1,k));return k*k*(3-2*k)},bend=(name,from,share)=>{const g=GEO[name];[g,g.lite].forEach(g=>{if(!g)return;const p=g.attributes.position,J=new Uint16Array(p.count*4),Q=new Float32Array(p.count*4);for(let i=0;i<p.count;i++){const[n,s]=share(p.getX(i),p.getY(i),p.getZ(i));J.set([19,20,21,0],i*4);Q.set([(1-n)*(1-s),n*(1-s),s,0],i*4)}g.setAttribute('skinIndex',new THREE.BufferAttribute(J,4));g.setAttribute('skinWeight',new THREE.BufferAttribute(Q,4))});SKIN[name].skinning=true;SKIN[name].needsUpdate=true;
 const m=new THREE.SkinnedMesh(g,SKIN[name]);m.position.set(0,1.2,.1);m.castShadow=m.receiveShadow=true;m.frustumCulled=false;arm.add(m);m.updateMatrixWorld(true);m.bind(skeleton,from);return m};
const bust=bend('chest_skin',fromChest,(x,y)=>{const mid=soft((.36-Math.abs(x))/.16);return[soft((y-1.36)/.20)*mid,soft((y-1.60)/.24)]});
const mane=bend('head_hair',fromChest.clone().multiply(HEAD),(x,y,z)=>{const beard=soft((z-.02)/.10)*soft((.26-Math.abs(x))/.07);return[.6,Math.max(beard,soft((y+.60)/.38))]});mane.layers.enable(2);
// the throat under his chin bends exactly like the neck it goes into, his jaw and all above it is skull
const face=bend('head_skin',fromChest.clone().multiply(HEAD),(x,y,z)=>{const h=1.985+1.06*y;return[soft((h-1.36)/.20),Math.max(soft((h-1.60)/.24),soft((z-.03)/.09)*soft((y+.40)/.08))]});
// the skull brooch moves with the bit of cloth it is pinned to
const pin=(()=>{const g=GEO.chest_gear,q=GEO.chest_robe,p=q.attributes.position,c=V3(0,0,0);g.computeBoundingBox();g.boundingBox.getCenter(c);let at=0,d=9;for(let i=0;i<p.count;i++){const e=(p.getX(i)-c.x)**2+(p.getY(i)-c.y)**2+(p.getZ(i)-c.z)**2;if(e<d){d=e;at=i}}const j=q.attributes.skinIndex,w=q.attributes.skinWeight;[g,g.lite].forEach(g=>{if(!g)return;const n=g.attributes.position.count,J=new Uint16Array(n*4),Q=new Float32Array(n*4);for(let i=0;i<n;i++){J.set([j.getX(at),j.getY(at),j.getZ(at),j.getW(at)],i*4);Q.set([w.getX(at),w.getY(at),w.getZ(at),w.getW(at)],i*4)}g.setAttribute('skinIndex',new THREE.BufferAttribute(J,4));g.setAttribute('skinWeight',new THREE.BufferAttribute(Q,4))});SKIN.chest_gear.skinning=true;SKIN.chest_gear.needsUpdate=true;
 const m=new THREE.SkinnedMesh(g,SKIN.chest_gear);m.castShadow=m.receiveShadow=true;m.frustumCulled=false;arm.add(m);m.updateMatrixWorld(true);m.bind(skeleton,fromChest.clone().multiply(new THREE.Matrix4().makeTranslation(0,0,.014)));return m})();
// ---- he watches you. His head comes round slowly, and the more debts you have paid the further he leans over the ledge
const gaze={y:0,p:0,r:0,lean:0,tilt:0,next:6000,on:false,skip:false},HIP=V3(0,.95,0),camAt=V3(0,0,0),bow=new THREE.Euler();
function posture(br){const a=.19*gaze.lean,k=1+br*.02;chest.scale.y=k;chest.rotation.x=a;bow.set(a,0,0);chest.position.set(0,HIP.y*k,0).applyEuler(bow).negate().add(HIP).add(CHEST);shoulder.copy(ARM.S).sub(CHEST);shoulder.y*=k;shoulder.applyEuler(bow).add(chest.position);
 const out=.30*gaze.lean;neck.scale.y=1/k;neck.rotation.set(out+gaze.p*.3,gaze.y*.42,gaze.r*.35);skull.rotation.set(-out-a+gaze.p*.7,gaze.y*.58,gaze.r*.65)}
function watching(n,ease,near,br){const phone=!!window.PHONE,still=phone&&!(near>.5);camAt.copy(C.position);win.worldToLocal(camAt);const ty=Math.atan2(camAt.x-.06,camAt.z+.30),tp=-Math.atan2(camAt.y-2.05,Math.hypot(camAt.x-.06,camAt.z+.30)),away=near>.5?look.yaw:0;
 if(n>gaze.next){gaze.next=n+rand(6500,14000);gaze.tilt=near>.4&&gaze.tilt===0?rand(.05,.15)*(Math.random()<.5?-1:1):0}
 const to={y:Math.max(-.62,Math.min(.62,ty-away*.28)),p:Math.max(-.22,Math.min(.22,tp)),r:gaze.tilt+Math.max(-.12,Math.min(.12,away*.16)),lean:Math.min(1,S.debt/11)+(score==='doom'||document.body.classList.contains('dying')?.22:dealing?Math.min(.5,1.22-Math.min(1,S.debt/11)):0)};
 let far=0;for(const k in to)far=Math.max(far,Math.abs(to[k]-gaze[k]));
 // phones only redraw him while he really moves, and let him settle quickly out of sight
 // a phone below 45 frames a second moves him every other frame, two steps at once
 if(phone){if(!gaze.on){if(RENDER.turning){RENDER.turning=false;RENDER.settle(cloak)}if(far<.035)return;gaze.on=true}const slow=RENDER.speed.fps>0&&RENDER.speed.fps<45&&!still;gaze.skip=slow&&!gaze.skip;RENDER.turning=!gaze.skip;if(gaze.skip)return;const s=still?1:slow?1-(1-ease(.055))**2:ease(.055);for(const k in to)gaze[k]+=(to[k]-gaze[k])*s;if(far<.006||still){Object.assign(gaze,to);gaze.on=false}posture(0);setPose(poseNow);return}
 const s=ease(.026);for(const k in to)gaze[k]+=(to[k]-gaze[k])*s;posture(br);setPose(poseNow)}
// a pose: where the wrist is, where the elbow points, which way the palm looks, wrist bend and turn, fingers [knuckle, middle, tip], and which way the three thumb bones run
const FIST={f:[-1.45,-1.65,-.35],t:[-.15,.90,.40,.58,.55,.60,.96,-.02,.26]};
const POSE={rest:{w:V3(0,1.206,.167),p:ARM.P,palm:V3(0,-1,0),bend:.089,turn:.415,f:[.224,-.727,-.564],t:[-.39,0,.92,-.30,-.02,.95,-.20,-.05,.97]},
 give:{w:V3(.07,1.37,.62),p:V3(-.22,-.10,1.0),palm:V3(0,1,0),bend:.02,turn:-.62,f:[-.33,-.44,-.44],t:[-.67,.20,.72,-.55,.28,.78,-.45,.40,.80]},
 offer:{w:V3(-.24,1.43,.94),p:V3(-.8,-.6,.1),palm:V3(.6,.8,0),bend:.05,turn:0,f:[-.12,-.22,-.18],t:[-.67,.20,.72,-.55,.28,.78,-.45,.40,.80]},
 clasp:{w:V3(-.22,1.43,.96),p:V3(-.6,-1,.1),palm:V3(.75,.65,0),bend:.05,turn:0,f:[-.62,-.95,-.50],t:[-.40,.62,.66,.05,.66,.74,.30,.50,.80]},
 hold:{w:V3(.016,1.507,.408),p:V3(-.101,-.014,1),palm:V3(0,-.5,-.87),bend:.019,turn:.213,...FIST},
 up:{w:V3(-.01,1.60,.46),p:V3(-.22,-.08,1.0),palm:V3(0,-.2,-.98),bend:0,turn:.15,...FIST},
 choke:{w:V3(-.30,1.55,1.18),p:V3(-.80,.30,.55),palm:V3(0,-1,0),bend:0,turn:0,...FIST},
 slam:{w:V3(.019,1.251,.288),p:V3(-.26,-.09,1),palm:V3(0,-.2,-.98),bend:-.131,turn:-.012,...FIST}};
const poseNow={},shoulder=ARM.S.clone(),THUMB=V3(Math.sin(-.82),0,Math.cos(-.82)),THUMB_Q=new THREE.Quaternion().setFromAxisAngle(V3(0,1,0),-.82);let tapAt=-9;
// leaning out brings his beard over his hand, so a lifted fist swings further out. Lying on the stone or held out for coins it stays where it is
function setPose(pose,taps){const q={...pose,w:pose.w.clone()};q.w.z+=.135*gaze.lean*soft((q.w.y-1.215)/.07)*soft((.60-q.w.z)/.12);const e=elbowAt(q.w,q.p),u=e.clone().sub(shoulder),far=u.length(),f=q.w.clone().sub(e).normalize();u.normalize();const n=u.clone().cross(f).normalize(),b=(x,y)=>new THREE.Matrix4().makeBasis(x,y,x.clone().cross(y));
 const Ru=b(u,n).multiply(b(U0,N0).transpose()),Rf=b(f,n).multiply(b(V3(0,0,1),N0).transpose());upper.position.copy(shoulder);upper.quaternion.setFromRotationMatrix(Ru);fore.position.copy(U0).multiplyScalar(far);fore.quaternion.setFromRotationMatrix(Ru.clone().transpose().multiply(Rf));
 if(q.roll===undefined){const v=q.palm.clone().applyMatrix4(Rf.clone().transpose());q.roll=pose.roll=Math.atan2(-v.x,v.y)}twist.rotation.z=q.roll;wrist.rotation.x=q.bend;wrist.rotation.y=q.turn;
 fingers.forEach((g,i)=>{if(i===4)return;const k=taps?taps(i):0;g[0].rotation.x=q.f[0]-k;g[1].rotation.x=q.f[1]+k*.35;g[2].rotation.x=q.f[2]});
 let was=THUMB,turn=THUMB_Q;fingers[4].forEach((g,i)=>{const d=V3(q.t[i*3],q.t[i*3+1],q.t[i*3+2]).normalize(),now=new THREE.Quaternion().setFromUnitVectors(was,d).multiply(turn);g.quaternion.copy(i?turn.clone().invert().multiply(now):now);was=d;turn=now});Object.assign(poseNow,pose)}
// the palm turns over the way a wrist can: past his chest, never the other way round
for(const k in POSE)setPose(POSE[k]);for(const k in POSE)if(k!=='rest'){let d=POSE[k].roll-POSE.rest.roll;d=Math.atan2(Math.sin(d),Math.cos(d));POSE[k].roll=POSE.rest.roll+(d<0?d+Math.PI*2:d)}POSE.fist={...POSE.give,...FIST};
setPose(POSE.rest);
// phones keep the resting arm in the still picture of the room and only draw it by itself while it moves
const armLive=on=>{if(RENDER.wake)[cloak,...hand].forEach(m=>RENDER.wake(m,on))};
// one pose turns into another. lift and out: how far the hand swings up and towards you on the way, quick: how much sooner the fingers are done
function between(a,b,e,lift=0,out=0,quick=1){const mix=(x,y,k=e)=>x+(y-x)*k,s=Math.sin(Math.PI*e),k=Math.min(1,e*quick),w=a.w.clone().lerp(b.w,e);w.y+=lift*s;w.z+=out*s;return{w,p:a.p.clone().lerp(b.p,e),palm:b.palm,roll:mix(a.roll,b.roll),bend:mix(a.bend,b.bend),turn:mix(a.turn,b.turn),f:a.f.map((x,i)=>mix(x,b.f[i],k)),t:a.t.map((x,i)=>mix(x,b.t[i],k))}}
async function armTo(to,ms,lift,out,quick,ease=k=>k*k*(3-2*k)){const a={...poseNow},t0=performance.now();armLive(true);let k=0;while(k<1){await wait(16);k=Math.min(1,(performance.now()-t0)/ms);setPose(between(a,to,ease(k),lift,out,quick))}setPose(to);if(to===POSE.rest)armLive(false)}
// his fingers drum on the stone, one after the other
function drumFingers(n){if(tapAt<0)return;if(busy){tapAt=-9;return}const k=(n-tapAt)/1000;if(k>.75){tapAt=-9;setPose(POSE.rest);armLive(false);return}setPose(POSE.rest,i=>{const u=(k-(3-i)*.07)/.26;return i>3||u<0||u>1?0:.34*Math.sin(Math.PI*u)})}
W.add(C);const grip=group(0,0,0,C);grip.visible=false;
// forearm from your left, palm across the throat, four fingers round one side, thumb round the other
P3('grip_skin',0,0,0,grip);P3('grip_gear',0,0,0,grip);
grip.traverse(o=>{if(o.isMesh){o.frustumCulled=false;if(window.PHONE){o.userData.live=true;o.castShadow=o.receiveShadow=false}}}); // phones do not redraw shadows for hands that move
const gripLight=new THREE.PointLight(0x8dffb0,0,1.3);gripLight.position.set(.15,.15,-.15);C.add(gripLight); // always there but dark: adding a light mid-game would rebuild every material

// ---------- pillars (right side) ----------
const tip=group(5.2,0,3.1+SHOPZ);tip.rotation.y=-Math.PI/2;
P3('jar_stand',0,0,0,tip);P3('jar',0,0,0,tip);P3('jar_teeth',0,0,0,tip);
const lid=P3('jar_lid',0,0,0,tip);
// warm light over the offerings
const shopL=new THREE.PointLight(0xffd8a8,1.15,4.2,1.3);shopL.position.set(4.1,2.4,SHOPZ);W.add(shopL);
tip.userData={kind:'jar'};
const pearlM=glassy({color:0xd9ccd0,roughness:.2,emissive:0xffffff},'pearl','totalEmissiveRadiance=vec3(.115,.10,.112)*(.4+f)+mix(vec3(.20,.42,.40),vec3(.48,.22,.34),clamp(normal.y*.6+.5,0.,1.))*pow(1.-f,2.)*.42+vec3(1.,.95,.88)*pow(max(dot(normal,normalize(vec3(-.36,.62,.68))),0.),110.)*1.3;'),PEARL_AT=[0,-.055,.04];
function pearlShow(){trinkets.forEach(t=>{if(t.pearl){const k=.3+.7*(S.pearl||0)/(L.PEARL-1);t.pearl.scale.setScalar(k);t.pearl.position.y=PEARL_AT[1]-.04*(1-k)}})}
// little god decorations, also used for relic trinkets on the machine
// what moves on the sigil relics: ripples of sound at the ear and the strings, gold dust catching the light, sparks off the steel, heat over the blade.
// The points come from tools/relics_sigil.py, which prints them when it bakes
const EAR=[-0.0274,0.041,0.0562],HEAP=[0.056,-0.2115,0.044],STRIKE=[0.009,-0.08,0.034],HEAT=[-0.04,-0.039,0.024],unit=plane(1,1),rippleT=canvas(128,128,g=>{const r=g.createRadialGradient(64,64,44,64,64,63);[[0,0],[.40,.10],[.74,.80],[.82,1],[.90,.45],[1,0]].forEach(([a,o])=>r.addColorStop(a,`rgba(255,255,255,${o})`));g.fillStyle=r;g.fillRect(0,0,128,128)});
const ripples=(e,at,from,to,out,turn)=>{const r=[0,1,2].map(()=>{const o=M(unit,basic({map:rippleT,color:0x58b0ff,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,fog:false,opacity:0}),...at,e);o.castShadow=false;o.rotation.y=turn;return o});return n=>{const loud=.55;r.forEach((o,i)=>{const u=(n/2700+i/3)%1;o.scale.setScalar(from+(to-from)*u);o.position.z=at[2]+out*u;o.material.opacity=Math.sin(Math.PI*u)*(1-u*.4)*loud})}};
// the glass of the bottle is blown here so you can see through it: same outline and tilt as in tools/relics_more2.py
const bottleM=glassy({color:0x1f6a60,roughness:.06,transparent:true,opacity:.30,depthWrite:false},'bottle','totalEmissiveRadiance=vec3(.05,.20,.17)*(.25+f)+vec3(.55,1.,.90)*pow(1.-f,2.6)*.85+vec3(1.,.96,.88)*pow(max(dot(normal,normalize(vec3(-.42,.50,.72))),0.),160.)*1.5;'),bottleG=new THREE.LatheGeometry([[.001,.012],[.020,.010],[.036,.004],[.046,.001],[.054,.005],[.0575,.016],[.0575,.09],[.0575,.165],[.0550,.186],[.0500,.198],[.0440,.207],[.0360,.216],[.0290,.224],[.0240,.232],[.0205,.240],[.0185,.256],[.0185,.284],[.0225,.287],[.0240,.294],[.0225,.301],[.0185,.303]].map(q=>new THREE.Vector2(...q)),48);
const STIR={torch:e=>{const f=fire(.15,.20,0x5a0a02,0xff6a10,0xffe9a0,91,{speed:1.25,gain:1.6}),h=halo(.46,0xff7a20,.4);f.position.set(-.004,.205,.022);h.position.set(-.004,.185,.02);e.add(f,h);return n=>{h.material.opacity=.36+.07*Math.sin(n/140)+.05*Math.sin(n/61)}},
 cloud:e=>{const sp=GEO.relic_cloud_spark?P3('relic_cloud_spark',0,0,0,e):null,f=halo(.42,0x9cc8ff,0);f.position.set(0,.12,.07);e.add(f);if(sp)sp.castShadow=false;return n=>{const t=(n+e.id*410)%2300,on=t<420&&(t/46|0)%3!==1;if(sp)sp.visible=on;f.material.opacity=t<520?(1-t/520)*.75:0}},
 bottle:e=>{const o=M(bottleG,bottleM,-.052,-.2055,-.010,e);o.rotation.set(-.10,0,-.34,'ZYX');o.castShadow=o.receiveShadow=false;return()=>{}},
 nymph:e=>ripples(e,EAR,.03,.24,.085,.16),siren:e=>ripples(e,[-.006,.035,.02],.08,.34,.07,-.1),
 dust:e=>{const q=[0,1,2,3,4,5,6].map(i=>{const o=halo(.034,0xffe9a0,0),a=i*2.4,d=.012+i*.008;o.position.set(HEAP[0]+Math.sin(a)*d,HEAP[1]+.064-d*.85,HEAP[2]+Math.cos(a)*d+.012);e.add(o);return o});return n=>q.forEach((o,i)=>{o.material.opacity=Math.pow(Math.max(0,Math.sin(n/(420+i*37)+i*2.1)),14);o.scale.setScalar(.020+.026*o.material.opacity)})},
 tinder:e=>{const sp=GEO.relic_tinder_spark?P3('relic_tinder_spark',0,0,0,e):null,f=halo(.20,0xffc070,0),g=halo(.24,0xff5a14,.3),k=fire(.075,.17,0x0b0a0a,0x2a2725,0x474340,83,{speed:.45,gain:.75});f.position.set(...STRIKE);g.position.set(-.004,-.145,.03);k.position.set(-.03,-.065,.03);e.add(f,g,k);if(sp)sp.castShadow=false;return n=>{const t=(n+e.id*370)%1700,on=t<340&&(t/48|0)%3!==1;if(sp)sp.visible=on;f.material.opacity=t<420?(1-t/420)*.85:0;g.material.opacity=.20+.09*Math.sin(n/310)+.05*Math.sin(n/97)}},
 forge:e=>{const a=halo(.30,0xff6a1c,.4),b=halo(.15,0xffc060,.35);a.position.set(HEAT[0],HEAT[1]+.004,HEAT[2]+.01);b.position.set(HEAT[0],HEAT[1]+.004,HEAT[2]+.012);e.add(a,b);return n=>{a.material.opacity=.26+.07*Math.sin(n/420);b.material.opacity=.26+.08*Math.sin(n/260+1)}}};
let stirring=[];const stir=n=>{stirring=stirring.filter(o=>o.e.parent);stirring.forEach(o=>o.go(n))};
// a loose part with pictures of its own, and one that turns round a point (its place is already in the model)
const part=(e,n)=>{const w=WAKE(n),o=P3(n,0,0,0,e);if(w){o.visible=false;w.then(()=>o.visible=true)}return o},turning_=(e,n,at)=>{const g=group(...at,e);part(g,n).position.set(-at[0],-at[1],-at[2]);return g};
// the points and sizes come from tools/relics_more3.py: FOOT is where every relic stands
const FOOT=-.2165,COGS=[['ga',-.014,.020,48,1],['gb',.0705,.0755,20,-1],['gc',-.0755,-.0665,21,-1],['gd',.0600,-.0580,19,-1]];
Object.assign(STIR,{
 cyclops:e=>{const sp=P3('relic_cyclops_spark',0,0,0,e),f=halo(.40,0x9cc8ff,0);f.position.set(0,.02,.05);e.add(f);sp.castShadow=false;return n=>{const t=(n+e.id*290)%2700,on=t<460&&(t/50|0)%3!==1;sp.visible=on;f.material.opacity=t<560?(1-t/560)*.7:0}},
 antik:e=>{const l=COGS.map(([k,x,y,teeth,way])=>[turning_(e,'relic_antik_'+k,[x,FOOT+.168+y,0]),way*48/teeth]);return n=>l.forEach(([g,v])=>g.rotation.z=n/5200*v)},
 steam:e=>{const at=[0,FOOT+.300,0],b=turning_(e,'relic_steam_ball',at),q=[0,1,2,3,4,5,6].map(()=>{const o=halo(.1,0xd8e4ea,0);o.material.blending=THREE.NormalBlending;e.add(o);return o}),h=halo(.30,0xff6a1c,.4);h.position.set(0,FOOT+.035,.03);e.add(h);
  return n=>{b.rotation.x=n/300;h.material.opacity=.30+.08*Math.sin(n/160)+.04*Math.sin(n/57);q.forEach((o,i)=>{const u=(n/1500+i/7)%1,s=i%2?1:-1;o.position.set(at[0]+s*(.012+u*.05)+Math.sin(n/300+i)*.008*u,at[1]+.03+u*.16,at[2]+Math.cos(i*2.1)*.05*(.4+u));o.scale.setScalar(.035+u*.11);o.material.opacity=.26*Math.sin(Math.PI*Math.min(1,u*1.3))*(1-u)})}},
 ixion:e=>{const at=[0,FOOT+.196,0],w=turning_(e,'relic_ixion_wheel',at),h=halo(.52,0xff6a1c,.3),f=[0,1,2,3,4,5].map(i=>{const q=fire(.075,.115,0x5a0a02,0xff6a10,0xffe08a,140+i*7,{speed:1.2,gain:1.5});e.add(q);return q});h.position.set(at[0],at[1],at[2]-.03);e.add(h);
  return n=>{const a=n/1500;w.rotation.z=-a;h.material.opacity=.24+.05*Math.sin(n/130)+.04*Math.sin(n/53);f.forEach((q,i)=>{const b=-a+i*Math.PI/3;q.position.set(at[0]+Math.cos(b)*.136,at[1]+Math.sin(b)*.136+.045,at[2]+.024)})}},
 beetle:e=>{const g=turning_(e,'relic_beetle_ball',[.056,FOOT+.092,0]);return n=>{g.rotation.z=-n/2600-.10*Math.sin(n/330)}},
 // the potsherd has your most common symbol scratched in it
 ostrakon:e=>{const l=[0,1,2,3,4,5,6,7].map(i=>{const n='relic_ostrakon_s'+i;if(!SKIN[n].isMeshStandardMaterial){GEO[n].computeVertexNormals();SKIN[n]=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.9})}const o=M(GEO[n],SKIN[n],0,0,0,e);o.castShadow=false;return o});let next=0;return n=>{if(n<next)return;next=n+500;const c=L.common(S);l.forEach((o,i)=>o.visible=i===c)}},
 shackles:e=>{const h=halo(.42,0x18e2b8,.2);h.position.set(0,FOOT+.075,-.15);e.add(h);return n=>{h.material.opacity=.20+.07*Math.sin(n/640)+.03*Math.sin(n/171)}},
 whip:e=>{const h=halo(.20,0x18e2b8,.3);h.position.set(-.066,FOOT+.105,-.05);e.add(h);return n=>{h.material.opacity=.20+.10*Math.sin(n/300)}},
 // pale specks drift off the flowers
 asphodel:e=>{const h=halo(.42,0xcfd8ff,.12),q=[0,1,2,3,4,5].map(()=>{const o=halo(.022,0xf4ecff,0);e.add(o);return o});h.position.set(0,FOOT+.29,-.10);e.add(h);return n=>{h.material.opacity=.11+.03*Math.sin(n/900);q.forEach((o,i)=>{const u=(n/5200+i/6)%1,a=i*2.4;o.position.set(Math.sin(a)*(.05+.05*u)+.012*Math.sin(n/700+i),FOOT+.33-.26*u,.05+Math.cos(a)*.05);o.material.opacity=.75*Math.sin(Math.PI*u)})}},
 // rot glows in the urn and its breath creeps out
 miasma:e=>{const h=halo(.13,0x12d8a8,.2),h2=halo(.50,0x0fae8c,.2),q=[0,1,2,3,4,5,6].map(()=>{const o=halo(.1,0x18c8a0,0);e.add(o);return o});h.position.set(0,FOOT+.145,.075);h2.position.set(0,FOOT+.13,-.16);e.add(h,h2);return n=>{h.material.opacity=.13+.05*Math.sin(n/520)+.03*Math.sin(n/143);h2.material.opacity=.20+.05*Math.sin(n/760+1);q.forEach((o,i)=>{const u=(n/4600+i/7)%1,top=i%2,a=i*2.4;o.position.set((top?.03:.0)+Math.sin(a+u*2.2)*(.02+.07*u),FOOT+(top?.255+.12*u:.13-.09*u),(top?.0:.085)+.05*u);o.scale.setScalar(.05+.13*u);o.material.opacity=.13*Math.sin(Math.PI*u)})}}});
const MOVES={antik:'antik_ga',steam:'steam_ball',ixion:'ixion_wheel',beetle:'beetle_ball',cyclops:'cyclops_spark',ostrakon:'ostrakon_s0'};
function emblem(g,p,x,y,z,sc,id){const e=group(x,y,z,p),w=WAKE('relic_'+id);e.scale.setScalar(sc||1);if(w){e.visible=false;w.then(()=>e.visible=true)}P3(GEO['relic_'+id]?'relic_'+id:'emblem'+g,0,0,0,e);if(GEO['relic_'+id+'_glow'])P3('relic_'+id+'_glow',0,0,0,e);if(id==='collar')e.heads=[1,2,3].map(k=>P3('relic_collar_lit'+k,0,0,0,e));if(id==='pearl')e.pearl=M(ball(.052),pearlM,...PEARL_AT,e);
 if(id==='rock'&&GEO.relic_rock_ball){const b=WAKE('relic_rock_ball');e.ball=P3('relic_rock_ball',0,0,0,e);if(b){e.ball.visible=false;b.then(()=>e.ball.visible=true)}e.at=0;rockAt(e,0)}
 if(id==='phoenix')e.add(ashFire.clone());if(id==='pandora')e.add(boxGlow.clone());if(id==='mirror')e.glass=group(...GLASS,e);if(STIR[id]&&GEO['relic_'+id]&&(!MOVES[id]||GEO['relic_'+MOVES[id]]))stirring.push({e,go:STIR[id](e)});return e}
// Sisyphus' Rock climbs the hill with every spin: ROCK_PATH and its radius match tools/relics_cursed.py
const ROCK_PATH=[[-.088,-.120,.042],[.080,.142,.004]],ROCK_R=.060,rockAt=(e,t)=>{const[a,b]=ROCK_PATH;e.ball.position.set(...a.map((v,i)=>v+(b[i]-v)*t));e.ball.rotation.z=-t*Math.hypot(b[0]-a[0],b[1]-a[1])/ROCK_R};
function rolling(){trinkets.forEach(t=>{if(t.ball){const to=Math.min(1,(S.push||0)/7);t.at+=(to-t.at)*(to<t.at?.05:.035);rockAt(t,t.at)}})}
const ashFire=fire(.15,.22,0x7a1602,0xff6a10,0xffe09a,71,{speed:1.1,gain:1.5}),boxGlow=halo(.34,0x5dff2a,.34);ashFire.position.set(.012,.055,.03);boxGlow.position.set(0,.03,.05);
// Narcissus Mirror: a flattened copy of the relic it is copying, seen in the glass
const GLASS=[0,.074,.0165];
function mirrorShow(){const id=L.reflected(S);trinkets.forEach(t=>{const g=t.glass;if(!g||g.shows===id)return;g.shows=id;g.children.slice().forEach(c=>g.remove(c));if(!id||!GEO['relic_'+id])return;['relic_'+id,'relic_'+id+'__glow','relic_'+id+'_glow'].forEach(n=>{if(GEO[n]){const o=M(GEO[n],SKIN[n],0,0,0,g);o.scale.set(-.27,.27,.012);o.castShadow=false}})})}
// relics with their own model come from GEO['relic_<id>'], the rest still use their god's emblem
const pillars=[0,1,2,3,4].map(i=>{const a=(i-2)*.82,p=group(5.3+Math.cos(a)*.5,0,a*1.35-.1+SHOPZ);p.rotation.y=-Math.PI/2;
 P3('pillar',0,0,0,p);
 const glow=basic({color:0xffffff,transparent:true,opacity:.75});const r1=M(ring(.2505,.0062),glow,0,.2015,0,p),r2=M(ring(.1865,.0055),glow,0,1.0065,0,p);r1.rotation.x=r2.rotation.x=Math.PI/2;const aura=halo(1.15,0xffffff,.16);aura.position.set(0,1.62,-.12);p.add(aura);
 const cracks=group(0,0,0,p),girth=y=>.2085-.029*Math.pow(1-(.992-y)/.706,1.5);[[[1.35,.985],[1.65,.84],[1.45,.72],[1.75,.58],[1.6,.44],[1.8,.31]],[[1.45,.72],[1.15,.62],[1.05,.5],[1.2,.41]],[[2.2,.92],[2.05,.80],[2.3,.68],[2.2,.58]],[[1.75,.58],[2.05,.50],[2.0,.38]],[[1.2,.93],[1.02,.83],[1.1,.74]]].forEach(path=>{const q=[];path.forEach(([a,y],k)=>{for(let j=0;j<4&&(k<path.length-1||!j);j++){const t=j/4,n=path[k+1]||path[k],b=a+(n[0]-a)*t+(j?Math.sin(k*7+j*5)*.05:0),h=y+(n[1]-y)*t,r=girth(h);q.push(new THREE.Vector3(Math.cos(b)*r,h,Math.sin(b)*r))}});
  M(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(q),q.length*3,.0052,5),basic({color:0x8dff34}),0,0,0,cracks)});
 p.userData={kind:'pillar',i,glow,aura,cracks,top:null,item:null,near:0,spin:0,size:2.1,box:null};return p});
// relics nobody can see give their textures back
const KIN={};for(const n in GEO){const m=/^relic_([a-z]+)(_|$)/.exec(n);if(m)(KIN[m[1]]=KIN[m[1]]||[]).push(n)}
const rest=()=>REST(new Set([...S.relics,...S.spare,...S.shop.map(i=>i.id)].flatMap(i=>KIN[i]||[])));
// where a relic floats so that its foot just clears the pillar
const PTOP=(GEO.pillar.computeBoundingBox(),GEO.pillar.boundingBox.max.y),floor=id=>{const g=GEO['relic_'+id];if(!g)return 1.5;if(!g.boundingBox)g.computeBoundingBox();return PTOP+.022-2.1*g.boundingBox.min.y};
// the relic you are looking at comes off its pillar and hangs in front of you, turning. near: 0 on the pillar, 1 in front of you
let held=-1,heldAt=new THREE.Vector3();const HOLD={d:.95,x:-.43,y:-.14,tall:1.08,wide:.52};let dimmed=false;
const stage=group(0,0,0),stands=[...pillars,stage];stage.userData={near:0,spin:0,rush:0,size:.001,y:0,top:null,box:null}; // number 5: what comes off the anvil
// a dark sheet between it and the rest of the room, so only what you hold is lit
const veil=M(plane(1,1),basic({color:0x060404,transparent:true,opacity:0,depthWrite:false}),0,0,0,W);veil.visible=false;
function holding(n,ease,beats){if(held>=0&&(view!==(held<5?'shop':'anvil')||!up('card','block')))held=-1;if(dimmed!==held>=0)document.body.classList.toggle('holding',dimmed=held>=0);let most=0;stands.forEach((pl,i)=>{const u=pl.userData,t=u.top;if(!t)return;const on=held===i,idle=Math.sin(n/900+i)*(u.size>1.6?.22:.55),bob=u.y+Math.sin(n/500+i)*.014;
  u.near+=((on?1:0)-u.near)*ease(on?.13:.17);if(!on&&u.near<.004)u.near=0;if(!u.near&&pl===stage){pl.remove(t);u.top=null;return}if(!u.near){t.position.set(0,bob,0);t.rotation.set(0,idle,0);t.scale.setScalar(u.size);return}
  if(on){u.spin+=(.0105+(u.rush||0))*beats;u.rush=(u.rush||0)*Math.pow(.955,beats)}else u.spin=Math.atan2(Math.sin(u.spin),Math.cos(u.spin));
  const k=u.near,b=u.box;most=Math.max(most,k);const half=HOLD.d*Math.tan(C.fov*Math.PI/360),wide=half*C.aspect,s=Math.min(HOLD.tall*half/b.h,HOLD.wide*wide/b.w),q=u.size+(s-u.size)*k;C.updateMatrixWorld();pl.worldToLocal(heldAt.set(HOLD.x*wide,HOLD.y*half-b.y*s+Math.sin(n/640)*.006,-HOLD.d).applyMatrix4(C.matrixWorld));
  t.position.set(heldAt.x*k,bob+(heldAt.y-bob)*k+Math.sin(k*Math.PI)*.12,heldAt.z*k);t.rotation.set(.10*k,idle*(1-k)+u.spin*k,0);t.scale.setScalar(q)});
 veil.visible=most>.01;if(veil.visible){const h=2*1.5*Math.tan(C.fov*Math.PI/360)*1.1;C.updateMatrixWorld();veil.position.set(0,0,-1.5).applyMatrix4(C.matrixWorld);veil.quaternion.copy(C.quaternion);veil.scale.set(h*C.aspect,h,1);veil.material.opacity=.80*most}}
const boxOf=id=>{const g=GEO['relic_'+id];if(!g)return{h:.16,w:.16,y:0};if(!g.boundingBox)g.computeBoundingBox();const a=g.boundingBox.min,b=g.boundingBox.max;return{h:b.y-a.y,w:2*Math.hypot(Math.max(-a.x,b.x),Math.max(-a.z,b.z)),y:(a.y+b.y)/2}};
function dressShop(){S.shop.forEach((it,i)=>{const u=pillars[i].userData;if(held!==i||!it.id)u.near=u.spin=0;if(u.top)pillars[i].remove(u.top);if(u.deco)pillars[i].remove(u.deco);
 const r=L.RELICS[it.id],cursed=r&&r.g===8;
 hex(u.glow.color,cursed?0x4f8f14:L.GODS[it.god].c);u.aura.material.color.copy(u.glow.color);u.aura.visible=!!r;u.cracks.visible=!!cursed;const shut=L.shutShop(S);
 u.deco=group(0,0,0,pillars[i]);emblem(it.god,u.deco,0,.650,.246,.58);if(shut)hex(u.glow.color,0x1c2026);if(S.hold===i){const o=new THREE.Sprite(savedM());o.position.set(0,.875,.30);o.scale.set(.40,.125,1);u.deco.add(o)}
 u.y=r?floor(r.id):0;u.size=r&&GEO['relic_'+r.id]?2.1:1.5;u.box=r&&boxOf(r.id);u.top=r?emblem(r.g,pillars[i],0,u.y,0,u.size,r.id):null;if(r&&r.id==='fullmoon'){const q=halo(.62,0xa4d6ff,.6);q.position.set(0,.045,-.06);u.top.add(q);M(plane(.3,.3),shopSheen,0,.045,.14,u.top)}
 if(window.PHONE&&u.top)u.top.traverse(o=>o.receiveShadow=false)}); // they turn, and phones do not redraw their shadows
 lid.visible=false;rest()}

// ---------- relics on the machine ----------
const SPOTS=[[-.98,2.485,.24],[.98,2.485,.24],[-1.56,1.935,.21],[1.94,1.935,.21],[-1.56,1.435,.21],[1.94,1.435,.21],[-1.56,.935,.21],[1.94,.935,.21],[-2.03,1.935,.21],[-2.03,1.435,.21],[-1.36,.365,.42],[1.42,.365,.46]];
let trinkets=[],bolt=null; // bolt: the padlock where your next relic could go
// relics with a flat foot stand on an iron shelf clamped to the rack, the others hang from its hooks
const STANDS=new Set('sandal thief vine drunk warhelm spear drum trophy shell tide whirl kraken jar thunder chain eagle wrath candle scrown midas medusa pandora rock mirror heel thread phoenix scissors feather loom grip charon lantern fullmoon collar pearl nymph siren dust jaw tinder forge dice scale mask thyrsus scroll web snare hind hammer notch chest bottle cloud wreath pome ledger horn branch torch hydra clapper gboots hides fruit tambour ggrapes jars nest whistle gowl oil bowrack lyre gbow timber armour trumpet ghelm shackles whip asphodel miasma ingots creel bell gtrident salt cyclops gong gbolt marble bonerack chimes gfork ore find nepenthe spill star vase ostrakon necklace cadmus blood antik steam ixion beetle key necro chisel skywalk krater drowned belt tempest'.split(' ')),RACK=new Set([2,3,4,5,6,7,8,9]);let shelves=[];
function shelve(e,i,id){if(!RACK.has(i%12)||!STANDS.has(id)||!GEO.shelf||!GEO['relic_'+id])return false;const g=GEO['relic_'+id];if(!g.boundingBox)g.computeBoundingBox();const y=SPOTS[i%12][1]-.203,k=id==='collar'?1.06:.94;e.scale.multiplyScalar(k);e.position.y=y+.0005-g.boundingBox.min.y*e.scale.y;shelves.push(P3('shelf',SPOTS[i%12][0],y,SPOTS[i%12][2],mc));return true}
function dressMachine(){trinkets.concat(shelves).forEach(t=>mc.remove(t));shelves=[];trinkets=S.relics.map((id,i)=>{const p=SPOTS[i%12],e=emblem(L.RELICS[id].g,mc,p[0],p[1],p[2],1,id);e.userData={kind:'relic',k:i};const up=shelve(e,i,id);if(id==='fullmoon')hangMoon(e);if(id==='collar'&&!up){e.position.y+=.13;e.position.z+=.1;e.scale.setScalar(1.3)}if(id==='pearl'&&!up){e.position.y+=.11;e.position.z+=.19;e.rotation.x=.25}if(id==='drum')M(plane(.18,.18),drumFace,-.0343,0,.0971,e).rotation.y=-.34;if(id===S.asleep||id===S.faded){stirring=stirring.filter(o=>o.e!==e);e.traverse(o=>{if(!o.isMesh)return o.isSprite&&(o.visible=false);if(o.material.isMeshStandardMaterial){o.material=o.material.clone();o.material.color.setScalar(.16);o.material.emissiveIntensity=0}else o.visible=false})}return e});crown.visible=!S.relics.includes('scrown');
 if(bolt)mc.remove(bolt);bolt=null;if(S.slots<12&&GEO.slot_lock){const p=SPOTS[S.slots];bolt=group(p[0],p[1],p[2],mc);const o=P3('slot_lock',0,0,0,bolt);if(RACK.has(S.slots)){o.scale.setScalar(.94);if(GEO.shelf)P3('shelf',0,-.203,0,bolt)}}
 // further back once the two low places are in use
 [['left',-1.25],['right',1.6]].forEach(([k,x])=>VIEWS[k].p=S.slots<10?[x,1.72,.95]:[x,1.45,1.36]);moonPhase();drumShow();pearlShow();dogsShow();mirrorShow();stowShow();rest()}
// Cerberus Collar: one collar lights up for each head that has eaten
function dogsShow(){trinkets.forEach(t=>{if(t.heads)t.heads.forEach((m,k)=>m.visible=k<(+S.collarUsed||0))})}
// War Drum: the next win's multiplier painted on the skin, beating faster as it grows
const drumT=canvas(256,256),drumFace=basic({map:drumT,transparent:true,depthWrite:false});let nextBeat=0,beatAt=-9e9;
function drumShow(){const g=drumT.userData.g,n=L.drumBeat(S),word='×'+n,size=Math.min(168,176/EMS(word));g.clearRect(0,0,256,256);
 [[n>1?'rgba(60,8,4,.8)':'rgba(40,20,10,.5)',5],[n>1?'#a5130a':'#4e2a16',0]].forEach(([c,o])=>LETTER(g,word,128+o,128+size*.26+o,size,c,{thick:.05}));drumT.needsUpdate=true}
function drumming(n){const d=trinkets.find(t=>S.relics[t.userData.k]==='drum');if(!d)return;const k=L.drumBeat(S)-1;
 if(k>0&&!busy&&view==='machine'&&n>nextBeat){nextBeat=n+Math.max(260,1300-k*150);beatAt=n;sfx('beat',{v:Math.min(1.3,.6+k*.12),pan:.3})}
 d.scale.setScalar(1+Math.max(0,1-(n-beatAt)/180)*.14)}
// Full Moon fills a quarter each spin: a shadow slides off it, then it glows
const moonT=canvas(256,256),glowT=canvas(64,64,(g)=>{const r=g.createRadialGradient(32,32,8,32,32,32);[[0,'200,240,255,.9'],[.2,'175,225,255,.55'],[.45,'145,205,255,.22'],[.72,'125,192,255,.06'],[1,'120,190,255,0']].forEach(([a,c])=>r.addColorStop(a,`rgba(${c})`));g.fillStyle=r;g.fillRect(0,0,64,64)});
const moonShade=basic({map:moonT,transparent:true,depthWrite:false}),glowOf=o=>basic({map:glowT,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,fog:false,opacity:o}),moonGlow=glowOf(0),shopSheen=glowOf(.3);
function hangMoon(e){M(plane(.258,.258),moonShade,0,.045,.135,e);M(plane(.56,.56),moonGlow,0,.045,-.05,e)}
function moonPhase(){const lit=L.moonLit(S)/4,g=moonT.userData.g;g.clearRect(0,0,256,256);g.fillStyle='rgba(5,9,18,.88)';
 if(lit<1){g.beginPath();g.arc(128,128,127,-Math.PI/2,Math.PI/2,true);g.ellipse(128,128,Math.abs(1-2*lit)*127,127,0,Math.PI/2,-Math.PI/2,lit<.5);g.fill()}
 moonT.needsUpdate=true;moonGlow.userData.full=lit===1}

// ---------- the Oracle (tools/oracle.py): behind you on the left. After every debt she lays out three shards of a pot and you keep one ----------
const ORA=[-3.3,4.3,2.16],oraF=[Math.sin(ORA[2]),Math.cos(ORA[2])],sib=group(ORA[0],0,ORA[1]);sib.rotation.y=ORA[2];['oracle','oracle_mask','oracle_gear','oracle_table'].forEach(n=>P3(n,0,0,0,sib).traverse(o=>{if(o.material===SKIN.oracle_gear__glow)o.userData.live=true}));
[[.62,1.25,-.40,.02,3],[.62,1.35,.40,-.02,19],[.8,1.7,.02,-.40,37]].forEach(([w,h,x,z,seed])=>{const q=fire(w,h,0x0c0a18,0x2b2446,0x7a6aa6,seed,{speed:.32,gain:.42});q.position.set(x,h/2-.02,z);sib.add(q)});
SKIN.oracle_table.normalScale.set(.4,-.4);const sibAura=halo(1.5,0x7a4cff,.16);sibAura.position.set(0,1.46,-.22);sib.add(sibAura);
// the slope of her table: x along it, s up from its foot, h above it. Same numbers as SLOPE and bow() in tools/oracle.py
const onSlope=(x,s,h)=>[x,.762+.530*s+.848*h,.92-.848*s+.530*h],LEAN=-1.012,bowed=(x,y)=>-(x*x)/.62-(y*y)/1.3;
let chosen=-1,laid=null,flare=0;
const SPREAD={4:[-.505,-.168,.168,.505],3:[-.41,0,.41],2:[-.22,.22],1:[0]},shards=[-.41,0,.41,.505].map((x,k)=>{const shape='shard'+k%3;const g=group(0,0,0,sib),t=canvas(256,256),d=new THREE.PlaneGeometry(.18,.18,14,14),p=d.attributes.position;{const o=P3(shape,0,0,0,g);if(k===3)o.rotation.z=2.6}for(let i=0;i<p.count;i++)p.setZ(i,bowed(p.getX(i),p.getY(i)-.003)+.0019);d.computeVertexNormals();
 M(d,mat({map:t,transparent:true,depthWrite:false,roughness:.32,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2}),0,-.003,0,g).castShadow=false;
 const e=M(plane(.62,.62),basic({map:haloT,color:0x9a62ff,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,fog:false,opacity:0}),...onSlope(x,.29,.003),sib);e.castShadow=false;e.rotation.x=LEAN;g.visible=e.visible=false;GEO[shape].computeBoundingBox();
 const b=document.createElement('button');b.className='shard';b.tabIndex=-1;b.onclick=()=>choose(k);$('shards').appendChild(b);return{g,t,e,b,x,size:1,rest:-GEO[shape].boundingBox.min.z*.86,turn:[.05,-.03,-.06,.04][k],from:0,out:0,rise:0,rung:false}});
// what a shard gives you, painted the old way: black figures, their details scratched back to the clay, a little worn
const figure=once(key=>{const n=256,c=document.createElement('canvas');c.width=c.height=n;const g=c.getContext('2d');g.drawImage(SPRITES[key],14,14,228,228);const d=g.getImageData(0,0,n,n),p=d.data,l=new Float32Array(n*n);for(let k=0;k<n*n;k++)l[k]=(p[k*4]*.3+p[k*4+1]*.59+p[k*4+2]*.11)/255*(p[k*4+3]/255);
  const soft=(a,r)=>{const run=(a,dx,dy)=>{const o=new Float32Array(n*n);for(let i=0;i<n;i++){let s=0;const q=j=>a[(dx?i*n+j:j*n+i)];for(let j=-r;j<n;j++){if(j+r<n)s+=q(j+r);if(j-r-1>=0)s-=q(j-r-1);if(j>=0)o[dx?i*n+j:j*n+i]=s/(2*r+1)}}return o};return run(run(a,1,0),0,1)},fine=soft(l,1),wide=soft(l,7);
  for(let y=0;y<n;y++)for(let x=0;x<n;x++){const k=y*n+x,a=p[k*4+3]/255,cut=Math.max(0,Math.min(1,(wide[k]-fine[k]-.055)*14)),shine=Math.max(0,Math.min(1,(fine[k]-wide[k]-.10)*6)),worn=Math.max(0,Math.min(1,(fogAt(x/17,y/17)*.55+fogAt(x/5,y/5)*.45-.70)*9));p[k*4]=26+shine*46;p[k*4+1]=20+shine*30;p[k*4+2]=18+shine*20;p[k*4+3]=255*a*(1-cut*.92)*(1-worn*.85)}g.putImageData(d,0,0);return c});
const MOTIF={h:[10,11,12,13,14],v:[2,7,12,17],d:[0,6,12,18],block:[6,7,11,12],vee:[0,6,12,8,4]};
function paintShard(u,id){const g=u.t.userData.g;g.clearRect(0,0,256,256);if(id==='luck')g.drawImage(figure('luck'),0,0);else if(!MOTIF[id])g.drawImage(figure('s'+id[1]),0,0);
 else{for(let k=0;k<20;k++){const x=30+k%5*40,y=50+(k/5|0)*40,j=i=>(fogAt(k*3.1+i,id.length*5+i*2.7)-.5)*5,on=MOTIF[id].includes(k);g.fillStyle=g.strokeStyle='#1a1412';g.lineWidth=2.6;g.beginPath();g.moveTo(x+j(1),y+j(2));g.lineTo(x+35+j(3),y+j(4));g.lineTo(x+35+j(5),y+35+j(6));g.lineTo(x+j(7),y+35+j(8));g.closePath();if(on)g.fill();else{g.globalAlpha=.55;g.stroke();g.globalAlpha=1}}
  g.globalCompositeOperation='destination-out';for(let k=0;k<260;k++){const x=fogAt(k*1.7,3)*340-42,y=fogAt(k*2.3,9)*340-42;g.globalAlpha=.5;g.fillRect(x,y,1+k%4,1+k%3)}g.globalAlpha=1;g.globalCompositeOperation='source-over'}
 u.t.needsUpdate=true;u.b.innerHTML=`${L.shardName(id).replace(' lines','')}<b>${L.shardGain(id)}</b>`;u.b.setAttribute('aria-label',L.shardText(id))}
// one by one they slide out of her sleeves
function layOut(){if(!S.offer||laid===S.offer)return;laid=S.offer;chosen=-1;const now=performance.now(),n=S.offer.length;shards.forEach((u,k)=>{Object.assign(u,{from:k<n?now+k*230:0,out:0,rise:0,rung:false});if(k<n){u.x=SPREAD[n][k];u.size=n>3?.84:1;u.w=0;u.e.position.set(...onSlope(u.x,.29,.003));paintShard(u,S.offer[k])}})}
const allOut=()=>performance.now()>Math.max(...shards.map(u=>u.from))+300;
const sweepUp=()=>{laid=null;chosen=-1;shards.forEach(u=>{u.g.visible=u.e.visible=false;u.from=u.out=0})};
// her knucklebones: one for every point of luck
let tossed=[];function bonesShow(){const n=Math.min(12,L.luckOf(S));if(n===tossed.length)return;tossed.forEach(o=>sib.remove(o));tossed=Array.from({length:n},(_,i)=>{const o=P3('knuckle',(i%2?-1:1)*(.679+.008*Math.sin(i*5)),.768,.925-(i>>1)*.079,sib);o.rotation.set(Math.PI/2+(i%3?0:.5),0,i*2.4);return o})}
function choose(k){if(busy||view!=='oracle'||!S.offer||laid!==S.offer||!allOut())return;audio();if(chosen===k)return takeShard();chosen=k;sfx('lift',{pan:shards[k].x*.8});buzz(10);say(L.shardNews(S,S.offer[k]),1e7);hud()}
async function tossShards(){if(busy||view!=='oracle'||!L.canToss(S)||!allOut())return;audio();const now=performance.now();chosen=-1;L.toss(S);busy=true;save();hud();sfx('teeth');sfx('omen',{when:.25,v:.7});say('She sweeps them away and reaches for others.',3000);shards.forEach((u,k)=>{if(u.from)u.out=now+k*70});await wait(620);sweepUp();busy=false;layOut();hud()}
async function takeShard(){const k=chosen;if(busy||k<0||!S.offer)return;const id=L.take(S,k);if(!id)return;busy=true;teach('shard');save();hud();sfx('omen');if(id==='luck')sfx('bones',{when:.3});buzz([15,40,60]);say(`Yours: ${L.shardText(id)}.`,3000);flare=1;const now=performance.now();shards.forEach((u,i)=>{if(u.from)u.out=now+(i===k?120:0)});await wait(1250);
 sweepUp();bonesShow();busy=false;if(S.offer){layOut();say('One more. Pick again.');return hud()}go('machine')}
// the labels under the shards never touch: on a low wide screen the shards themselves lie closer together than their labels are wide
function apart(l){if(!l.length)return;for(let r=0;r<6;r++)for(let i=1;i<l.length;i++){const a=l[i-1],b=l[i],d=(a.w+b.w)/2+12-(b.px-a.px);if(d>0){a.px-=d/2;b.px+=d/2}}
 const shift=d=>l.forEach(u=>u.px+=d),end=l[l.length-1],over=end.px+end.w/2-RENDER.size()[0]+10;if(over>0)shift(-over);const under=10-l[0].px+l[0].w/2;if(under>0)shift(under)}
// every frame: sliding in, rising when picked, flying to you or back to her
const atS=new THREE.Vector3();function oracling(n,ease){const now=performance.now();shards.forEach((u,k)=>{const f=u.from?Math.min(1,Math.max(0,(now-u.from)/430)):0,q=u.out?Math.min(1,Math.max(0,(now-u.out)/(k===chosen?620:380))):0;u.g.visible=f>0&&q<1;u.e.visible=u.g.visible&&u.rise>.01;if(!u.g.visible)return;
  if(f>.8&&!u.rung){u.rung=true;sfx('shard',{pan:u.x*.8})}const to=chosen===k?1:0;u.rise+=(to-u.rise)*ease(.17);if(Math.abs(to-u.rise)<.002)u.rise=to;
  const e=1-Math.pow(1-f,3),b=k===chosen?0:q*q*(3-2*q),r=u.rise,z=e*(1-b);u.g.position.set(...onSlope(u.x*z,.60-.312*z,u.rest+Math.sin(z*Math.PI)*.045+r*(.085+Math.sin(n/420)*.006)));u.g.rotation.set(LEAN+r*.34,0,(u.turn+(1-z)*(k-1||.6)*1.3)*(1-r));let s=(.35+.65*Math.min(1,z*1.6))*u.size;
  if(k===chosen&&q>0){const m=q*q;atS.set(ORA[0]+oraF[0]*1.72,1.42,ORA[1]+oraF[1]*1.72);sib.worldToLocal(atS);u.g.position.lerp(atS,m);s*=1-m*.75}u.g.scale.setScalar(s);u.e.material.opacity=r*(.55+.10*Math.sin(n/260))*(1-q)});
 flare*=1-ease(.03);SKIN.oracle_gear__glow.color.setScalar((view==='oracle'?1.25+.25*Math.sin(n/700):1)+flare*2.2);sibAura.material.opacity=.13+.03*Math.sin(n/900)+flare*.5;
 const all=view==='oracle'&&!busy&&laid&&laid===S.offer&&allOut()&&!up('panel','flex');const row=all?shards.filter(u=>u.from>0):[];row.forEach(u=>{atS.set(...onSlope(u.x,.055,.02));sib.localToWorld(atS);const p=seen(atS.x,atS.y,atS.z);u.px=p.x;u.py=p.y;u.w=u.w||u.b.offsetWidth});apart(row);shards.forEach((u,k)=>{const show=all&&u.from>0;if(show){const t=`translate(${Math.round(u.px)}px,${Math.round(u.py)}px) translate(-50%,-38%)`;if(t!==u.at)u.b.style.transform=u.at=t}if(u.on!==show){u.on=show;u.b.classList.toggle('on',!!show)}const p=chosen===k;if(u.up!==p){u.up=p;u.b.classList.toggle('up',p)}})}
// the shard under your finger
function nearShard(p){const h=RENDER.size()[1];let best=-1,d=h*.2;shards.forEach((u,k)=>{if(!u.from)return;atS.set(0,0,0);u.g.localToWorld(atS);const q=seen(atS.x,atS.y,atS.z),e=Math.hypot(q.x-p.x,q.y-p.y);if(e<d){d=e;best=k}});return best}
// nothing to pick: what she gave you so far
function showOracle(){const own=Object.entries(S.shards||{}).filter(q=>q[1]>0);card(`<h2 style="--god:#c79bff">The Oracle</h2>`+(own.length?`<small>Your shards so far</small><div id="own" class="${own.length>5?'two':''}">${own.map(([id,n])=>`<span>${L.shardName(id).replace(' lines','')}</span><b>${L.shardGain(id,n)}</b>`).join('')}</div>`:'<div>Pay a debt and she lays out three shards. You keep one for the whole run.</div>'))}
function toOracle(){go('oracle');sfx('oracle');if(S.offer){setTimeout(()=>{if(view==='oracle'&&S.offer&&!busy){layOut();say(S.keep>1?`Pick ${S.keep} shards to keep, one by one.`:'Pick a shard to keep.',6000)}},750)}else setTimeout(()=>{if(view==='oracle'&&!busy&&!S.offer)showOracle()},750)}

// ---------- the storage jar (tools/places.py): right of the machine. Up to three relics lie in its straw and do nothing ----------
const JAR=[2.62,-.62],STRAW=.955,pithos=group(JAR[0],0,JAR[1]);if(GEO.storage){P3('storage',0,0,0,pithos);pithos.rotation.y=-.75}
let stowed=[];function stowShow(){stowed.forEach(o=>pithos.remove(o));stowed=S.spare.map((id,i)=>{const a=[-.55,2.35,.95][i],e=emblem(L.RELICS[id].g,pithos,Math.sin(a)*.128,STRAW,Math.cos(a)*.132,.64,id),g=GEO['relic_'+id];if(g){if(!g.boundingBox)g.computeBoundingBox();e.position.y=STRAW-g.boundingBox.min.y*.64-.03}e.rotation.set(Math.cos(a)*.22,a*.35,-Math.sin(a)*.22);return e})}
// ---------- the Great Scroll (tools/places.py): behind you on the right. Every relic there is, and what it does ----------
const DESK=[2.45,4.05,-2.55],desk=group(DESK[0],0,DESK[1]);desk.rotation.y=DESK[2];if(GEO.lectern){P3('lectern',0,0,0,desk);if(GEO.lectern_paper)P3('lectern_paper',0,0,0,desk);const g=group(.50,1.02,.02,desk),q=fire(.030,.062,0x7a2204,0xff8a1c,0xfff0b8,177,{gain:3.2,speed:.8}),e=halo(.6,0xff8a30,.26);q.userData.face=true;g.userData.turn=DESK[2];g.add(q,e);candles.push(g)}
// ---------- the anvil (tools/forge.py): behind you, between the Oracle and the Great Scroll. Two relics go in, one comes out ----------
const ANV=[-.72,4.62,3.02],anvF=[Math.sin(ANV[2]),Math.cos(ANV[2])],TOP=.800,anvil=group(ANV[0],0,ANV[1]);anvil.rotation.y=ANV[2];
// the hammer hangs on the end of its own handle: turn swing and the head comes up
const swing=group(0,TOP+.075,.52,anvil),coalFire=halo(.95,0xff7a24,.30),hotSpot=halo(.62,0xffa040,0);
if(GEO.forge){P3('forge',0,0,0,anvil);P3('forge_hammer',0,-.075,-.52,swing);swing.rotation.y=.16;const g=group(-.545,.60,-.03,anvil),q=fire(.15,.17,0x7a2204,0xff8a1c,0xffe09a,311,{gain:2.1,speed:.85});q.userData.face=true;g.userData.turn=ANV[2];g.add(q,coalFire);candles.push(g);hotSpot.position.set(0,TOP+.05,.03);hotSpot.visible=false;anvil.add(hotSpot);stage.position.set(ANV[0],TOP+.06,ANV[1]);stage.rotation.y=ANV[2]}
// sparks: one mesh for all of them, long in the direction they fly
const SPARKS=90,sparkM=basic({color:0xffffff});sparkM.color.setRGB(3.4,1.55,.38);const ember3=new THREE.InstancedMesh(box(.0055,.0055,.055),sparkM,SPARKS);ember3.visible=ember3.castShadow=ember3.frustumCulled=false;ember3.userData.live=true;anvil.add(ember3);
let flying=[],heatUp=0;const spM=new THREE.Matrix4(),spQ=new THREE.Quaternion(),spV=new THREE.Vector3(),spS=new THREE.Vector3(),spP=new THREE.Vector3(),AHEAD=new THREE.Vector3(0,0,1);
function strike(k){for(let i=0;i<12+k*58&&flying.length<SPARKS;i++){const a=rand(0,6.28),s=rand(.5,2.4)*(.55+k*.75);flying.push({p:[rand(-.05,.05),TOP+.015,rand(-.04,.04)],v:[Math.cos(a)*s,rand(.5,3)*(.5+k*.6),Math.sin(a)*s],t:rand(.3,.85),l:1})}}
function forging(n,beats){coalFire.material.opacity=.26+.07*Math.sin(n/170)+.04*Math.sin(n/61);hotSpot.visible=heatUp>.01;if(hotSpot.visible){hotSpot.material.opacity=Math.min(1,heatUp);heatUp*=Math.pow(.972,beats)}
 if(!flying.length){ember3.visible=false;return}const dt=beats*.0167;flying=flying.filter(q=>(q.t-=dt)>0);ember3.visible=flying.length>0;ember3.count=flying.length;
 flying.forEach((q,i)=>{q.v[1]-=6.2*dt;for(let j=0;j<3;j++)q.p[j]+=q.v[j]*dt;if(q.p[1]<.01&&q.v[1]<0){q.p[1]=.01;q.v[1]*=-.35}spV.set(...q.v);const s=spV.length()||1,thin=Math.min(1,q.t*5);spQ.setFromUnitVectors(AHEAD,spV.divideScalar(s));spM.compose(spP.set(...q.p),spQ,spS.set(thin,thin,.25+Math.min(1.5,s*.45)));ember3.setMatrixAt(i,spM)});ember3.instanceMatrix.needsUpdate=true}
const deskF=[Math.sin(DESK[2]),Math.cos(DESK[2])],facing=(p,x,z)=>Math.atan2(p[0]-x,p[2]-z),JARP=[1.72,1.86,.42];

// ---------- camera ----------
// left and right are the relic racks, lines is the marble slab. HOME says whose lamps light a place
const SLAB=[-2.25,-.55,.697];if(GEO.stele)P3('stele',SLAB[0],0,SLAB[1]).rotation.y=SLAB[2];
const VIEWS={machine:{p:[0,1.54,1.56],yaw:0,pitch:-.044},window:{p:[-3.5,1.92,-.6],yaw:Math.PI/2,pitch:-.032},shop:{p:[2.3,1.9,SHOPZ],yaw:-Math.PI/2,pitch:-.135},
 left:{p:[-1.25,1.72,.95],yaw:0,pitch:-.03},right:{p:[1.6,1.72,.95],yaw:0,pitch:-.03},lines:{p:[SLAB[0]+Math.sin(SLAB[2])*1.12,1.0,SLAB[1]+Math.cos(SLAB[2])*1.12],yaw:SLAB[2],pitch:-.36},oracle:{p:[ORA[0]+oraF[0]*1.70,1.60,ORA[1]+oraF[1]*1.70],yaw:ORA[2],pitch:-.38},jar:{p:JARP,yaw:facing(JARP,...JAR),pitch:-.62},scroll:{p:[DESK[0]+deskF[0]*1.12,1.74,DESK[1]+deskF[1]*1.12],yaw:DESK[2],pitch:-.52},anvil:{p:[ANV[0]+anvF[0]*1.08,1.50,ANV[1]+anvF[1]*1.08],yaw:ANV[2],pitch:-.46}},HOME={oracle:'machine',anvil:'machine',jar:'machine',scroll:'machine',machine:'machine',left:'machine',right:'machine',lines:'machine',window:'window',shop:'shop'};
let lean=null; // where you lean in to look at one relic, until its card closes
const leanTo=t=>{if(!atRack())return;const p=t.position,d=view==='left'?1:-1;lean=[p.x+d*.36,p.y+.03,p.z-1.2+1.02];look.yaw=look.pitch=0};
const look={yaw:0,pitch:0},been=new Set(store.get('hades-been')||[]);
function go(v){if(v!==view)[0,.27,.52].forEach((t,i)=>sfx('step',{when:t,v:1-i*.15,pan:i%2?.15:-.15}));view=v;lean=null;document.body.dataset.view=v;picking=false;look.yaw=look.pitch=0;$('card').style.display='none';if(v!=='scroll')$('scroll').style.display='none';if(v!=='machine')noWin();if(chosen>=0){chosen=-1;say('')}const to=v==='left'?[-1.35,2.5,.75]:v==='right'?[1.5,2.5,.75]:v==='oracle'?[ORA[0]+oraF[0]*1.95+oraF[1]*.6,2.55,ORA[1]+oraF[1]*1.95-oraF[0]*.6]:v==='jar'?[1.7,2.5,.5]:v==='scroll'?[DESK[0]+deskF[0]*1.5,2.6,DESK[1]+deskF[1]*1.5]:v==='anvil'?[ANV[0]+anvF[0]*1.3-.5,2.6,ANV[1]+anvF[1]*1.3]:[0,2.75,.45];if(lamp.position.x!==to[0]){lamp.position.set(...to);lamp.userData.stale=true}hud()} // the lamp comes along to the racks and to the Oracle
// walking over because you tapped it
function visit(v){if(busy)return;audio();if(v==='oracle')toOracle();else go(v);const fresh=!been.has(v);been.add(v);store.set('hades-been',[...been]);
 if(v==='left'||v==='right')say(S.relics.length?`Relics: ${S.relics.length} of ${S.slots}. Tap one.`:'No relics yet. The pillars sell them.');else if(v==='shop'&&fresh)say('Tap a pillar to see its relic.');else if(v==='window'&&fresh)say('Tap him when you can pay.');
 if(v==='lines')setTimeout(()=>{if(view==='lines'&&!busy)openLines()},750);if(v==='scroll'){sfx('scroll',{when:.45});setTimeout(()=>{if(view==='scroll'&&!busy)openScroll()},850)}if(v==='jar')setTimeout(()=>{if(view==='jar'&&!busy)showStore()},700);if(v==='anvil')setTimeout(()=>{if(view==='anvil'&&!busy)openForge()},1000)}
C.position.set(...VIEWS.machine.p);
let down=null;
R.domElement.addEventListener('pointerdown',e=>{audio();const p=RENDER.at(e);down={x:p.x,y:p.y,lx:p.x,ly:p.y}});
addEventListener('pointermove',e=>{if(!down)return;const p=RENDER.at(e);if(held>=0){stands[held].userData.spin+=(p.x-down.lx)*.012;down.lx=p.x;down.ly=p.y;return}look.yaw+=(p.x-down.lx)*.004;look.pitch=Math.max(-.6,Math.min(.6,look.pitch+(p.y-down.ly)*.003));down.lx=p.x;down.ly=p.y});
const ray=new THREE.Raycaster();
// what can be tapped: unseen boxes round every place, so a tap never has to search a detailed model
const PLACES=[['window',-5.3,1.75,-.6,.9,2.5,2.5],['shop',5.5,1.2,.6+SHOPZ,1.3,2.4,6.2],['machine',0,1.4,-1.12,2.9,2.8,1],['left',-1.8,1.5,-.97,.8,1.75,.5],['right',1.94,1.5,-.97,.6,1.75,.5],['lines',SLAB[0],.52,SLAB[1],.74,1.06,.74],['oracle',-2.95,.9,4.05,1.6,1.8,1.7],['jar',JAR[0],.5,JAR[1],.8,1.15,.8],['scroll',DESK[0],1,DESK[1],1.3,1.9,1.2],['anvil',ANV[0],.62,ANV[1],1.5,1.25,.9]].map(([to,x,y,z,a,b,c])=>{const o=new THREE.Mesh(box(a,b,c),basic({color:0}));o.position.set(x,y,z);o.visible=false;o.userData.to=to;W.add(o);return o});
const spot=new THREE.Vector3(),seen=(x,y,z)=>{const[w,h]=RENDER.size();spot.set(x,y,z).project(C);return{x:(spot.x+1)/2*w,y:(1-spot.y)/2*h,front:spot.z<1}};
// the relic or padlock closest to your finger
function closest(p,reach){let best=null;[...trinkets,...(bolt?[bolt]:[])].forEach(t=>{const q=seen(t.position.x,t.position.y,t.position.z-1.2),d=Math.hypot(q.x-p.x,q.y-p.y);if(q.front&&d<reach){reach=d;best=t}});return best}
const aim=p=>{const[vw,vh]=RENDER.size();ray.setFromCamera({x:p.x/vw*2-1,y:-p.y/vh*2+1},C)},atRack=()=>view==='left'||view==='right';
addEventListener('pointerup',e=>{const d=down,p=RENDER.at(e);down=null;shutOff();if(!d||Math.hypot(p.x-d.x,p.y-d.y)>10)return;if(pullNow){aim(p);if(ray.intersectObject(lever,true)[0])pull();return}if(busy)return;aim(p);
 if(picking){const h=ray.intersectObjects(drums)[0];if(h)return(picking==='stone'?turnStone:lookAgain)(h.object.userData.col);picking=false;say('');return hud()}
 if(view==='oracle'&&S.offer&&laid){const k=nearShard(p);if(k>=0)return choose(k);if(chosen>=0){chosen=-1;say('');return hud()}}
 if(held>=0&&stands[held].userData.top&&ray.intersectObject(stands[held].userData.top,true)[0])return;$('card').style.display='none';const near=closest(p,atRack()?74:view==='machine'?34:0);
 if(near&&atRack())return near===bolt?showLock():showRelic(near.userData.k);
 if(ray.intersectObject(lever,true)[0])return pull();
 if(near)return visit(near.position.x<0?'left':'right');
 if(view==='machine'&&tellTile(ray.intersectObjects(drums)[0]))return;
 if(view==='shop'){const hit=ray.intersectObjects([...pillars,tip],true)[0];let o=hit&&hit.object;while(o&&!o.userData.kind)o=o.parent;if(o)return o.userData.kind==='jar'?showJar():showPillar(o.userData.i)}
 const hit=ray.intersectObjects(PLACES)[0],to=hit&&hit.object.userData.to;if(!to)return;
 if(to==='window'&&view==='window')return showHades();if(to==='lines'&&view==='lines')return openLines();if(to==='oracle'&&view==='oracle')return S.offer?layOut():showOracle();if(to==='jar'&&view==='jar')return showStore();if(to==='scroll'&&view==='scroll')return openScroll();if(to==='anvil'&&view==='anvil')return openForge();if(to!==view)visit(to)});
if(!window.PHONE)R.domElement.addEventListener('mousemove',e=>{if(down)return;const p=RENDER.at(e);aim(p);const h=ray.intersectObjects(PLACES)[0],to=h&&h.object.userData.to;R.domElement.style.cursor=!busy&&(picking||view==='oracle'&&laid&&nearShard(p)>=0||ray.intersectObject(orb)[0]||closest(p,atRack()?74:view==='machine'?34:0)||to&&(to!==view||to==='window'||to==='shop'))?'pointer':''});
// a name on whatever you turn to. New players also see it on what they have not tried yet
const TAGS=[['window','Hades',-4.85,1.02,-.6],['shop','Shop',5.1,2.25,-.1+SHOPZ],['left','Relics',-1.8,2.27,-.96],['right','Relics',1.94,2.27,-.96],['lines','Lines',SLAB[0],1.16,SLAB[1]],['oracle','Oracle',ORA[0],1.90,ORA[1]],['jar','Storage',JAR[0],1.16,JAR[1]],['scroll','Great Scroll',DESK[0],1.72,DESK[1]],['anvil','Anvil',ANV[0],1.28,ANV[1]],['machine','Reels',0,1.36,-.9]].map(([to,name,...at])=>{const b=document.createElement('button');b.className='tag';b.textContent=name;b.setAttribute('aria-label',name);b.tabIndex=-1;b.onclick=()=>visit(to);$('tags').appendChild(b);return{to,at,b,on:false}});
const up=(id,v)=>$(id).style.display===v,AWAY=.55,STOPS=[-3.24,-2.36,-1.17,0,1.11,2.15,3.04]; // where the arrows turn your head: the anvil, the Great Scroll, shop, reels, Hades, the Oracle, the anvil again
function signs(){const[w,h]=RENDER.size(),off=busy||picking||!up('title','none')||up('panel','flex')||up('card','block')||up('black','flex')||up('scroll','flex'),turned=Math.abs(look.yaw)+Math.abs(look.pitch)>.15;const near=[];
 TAGS.forEach(t=>{const q=seen(...t.at);t.q=q;t.want=false;if(q.x<196)q.y=Math.max(q.y,136);else if(q.x>w-196)q.y=Math.max(q.y,128);if((q.x<105||q.x>w-105)&&Math.abs(q.y-h/2)<60)q.y=h/2+60;if(off||t.to===view||!q.front||q.x<40||q.x>w-40||q.y<26||q.y>h-20)return;
  if(turned){const d=Math.hypot(q.x-w/2,(q.y-h/2)*.6);if(d<w*.34)near.push([d,t])}else t.want=view==='machine'&&!been.has(t.to)&&(t.to==='lines'||t.to==='left'&&S.relics.length>0)});
 // the closest one, and a second only if the two do not cover each other
 near.sort((a,b)=>a[0]-b[0]).slice(0,2).forEach(([,t],i)=>t.want=!i||Math.abs(t.q.x-near[0][1].q.x)>150||Math.abs(t.q.y-near[0][1].q.y)>44);
 TAGS.forEach(t=>{if(t.want!==t.on){t.on=t.want;t.b.classList.toggle('on',t.on);t.b.classList.toggle('fresh',!been.has(t.to))}if(t.on){const s=`translate(${Math.round(t.q.x)}px,${Math.round(t.q.y)}px) translate(-50%,-50%)`;if(s!==t.s)t.b.style.transform=t.s=s}});
 [['west',view==='right'||view==='machine'&&look.yaw<STOPS[6]-AWAY],['east',view==='left'||view==='machine'&&look.yaw>STOPS[0]+AWAY]].forEach(([id,on])=>{on=on&&!off;if(signs[id]!==on){signs[id]=on;$(id).classList.toggle('on',on)}})}
$('west').onclick=()=>{if(busy)return;audio();if(view==='right')return visit('left');look.pitch=0;look.yaw=STOPS.find(a=>a>look.yaw+.3)??STOPS[6]};
$('east').onclick=()=>{if(busy)return;audio();if(view==='left')return visit('right');look.pitch=0;look.yaw=[...STOPS].reverse().find(a=>a<look.yaw-.3)??STOPS[0]};
// beside: the buttons stand next to the text, not under it
function card(html,buttons,beside){if(!beside)held=-1;sfx('page');const c=$('card');c.scrollTop=0;c.classList.toggle('plate',!beside);c.classList.toggle('beside',!!beside);c.innerHTML=beside?`<div class="both"><div class="plate">${html}</div><div class="side"></div></div>`:html;const to=beside?c.querySelector('.side'):c;(buttons||[]).forEach(([t,fn,off])=>{const b=document.createElement('button');if(beside)b.innerHTML=t;else b.textContent=t;b.disabled=!!off;b.onclick=fn;to.appendChild(b)});c.style.display='block'}
const gname=g=>g<8?L.GODS[g].n:g===8?'Cursed':g===10?'Fused':'Sigil',gcol=g=>g<8?'#'+L.GODS[g].c.toString(16).padStart(6,'0'):g===8?'#8fd83a':g===10?'#ffb35c':'#ffe9a8',kin=r=>r.of?`Fused from ${r.of.map(q=>L.RELICS[q].n).join(' and ')}`:gname(r.g);
// what a relic can become on the anvil, and with which other one
const match=id=>{const f=L.FUSED.find(q=>q[2].includes(id));return f&&{into:f[1],other:f[2].find(q=>q!==id)}},
 matchNote=(id,always)=>{const q=match(id);return q&&(always||L.holds(S,q.other))?`<small style="margin-top:6px">${L.holds(S,q.other)?'You can fuse this with your':'Can be fused with'} ${L.RELICS[q.other].n}</small>`:''};
// a small picture of a relic, from relics.js
const PICS=window.RELIC_PICS||{cols:1,rows:1,order:[]},thumb=id=>{const k=PICS.order.indexOf(id),x=k%PICS.cols,y=k/PICS.cols|0;return k<0?'<i class="pic"></i>':`<i class="pic" style="background-size:${PICS.cols*100}% ${PICS.rows*100}%;background-position:${PICS.cols>1?x/(PICS.cols-1)*100:0}% ${PICS.rows>1?y/(PICS.rows-1)*100:0}%"></i>`};if(PICS.src)document.documentElement.style.setProperty('--relics',`url(${PICS.src})`);
const teethT=n=>n+(n===1?' tooth':' teeth');
function showPillar(i){const it=S.shop[i],r=L.RELICS[it.id];if(!r)return card(L.shutShop(S)?`<h2>Shut</h2><div>${S.pact==='shut'?'That was the deal.':'Thanatos stands guard.'} The shop opens again when you pay.</div>`:'This pillar is empty. They restock when you pay your debt, or for teeth in the tip jar.');
 const full=S.relics.length>=S.slots,now=L.INSTANT.has(r.id),dear=S.teeth<L.price(S,r.id),grab=spare=>{const was=S.coins,had=S.teeth-L.price(S,r.id);if(!L.buy(S,i,spare))return;held=-1;teach('own');sfx(r.g===8?'curse':'buy');if(r.g===8)mutter('curse',.6);buzz(r.g===8?[40,60,90]:20);dressShop();dressMachine();paint(S.grid);save();hud();
   if(r.id==='find'){sfx('pour2',{when:.15});return card(`<b>${r.n}</b>: +${fmt(S.coins-was)} coins, straight into your purse.`)}if(r.id==='cadmus'){sfx('teeth',{when:.15});return card(`<b>${r.n}</b>: +${teethT(S.teeth-had)}.`)}
   if(spare){sfx('stow',{when:.2});return card(`<b>${r.n}</b> is in your storage jar. It does nothing until you take it out.`)}
   if(r.id==='scissors'&&L.canCut(S))return pickCut();if(r.id==='pandora')return boxNews();card(`<b>${r.n}</b> is strapped to your machine.${r.g===8?relicNote(r.id):''}${hintFuse()}`)},cost=L.price(S,r.id);
 card(`<h2 style="--god:${gcol(r.g)}">${r.n}</h2><small>${gname(r.g)}</small><div>${r.t}</div>${matchNote(r.id)}${r.g===8?`<small style="margin-top:6px">${L.canFeed(S,r.id)?'':'Once it is on your machine, it stays there'}</small>`:''}<div class="cost${dear?' dear':''}"><i class="ic s tooth"></i>Costs ${teethT(cost)}<span>You have ${S.teeth}${full&&!now?'. No free slot on your machine':''}</span></div>`,[...(full&&!now?[]:[['Purchase',()=>grab(),dear]]),...(!now&&L.canStow(S,r.id)&&(full||S.spare.length)?[['Store it',()=>grab(true),dear]]:[]),...(full&&!now?[['Your relics',()=>visit('left')]]:[]),...(L.canHold(S,i)?[[S.hold===i?'Stop saving it':'Save it',()=>{L.hold(S,i);sfx('stow');dressShop();save();showPillar(i);say(S.hold===i?`${r.n} stays when the shop restocks.`:'')}]]:[]),['Put back',()=>$('card').style.display='none']],true);if(held!==i){held=i;const u=pillars[i].userData;if(!u.near)u.spin=0;look.yaw=look.pitch=0;sfx('lift',{v:.8})}}
function showJar(){if(L.shutShop(S))return card(`<h2>Tip jar</h2><div>${S.pact==='shut'?'Hades has his hand on it, that was the deal.':'Thanatos has his hand on it.'} Nothing restocks until you pay.</div>`);const n=L.restock(S);card(`<h2>Tip jar</h2><div>Drop in ${teethT(n)} and the pillars change. Every time costs 2 more, until your spins refill.</div>`,[[`New relics: ${teethT(n)}`,()=>{if(L.refresh(S)){sfx('teeth');sfx('grind',{when:.35});dressShop();save();hud();card(`<h2>Tip jar</h2><div>The pillars grind and change. Again would be ${teethT(L.restock(S))}.</div>`,[[`Again: ${teethT(L.restock(S))}`,showJar,S.teeth<L.restock(S)]])}},S.teeth<n]])}
// the storage jar: what is in it, and what you can do with it
function showStore(){const n=S.spare.length,free=S.relics.length<S.slots;card(`<h2>Storage jar</h2><small>${n} of ${L.SPARES}</small><div>${n?'These do nothing while they are in here.':'Room for 3 relics that do nothing while they are in here. Put one in from your relics, or straight from the shop. Cursed ones will not go in.'}</div>${n?'<div id="kept"></div>':''}`,n&&!free?[['See your relics',()=>visit('left')]]:[]);
 if(n)S.spare.forEach((id,j)=>{const d=document.createElement('div'),b=document.createElement('button');d.innerHTML=thumb(id)+L.RELICS[id].n+'<br>';b.textContent=free?'Take out':'Swap';b.onclick=()=>free?takeOut(j):pickSwap(j);d.appendChild(b);d.querySelector('.pic').onclick=()=>card(`<h2 style="--god:${gcol(L.RELICS[id].g)}">${L.RELICS[id].n}</h2><small>In your storage jar</small><div>${L.RELICS[id].t}</div>`,[['Back',showStore],[free?'Take out':'Swap',()=>free?takeOut(j):pickSwap(j)]]);$('kept').appendChild(d)})}
const settled=(id,text)=>{sfx('stow');teach('own');dressMachine();webbed();paint(S.grid);save();hud();say(text)};
function takeOut(j){const id=S.spare[j];if(!L.bring(S,j))return;settled(id,`${L.RELICS[id].n} is on your machine.`);S.spare.length?showStore():$('card').style.display='none'}
// full machine: which one goes into the jar instead
function pickSwap(j){const into=S.spare[j];card(`<h2>Swap for ${L.RELICS[into].n}</h2><small>Tap the one that goes into the jar</small><div id="kept" style="flex-wrap:wrap"></div>`,[['Back',showStore]]);S.relics.forEach((id,k)=>{if(L.cursed(id))return;const b=document.createElement('button');b.style.cssText='padding:2px;margin:0';b.innerHTML=thumb(id);b.firstChild.style.cssText+=';width:46px;height:46px;margin:0';b.setAttribute('aria-label',L.RELICS[id].n);b.onclick=()=>{if(!L.swap(S,j,k))return;settled(into,`${L.RELICS[into].n} for ${L.RELICS[id].n}.`);showStore()};$('kept').appendChild(b)})}
// Hunter's Mark: pick your prey
const pic=(i,off)=>{const im=new Image();im.src=(off?barrenT:tiles)[i].toDataURL();im.alt='';return im};
function pickSymbol(col,head,small,list,fn){picking=false;card(`<h2 style="--god:${col}">${head}</h2><small>${small}</small><div id="prey"></div>`);
 const box=$('prey');list.forEach(i=>{const n=L.ICONS[i],b=document.createElement('button'),off=L.barren(S,i);b.setAttribute('aria-label',n);b.appendChild(pic(i,off));b.disabled=off;b.onclick=()=>{if(!busy)fn(i,n)};box.appendChild(b)})}
function pickPrey(){const k=1+L.has(S,'mark');pickSymbol('#8fe0a0','Pick your prey',`It pays ${k}x until your spins refill`,L.ICONS.map((_,i)=>i).filter(i=>i!==S.removed),(i,n)=>{if(!L.hunt(S,i))return;sfx('hunt');$('card').style.display='none';paint(S.grid);save();hud();say(`Hunting: ${n}. Pays ${k}x.`)})}
// Fates' Scissors: one common symbol, gone for good
function pickCut(){pickSymbol('#8fd83a','Cut which one?','It never comes back',[0,1,2,3],(i,n)=>{if(!L.cut(S,i))return;sfx('snip');$('card').style.display='none';save();hud();say(`Snip. No more ${n.toLowerCase()}.`)})}
// what the newer relics have to say for themselves
const NOTES={dice:()=>S.lastWin>0?`<br>Last win: ${fmt(S.lastWin)}${L.canBet(S)?'':'. Already rolled until your spins refill'}`:'<br>Nothing won yet to bet',thyrsus:()=>S.count%2?'<br>The vines are ready for the next spin':'<br>The vines rest for one spin',web:()=>(S.web||[]).length?`<br>Holding ${S.web.length} tile${S.web.length>1?'s':''} for the next spin`:'',snare:()=>`<br>Your next win pays ${1+(S.snare||0)*Math.max(1,L.has(S,'snare'))}x`,notch:()=>`<br>Every win pays ${xT(1+(S.edge||0)*Math.max(1,L.has(S,'notch')))} now`,star:()=>`<br>Everything pays ${xT(1+(1+L.STARRY*(S.star||0))*Math.max(1,L.has(S,'star')))} now`,necklace:()=>`<br>You hold ${teethT(S.teeth)}: every line pays ${xT(1+L.teethUp(S))}`,krater:()=>`<br>So far: every line +${Math.round((S.brew||0)*100)}%`,spill:()=>S.puddle?`<br>Every line pays ${xT(1+L.PUDDLE*S.puddle*Math.max(1,L.has(S,'spill')))} now`:'<br>Nothing spilled yet',vase:()=>S.vased?'<br>It has happened: every line is doubled':'<br>Not yet this time',ostrakon:()=>`<br>Right now that is ${L.ICONS[L.common(S)].toLowerCase()}`,nepenthe:()=>L.richest(S)>=0?`<br>Right now that is ${L.ICONS[L.richest(S)].toLowerCase()}`:'',steam:()=>`<br>So far: every symbol +${Math.round(L.ENGINE*S.engine*100)}%`,ixion:()=>`<br>So far: every line +${Math.round(L.WHEEL*S.wheel*100)}%`,beetle:()=>`<br>So far: every symbol +${Math.round(L.CRUMB*S.crumbs*100)}%`,chisel:()=>`<br>So far: every line +${Math.round(L.CARVE*S.carved*100)}%`,blood:()=>S.fresh?'<br>Ready: your next spin':'<br>Used until your spins refill',wine:()=>S.grapes?`<br>Grape wins pay ${xT(1+.25*S.grapes*Math.max(1,L.has(S,'wine')))} now`:'',
 chest:()=>`<br>Inside: ${fmt(S.chest||0)} coins`,cloud:()=>`<br>Bolts gathered: ${S.charge||0} of ${L.CHARGE}`,wreath:()=>S.best?`<br>Win to beat: ${fmt(S.best)}`:'<br>Any win beats nothing',pome:()=>`<br>Seeds left: ${L.seeds(S)}${S.swell?`. This debt is up ${S.swell*10}%`:''}`,ledger:()=>L.canPush(S)?`<br>That is ${fmt(Math.floor(L.debtOf(S)/2))} off now, and ${fmt(Math.round(Math.floor(L.debtOf(S)/2)*1.25))} more on the next one`:S.next?`<br>${fmt(S.next)} moved onto the next debt`:'<br>Not on this one',branch:()=>L.canPay(S)?'':'<br>You can pay once your last spin is gone',torch:()=>S.asleep?`<br>Knocked out: ${L.RELICS[S.asleep].n}`:'',hydra:()=>S.hydraUsed?'<br>It has eaten until your spins refill':''};
// relics you use yourself: the buttons on their card
const useDice=()=>{const s=fmt(Math.min(S.lastWin,S.coins));card(`<h2 style="--god:${gcol(0)}">Loaded Dice</h2><div>Bet your last win: <b>${s}</b> coins.<br>6 times in 10 you win that much again, 4 in 10 you lose it.</div>`,[['Roll',throwDice]])};
const acts=id=>[...(id==='dice'&&L.canBet(S)&&!(S.spins===0&&S.coins>=L.debtOf(S))?[[`Bet ${fmt(Math.min(S.lastWin,S.coins))}`,throwDice]]:[]),...(id==='pome'&&L.canEat(S)?[['Eat a seed: +3 spins',eatSeed]]:[]),...(id==='ledger'&&L.canPush(S)?[['Push half to the next debt',pushDebt]]:[])];
// what came out of Pandora's Box when you bought it
const boxText=()=>S.pandora?`Gift: ${L.RELICS[S.pandora].n}. ${L.RELICS[S.pandora].t}<br>Curse: ${L.evilText(S)}`:'';
function boxNews(){if(S.relics.includes('pandora')&&S.pandora)sfx('box',{when:.3}),card(`<h2 style="--god:${gcol(8)}">Pandora's Box</h2><div>${boxText()}</div><small style="margin-top:6px">It stays on your machine for this run</small>`,[...(L.canHunt(S)?[['Pick your prey',pickPrey]]:[]),...acts(S.pandora)])}
const xT=n=>(+n.toFixed(2)).toLocaleString('en-US')+'x',GROWN=id=>{const i=L.GOLDEN.indexOf(id);return i>=0?`<br>So far: +${fmt(S.grow[i])}`:''},WEAR=id=>L.BASKET.includes(id)&&S.life[id]?`<br>Good for ${S.life[id]} more refill${S.life[id]>1?'s':''}`:'';
const relicNote=id=>S.faded===id?'<br>Forgotten. It does nothing until your spins refill':S.asleep===id?'<br>The eagle knocked it out. It wakes when your spins refill':NOTES[id]?NOTES[id]():(id==='tinder'||id==='forge')&&S.ember?`<br>Everything pays ${xT(1+S.ember)} right now`:id==='pandora'&&S.pandora?'<br>'+boxText():id==='rock'?`<br>The next spin pays ${L.rockPay((S.push||0)+1)}x`:id==='mirror'?(L.reflected(S)?`<br>Copying: ${L.RELICS[L.reflected(S)].n}`:'<br>Nothing to copy yet'):id==='heel'?`<br>Pays nothing: ${L.ICONS[S.heel]}`:id==='scissors'?(S.removed>=0?`<br>Cut: ${L.ICONS[S.removed]}`:''):id==='medusa'&&S.held?`<br>Column ${S.held.x+1} is stone`:id==='mark'&&S.hunt>=0?`<br>Hunting: ${L.ICONS[S.hunt]}`:id==='fullmoon'?(L.moonLit(S)===4?`<br>The next spin pays ${1+2*L.has(S,'fullmoon')}x!`:`<br>Spins to go: ${5-L.moonLit(S)}`):id==='drum'?`<br>Your next win pays ${L.drumBeat(S)}x`:id==='pearl'?`<br>Dead spins to go: ${Math.ceil((L.PEARL-(S.pearl||0))/Math.max(1,L.has(S,'pearl')))}`:(id==='shackles'||id==='miasma')&&(S.nailed||[]).length?`<br>Chained right now: ${S.nailed.length}`:id==='asphodel'?`<br>${S.sprout>=0?'A flower is waiting':'Winning spins to go: '+Math.max(1,Math.ceil((L.BLOOM-(S.buds||0))/Math.max(1,L.has(S,'asphodel'))))}`:id==='collar'?`<br>Heads still hungry: ${L.HEADS-(+S.collarUsed||0)}`:GROWN(id)+WEAR(id);
function showRelic(k){const r=L.RELICS[S.relics[k]],back=Math.max(1,r.p/2|0);if(trinkets[k])leanTo(trinkets[k]);card(`<h2 style="--god:${gcol(r.g)}">${r.n}</h2><small>${kin(r)}</small><div>${r.t}${relicNote(r.id)}</div>${matchNote(r.id,true)}${!L.canFeed(S,r.id)?'<small style="margin-top:6px">Hades will not take this one back</small>':''}`,[...(L.canHunt(S)&&(r.id==='mark'||r.id==='pandora')?[['Pick your prey',pickPrey]]:[]),...(r.id==='scissors'&&L.canCut(S)?[['Cut a symbol',pickCut]]:[]),...(r.id==='medusa'&&L.canFreeze(S)?[['Pick a column',()=>{go('machine');stare()}]]:[]),...acts(r.id==='pandora'?S.pandora:r.id),...(L.canStow(S,r.id)?[['Put in storage',()=>{if(!L.stow(S,k))return;$('card').style.display='none';settled(r.id,`${r.n} is in your storage jar.`)}]]:[]),...(!L.canFeed(S,r.id)?[]:[[`Feed to Hades: +${back} ${back>1?'teeth':'tooth'}`,e=>{const b=e.currentTarget;if(!b.dataset.sure){b.dataset.sure=1;b.textContent='Tap again to feed it';return}L.feed(S,k);teach('feed');sfx('feed');mutter('feed',.45);dressMachine();webbed();paint(S.grid);save();hud();$('card').style.display='none';if(S.grew&&S.grew.length){sfx('hydra',{when:.4});card(`<h2 style="--god:${gcol(8)}">Two grow back</h2><div>${S.grew.map(q=>`<b>${L.RELICS[q].n}</b>: ${L.RELICS[q].t}`).join('<br>')}</div>`)}}]])])}
// ---------- fusing ----------
let recipe=0;
const hintFuse=()=>!been.has('anvil')&&L.FUSED.some((_,k)=>L.canFuse(S,k))?'<small style="margin-top:6px">Two of your relics can be fused at the anvil, behind you</small>':'';
function openForge(fresh=true){if(fresh){const k=L.FUSED.findIndex((_,i)=>L.canFuse(S,i));if(k>=0&&!L.canFuse(S,recipe))recipe=k}
 const[id,n,parts,t]=L.FUSED[recipe],have=L.forgeable(S,recipe),got=L.holds(S,id),ok=L.canFuse(S,recipe),pick=have.map(l=>l[0]),
  p=page('',`<div id="gods" class="fuse"><nav></nav><article><h2 style="color:${gcol(10)}">${n}</h2><div>${t}.</div><div class="pair"></div><p class="quiet">${got?'You already have this one.':!pick[0]||!pick[1]?pick[0]||pick[1]?`You still need ${L.RELICS[parts[pick[0]?1:0]].n}.`:'You need both of these, and no other relic will do.':`Both of these get used up. You have ${teethT(S.teeth)}.`}</p></article></div>`,[]),nav=p.querySelector('nav'),pair=p.querySelector('.pair');
 L.FUSED.forEach((f,k)=>{const b=press('',()=>{recipe=k;openForge(false)});b.innerHTML=thumb(f[0])+`<span>${f[1]}</span>`;b.className=(k===recipe?'on ':'')+(L.holds(S,f[0])?'got':L.canFuse(S,k)?'can':'');nav.appendChild(b)});
 parts.forEach((q,i)=>{const r=L.RELICS[q],b=document.createElement('div');b.className=pick[i]?'':'none';b.innerHTML=thumb(q)+`<span>${r.n}</span><small>${L.GODS[r.g].n}${pick[i]?'':L.isOpen(book,q)?', not yours yet':', locked'}</small>`;if(i){const q=document.createElement('i');q.textContent='+';pair.appendChild(q)}pair.appendChild(b)});
 const d=document.createElement('div');d.className='many';d.append(press(`Fuse: ${L.FUSE} teeth`,()=>{shutPanel();smith(recipe,pick[0],pick[1])},!ok),press('Close',shutPanel));p.querySelector('article').appendChild(d)}
// the hammer does the work on its own. It lifts, comes down three times, and what was two relics is one
async function smith(k,a,b){if(busy)return;const r=L.RELICS[L.FUSED[k][0]],top_=emblem(10,stage,0,0,0,.001,r.id),two=[a,b].map(id=>emblem(L.RELICS[id].g,anvil,9,9,9,.001,id)),q=L.fuse(S,k,a,b);if(!q){stage.remove(top_);two.forEach(e=>anvil.remove(e));return}
 busy=true;save();look.yaw=look.pitch=0;hud();sfx('teeth');const SIZE=.92,foot=[a,b].map(id=>{const g=GEO['relic_'+id];boxOf(id);return g?-g.boundingBox.min.y:.08});
 const run=async(ms,f)=>{const t0=performance.now();for(;;){const u=Math.min(1,(performance.now()-t0)/ms);f(u);await frame();if(u===1)return}},turn=(to,ms,ease)=>{const from=swing.rotation.x;return run(ms,u=>{swing.rotation.x=from+(to-from)*ease(u)})},soft=u=>u*u*(3-2*u),fall=u=>u*u;
 sfx('lift',{when:.1});await turn(1.2,520,soft);
 // the two relics come over your shoulders and land side by side
 sfx('lift',{v:.7,pan:-.5});sfx('lift',{v:.7,pan:.5,when:.16});await run(780,u=>two.forEach((e,i)=>{const d=i?1:-1,w=Math.max(0,Math.min(1,u*1.25-i*.25)),s=w*w*(3-2*w);e.position.set(d*(.10+.62*(1-s)),TOP+foot[i]*SIZE+.42*Math.sin(Math.PI*Math.min(1,s*.5+.5))*(1-s)+.25*(1-s),.95*(1-s));e.rotation.y=d*(1-s)*5;e.scale.setScalar(SIZE*(.35+.65*s))}));sfx('stow',{v:.6});await wait(160);
 for(let h=0;h<3;h++){const big=h===2;await turn(big?1.62:1.05,big?460:230,soft);if(big){heatUp=Math.max(heatUp,.7);await wait(150)}await turn(0,big?85:105,fall);
  sfx('anvil',{v:big?1.3:.62+h*.16,rate:big?.94:1.14-h*.06});strike(big?1:.25+h*.22);shake=Math.max(shake,big?1:.3+h*.15);buzz(big?[35,25,160]:30);heatUp=big?1.5:.45+h*.3;if(big){flash(.8,'#ffe6b0');two.forEach(e=>anvil.remove(e))}
  else{two.forEach((e,i)=>{const s=SIZE*(1-.30*(h+1));e.scale.set(SIZE*(1+.16*(h+1)),s,SIZE*(1+.16*(h+1)));e.position.x*=.5;e.position.y=TOP+foot[i]*s;e.rotation.y+=rand(-.3,.3)});await turn(.14,70,soft)}}
 // and there it is
 sfx('whoosh');const u=stage.userData;Object.assign(u,{top:top_,box:boxOf(r.id),near:.01,spin:-7.4,rush:.33});dressMachine();webbed();paint(S.grid);teach('own');save();turn(.35,160,soft).then(()=>turn(0,700,soft));
 card(`<h2 style="--god:${gcol(10)}">${r.n}</h2><small>${kin(r)}</small><div>${r.t}.</div><div class="cost" style="font-size:19px">${q.to==='jar'?'Your machine is full, so it is in your storage jar':'It is on your machine now'}</div>`,[['Nice',()=>{$('card').style.display='none';sfx('stow')}],['Back to the reels',()=>{$('card').style.display='none';visit('machine')}]],true);held=5;
 busy=false;hud();await wait(1100);mutter('fuse',1,true)}
// the padlock where your next relic could go
function showLock(){const p=L.slotPrice(S);leanTo(bolt);card(`<h2>Locked slot</h2><div>You can carry ${S.slots} relics. Unlock this for one more.</div>`,[[`Unlock: ${teethT(p)}`,()=>{L.buySlot(S);sfx('slot');dressMachine();save();hud();$('card').style.display='none';say(`Unlocked. Room for ${S.slots} relics.`)},S.teeth<p]])}
function showHades(){const d=L.debtOf(S),ok=S.coins>=d;sfx('growl',{v:.5});card(`<h2 style="--god:#7df09a">Hades</h2><div>${ok&&!L.canPay(S)?"You have what you owe, but Tantalus' Branch keeps it out of reach until your last spin is gone.":ok?'You have what you owe. Paying early gets you more teeth.':`You owe ${fmt(d)}. You have ${fmt(S.coins)}.`}</div>`,L.canPay(S)?[[`Pay: +${teethT(L.teethFor(S).teeth)}`,payNow]]:[])}
// ---------- lines: every shape that wins, the places it can sit, and what it pays with your relics ----------
const SHAPES=[['h','Sideways'],['v','Up and down'],['d','Diagonal'],['block','2x2 block'],['vee','V shape'],['full','Full board']];let turning=0;
function openLines(){clearInterval(turning);const p=$('panel'),all=L.lines(S);let raised=false,low=false;p.style.background='';
 const pays=(n,m)=>{const up=m>n;if(up)raised=true;if(m<n)low=true;return `<b class="${up?'up':m<n?'down':''}">${m<10&&m%1?+m.toFixed(1):fmt(m)}</b>`};
 p.innerHTML='<div class="snug"><h2>Lines</h2><div id="rule">The same symbol in any of these shapes wins.</div><div id="shapes"></div><div>That many times what the symbol is worth:</div><div id="worth"></div><div id="fine"></div></div>';
 const boards=SHAPES.map(([kind,name])=>{const own=all.filter(l=>l.kind===kind),lens=[...new Set(own.map(l=>l.len))].sort((a,b)=>a-b),d=document.createElement('div');
  d.innerHTML=`<div>${name}</div><div class="board">${'<i></i>'.repeat(20)}</div>`+lens.map(n=>{const l=own.find(q=>q.len===n);return `<div class="pays">${lens.length>1?`<span>${n===2?'2 forks':n+' tiles'}</span>`:''}${pays(L.shape(l),L.shapeOf(S,l)*L.shapeBoost(S,l)).replace('</b>','x</b>')}</div>`}).join('');
  $('shapes').appendChild(d);return{own,lens,cells:[...d.querySelectorAll('.board i')],rows:[...d.querySelectorAll('.pays')],was:null}});
 L.ICONS.forEach((n,i)=>{if(i===S.removed)return;const d=document.createElement('div'),off=L.barren(S,i);d.setAttribute('aria-label',n);d.innerHTML=off?'<b>0</b>':pays(L.PAY[i],L.payOf(S,i)*L.iconBoost(S,i));d.prepend(pic(i,off));$('worth').appendChild(d)});
 $('fine').textContent='One spin can win several lines. A longer line replaces the shorter ones inside it.'+(raised?' Green numbers have gone up this run.':'')+(L.luckOf(S)?` Luck ${L.luckOf(S)}: every spin, up to ${L.luckOf(S)} tile${L.luckOf(S)>1?'s turn':' turns'} into a copy of the one next to it.`:'');
 if(low&&L.foe(S)){const r=$('rule');r.textContent=`${L.foeName(S.foe.id)}: ${L.foeText(S).toLowerCase()}.`;r.style.color='#ff8a6a'}
 let n=0;const turn=()=>{if(p.style.display==='none'||!$('shapes'))return clearInterval(turning);
  boards.forEach(b=>{const k=n%b.lens.length,list=b.own.filter(l=>l.len===b.lens[k]&&(l!==b.was||b.own.length<2)),l=list[Math.random()*list.length|0]||b.was;b.was=l;b.cells.forEach((c,j)=>c.className=l.c.includes(j)?'on':'');b.rows.forEach((r,j)=>r.classList.toggle('lit',b.rows.length>1&&j===k))});n++};
 const c=document.createElement('button');c.textContent='Close';c.className='corner';c.onclick=()=>{p.style.display='none';if(view==='lines')go('machine')};p.appendChild(c);p.style.display='flex';p.scrollTop=0;turn();turning=setInterval(turn,1100)}
// ---------- settings ----------
const seedText=t=>t.match(/.{1,4}/g).join('-'),press=(text,fn,off)=>{const b=document.createElement('button');b.textContent=text;b.disabled=!!off;b.onclick=fn;return b},shutPanel=()=>{const p=$('panel');p.style.display='none';p.style.background=''};
// a full page: a heading, what it says, and buttons under it
function page(head,html,buttons,dark){const p=$('panel'),d=document.createElement('div');p.style.background=dark||up('title','flex')?'#070504':'';p.innerHTML=(head?`<h2>${head}</h2>`:'')+html;d.className='many';d.append(...buttons.map(q=>press(...q)));p.appendChild(d);p.style.display='flex';p.scrollTop=0;return p}
function openSettings(){const home=up('title','flex'),p=page('Settings','<div id="knobs"></div>',[['Help',()=>openHelp(0,openSettings)],...(home?[]:[['Main menu',()=>{shutPanel();toTitle()},busy],['Give up',giveUp,busy]]),['Close',shutPanel]]);
 const row=(name,...kids)=>{const d=document.createElement('div'),s=document.createElement('span');d.className='knob';s.textContent=name;d.append(s,...kids);$('knobs').appendChild(d)},b=(t,name,fn,on)=>{const q=press(t,()=>{fn();openSettings()});q.setAttribute('aria-label',name);if(on!==undefined){q.className=on?'on':'';q.setAttribute('aria-pressed',!!on)}return q};
 [['fx','Sounds'],['music','Music']].forEach(([k,name])=>{const s=document.createElement('span');s.innerHTML=pips(Math.round(SOUND.set[k]*10),10);row(name,b('-',name+' down',()=>SOUND.volume(k,SOUND.set[k]-.1)),s,b('+',name+' up',()=>{SOUND.volume(k,SOUND.set[k]+.1);if(k==='fx')sfx('coin')}))});
 row('Speed',...TEMPOS.map(t=>b(t+'x','Animation speed '+t+'x',()=>{tempo=t;store.set('hades-speed',t)},t===tempo)));
 row('Song',b(`Skip: ${SOUND.song}`,'Skip this song',SOUND.skip));
 row('Shaking',b('Normal','Normal shaking and flashes',()=>{calmer=false;store.set('hades-calm',false)},!calmer),b('Less','Less shaking and flashes',()=>{calmer=true;store.set('hades-calm',true)},calmer));
 if(navigator.vibrate&&navigator.maxTouchPoints)row('Vibration',b('On','Vibration on',()=>{SOUND.volume('buzz',true);buzz(40)},SOUND.set.buzz),b('Off','Vibration off',()=>SOUND.volume('buzz',false),!SOUND.set.buzz));
 row('Hades talks',b('On','Hades talks',()=>{talks=true;store.set('hades-talk',true)},talks),b('Off','Hades keeps quiet',()=>{talks=false;store.set('hades-talk',false);$('voice').classList.remove('on')},!talks));
 row('Show FPS',b('On','Show frames a second',()=>{showFps=true;store.set('hades-fps',true)},showFps),b('Off','Hide frames a second',()=>{showFps=false;store.set('hades-fps',false)},!showFps));
 if(!home){const s=document.createElement('div');s.className='quiet';s.textContent=`Seed of this run: ${seedText(S.seed)}${S.typed?' (typed in)':''}${S.god>=0?`. ${L.GODS[S.god].n}: ${L.PATRON[S.god][1].toLowerCase()}`:''}`;if(S.daily)s.textContent=`The daily run of ${dayName(S.daily)}, with ${L.GODS[S.god].n}: ${L.PATRON[S.god][1].toLowerCase()}`;if(S.river)s.textContent+=`. River: ${L.RIVERS[S.river-1][0]}`;p.appendChild(s)}}
// straight to Tartarus, but only if you mean it
function giveUp(){page('Give up?','<div>This run ends here and you go straight to Tartarus.</div>',[['Give up',()=>{if(busy)return;shutPanel();S.dead=true;busy=true;sfx('growl');tartarus()}],['Keep playing',shutPanel]])}
$('set').onclick=$('set2').onclick=openSettings;

// ---------- help ----------
const tilePic=kind=>{const c=document.createElement('canvas'),g=c.getContext('2d');c.width=c.height=100*TILE;g.scale(TILE,TILE);mark(g,{i:{repeat:2,golden:1,carved:3,tribute:0,tooth:4,ember:5}[kind],s:kind},0,0);return c.toDataURL()};
const TILES=[['repeat','Repeat','the line goes off again.'],['golden','Golden','that symbol pays more for this run.'],['carved','Carved','every line pays more for this run.'],['tribute','Tribute','you get a share of your debt in coins.'],['tooth','Tooth','you get to keep it.'],['ember','Burning','everything pays more until your spins refill.']];
const HELP=[['The goal',()=>"<p>You died owing Hades money. Win coins on his machine and pay him before your spins run out.</p><p>Every debt gives you 8 spins, and they refill twice. After the last one you have to pay.</p><p>Clear 15 debts and you walk into Elysium. Come up short once and it's Tartarus.</p>"],
 ['Spinning',()=>'<p>3 or more of the same symbol in a row pays: sideways, up and down or diagonal. So do 2x2 blocks and V shapes. Rare symbols and long lines pay the most.</p><p>Forks are so rare that 2 in a row is enough.</p><p>The marble slab left of the machine shows every line and what it pays right now.</p><p>After a win, tap the number to see where it came from. Too slow? Tap the screen while it counts.</p>'],
 ['Paying Hades',()=>'<p>Hades sits behind the window on your left. Tap him once you have enough.</p><p>Paying early is worth it: 2 teeth if you use every spin, 4 or 6 if you pay before a refill, 8 if you never needed to spin. You also keep up to 2 spins you had left.</p>'],
 ['Teeth and the shop',()=>`<p>Teeth buy relics from the pillars on your right. The pillars change when you pay a debt, or for teeth in the tip jar.</p><p>You carry 8 relics and can unlock up to 4 more slots. The storage jar holds 3 you want to save for later, and Hades eats the ones you are done with for half the teeth.</p><p>Cursed relics are strong, but you can never get rid of them. The Great Scroll behind you lists every relic.</p>`],
 ['Special tiles',()=>`<ul>${TILES.map(([k,n,t])=>`<li><img src="${tilePic(k)}" alt=""><span><b style="font-weight:normal;color:#ffd35c">${n}</b>: ${t}</span></li>`).join('')}</ul><p style="margin-top:8px">They only show up once you own a relic that makes them, and only count when you win with them. Tap one on the reels to see what it does.</p>`],
 ['The Oracle',()=>'<p>After every debt the Oracle lays out 3 pieces of a broken pot. You keep one for the whole run.</p><p>They make a symbol or a kind of line pay more, or give you luck: every spin, one tile for each point copies the one next to it.</p><p>Nothing good? 5 teeth gets you different ones.</p>'],
 ['Double or nothing',()=>"<p>From debt 3 on, any spin can bring up three burning skulls. Hades takes every coin you hold and gives you one spin.</p><p>Any line doubles it. No line and it's all gone. Your relics don't help you here.</p><p>Coins you've already paid him are safe, so don't sit on a pile. Caduceus can stop him once.</p>"],
 ['Trouble',()=>`<p>On debts 3, 6, 9 and 12 Hades sends somebody to make it harder. Debt 15 is the man himself. The painted plate next to your debt shows who's coming, and ${teethT(L.awayPrice(S))} gets you somebody else.</p><ul>${L.FOES.map(([id,n,x])=>`<li><img class="dish" src="${foePic(id)}" alt=""><span><b style="font-weight:normal;color:#ffd35c">${n}</b>: ${x}.</span></li>`).join('')}</ul><p>Beat one and you get 3 extra teeth.</p>`],
 ['Deals and the anvil',()=>`<p>After debts 4, 7, 10 and 13 Hades holds out his hand with a deal. Shake on it or say no, both are fine. Some deals make one symbol show up 15% more often for the rest of your run, and he likes to offer the one you are building. Say no every single time and see what happens.</p><p>At the anvil behind you two relics become one, for ${L.FUSE} teeth. Only these pairs work, and both get used up.</p><ul>${L.FUSED.map(f=>`<li>${thumb(f[0])}<span><b style="font-weight:normal;color:#ffb35c">${f[1]}</b>: ${L.RELICS[f[2][0]].n} and ${L.RELICS[f[2][1]].n}</span></li>`).join('')}</ul>`],
 ['Rivers and daily runs',()=>`<p>Reach Elysium and the first of five rivers opens. Every river makes it harder, and you get the rules of the ones before it too.</p><ul>${L.RIVERS.map(([n,t],i)=>`<li><img src="${riverPic(i+1)}" alt=""><span><b style="font-weight:normal;color:#ffd35c">${n}</b>: ${t}.</span></li>`).join('')}</ul><p style="margin-top:8px">The daily run is the same for everybody: same seed, same god, every relic unlocked. You get one try a day.</p>`],
 ['Gods and unlocks',()=>`<p>Start a run with a god and you get a relic from them and some help, but only 2 teeth instead of 4. Hermes, Dionysus and Athena always listen. Own 3 relics from Artemis, Ares, Poseidon or Zeus at once to win them over. Hades wants to see you reach Elysium first.</p><p>About half the relics are locked at first. The Great Scroll tells you how to open each one. Most add up over all your runs, so a bad run still gets you somewhere.</p><p>A relic's card keeps it short. The Great Scroll has the full story, with the numbers.</p>`]];
function openHelp(k=0,back=shutPanel){const p=page('',`<div id="help"><nav></nav><article><h2>${HELP[k][0]}</h2>${HELP[k][1]()}</article></div>`,[]),c=press('Close',back);HELP.forEach(([n],i)=>{const b=press(n,()=>openHelp(i,back));if(i===k)b.className='on';p.querySelector('nav').appendChild(b)});c.className='corner';p.appendChild(c)}

// ---------- the Great Scroll: every relic, god by god ----------
const INKS=['#8a5a00','#6a1c96','#5a5236','#1d6b34','#98160f','#123f9c','#7d6400','#0b6358','#3f6a08','#7a5712','#a3430c'];let sift=-1;
function openScroll(){const box=$('sift'),add=(v,name,kid)=>{const b=press(kid?'':name,()=>{sift=v;openScroll()});if(kid)b.appendChild(kid);b.setAttribute('aria-label',name);b.className=v===sift?'on':'';box.appendChild(b)};box.innerHTML='';add(-1,'All');add(-2,'Mine');L.ICONS.forEach((n,i)=>add(i,n,pic(i)));
 const own=new Set(S.relics),kept=new Set(S.spare),all=[...L.R,...L.FUSED].map(a=>L.RELICS[a[0]]),list=all.filter(r=>sift===-1||(sift===-2?own.has(r.id)||kept.has(r.id):(L.HELPS[r.id]||[]).includes(sift)));
 $('paper').innerHTML=`<h2>The Great Scroll</h2><div style="text-align:center;color:#7a4a1c">${sift===-1?(n=>n<all.length?`${n} of ${all.length} relics unlocked`:`Every relic there is: ${all.length} of them`)(all.filter(r=>L.isOpen(book,r.id)).length):sift===-2?(list.length?'The ones you own':'You own nothing yet'):`Good for ${L.ICONS[sift].toLowerCase()}`}</div>`+[0,1,2,3,4,5,6,7,10,8,9].map(g=>{const l=list.filter(r=>r.g===g);return l.length?`<h3 style="--ink:${INKS[g]}">${g===9?'Special tiles':g===10?'Fused at the anvil':gname(g)}</h3>`+l.map(r=>{const mine=own.has(r.id),jar=kept.has(r.id),q=mine||jar||L.isOpen(book,r.id)?null:L.path(book,r.id);return `<div class="entry${mine||jar?' mine':''}${q?' shut':''}">${thumb(r.id)}<div><b>${r.n}</b> <span>${q?'· locked':r.of?r.of.map(q=>L.RELICS[q].n).join(' + '):teethT(r.p)}${mine?' · on your machine':jar?' · in storage':''}</span><br>${q?`${q.text}${q.need>1?`<u><i style="width:${Math.round(q.have/q.need*100)}%"></i><em>${fmt(q.have)} of ${fmt(q.need)}</em></u>`:''}`:r.d+(match(r.id)?`<br><span>Fuses with ${L.RELICS[match(r.id).other].n} into ${match(r.id).into}</span>`:'')}</div></div>`}).join(''):''}).join('');
 $('paper').scrollTop=0;$('scroll').style.display='flex';$('sift').style.gridTemplateRows='repeat(5,48px)'}
{let was=0;const rods=[...document.querySelectorAll('.rod i')];$('paper').addEventListener('scroll',()=>{const y=$('paper').scrollTop;rods.forEach((r,i)=>r.style.backgroundPositionY=(i?-y:y)*.6+'px');if(Math.abs(y-was)>150){was=y;sfx('paper',{v:.6})}},{passive:true})}
$('shut').onclick=()=>{$('scroll').style.display='none';if(view==='scroll')go('machine')};

// ---------- why a win paid what it did ----------
let lastRes=null;const noWin=()=>{$('win').textContent='';$('win').classList.remove('ask');lastRes=null},SHAPE={h:'Sideways',v:'Up and down',d:'Diagonal',block:'2x2 block',vee:'V shape',full:'Full board'},FROM={shape:'your line relics',ember:'fire',fell:'War Hammer',foe:'The Sirens',pact:'your deal'};
const fromT=l=>l.map(([id,x])=>`${FROM[id]||(L.RELICS[id]||{n:id}).n} ${xT(x)}`).join(', ');
function openWhy(){const r=lastRes;if(!r||busy)return;const steps=r.steps.filter(s=>s.wins.length);let html='';
 steps.forEach(s=>{if(steps.length>1&&s.label)html+=`<div class="all" style="color:#d9a066">${s.label}</div><b></b>`;const seen_=new Map();s.wins.forEach(w=>{const k=w.kind+w.icon+w.c.join();if(!seen_.has(k))seen_.set(k,[]);seen_.get(k).push(w)});
  let sum=0;seen_.forEach(l=>{const w=l[0],v=l.reduce((a,q)=>a+q.v,0);sum+=v;html+=`<img src="${tiles[w.icon].toDataURL()}" alt=""><div>${SHAPE[w.kind]}${'hvd'.includes(w.kind)?', '+w.len+' in a row':''}${l.length>1?`, goes off ${l.length} times`:''}${w.mix?', boots and bolts':''}${w.f.length?`<br><span style="color:#d9a066;font-size:18px">${fmt(w.base)} for the line, ${fromT(w.f)}</span>`:''}</div><b>${fmt(v)}</b>`});
  if(s.parts.length)html+=`<div class="all" style="color:#7dffa0">Then everything: ${fromT(s.parts)}</div><b>${fmt(sum*s.mult)}</b>`;html+='<hr>'});
 if(r.crown)html+=`<div class="all">Laurel Wreath, your best win yet: ${xT(r.crown)}</div><b></b>`;if(r.trib)html+=`<div class="all">Tribute tiles</div><b>+${fmt(r.trib)}</b>`;
 page('Where it came from',`<div id="sums">${html}<div class="all" style="font-size:24px">Total</div><b style="font-size:30px">${fmt(r.total+(r.trib||0))}</b></div>`,[['Close',shutPanel]])}
$('win').onclick=openWhy;
// tapping a special tile on the reels tells you what it does
const TILE_SAYS={repeat:()=>`Repeat: win with it and the line goes off ${L.has(S,'siren')?'2 more times':'again'}.`,golden:i=>`Golden: win with it and ${L.ICONS[i].toLowerCase()} pay${i<2?'':'s'} +${fmt(L.GROW[i]*(1+L.has(S,'fleece')))} for this run.`,carved:()=>`Carved: win with it and every line pays ${Math.round(L.CARVE*100)}% more for this run.`,tribute:i=>`Tribute: win with it and you get ${brief(L.SHARE[i]*L.debtOf(S))} coins.`,tooth:()=>'Win with it and the tooth is yours.',ember:()=>`Burning: win with it and everything pays +${L.EMBER*(1+L.has(S,'forge'))}x until your spins refill.`};
function tellTile(h){if(!h||!h.uv)return false;const y=Math.floor(((1-h.uv.y)*432-16)/100),k=y*5+h.object.userData.col,c=y>=0&&y<4?S.grid[k]:null;if(!c)return false;if(c.dog)say('Cerberus lies here. Nothing on this column pays.',4000);else if(c.i===L.MINO)say('The Minotaur pays nothing, but wins touching him pay 4x.',4000);else if(c.s&&TILE_SAYS[c.s])say(TILE_SAYS[c.s](c.i),4000);else if(S.lure&&S.lure[c.i])say(`${L.lureText(S,c.i)}. That was the deal.`,4000);else return false;sfx('ui');return true}

// ---------- HUD ----------
const pips=(n,of)=>'<span class="pips">'+Array.from({length:of},(_,i)=>`<i class="${i<n?'on':''}"></i>`).join('')+'</span>';
// what a spin has won but the reels have not shown yet
let unseen=null;const hide=r=>unseen={coins:r.total+(r.trib||0)-(r.leak||0)-(r.locked||0),teeth:r.teeth,spins:r.extra+(r.shield?1:0)};
// out of spins on the last round and short, but something you own could still save you
const stuck=()=>!S.dead&&S.round===L.rounds(S)&&S.spins===0&&S.coins+(S.chest||0)<L.debtOf(S)&&(L.canEat(S)||L.canPush(S)||L.canBet(S)),STUCK='Out of spins and short. Use a relic, or tap Done.';
const bountyPic=once(i=>{const c=document.createElement('canvas');c.width=c.height=48;c.getContext('2d').drawImage(tiles[i],0,0,48,48);return c.toDataURL()});
function hud(){if(!busy)webbed();const q=unseen||{coins:0,teeth:0,spins:0},coins=S.coins-q.coins,d=q.debt||L.debtOf(S),paid=coins>=d;document.body.classList.contains('duel')?marquee('His chair','One spin each'):marquee(brief(d),paid?'Pay up':'You owe');
 const owed=brief(d);$('hud').innerHTML=`<div id="debt" class="plate"><div class="lbl">Debt ${S.debt+1}${S.endless?'':' of 15'}</div><div class="big" style="font-size:calc(${Math.min(36,126/EMS(owed))|0}px*var(--debt,1))">${owed}</div><div class="bar${paid?' full':''}"><i style="width:${Math.max(0,Math.min(100,coins/d*100))}%"></i></div><div class="row"><i class="ic s coin" style="margin:0"></i><span>${brief(coins)}</span></div></div>
 <div id="stat" class="plate"><div class="row"><span><i class="ic s tooth"></i>Teeth</span><span>${S.teeth-q.teeth}</span></div><div class="row"><span>Round</span>${pips(S.round,L.rounds(S))}</div><div class="row"><span>Spins</span><span>${S.spins-q.spins}</span></div><div class="row"><span><i class="ic s luck"></i>Luck</span><span>${L.luckOf(S)}</span></div>${S.pact?`<div class="row"><span>Deal</span><span>${{double:'pays 2x',loan:'skulls 3x',storm:'skulls 2x',tired:'-1 spin',shut:'shop shut'}[S.pact]}</span></div>`:''}${S.bounty?`<div class="row"><span><img id="wanted" src="${bountyPic(S.bounty.i)}" alt="${L.ICONS[S.bounty.i]}">Hunt</span><span>${(q.hunt??S.bounty.n)<L.BOUNTY?(q.hunt??S.bounty.n)+' of '+L.BOUNTY:'done'}</span></div>`:''}</div>`;foeShow();
 const owl=L.canLook(S)||stuck();$('spin').disabled=!pullNow&&(busy||(view==='machine'&&S.spins<1&&!owl));$('spin').textContent=view==='oracle'&&chosen>=0?'Take':view!=='machine'?'Back':S.spins<1&&owl?'Done':'Spin';
 $('pick').style.display=S.offer&&view!=='oracle'&&!busy&&!S.dead?'':'none';
 $('look').style.display=L.canLook(S)&&view==='machine'&&!busy?'':'none';$('look').textContent=picking==='eyes'?'Cancel':'Owl Eyes';$('toss').style.display=S.offer&&view==='oracle'&&!busy&&!S.dead?'':'none';$('toss').textContent=`New shards: ${L.tossPrice(S)} teeth`;$('toss').disabled=!L.canToss(S);
 $('stare').style.display=L.canFreeze(S)&&view==='machine'&&!busy?'':'none';$('stare').textContent=picking==='stone'?'Cancel':'Medusa';
 $('cut').style.display=L.canCut(S)&&view==='machine'&&!busy?'':'none';
 const last=S.spins<1&&S.coins>=d;$('dice').style.display=L.canBet(S)&&!last&&view==='machine'&&!busy?'':'none';$('seed').style.display=L.canEat(S)&&S.spins<1&&!last&&view==='machine'&&!busy?'':'none';$('push').style.display=L.canPush(S)&&stuck()&&view==='machine'&&!busy?'':'none';
 $('hunt').style.display=L.canHunt(S)&&view==='machine'&&!busy?'':'none';
 const t=L.teethFor(S);$('pay').textContent=`Pay Hades: +${t.teeth} teeth`;$('pay').style.display=paid&&L.canPay(S)&&view!=='oracle'?'':'none';$('pay').disabled=busy;if(!busy){moonPhase();drumShow();pearlShow();dogsShow()}}
let sayT;const say=(t,ms=2600)=>{$('msg').textContent=t;clearTimeout(sayT);if(t)sayT=setTimeout(()=>{$('msg').textContent=''},ms)};
// the daily run has a place of its own, so it never wipes the run you have going
const slot=()=>S.daily?'hades-day':'hades-run';
function save(){store.set(slot(),S.dead?null:S);if(!S.typed)store.set('hades-best',Math.max(store.get('hades-best')||0,S.debt))}
// ---------- Hades talks: a line now and then, with a growl under it ----------
const TALK={first:['Sit. You owe me.'],start:['Back already?','Another one. They never learn.','I kept your seat warm.','You again. Good.'],throne:['You sat in my chair once. Do not get used to it.'],
 tight:['Cutting it close. I like that.','One more spin and my hand was round your throat.','I had already made room for you down there.'],early:['So soon? I was comfortable.','In a hurry, are we.','Quick. I should have asked for more.'],paid:['It counts. This time.','Every coin of it. Pity.','Fine. Next.'],
 beat:["They don't make monsters like they used to.",'I will send a worse one.'],lost:['Thank you for the donation.','It was never yours.','That was generous of you.'],won:['Take it. I will have it back.','Hm. Enjoy the weight of it.'],
 pile:["That's a lot to leave lying around.",'All that gold. I can smell it from here.'],dry:['It does that.','Hungry thing, that machine.','Keep feeding it.'],last:['One left. Make it a good one.','I am warming up my hand.','Last one. Take your time.'],
 big:['Careful. I notice things like that.','Who taught you that?','Do that again. I dare you.'],feed:['Chewy.','I have had better.','More.'],curse:['That one always finds its way back to me.','Good choice. For me.'],
 seed:['She ate six of those. She never left.'],push:['Later, then. It will cost you.'],phoenix:['Once.'],final:['This one I play myself.'],fuse:['I felt that from here.','Two gods in one. They would hate that.'],idle:['I have forever. You do not.','Take your time. I took everybody else\'s.']},
 ASKS=[['Come closer. I have an offer.'],['You said no last time. Try this one.','We did well last time. Again?'],['Third time. I am being generous.','You know how this works by now.'],['Last offer. I will not ask again.','One more, for old times.']],YES=['A pleasure.','Done. No take-backs.','Good. You are easy to like.'],NO=['Your loss.','No again. Stubborn.','Nobody tells me no three times.','Fine. Then we settle it at the end. You and me.'];
const lastSaid={};let hushed=0,voiceT,dry=0,talks=store.get('hades-talk')!==false;
function speak(text,v=.36,always){if(!talks&&!always)return;const b=$('voice');b.innerHTML=text.split(' ').map((w,i)=>`<i style="animation-delay:${i*85}ms">${w}</i>`).join(' ');b.classList.add('on');sfx('growl',{v,rate:rand(.86,1.04),pan:view==='window'?0:-.45});clearTimeout(voiceT);voiceT=setTimeout(()=>b.classList.remove('on'),2100+text.length*55);hushed=performance.now()+24000}
// chance: how often he bothers. He never talks twice within 24 seconds unless it matters, and never says the same thing twice in a row
function mutter(key,chance=1,matters){const l=TALK[key];if(Math.random()>chance||!matters&&performance.now()<hushed)return;const o=l.filter(t=>t!==lastSaid[key]);speak(lastSaid[key]=(o.length?o:l)[Math.random()*(o.length||l.length)|0])}
// what he thinks of a spin
function remark(res,held){const d=L.debtOf(S);dry=res.total||res.trib?0:dry+1;if(S.round===L.rounds(S)&&S.spins===1&&S.coins<d)return mutter('last',.8,true);if(res.total>d*.8&&held<d)return mutter('big',.7);if(dry===4)return mutter('dry',.6);if(S.coins>d*2.5&&S.debt>=L.SAFE)mutter('pile',.25)}
let touched=0;addEventListener('pointerdown',()=>touched=performance.now(),true);setInterval(()=>{if(touched&&performance.now()-touched>55000&&!busy&&!S.dead&&view==='machine'&&up('title','none')&&!up('panel','flex')){touched=0;mutter('idle')}},2000);

// ---------- deals ----------
// after debts 4, 7, 10 and 13 he leans out with his hand open. busy stays on, so nothing else can be tapped
let dealing=false;
const DONE={gold:()=>{sfx('pour3');spill(40,1)},teeth:()=>{sfx('teeth');sfx('teeth',{when:.2,rate:1.1})},slot:()=>{sfx('slot');sfx('curse',{when:.35})},double:()=>sfx('crown'),loan:()=>{sfx('pour3');spill(30,.8)},bless:()=>sfx('chisel'),bite:()=>{sfx('teeth');sfx('teeth',{when:.15,rate:1.1});sfx('teeth',{when:.32,rate:.93})}},
 NOW={gold:b=>`Your coins are doubled. No teeth left.`,teeth:()=>`10 teeth. You owe ${fmt(L.debtOf(S))} now.`,slot:b=>`One more slot, with ${L.RELICS[b.r].n} in it.`,double:()=>'Everything pays double. Your spins refill one time less.',loan:()=>'Half of it is yours. Watch out for the skulls.',bless:()=>'Every symbol is worth 50% more. No Oracle for 2 debts.',bite:()=>`${S.teeth} teeth. Not a coin left.`};
async function bargain(){
 const n=Math.min(3,S.taken+S.refused),line=ASKS[n][S.taken&&ASKS[n][1]?1:0],[get,pay]=L.bidText(S),bid=S.bid,more=L.lured(bid.id);busy=dealing=true;go('window');look.yaw=-.24;document.body.classList.add('dealing');hud();await wait(650);
 sfx('growl',{v:.7,rate:.9});sfx('arm',{when:.25,pan:-.2});await armTo(POSE.offer,1150,.10,.05);
 const yes=await new Promise(ok=>card(`<div class="says">“${line}”</div><div class="terms">${bid.r?thumb(bid.r):more<0?'':`<img class="sym" alt="" src="${SPRITES['s'+more].src}">`}<small>You get</small><div>${get}</div><small class="bad">It costs you</small><div>${pay}</div></div>`,[['Shake on it',()=>ok(true)],['No',()=>ok(false)]]));
 $('card').style.display='none';
 if(yes){L.shake(S);save();sfx('fist');buzz([30,40,90]);const c=POSE.clasp;await armTo(c,170);shake=.5;for(let k=0;k<3;k++){const d=k%2?-.035:.045;await armTo({...c,w:c.w.clone().add(V3(0,d,0))},130);if(!k)sfx('choke',{v:.25,rate:1.3})}await armTo(c,120);
  if(more<0){DONE[bid.id]();say(NOW[bid.id](bid),4200)}else{sfx('omen');sfx(['step','teeth','hoot','lock','stone','pour2','zap','teeth'][more],{when:.3});say(`${L.lureText(S,more)} now.`,4200)}speak(YES[Math.random()*3|0]);dressShop();dressMachine();webbed();paint(S.grid);unseen=null;hud();await wait(500);await armTo(POSE.rest,760,.10,.04)}
 else{L.refuse(S);save();speak(NO[Math.min(3,Math.max(0,S.refused-1))],.55);await wait(350);sfx('arm',{pan:-.4,rate:.85});await armTo(POSE.rest,1250,.06,.02);if(S.refused>3&&!S.taken)await wait(900)}
 await wait(yes?1300:500);look.yaw=0;dealing=false;document.body.classList.remove('dealing')}
// after paying: the offer first, then the Oracle, if she still talks to you
async function onward(blind){if(S.bid)await bargain();busy=false;hud();if(S.offer)return visit('oracle');go('machine');if(blind)say('The Oracle gives you nothing this time. That was the deal.',4200)}
// ---------- trouble ----------
// Athena: the word on the pillar you save
const savedM=once(()=>new THREE.SpriteMaterial({map:canvas(256,80,g=>{g.fillStyle='#1a100a';g.strokeStyle='#ffd35c';g.lineWidth=5;g.beginPath();g.rect(4,6,248,68);g.fill();g.stroke();LETTER(g,'Saved',128,41,50,'#ffd35c',{thick:.03})}),fog:false}));
// the painted plate beside your debt: who comes next, or who is on you right now
// on the last river nobody tells you
let dish='';const nobody=once(()=>{const c=document.createElement('canvas'),g=c.getContext('2d');c.width=c.height=220;const e=g.createRadialGradient(110,96,10,110,110,112);e.addColorStop(0,'#3a3350');e.addColorStop(1,'#0c0912');g.fillStyle=e;g.fillRect(0,0,220,220);g.strokeStyle='#8f7fc055';g.lineWidth=5;for(let k=0;k<5;k++){g.beginPath();for(let x=0;x<=220;x+=10)g.lineTo(x,40+k*36+9*Math.sin(x/24+k*1.7));g.stroke()}LETTER(g,'?',110,150,128,'#d8ccff',{thick:.03});return c.toDataURL()}),veiled=()=>S.river>4&&!L.foe(S),foePic=id=>{if(id==='?')return nobody(0);const o=SPRITES['foe_'+id];return o.src||o},who=id=>id==='?'?'Somebody':L.foeName(id),shortName=id=>L.foeName(id).replace('The ','');
function foeShow(){const f=S.foe&&veiled()?{id:'?'}:S.foe,b=$('foe');if(!f||S.dead){b.style.display='none';return}const on=!!L.foe(S);if(dish!==f.id){dish=f.id;b.firstChild.style.backgroundImage=`url(${foePic(f.id)})`}b.style.display='';b.classList.toggle('on',on);const s=on?S.naps?'Zzz '+S.naps:shortName(f.id):'Debt '+(L.whenFoe(S)+1);if(b.lastChild.textContent!==s)b.lastChild.textContent=s;b.setAttribute('aria-label',who(f.id))}
const prize=()=>L.lootOf(S),extraT=n=>n+(n===1?' extra tooth':' extra teeth'),foeMore=()=>S.foe.id==='hypnos'&&L.foe(S)?S.naps?`<br>They wake in ${S.naps} spin${S.naps>1?'s':''}.`:'<br>They are awake until your spins refill.':'';
const swapFoe=again=>L.foe(S)||S.foe.id==='hades'||veiled()?[]:[[`Somebody else: ${teethT(L.awayPrice(S))}`,()=>{if(!L.sendAway(S))return;sfx('teeth');sfx('trouble',{when:.25,v:.7});save();hud();again()},!L.canAway(S)]];
const foeWhat=()=>veiled()?'Somebody is coming, but Lethe keeps the name to herself':L.foeText(S);
function foeCard(){const f=veiled()?{id:'?'}:S.foe,on=!!L.foe(S);card(`<img class="dish" src="${foePic(f.id)}" alt=""><h2 style="--god:#ff9a5c">${who(f.id)}</h2><small>${on?'Here until you pay':'Comes on debt '+(L.whenFoe(S)+1)}</small><div>${foeWhat()}.${foeMore()}</div><small>Pay that debt and you get ${extraT(prize())}</small>`,swapFoe(foeCard))}
$('foe').onclick=()=>{if(!busy){audio();foeCard()}};
// a whole page for when somebody is beaten, and for when the next one walks in
const foeNews=beat=>new Promise(done=>{const shut=()=>{shutPanel();done()},show=()=>{const f=veiled()?{id:'?'}:S.foe,on=!!L.foe(S);if(on){sfx('trouble');if(f.id==='cerberus')sfx('howl',{when:.6});buzz([40,60,120])}
  page(beat?`${L.foeName(beat)}: beaten. +${teethT(prize())}`:'',`<div id="come"><img class="dish${on?' hit':''}" src="${foePic(f.id)}" alt=""><div><small>${on?'Hades sends somebody':'Next, on debt '+(L.whenFoe(S)+1)}</small><h2>${who(f.id)}</h2><div>${foeWhat()}.</div>${on?`<small>Pay this debt and you get ${extraT(prize())}</small>`:''}</div></div>`,[[on?'Bring it on':'Fine',shut],...swapFoe(show)])};show()});
// Hypnos: letters drift up from the relics while they sleep
const zees=[0,1,2,3,4].map(i=>{const o=new THREE.Sprite(new THREE.SpriteMaterial({transparent:true,depthWrite:false,fog:false,opacity:0}));o.visible=false;mc.add(o);return o});let zeeT=null;
function snoring(n){const on=S.naps>0&&!busy&&trinkets.length>0&&L.foe(S)==='hypnos';if(!on&&!zees[0].visible)return;if(!zeeT){zeeT=canvas(64,64,g=>{g.shadowColor='#000';g.shadowBlur=6;LETTER(g,'Z',32,50,52,'#d8ccff',{thick:.06})});zees.forEach(o=>o.material.map=zeeT)}
 zees.forEach((o,i)=>{o.visible=on;if(!on)return;const u=(n/2600+i/5)%1,q=trinkets[(i*3+Math.floor(n/2600+i/5))%trinkets.length].position;o.position.set(q.x+.05+.05*Math.sin(u*7+i),q.y+.08+u*.30,q.z+.12);o.scale.setScalar(.10+.15*u);o.material.opacity=Math.min(1,Math.sin(Math.PI*u)*1.6)})}
// ---------- unlocks ----------
const toasts=[];let toasting=false;
async function toastNext(){if(toasting||!toasts.length)return;toasting=true;const q=toasts.shift(),b=$('toast');b.innerHTML=q;b.classList.add('on');sfx('unlock');buzz([15,60,30]);await Promise.race([wait(4600),new Promise(r=>b.onclick=r)]);b.classList.remove('on');await wait(320);toasting=false;toastNext()}
// something happened that may unlock a relic or a god
function teach(what,x){const u=L.learn(book,S,what,x);store.set('hades-book',book);if(!u.relics.length&&!u.gods.length)return;S.locked=S.locked.filter(id=>!L.isOpen(book,id));S.news=[...(S.news||[]),...u.relics];if(!S.dead)store.set(slot(),S);
 if(u.relics.length)toasts.push(`<div>${u.relics.slice(0,3).map(thumb).join('')}</div><span><small>Unlocked for the shop</small>${u.relics.slice(0,u.relics.length>3?2:3).map(id=>L.RELICS[id].n).join(', ')}${u.relics.length>3?` and ${u.relics.length-2} more`:''}</span>`);u.gods.forEach(g=>toasts.push(`<div><img src="${bountyPic(g)}" alt=""></div><span><small>New starting god</small>${L.GODS[g].n}</span>`));toastNext()}
// ---------- the five rivers ----------
const INRIVER=['#c9a468','#8fb0d8','#9fa8c4','#58cfe0','#ff7a30','#c8b4f4'],riverTop=()=>Math.min(5,Math.max(book.n.river||0,won()?1:0));
const riverPic=once(n=>{const c=document.createElement('canvas'),g=c.getContext('2d');c.width=c.height=96;const e=g.createLinearGradient(0,0,0,96);e.addColorStop(0,'#2a211c');e.addColorStop(1,'#0d0908');g.fillStyle=e;g.fillRect(0,0,96,96);g.lineCap='round';g.strokeStyle=INRIVER[n];g.lineWidth=7;
 if(!n){g.beginPath();g.moveTo(16,66);g.lineTo(80,66);g.stroke();g.lineWidth=4;g.globalAlpha=.6;[[24,54,20],[52,50,22],[36,40,18]].forEach(([x,y,w])=>{g.beginPath();g.moveTo(x,y);g.lineTo(x+w,y);g.stroke()});return c.toDataURL()}
 for(let k=0;k<3;k++){g.globalAlpha=1-k*.22;g.beginPath();for(let x=12;x<=84;x+=3){const y=30+k*21+(n===4?-Math.abs(Math.sin((x+k*9)/11))*14+5:n===3?((x/12|0)%2?-5:5):Math.sin((x+k*13)/9.2)*6);x===12?g.moveTo(x,y):g.lineTo(x,y)}g.stroke()}return c.toDataURL()});
function pickRiver(then,back){const top_=riverTop();if(!top_)return then(0);let k=Math.min(top_,Math.max(0,store.get('hades-river')|0));
 const show=()=>{const p=page('How deep do you go?','<div id="gods" class="rivers"><nav></nav><article></article></div>',[],true),nav=p.querySelector('nav'),art=p.querySelector('article');
  [0,1,2,3,4,5].forEach(n=>{const b=press('',()=>{k=n;show()}),s=document.createElement('span'),im=document.createElement('img');im.src=riverPic(n);im.alt='';s.textContent=n?L.RIVERS[n-1][0]:'Dry land';b.append(im,s);b.className=(n===k?'on ':'')+(n>top_?'shut':'');nav.appendChild(b)});
  const open_=k<=top_,rules=L.RIVERS.slice(0,k);art.innerHTML=`<h2 style="color:${INRIVER[k]}">${k?rules[k-1][0]:'Dry land'}</h2>`+(!open_?`<p>Still closed. Reach Elysium on ${L.RIVERS[k-2][0]} to open it.</p>`:!k?'<p>The game as you know it, nothing extra.</p>':'')+(k?`<ul>${rules.map(([n,t],i)=>`<li${i===k-1?' class="new"':''}>${t}</li>`).join('')}</ul>`:'')+(open_&&k&&k<5&&k===top_?`<p class="quiet">Reach Elysium on it and ${L.RIVERS[k][0]} opens.</p>`:k===5&&open_?'<p class="quiet">Hardly anybody crosses this one.</p>':'');
  const d=document.createElement('div');d.className='many';d.append(press('Start',()=>{store.set('hades-river',k);then(k)},!open_),press('Back',back));art.appendChild(d)};show()}
const newRun=seed=>pickGod(g=>pickRiver(r=>start(null,seed||null,g,r),()=>newRun(seed)));
// ---------- the daily run: one seed and one god a day, the same for everybody, one try ----------
const dayOf=d=>[d.getFullYear(),d.getMonth()+1,d.getDate()].map(n=>String(n).padStart(2,'0')).join('-'),today=()=>dayOf(new Date()),dayBefore=day=>{const d=new Date(day+'T12:00');d.setDate(d.getDate()-1);return dayOf(d)},dayName=day=>new Date(day+'T12:00').toLocaleDateString('en-GB',{day:'numeric',month:'long',year:'numeric'}),daysT=n=>n+(n===1?' day':' days');
// what goes in the record when the daily run is over
function closeDay(how){const q=store.get('hades-daily');if(!S.daily||!q||q.day!==S.daily)return;store.set('hades-daily',{...q,debts:Math.min(15,S.debt),big:S.big||0,done:true,won:!!how,sat:how==='throne'})}
const dayLine=q=>q.sat?'took the throne':q.won?'reached Elysium':`${q.debts} of 15 debts`,dayText=q=>`Elysium or Bust, ${dayName(q.day)}\n${Array.from({length:15},(_,i)=>i<q.debts?'🟨':i===q.debts?'🟥':'⬛').join('')}\n${dayLine(q)[0].toUpperCase()+dayLine(q).slice(1)} with ${L.GODS[q.god].n}\nBiggest win: ${brief(q.big)}\nStreak: ${daysT(q.streak)}`,
 dayCard=q=>`<div class="days">${Array.from({length:15},(_,i)=>`<i class="${i<q.debts?'on':i===q.debts?'bust':''}"></i>`).join('')}</div><div>${dayLine(q)[0].toUpperCase()+dayLine(q).slice(1)} with ${L.GODS[q.god].n}. Streak: ${daysT(q.streak)}</div>`;
// some phones do not let a page reach the clipboard, so there is a second way, and a third: you copy it by hand
async function copyDay(b){const text=dayText(store.get('hades-daily'));let ok=false;try{await navigator.clipboard.writeText(text);ok=true}catch(e){}if(!ok){const t=document.createElement('textarea');t.id='copy';t.value=text;t.readOnly=true;b.parentNode.before(t);t.focus();t.select();t.setSelectionRange(0,999);try{ok=document.execCommand('copy')}catch(e){}if(ok)t.remove()}b.textContent=ok?'Copied':'Copy it from the box';sfx('ui')}
const copyKnob=['Copy result',e=>copyDay(e.currentTarget)];
function openDaily(){const day=today(),run=store.get('hades-day'),q=store.get('hades-daily'),d=L.daily(day),r=L.RELICS[L.PATRON[d.god][0][0]];if(run&&run.daily===day&&!(q&&q.day===day&&q.done))return start(run);
 if(q&&q.day===day)return page('Daily run',dayCard(q)+'<div class="quiet">The next one is tomorrow.</div>',[copyKnob,['Close',shutPanel]]);
 const go_=()=>{store.set('hades-daily',{day,god:d.god,streak:q&&q.day===dayBefore(day)?q.streak+1:1,debts:0,big:0,done:false});start(null,null,-1,0,day)};
 page('Daily run',`<div style="max-width:600px">Everybody gets the same run today: same seed, same god, every relic unlocked. You get one try. It does not count for your best and unlocks nothing.</div><div class="gift">${thumb(r.id)}<div><b>${L.GODS[d.god].n}</b><br>${r.n}: ${r.t}</div></div><div class="quiet">${L.PATRON[d.god][1]}${q&&q.day===dayBefore(day)?`. Streak: ${daysT(q.streak)}`:''}</div>`,[['Start',go_],...(run?[['Finish the last one',()=>start(run)]]:[]),['Back',shutPanel]])}
// ---------- who you start with ----------
function pickGod(then){let k=store.get('hades-god');if(typeof k!=='number'||k<0||!L.godOpen(book,k))k=-1;
 const show=()=>{const open_=k<0||L.godOpen(book,k),p=page('Who do you pray to?','<div id="gods"><nav></nav><article></article></div>',[],true),nav=p.querySelector('nav'),art=p.querySelector('article');
  [0,1,2,3,4,5,6,7,-1].forEach(g=>{const b=press('',()=>{k=g;show()}),s=document.createElement('span');if(g>=0){const im=pic(g);b.appendChild(im);if(!L.godOpen(book,g))b.classList.add('shut')}else{const i=document.createElement('i');i.className='ic tooth';b.appendChild(i)}s.textContent=g<0?'Nobody':L.GODS[g].n;b.appendChild(s);if(g===k)b.classList.add('on');if(g>=0&&book.n['win'+g])b.classList.add('won');nav.appendChild(b)});
  if(k<0)art.innerHTML='<h2>Nobody</h2><p>No relic and no help, but you start with 4 teeth.</p>';
  else if(!open_)art.innerHTML=`<h2 style="color:${gcol(k)}">${L.GODS[k].n}</h2><p>Not listening yet.</p><p>${L.godPath(k)}.${k<7?` Your best so far: ${Math.min(3,book.n['god'+k]||0)}.`:''}</p>`;
  else{const r=L.RELICS[L.PATRON[k][0][0]];art.innerHTML=`<h2 style="color:${gcol(k)}">${L.GODS[k].n}</h2><div class="gift">${thumb(r.id)}<div><b>${r.n}</b><br>${r.t}</div></div><p class="perk">${L.PATRON[k][1]}.</p><p class="quiet">You start with 2 teeth instead of 4. ${L.GODS[k].n} shows up in the shop more often.${book.n['win'+k]?` You have reached Elysium with them${book.n['win'+k]>1?`, on ${L.RIVERS[book.n['win'+k]-2][0]}`:''}.`:''}</p>`}
  const d=document.createElement('div');d.className='many';d.append(press(riverTop()?'Next':'Start',()=>{store.set('hades-god',k);then(k)},!open_),press('Back',()=>{shutPanel();if(up('black','flex'))$('black').style.zIndex=''}));art.appendChild(d)};show()}
// the whole amounts, for when 1.24M is not good enough
$('hud').onclick=e=>{if(e.target.closest('#debt'))say(`You owe ${fmt(L.debtOf(S))}. You have ${fmt(S.coins-(unseen?unseen.coins:0))}.`,4500)};

// ---------- tapping fingers when you're in trouble ----------
let nextTap=0,tapStep=0,shake=0;
function tapping(n){const d=L.debtOf(S);if(busy||S.dead||S.round!==L.rounds(S)||S.spins>2||S.coins>=d){return}
 if(n>nextTap){sfx('tap',{pan:-.6,v:view==='window'?1:.45});tapStep++;if(view==='window'&&tapAt<0){tapAt=n;armLive(true)}const short=1-S.coins/d;nextTap=n+(tapStep%4===0?900-short*600:240-short*130)}}

// ---------- spinning ----------
// every column is a strip: the symbols you had drop out, a few roll past, and the four you get land last with a small bump.
// first: when the first column lands, gap: how long until the next one, both in ms at full speed
// pass: columns in which a burning skull goes by and does nothing
async function roll(grid,cols,first,gap,land,beat,pass){hot=null;{const was=painted[0];cols=cols.filter(c=>!(grid[c].dog&&was[c].dog));if(!cols.length)return paint(grid)}
 const k=tempo,old=painted[0],falls={},t0=performance.now(),last=(first+gap*(cols.length-1))/k;let still=0,t=0;
 cols.forEach((c,i)=>{const ms=(first+gap*i)/k,rows=Math.max(4,Math.round(ms*k*.009)),four=g=>[0,1,2,3].map(y=>g[y*5+c].dog?{...g[y*5+c],dog:y+1}:g[y*5+c]),f=falls[c]={ms,rows,left:rows,strip:[...four(grid),...Array.from({length:rows-4},()=>L.filler(S)),...four(old)]};if(pass&&pass.includes(c)&&rows>4)f.strip[4+((rows-4)/2|0)]=BURNING});
 for(;;){for(const c in falls){const f=falls[c];f.left=t<f.ms?f.rows*(1-t/f.ms):-.06*Math.sin(Math.min(1,(t-f.ms)/130)*Math.PI)}
  while(still<cols.length&&t>=falls[cols[still]].ms)land(cols[still++]);
  if(beat)beat(t*k);if(t>last+130)break;paint(grid,null,falls);await frame();t=performance.now()-t0}
 paint(grid)}
const whirr=v=>SOUND.loop('reel',v,.4+.6*tempo);
async function animate(res,pass){
 const first=res.steps[0];if(res.slept)say('Your relics are asleep.',1800);lever.userData.t=performance.now();sfx('lever',{pan:.35});buzz(18);if(trinkets.some(t=>t.ball))sfx('roll',{when:.2});const run=whirr(),pre=res.pre||[],plain=!res.candle&&!res.slaps.length,base=pre[0]||first,turned=new Set(pre.flatMap(p=>p.to.map(q=>q[0])));webs=res.hung||[];links=new Map((res.chained||[]).map(k=>[k,links.get(k)||0]));bud=res.bloom>=0?res.bloom:-1;just=[];const deer=res.hind?hindRun():null;
 // each reel lands with its own thud, and rings if it just finished a winning line
 const land=c=>{sfx('stop'+(c+1),{pan:-.5+c*.25});buzz(8);if(plain&&first.wins.some(w=>Math.max(...w.c.map(k=>k%5))===c&&!w.c.some(k=>turned.has(k))))sfx('hot',{rate:Math.pow(2,(c-2)/6),pan:-.5+c*.25});};
 await roll((res.candle||res.slaps[0]||base).grid,[0,1,2,3,4],510,115,land,null,pass);run.stop(.09);if(pass)sfx('dread',{v:.6});
 if(res.bloom>=0)await bloomUp(res.bloom,(res.candle||res.slaps[0]||base).grid);
 if(res.candle)await candleBurn(res.candle,(res.slaps[0]||base).grid);
 for(let i=0;i<res.slaps.length;i++)await krakenSlap(res.slaps[i],(res.slaps[i+1]||base).grid);
 for(let i=0;i<pre.length;i++)await PRE[pre[i].kind](pre[i],(pre[i+1]||first).grid);
 if(deer)await deer;
 if(first.wins.length||res.steps.some(s=>s.wins.length)){if(res.gears){sfx('gears');say('The gears catch: every line goes off twice.',3000);await pace(420/tempo)}else if(res.first){sfx('blood');say('First Blood: every line goes off twice.',3000);await pace(320/tempo)}}
 await animateWins(res);
 if(res.grew){sfx('star');say(`The star grows: everything pays ${xT(1+(1+L.STARRY*S.star)*L.has(S,'star'))}.`,3400)}
 if(res.brewed>0){sfx('drip',{v:1.4});sfx('drip',{when:.16,rate:1.25,v:1.4});say(`The krater fills: every line pays +${Math.round(S.brew*100)}% now.`,3400)}
 if(res.steam){sfx('steam');say('The engine picks up speed: every symbol is worth more.',3400)}
 if(res.ixion){sfx('wheel',{when:res.steam?.6:0});say(res.steam?'Engine and wheel both speed up: symbols and lines pay more.':'The wheel spins faster: every line pays more.',3400)}
 if(res.pearl){sfx('pearl');sfx('tooth',{when:.5});say('The pearl drops: +1 tooth.')}
 if(res.shield){sfx('aegis');say('Aegis: that spin is free.')}
 if(res.leak){sfx('bite');say(`The box bites: -${fmt(res.leak)} coins.`)}
 if(res.locked){sfx('lock');say(`The Sunken Chest locks away ${fmt(res.locked)}.`)}
 if(!res.total&&!res.shield&&!res.pearl&&S.snare&&L.has(S,'snare')){sfx('snare');say(`The snare tightens: your next win pays ${1+S.snare*L.has(S,'snare')}x.`)}
 if(res.stung){if(unseen)unseen.debt=0;hud();sfx('furies');shake=Math.max(shake,.3);say(`The Furies: you owe ${fmt(L.debtOf(S))} now.`,3200)}if(res.slept&&!S.naps){sfx('pearl',{v:.7});say('Your relics wake up.')}
 await forkEnd(res);webs=[];webbed();if(webs.length&&!res.hush){sfx('web');paint(S.grid)}}
// Golden Hind: she leaps clean across the machine while the reels turn
const doe=M(plane(1.25,1.25),basic({map:canvas(420,420,g=>g.drawImage(SPRITES.deer,0,0,420,420)),transparent:true,depthWrite:false}),0,1.36,.62,mc),doeGlow=halo(1.7,0xffc040,.42);doe.visible=false;doe.castShadow=false;doe.userData.live=true;doe.add(doeGlow);doeGlow.position.z=-.03;
async function hindRun(){const t0=performance.now(),ms=1350/tempo;say('The Golden Hind! Free spin, pays 2x.',3200);sfx('hind');buzz([15,90,15,90,15]);doe.visible=true;let k=0;
 while(k<1){k=Math.min(1,(performance.now()-t0)/ms);const b=k*3%1,up=k<1?Math.sin(Math.PI*b):0;doe.position.set(-2.1+4.2*k,1.18+.36*up,.62);doe.rotation.z=.30*Math.cos(Math.PI*b);await frame()}doe.visible=false}
// Storm Cloud: lightning runs along a whole row and leaves one symbol behind
async function stormRow(k,after){const g=gridT.userData.g,y=k.row*100+50;say('The Storm Cloud breaks!');sfx('thunder');buzz([50,40,40]);shake=1;
 for(let f=0;f<7;f++){paint(f<3?k.grid:after);g.save();g.beginPath();g.rect(0,0,500,400);g.clip();g.fillStyle=f%2?'rgba(255,255,220,.10)':calmer?'rgba(255,255,220,.14)':'rgba(255,255,220,.55)';g.fillRect(0,y-50,500,100);if(f<5)for(let i=0;i<5;i++)if((i+f)%2)zap(i*100+50+rand(-20,20),-10,i*100+50,y,5);g.restore();zap(-10,y+rand(-14,14),510,y+rand(-14,14),9-f);await wait(62/Math.sqrt(tempo))}
 paint(after);await wait(140/tempo)}
// Theatre Mask: one tile turns round and is somebody else
async function dressUp(k,after){const g=gridT.userData.g,[c,,i]=k.to[0],x=c%5*100,y=(c/5|0)*100,t0=performance.now(),ms=330/tempo;sfx('mask',{pan:(c%5-2)*.25});for(;;){const u=Math.min(1,(performance.now()-t0)/ms),w=Math.abs(Math.cos(u*Math.PI))*100;paint(k.grid);g.save();g.fillStyle='#17100b';g.fillRect(x,y,100,100);g.drawImage(u<.5?tiles[k.grid[c].i]:tiles[i],x+50-w/2,y,w,100);g.strokeStyle='#c45cff';g.lineWidth=7;g.globalAlpha=Math.sin(Math.PI*u)*.9+.1;g.strokeRect(x+4,y+4,92,92);g.restore();gridT.needsUpdate=true;if(u===1)break;await frame()}
 paint(after)}
// Thyrsus: a vine grows out of the line and takes the next tile
async function vineGrow(k,after){const g=gridT.userData.g,[c,f,i]=k.to[0],a=f>=0?[f%5*100+50,(f/5|0)*100+50]:[c%5*100+50,440],b=[c%5*100+50,(c/5|0)*100+50],dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy)||1,nx=-dy/l,ny=dx/l,p=(t,s)=>{const o=Math.sin(t*7+s*2.4)*15*Math.sin(Math.PI*Math.min(1,t*.9+.1));return[a[0]+dx*t+nx*o,a[1]+dy*t+ny*o]},t0=performance.now(),ms=420/tempo;sfx('vine',{pan:(c%5-2)*.25});
 for(;;){const u=Math.min(1,(performance.now()-t0)/ms),e=1-(1-u)*(1-u);paint(k.grid);g.save();g.beginPath();g.rect(0,0,500,400);g.clip();if(u>.55){g.globalAlpha=(u-.55)/.45;g.drawImage(tiles[i],b[0]-50,b[1]-50,100,100);g.globalAlpha=1}g.lineCap='round';
  for(const s of[0,1]){for(const[col,w]of[['rgba(8,20,4,.75)',11],['#4f9a34',6.5],['#9be06a',2]]){g.strokeStyle=col;g.lineWidth=w*(1-s*.3);g.beginPath();for(let q=0;q<=14;q++){const z=p(q/14*e,s);q?g.lineTo(...z):g.moveTo(...z)}g.stroke()}
   for(let q=1;q<6;q++){const t=q/6;if(t>e)break;const z=p(t,s),r=Math.min(1,(e-t)*5)*13,d=(q+s)%2?1:-1;g.save();g.translate(...z);g.rotate(Math.atan2(dy,dx)+d*1.1);g.fillStyle=q%2?'#5fae3e':'#3f8a30';g.strokeStyle='rgba(8,20,4,.7)';g.lineWidth=1.6;g.beginPath();g.moveTo(0,0);g.quadraticCurveTo(r*.7,-r*.75,r*1.7,0);g.quadraticCurveTo(r*.7,r*.75,0,0);g.fill();g.stroke();g.restore()}}
  g.globalAlpha=u;g.strokeStyle='#8be05a';g.lineWidth=7;g.strokeRect(b[0]-46,b[1]-46,92,92);g.restore();gridT.needsUpdate=true;if(u===1)break;await frame()}
 await wait(90/tempo);paint(after)}
// Nepenthe: the line you won with nods off and wakes up as your best symbol
async function dream(k,after){const g=gridT.userData.g,t0=performance.now(),ms=520/tempo;say('Nepenthe: forget those, have these.',2600);sfx('mask',{rate:.8});for(;;){const u=Math.min(1,(performance.now()-t0)/ms),w=Math.abs(Math.cos(u*Math.PI))*100;paint(k.grid);g.save();for(const[c,,i]of k.to){const x=c%5*100,y=(c/5|0)*100;g.fillStyle='#17100b';g.fillRect(x,y,100,100);g.drawImage(tiles[u<.5?k.grid[c].i:i],x+50-w/2,y,w,100);g.strokeStyle='#ff4a3a';g.lineWidth=7;g.globalAlpha=Math.sin(Math.PI*u)*.9+.1;g.strokeRect(x+4,y+4,92,92);g.globalAlpha=1}g.restore();gridT.needsUpdate=true;if(u===1)break;await frame()}paint(after)}
const PRE={luck:(k,a)=>luckTurn(k,a),storm:stormRow,mask:dressUp,vine:vineGrow,whip:lash};
// War Hammer: the winning tiles are smashed to bits and whatever is above them drops into the gap
async function hammerFall(before,step){const g=gridT.userData.g,gone=new Set(step.smash),bits_=step.smash.flatMap(k=>[0,1,2,3,4,5].map(j=>({k,i:before[k].i,sx:j%3*33.3,sy:(j/3|0)*50,vx:(j%3-1)*150+rand(-60,60),vy:-190+(j/3|0)*70+rand(-60,40),r:rand(-5,5)})));
 sfx('hammer',{rate:rand(.95,1.06)});buzz(45);shake=Math.min(1,.65+step.smash.length*.03);let t0=performance.now();const m1=210/tempo,m2=330/tempo;
 for(;;){const t=(performance.now()-t0)/m1,u=Math.min(1,t),s=u*.55;paint(before,null,null,{gone});g.save();g.beginPath();g.rect(0,0,500,400);g.clip();for(const q of bits_){const x=q.k%5*100+q.sx+16.6+q.vx*s,y=(q.k/5|0)*100+q.sy+25+q.vy*s+620*s*s;g.save();g.translate(x,y);g.rotate(q.r*s);g.globalAlpha=1-u*u;g.drawImage(tiles[q.i],q.sx*TILE,q.sy*TILE,33.3*TILE,50*TILE,-16.6,-25,33.3,50);g.restore()}
  if(u<.4){g.globalAlpha=(.4-u)*1.7;g.fillStyle='#fff2d0';step.smash.forEach(k=>g.fillRect(k%5*100,(k/5|0)*100,100,100))}g.restore();gridT.needsUpdate=true;if(u===1)break;await frame()}
 t0=performance.now();let rung=false;for(;;){const u=Math.min(1.25,(performance.now()-t0)/m2),by={},e=u<1?u*u:1-.045*Math.sin((u-1)/.25*Math.PI);for(const k in step.from){const f=step.from[k],y0=f<0?f:f/5|0,y1=k/5|0;if(y0!==y1)by[k]=(y0-y1)*100*(1-e)}paint(step.grid,null,null,{by});if(u>=1&&!rung){rung=true;sfx('stop'+(1+(Math.random()*5|0)),{v:1.1});shake=Math.max(shake,.3)}if(u===1.25)break;await frame()}
 paint(step.grid)}
// Loaded Dice: two bone dice tumble over the reels
const PIPS=[[],[[0,0]],[[-1,-1],[1,1]],[[-1,-1],[0,0],[1,1]],[[-1,-1],[1,1],[-1,1],[1,-1]],[[-1,-1],[1,1],[-1,1],[1,-1],[0,0]],[[-1,-1],[-1,0],[-1,1],[1,-1],[1,0],[1,1]]];
function drawDie(g,x,y,s,r,n){g.save();g.translate(x,y);g.rotate(r);const h=s/2,c=s*.2,box_=o=>{g.beginPath();g.moveTo(-h+c+o,-h+o);g.arcTo(h+o,-h+o,h+o,h+o,c);g.arcTo(h+o,h+o,-h+o,h+o,c);g.arcTo(-h+o,h+o,-h+o,-h+o,c);g.arcTo(-h+o,-h+o,h+o,-h+o,c);g.closePath()};g.fillStyle='rgba(0,0,0,.55)';box_(9);g.fill();const e=g.createLinearGradient(-h,-h,h,h);e.addColorStop(0,'#fff6dc');e.addColorStop(.55,'#e6d2a2');e.addColorStop(1,'#a98a58');g.fillStyle=e;box_(0);g.fill();g.strokeStyle='#4a3418';g.lineWidth=3;g.stroke();
 for(const[u,v]of PIPS[n]){g.fillStyle='rgba(120,90,50,.55)';g.beginPath();g.arc(u*s*.27,v*s*.27,s*.115,0,7);g.fill();g.fillStyle='#120a08';g.beginPath();g.arc(u*s*.27,v*s*.27,s*.085,0,7);g.fill()}g.restore()}
async function throwDice(){if(busy)return;const was=stuck(),q=L.bet(S);if(!q)return;busy=true;$('card').style.display='none';unseen={coins:q.win?q.stake:-q.stake,teeth:0,spins:0};go('machine');save();hud();$('win').textContent='';say(`${fmt(q.stake)} on the dice...`);await wait(420);sfx('dice');const g=gridT.userData.g,t0=performance.now(),ms=1150,end=q.win?6:1;let n=[3,5],at=0;
 for(;;){const u=Math.min(1,(performance.now()-t0)/ms),e=1-Math.pow(1-u,3);if(u<.82&&performance.now()-at>75){at=performance.now();n=n.map(()=>1+(Math.random()*6|0))}if(u>=.82)n=[end,end];paint(S.grid,[]);g.save();g.beginPath();g.rect(0,-16,500,432);g.clip();[[172,196,-1],[322,214,1]].forEach(([x,y,d],j)=>{const hop=Math.abs(Math.sin(Math.min(1,u*1.12)*Math.PI*2.5))*130*(1-e);drawDie(g,x+(1-e)*(d*60-260),y+(1-e)*150-hop,118,(1-e)*d*9+d*.13,n[j])});g.restore();gridT.needsUpdate=true;if(u===1)break;await frame()}
 unseen=null;hud();if(q.win){sfx('fin2');sfx('pour2',{when:.1});spill(16,.7);punch(1.2);party=performance.now()+900;shake=.6;buzz([40,40,90]);say(`Double six! +${fmt(q.stake)} coins.`)}else{sfx('dead');shake=.5;buzz(160);say(`Snake eyes. -${fmt(q.stake)} coins.`)}
 await wait(1300);paint(S.grid);busy=false;await used(was)}
// after using a relic with no spins left: carry on, or face him
async function used(was){save();hud();if(was&&S.spins===0){if(stuck())say(STUCK);else await finishRound()}}
async function eatSeed(){if(busy)return;const was=stuck(),n=L.eat(S);if(!n)return;$('card').style.display='none';sfx('munch');buzz(25);dressMachine();say(`+${n} spins. This debt is now ${fmt(L.debtOf(S))}.`,3600);mutter('seed',.5);await used(was)}
async function pushDebt(){if(busy)return;const was=stuck(),q=L.pushOn(S);if(!q)return;$('card').style.display='none';sfx('ledger');buzz([20,50,40]);say(`${fmt(q.half)} moved. The next debt grows by ${fmt(q.later)}.`,3600);mutter('push',.6);save();hud();if(was)await wait(1400);await used(was)}
// Prometheus' Torch: the eagle comes with every refill
function eagle(){if(!L.has(S,'torch'))return;dressMachine();if(S.asleep){sfx('eagle');say(`The eagle knocks out ${L.RELICS[S.asleep].n} until your spins refill.`,3600)}}
// Luck: for every point you have, a tile slides over the one next to it
async function luckTurn(k,after){const g=gridT.userData.g,b=k.grid.map(c=>({...c})),n=k.to.length,gap=Math.min(95,420/n)/tempo,ms=190/tempo,t0=performance.now();let done=0,begun=0;sfx('bones',{v:.8});
 for(;;){const t=performance.now()-t0;while(done<n&&t>=done*gap+ms){const[c,,i]=k.to[done];b[c]={...b[c],i};if(done%2===0||n<6)sfx('luck',{rate:1+done*.05,pan:(c%5-2)*.25});done++}
  paint(b);while(begun<n&&t>=begun*gap)begun++;g.save();
  for(let j=0;j<begun;j++){const[c,f,i]=k.to[j],x=c%5*100,y=(c/5|0)*100,u=Math.min(1,(t-j*gap)/ms),e=u*u*(3-2*u),late=Math.max(0,1-(t-j*gap-ms)/(ms*1.4));if(u<1){g.save();g.beginPath();g.rect(x,y,100,100);g.clip();g.drawImage(tiles[i],x+(f%5-c%5)*100*(1-e),y+((f/5|0)-(c/5|0))*100*(1-e),100,100);g.restore()}
   g.globalAlpha=u<1?.35+.65*e:late;g.strokeStyle='#c79bff';g.lineWidth=7;g.strokeRect(x+4,y+4,92,92);g.globalAlpha=1}
  g.restore();gridT.needsUpdate=true;if(done===n&&t>(n-1)*gap+ms*1.5)break;await frame()}
 paint(after)}
// Black Candle: teal fire climbs one column and leaves forks behind
const burn=group(0,0,.285,mc);burn.visible=false;[[.45,.66,0,1.15],[.37,.44,.008,1.5]].forEach(([w,h,z,speed],i)=>{const q=fire(w,h,0x01211f,0x0fa595,0xd6fff2,60+i*9,{speed,gain:2.3});q.position.set(0,h/2-.06,z);burn.add(q)});burn.add(halo(.95,0x20e0c0,.34));
async function candleBurn(k,after){
 const g=gridT.userData.g,F=13;say('The Black Candle burns!');sfx('candle');
 burn.visible=true;
  for(let f=0;f<=F;f++){const top=400-430*f/F,x=k.x*100;paint(f<F?k.grid:after);burn.position.x=(k.x-2)*.35;burn.position.y=2.07-(top+16)/432*1.42;burn.scale.y=Math.min(1,.35+f*.2);g.save();g.beginPath();g.rect(x,0,100,400);g.clip();
   if(f<F){g.save();g.beginPath();g.rect(x,top,100,400);g.clip();for(let y=0;y<4;y++)g.drawImage(tiles[7],x,y*100,100,100);g.restore()}
   g.globalCompositeOperation='lighter';const e=g.createLinearGradient(0,top-10,0,top+130);e.addColorStop(0,'rgba(20,190,170,0)');e.addColorStop(.10,'rgba(190,255,240,.95)');e.addColorStop(.35,'rgba(40,220,190,.55)');e.addColorStop(1,'rgba(10,120,110,0)');g.fillStyle=e;g.fillRect(x,top-10,100,140);
   g.restore();gridT.needsUpdate=true;await wait(52)}
  burn.visible=false;
 shake=.6;await wait(200)}
// Kraken Arm: a tentacle comes over the top, grabs a column and slaps it over its neighbour
const armPic=SPRITES.tentacle,armShade=(()=>{const c=document.createElement('canvas');c.width=armPic.width;c.height=armPic.height;const g=c.getContext('2d');g.drawImage(armPic,0,0);g.globalCompositeOperation='source-in';g.fillRect(0,0,c.width,c.height);return c})();
function drawArm(g,cx,reach,f,grab){const u=armPic.width/80,long=armPic.height/u,cut=4,at=y=>cx+Math.sin(y/62+f*.5)*(26-14*grab);
 for(const[im,dx,dy,al]of[[armShade,11,7,.5],[armPic,0,0,1]]){g.globalAlpha=al;for(let y=-20;y<reach;y+=cut){const from=(long-reach+y)*u;if(from>=0)g.drawImage(im,0,from,armPic.width,cut*u+1,at(y)-40+dx,y+dy,80,cut+.7)}}g.globalAlpha=1}
async function krakenSlap(k,after){
 const g=gridT.userData.g,F=11;say('Kraken Arm!');sfx('kraken');
 for(let f=0;f<=F;f++){const grab=Math.min(1,f/4),t=Math.max(0,(f-4)/(F-4)),x=(k.from+(k.to-k.from)*t*t)*100,lift=Math.sin(t*Math.PI)*22,cx=x+50;
  paint(k.grid);g.save();g.beginPath();g.rect(0,0,500,400);g.clip();
  if(f>4){g.fillStyle='rgba(0,0,0,.55)';g.fillRect(x+8,0,100,400);for(let y=0;y<4;y++)g.drawImage(tiles[k.grid[y*5+k.from].i],x-3,y*100-lift*.3,106,100)}
  drawArm(g,cx,430*grab,f,grab);
  g.restore();gridT.needsUpdate=true;await wait(46)}
 paint(after);shake=1;sfx('slap',{pan:(k.to-2)*.25});buzz(45);await wait(260)}
// lightning drawn over the reels
function zap(x0,y0,x1,y1,w){const g=gridT.userData.g,n=Math.max(4,Math.round(Math.hypot(x1-x0,y1-y0)/34)),p=[[x0,y0]],l=Math.hypot(x1-x0,y1-y0)||1,nx=-(y1-y0)/l,ny=(x1-x0)/l;
 for(let i=1;i<n;i++){const t=i/n,o=(i%2?1:-1)*(8+Math.random()*13);p.push([x0+(x1-x0)*t+nx*o,y0+(y1-y0)*t+ny*o])}p.push([x1,y1]);
 g.save();g.lineJoin='miter';g.lineCap='round';[['rgba(70,150,255,.55)',w*3.2],['#ffe23a',w*1.6],['#fffff0',w*.7]].forEach(([c,lw])=>{g.strokeStyle=c;g.lineWidth=lw;g.beginPath();p.forEach(([a,b],i)=>i?g.lineTo(a,b):g.moveTo(a,b));g.stroke()});g.restore();gridT.needsUpdate=true}
const mid=c=>[c.reduce((a,k)=>a+k%5*100+50,0)/c.length,c.reduce((a,k)=>a+(k/5|0)*100+50,0)/c.length];
// Thunderclap: a bolt hits one column and sets it spinning again
async function thunderStrike(before,x,after){
 say('Thunderclap!');sfx('thunder',{pan:(x-2)*.2});buzz([60,40,30]);shake=1;
 for(let f=0;f<5;f++){paint(before);const g=gridT.userData.g;g.fillStyle=f%2?'rgba(255,255,220,.12)':calmer?'rgba(255,255,220,.15)':'rgba(255,255,220,.6)';g.fillRect(x*100,-16,100,432);zap(x*100+50+Math.random()*30-15,-16,x*100+50,410,9);await wait(65)}
 await roll(after,[x],405,0,()=>{})}
// what a special tile just gave you, written over it
function lift(w,grid){const g=gridT.userData.g,of=s=>w.c.filter(k=>grid[k].s===s),put=(k,t,col)=>{const x=k%5*100+50,y=(k/5|0)*100+40,z=Math.min(40,88/EMS(t));g.save();g.shadowColor='#000';g.shadowBlur=8*TILE;LETTER(g,t,x,y,z,'#1a0a04',{thick:.22});g.shadowBlur=0;LETTER(g,t,x,y,z,col,{thick:.05});g.restore()};
 if(w.up){const l=of('golden');l.forEach(k=>put(k,'+'+fmt(w.up/l.length),'#ffe27a'))}if(w.carved)of('carved').forEach(k=>put(k,`+${Math.round(L.CARVE*100)}%`,'#fff6dc'));if(w.trib){const l=of('tribute');l.forEach(k=>put(k,'+'+brief(w.trib/l.length),'#ffd23d'))}gridT.needsUpdate=true}
// several wins in one spin build on each other: the next note up, more coins, harder drums, less and less time to breathe, then it all pays out
let party=0,counting=false;document.addEventListener('pointerdown',()=>{if(counting)rush=6},true);const WINCOL=['#ffd23d','#ffd23d','#ffc52e','#ffb224','#ffa01c','#ffba48','#ffdc8c','#fff4d2'],MARKS=[['golden','gold'],['ember','ember'],['tooth','tooth'],['carved','carve'],['tribute','tribute']];
let grown=1,sum='';const tally=v=>{sum='+'+fmt(v);$('win').textContent=sum},fits=()=>{const w=RENDER.size()[0];return Math.min(grown,Math.max(w-324,w*.5)/(EMS(sum||'+0')*84))};
const punch=k=>{const w=$('win'),g=fits();w.style.transform=`scale(${g})`;if(w.animate)w.animate([{transform:`scale(${k*g})`},{transform:`scale(${g})`}],{duration:280,easing:'cubic-bezier(.2,1.5,.4,1)'})};
function hitWin(n,w,grid){if(w.go)sfx('echo',{v:.7,rate:1+w.go*.06});const pan=(w.c.reduce((a,k)=>a+k%5,0)/w.c.length-2)*.25,hard=Math.min(1,(n-1)/8);
 sfx('win'+String(n<=12?n-1:10+n%2).padStart(2,'0'),{pan:pan*.6,v:.92+hard*.38});for(let i=0;i<1+(n>2)+(n>4)+(n>7);i++)sfx('coin',{when:i*.045,pan:pan+rand(-.3,.3),v:.8+hard*.7,rate:1+hard*.12});
 if(n>1)sfx('hit'+Math.min(4,n>>1),{v:.55+hard*.75});if(n>3)sfx('zill',{v:.8+hard*.6,pan:n%2?.5:-.5});
 MARKS.filter(m=>w.c.some(k=>grid[k].s===m[0])).forEach(m=>sfx(m[1],{when:.05,pan,v:n>6?.6:1}));
 spill(Math.min(10,2+n),.15+hard*.55);grown=1+hard*.5;punch(1.12+hard*.3);$('win').style.color=WINCOL[Math.min(WINCOL.length-1,n-1)];party=performance.now()+500/tempo;shake=Math.min(1,.28+hard*.55);buzz(12+Math.min(40,n*5))}
// how big the ending is: 1 a line, 2 a few, 3 big, 4 the one you tell people about
const sizeOf=(n,total)=>{const d=L.debtOf(S);return total>=d||n>6&&total>=d*.15||n>2&&total>=d*.6?4:n>3||total>=d*.5||n>2&&total>=d*.25?3:n>1||total>=d*.25?2:1};
const JACKPOT=9800; // as long as its sound, see tools/sounds.py
async function payout(size,n,lv=0){ // lv: how hard the multiplier landed just before, 0 to 7. Its colour and size stay
 if(size===1){sfx('pour1',{v:.8});spill(5,.3);return}
 const jack=size===4&&SOUND.has('jackpot');if(lv<3)$('win').style.color=WINCOL[size===2?2:size===3?4:7];grown=Math.max(lv?grown:1,[1,1,1.08,1.22,1.4][size]);if(jack)pourOn(JACKPOT,calmer?70:135,1.15,sfx('jackpot'));else sfx('pour'+(size-1),{when:.08,v:[1,1,.8,1,1.35][size]});sfx('fin'+size,{v:[1,1,.75,1.05,jack?1.1:1.7][size]});punch(1.1+size*.1);shake=Math.min(1,size*.27);party=performance.now()+[0,0,700,1500,jack?JACKPOT*.92:3000][size];
 if(size===2){rain(20,420,.6);return}
 SOUND.lower(size===4?.25:.5,jack?JACKPOT/1000-1.5:size===4?3.2:1.6);say(size===4?(n>1?n+' wins! Jackpot!':'Jackpot!'):n>1?n+' wins!':'Big win!');buzz(size===4?[60,50,60,50,60,50,260]:[50,60,160]);if(!jack)rain(size===4?190:60,size===4?2500:1150,size===4?1.15:.85);
 for(let i=0;i<size;i++){await wait(size===4?230:150);punch(1.14+i*.05)}}
// ---------- the multiplier ----------
// Every win has shown its plain amount by now. Then all the multiplying lands in one go: a number climbs over the reels, runs hotter at every mark it passes and slams into the winnings.
// The bigger it is, the longer it climbs and the wilder it lands: 1 is a nudge, 7 takes the roof off
const HOT=[1,2,4,8,20,60,200],BLAZE=['#a99c8c','#ffd23d','#ffa12e','#ff6a24','#ff3d3d','#d070ff','#3dffa0','#fff8dc'],heatOf=n=>HOT.filter(q=>n>=q).length;
const timesOf=n=>{let d=0;while(d<2&&Math.abs(+n.toFixed(d)-n)>n*.006)d++;return +n.toFixed(d)},timesT=n=>'×'+(n<1e6?n.toLocaleString('en-US'):brief(n));
const anim=(e,keys,ms,easing='ease-out',more)=>e.animate?e.animate(keys,{duration:ms,easing,...more}):null;
const bit=(cls,css,keys,ms,easing)=>{const e=document.createElement('i');e.className=cls;e.style.cssText=css;$('bits').appendChild(e);const q=anim(e,keys,ms,easing,{fill:'both'});if(q)q.onfinish=()=>e.remove();else e.remove()};
const sparks=(n,x,y,power,col)=>{n=Math.min(n,(window.PHONE?36:70)-$('bits').childElementCount);for(let i=0;i<n;i++){const a=rand(0,6.283),d=power*rand(.4,1),s=rand(4,11)|0,dx=Math.cos(a)*d*1.5,dy=Math.sin(a)*d;
 bit('',`width:${s}px;height:${s}px;background:${i%3?col:'#fff6d8'}`,[{transform:`translate(${x}px,${y}px)`},{transform:`translate(${x+dx*.8}px,${y+dy*.8}px)`,offset:.4},{transform:`translate(${x+dx}px,${y+dy+power*.45}px) scale(0)`}],rand(420,950),'cubic-bezier(.15,.7,.4,1)')}};
const wave=(x,y,size,col,ms=460)=>bit('ring',`width:${size}px;height:${size}px;border-width:${Math.max(5,size*.035)}px;border-color:${col}`,[{transform:`translate(${x-size/2}px,${y-size/2}px) scale(.12)`,opacity:1},{transform:`translate(${x-size/2}px,${y-size/2}px) scale(1)`,opacity:0}],ms,'cubic-bezier(.1,.7,.4,1)');
const flash=(o,col)=>{if(calmer)return;$('flash').style.background=col;anim($('flash'),[{opacity:o},{opacity:0}],340)};
// beams behind the number, on a dark pool so it reads over the symbols
let turningRays=null;function beams(col,x,y,size,o){const c=$('rays'),g=c.getContext('2d'),n=12;g.clearRect(0,0,256,256);g.globalCompositeOperation='source-over';
 g.fillStyle=col;for(let i=0;i<n;i++){const a=i/n*6.283,w=i%2?.09:.16;g.beginPath();g.moveTo(128,128);g.lineTo(128+Math.cos(a-w)*150,128+Math.sin(a-w)*150);g.lineTo(128+Math.cos(a+w)*150,128+Math.sin(a+w)*150);g.fill()}
 g.globalCompositeOperation='destination-in';let e=g.createRadialGradient(128,128,10,128,128,126);e.addColorStop(0,'rgba(0,0,0,.85)');e.addColorStop(.55,'rgba(0,0,0,.45)');e.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=e;g.fillRect(0,0,256,256);
 g.globalCompositeOperation='destination-over';e=g.createRadialGradient(128,128,20,128,128,124);e.addColorStop(0,'rgba(8,3,2,.86)');e.addColorStop(.5,'rgba(8,3,2,.55)');e.addColorStop(1,'rgba(8,3,2,0)');g.fillStyle=e;g.fillRect(0,0,256,256);
 c.style.width=c.style.height=size+'px';c.style.left=x-size/2+'px';c.style.top=y-size/2+'px';c.style.opacity=o;if(!turningRays)turningRays=anim(c,[{transform:'rotate(0deg)'},{transform:'rotate(360deg)'}],9000,'linear',{iterations:Infinity})}
let boomNo=0;function calm(id){if(id!==boomNo)return;$('boom').style.display='none';$('rays').style.opacity=0;if(turningRays)turningRays.cancel();turningRays=null}
const until=t=>wait(Math.max(0,t-performance.now()));
async function slam(base,total,grid,cells){
 const n=total/base,[w,h]=RENDER.size(),big=Math.min(1.7,h/360),x=w/2,y=h*.56,m=$('mult'),win=$('win'),slow=Math.pow(tempo,-.6)/(rush>1?2.2:1),id=++boomNo,lv=n<1?0:heatOf(n),end=timesT(timesOf(n)),col=BLAZE[lv],moves=[];
 const T=(dx,dy,s,r=0)=>`translate(${x+dx}px,${y+dy}px) translate(-50%,-50%) scale(${s}) rotate(${r}deg)`,move=(...q)=>moves.push(anim(m,...q)),top=()=>30+34*fits();
 const put=(t,c,px)=>{m.textContent=t;m.style.color=c;m.style.fontSize=Math.min(px*big*1.7,w*.8/EMS(t))+'px'};
 $('boom').style.display='block';m.style.transform=T(0,0,1);
 if(!lv){ // less than one: no party
  put(end,col,52);move([{transform:T(0,-14,1.25),opacity:0},{transform:T(0,0,1),opacity:1}],160);sfx('stone',{v:.55});hot=col;paint(grid,cells);await wait(430*slow)}
 else{
  const K=[0,2,4,7,10,13,16,20][lv],climb=[0,150,290,430,570,690,800,920][lv]*slow,hold=[0,110,130,160,200,240,280,330][lv]*slow;let was=0,next=performance.now();
  if(lv>2){sfx('rise',{rate:Math.min(2,Math.max(.5,900/(climb+hold))),v:.35+lv*.12});SOUND.lower(.55-lv*.05,(climb+hold)/1000+.6)}
  for(let i=1;i<=K;i++){const v=Math.pow(n,i/K),now=i===K?lv:Math.max(1,heatOf(v)),c=BLAZE[now];
   put(i===K?end:timesT(n<5?+v.toFixed(1):Math.round(v)),c,36+13*now+8*i/K);move([{transform:T(0,0,1.14+now*.05,rand(-now,now)*1.3)},{transform:T(0,0,1)}],130);
   hot=c;paint(grid,cells);sfx('win'+String(Math.min(11,Math.round(i*(3+lv*1.2)/K))).padStart(2,'0'),{v:.4+now*.08,pan:i%2?.25:-.25});shake=Math.max(shake,.05+now*.07);
   if(now>was&&(now>1||lv===1)){ // past a mark
    if(now>1)beams(c,x,y,(.62+now*.12)*h,.35+now*.08);wave(x,y,(.3+now*.11)*h,c);sparks(3+now*3,x,y,(40+now*17)*big,c);if(now>1){sfx('hit'+Math.min(4,now-1),{v:.5+now*.09});buzz(8+now*5)}if(now>3)flash(.05+now*.025,c)}
   was=now;await until(next+=climb/K*(1.35-.7*(i-.5)/K))}
  // it rears back, then flies
  sfx('mult',{when:Math.max(0,hold+120-180)/1000,v:.7+lv*.08});
  move([0,.15,.3,.45,.6,.75,.9,1].map((q,i)=>({transform:T(lv>2&&i<7?rand(-lv,lv):0,lv>2&&i<7?rand(-lv,lv):0,1+q*(.08+lv*.025))})),hold,'linear',{fill:'forwards'});await wait(hold)}
 move([{transform:T(0,0,lv?1.08+lv*.025:1)},{transform:T(0,top()-y,.36)}],120,'cubic-bezier(.6,0,1,.7)',{fill:'forwards'});await wait(120);
 m.textContent='';moves.forEach(q=>q&&q.cancel());win.style.color=col;
 const to=top(),bolts=()=>{const l=cells.map(k=>mid([k]));for(let i=0;i<Math.min(lv-2,l.length);i++){const p=l[Math.random()*l.length|0];zap(250+rand(-60,60),-16,...p,3+lv*.7)}};
 if(!lv){sfx('slap',{v:.35});await count(base,total,220*slow,0);punch(.9);setTimeout(calm,60,id);return 0}
 grown=Math.max(grown,1.04+lv*.085);punch(1.2+lv*.09);if(lv===7&&!calmer)win.className='wild';
 wave(x,to,(.35+lv*.13)*h,col);if(lv>2)wave(x,to,(.6+lv*.2)*h,'#fff6d8',620);if(lv>4)wave(x,to,(.9+lv*.25)*h,col,820);sparks(5+lv*7,x,to,(44+lv*26)*big,col);if(lv>1)flash([0,0,.10,.18,.28,.38,.46,.55][lv],col);
 shake=Math.max(shake,.15+lv*.19);party=performance.now()+300+lv*420;spill(3+lv*5,.25+lv*.13);if(lv>4)rain(lv*12,500+lv*130,.8+lv*.05);
 if(lv>2)sfx('zill',{v:.5+lv*.12});if(lv>3)sfx('hit4',{v:.6+lv*.1});if(lv>4)sfx('thunder',{v:.3+lv*.08});if(lv>5)sfx('slam',{v:.35+lv*.07});buzz(lv<4?14+lv*12:[40,30,40,30,40+lv*25]);
 if(lv>1){beams(col,x,to,(.8+lv*.22)*h,.3+lv*.09);const f=500+lv*330;anim($('rays'),[{opacity:.3+lv*.09},{opacity:0}],f);$('rays').style.opacity=0;setTimeout(calm,f,id)}else setTimeout(calm,1000,id);
 await count(base,total,[0,150,230,310,390,470,550,640][lv]*slow,lv,i=>{if(lv<5)return;if(i<5){paint(grid,cells);if(i<4)bolts()}});punch(1.1+lv*.03);return lv}
// the winnings run up from one amount to the next
async function count(from,to,ms,lv,each){const k=Math.max(3,ms/48|0),t0=performance.now();for(let i=1;i<=k;i++){const u=i/k;tally(from+(to-from)*(1-Math.pow(1-u,1.8)));if(lv&&(i%2||lv>3))sfx('coin',{v:.4+lv*.08,rate:.95+u*.35,pan:rand(-.35,.35)});if(each)each(i);await until(t0+ms*i/k)}}
async function animateWins(res){
 let shown=0,n=0,was=null,lv=0;const all=res.steps.reduce((a,s)=>a+s.wins.length,0),size=sizeOf(res.steps.reduce((a,s)=>a+s.wins.reduce((b,w)=>b+(w.go?.34:1),0),0),res.total+(res.trib||0)),last=res.steps.filter(s=>s.wins.length).pop(),paid=res.steps.reduce((a,s)=>a+s.total,0),lit=last&&last.wins.flatMap(w=>w.c);$('win').style.color=WINCOL[0];$('win').className='';grown=1;$('win').style.transform='';
 // the purse beside the reels keeps up with what you have been shown
 let given=0;rush=1;counting=true;const kept=res.total?1-(res.locked||0)/res.total:1,purse=()=>{if(unseen){unseen.coins=Math.max(0,Math.round((res.total-shown)*kept+(res.trib||0)-given));hud()}},end=res.steps[res.steps.length-1],beast=L.has(S,'horn')?S.mino:-1;let met=false,lit0=null;
 for(const step of res.steps){if(step.bolt!==undefined&&was)await thunderStrike(was,step.bolt,step.grid);if(step.smash&&was){if((res.caught||[]).length&&!res.grabbed){res.grabbed=true;webs=[...new Set([...webs,...res.caught])];sfx('web');paint(was,lit0);await wait(260/tempo)}await hammerFall(was,step)}was=step.grid;if(step.cure){paint(step.cure.grid);await pace(200/tempo);await dream(step.cure,step.grid)}paint(step.grid);if(step.label&&step.bolt===undefined&&!step.smash){sfx({Whirlpool:'whirl',Tide:'tide','Drunk reels':'drunk'}[step.label]||'page');say(step.label);await wait(450)}
  const chain=L.has(S,'chain');let from=null;
  for(const w of step.wins){n++;hot=w.go?'#8fd0ff':null;paint(step.grid,w.c);lift(w,step.grid);if(chain&&from&&!w.go){const p=[mid(from),...(w.c.length>5?[mid(w.c)]:w.c.map(c=>mid([c])))];for(let i=1;i<p.length;i++)zap(...p[i-1],...p[i],5);sfx('zap',{rate:1+n*.03})}from=w.c;shown+=w.base;given+=w.trib||0;tally(shown);purse();
   hitWin(n,w,step.grid);if(w.trib)say(`Tribute: +${fmt(w.trib)} coins.`);else if(w.up&&!w.go)say(`${L.ICONS[w.icon]} pay${w.icon<2?'':'s'} +${fmt(w.up)} more for this run.`);else if(w.go)say(`Again! ${n} wins!`);else if(beast>=0&&!met&&w.c.some(k=>Math.abs(k%5-beast%5)<2&&Math.abs((k/5|0)-(beast/5|0))<2)){met=true;sfx('bull');say('Right beside the Minotaur: 4x!')}else if(n>1)say(n+' wins!');await pace(Math.max(all>30?45:all>16?60:all>8?80:150,300*Math.pow(.87,n-1))/tempo)}hot=null;
  if(step.wins.length){lit0=step.wins.flatMap(w=>w.c);paint(step.grid,lit0);await pace(120/tempo)}}
 if(res.crown){sfx('crown');say(`Your best win yet! The wreath pays it ${res.crown}x.`,3400)}
 if(last){const flat=Math.abs(paid-shown)<.5,mild=flat||heatOf(paid/shown)<3;if(size===4&&mild){sfx('rise');await wait(820)}
  if(!flat){const seen_=end.smash?[]:lit;paint(end.grid,seen_);lv=await slam(shown,paid,end.grid,seen_)}shown=paid;purse()}
 paint(last?end.grid:S.grid,last&&!end.smash?lit:null);
 if(res.total)tally(res.total);else $('win').textContent='';if(res.trib){sfx('tribute');sfx('pour1',{when:.1,v:.8});say(`Tribute: +${fmt(res.trib)} coins.`,3000);spill(8,.4);await count(res.total,res.total+res.trib,260/tempo,2);punch(1.2)}counting=false;if(unseen){unseen.coins=0;hud()}
 if(res.total)await payout(size,all,lv);
 if(res.teeth){sfx(res.teeth>1?'teeth':'tooth',{when:.1});say(`+${res.teeth} teeth`)}if(res.extra){for(let i=0;i<Math.min(3,res.extra);i++)sfx('dog',{when:i*.4,rate:1-i*.08});say(`Cerberus eats: +${res.extra} spin${res.extra>1?'s':''}`)}
 if((res.caught||[]).length){webs=res.caught;if(!res.grabbed)sfx('web',{when:.1});paint(end.grid,last&&!end.smash?lit:null);res.hush=true}}
let pullNow=null; // the one spin against Hades is waiting for your hand
async function pull(){
 if(pullNow){const f=pullNow;pullNow=null;return f()}if(busy)return;audio();shutOff();if(view==='oracle'&&chosen>=0)return takeShard();if(view!=='machine')return go('machine');look.yaw=look.pitch=0;if(S.spins<1){if(L.canLook(S)||stuck()){S.looked=true;picking=false;await finishRound()}return}
 picking=false;busy=true;$('card').style.display='none';say('');noWin();
 const owed=L.debtOf(S),held=S.coins,hunted=S.bounty&&S.bounty.n,risky=S.debt>=L.SAFE&&held>0,res=L.spin(S);if(res.doom){unseen={coins:S.coins-held,teeth:0,spins:0};hud();save();await doom(res.doom);unseen=null;dry=0;mutter(res.doom.win?'won':'lost',1,true);teach('spin',res);busy=false;return spent()}
 hide(res);unseen.hunt=hunted;if(res.stung)unseen.debt=owed;hud();save();if(res.blocked)await saved();
 const near=risky&&!res.blocked&&!res.slaps.length&&!res.candle&&Math.random()<.07?Math.random()<.45?[1,2]:[1+(Math.random()*4|0)]:null;
 await animate(res,near);unseen=null;teach('spin',res);moonPhase();if(L.has(S,'fullmoon')&&L.moonLit(S)===4&&S.spins>0)sfx('moon'),say(`The moon is full. Next spin pays ${1+2*L.has(S,'fullmoon')}x.`);
 busy=false;hud();explain(res);remark(res,held);await spent()}
// that was the last spin: use what you still have, or face him
async function spent(){hud();if(S.spins===0){if(L.canLook(S))say('Out of spins. Use Owl Eyes, or tap Done.');else if(stuck())say(STUCK,6000);else await finishRound()}}
// once it is over, the number can be tapped
const explain=res=>{if(res.total||res.trib){lastRes=res;$('win').classList.add('ask')}};
async function lookAgain(x){
 if(S.held&&S.held.x===x)return say('That column is stone.');const res=L.secondLook(S,x);picking=false;if(!res)return hud();
 busy=true;say('');noWin();hide(res);hud();save();
 sfx('hoot');const run=whirr(.8);await roll(res.steps[0].grid,[x],672,0,()=>{run.stop(.09);sfx('stop'+(x+1),{pan:-.5+x*.25})});
 webs=(S.web||[]).map(q=>q.k);await animateWins(res);unseen=null;await forkEnd({nailed:res.nailed});
 teach('spin',res);busy=false;hud();explain(res);if(res.locked){sfx('lock');say(`The Sunken Chest locks away ${fmt(res.locked)}.`)}if(S.spins===0){if(stuck())say(STUCK,6000);else await finishRound()}}
// Medusa's Head: stone runs down the column you picked
async function turnStone(x){
 picking=false;gazing=true;if(!L.freeze(S,x)){gazing=false;return hud()}
 busy=true;save();hud();say('Medusa opens her eyes.');sfx('medusa',{pan:(x-2)*.2});const g=gridT.userData.g,F=16;
 for(let f=0;f<=F;f++){const y=f/F*400;paint(S.grid);g.save();g.beginPath();g.rect(x*100,0,100,y);g.clip();for(let k=0;k<4;k++)g.drawImage(stoneT[S.grid[k*5+x].i],x*100,k*100,100,100);g.restore();const e=g.createLinearGradient(0,y-26,0,y+60);e.addColorStop(0,'rgba(120,255,90,0)');e.addColorStop(.3,'rgba(190,255,150,.85)');e.addColorStop(1,'rgba(60,200,40,0)');g.fillStyle=e;g.fillRect(x*100,Math.max(0,y-26),100,86);gridT.needsUpdate=true;await wait(46)}
 gazing=false;paint(S.grid);shake=.7;sfx('stone',{pan:(x-2)*.25});buzz(60);busy=false;hud();say('Stone. It stays until your spins refill.')}
async function finishRound(){
 busy=true;hud();await wait(gush?2600:700);
 const tied=[...links.keys()],lost=S.faded,r=L.endRound(S);just=[];if(lost&&lost!==S.faded)dressMachine();
 if(r==='round'){say(S.sea?`The sea brings you ${fmt(S.sea)} coins. Your spins refill.`:`Round ${S.round}. Your spins refill.`);if(S.sea)sfx('tide',{v:.8});sfx('lever',{v:.55});save();
  if(L.dogAt(S)>=0){const was=painted[0],move=[0,1,2,3,4].filter(c=>!!was[c].dog!==!!S.grid[c].dog);sfx('growl',{v:.6});if(move.length){say('Your spins refill. Cerberus rolls over to the other side.');just=[];webs=[];await roll(S.grid,move,420,160,()=>sfx('stop1',{v:1.2}))}}
  if(S.naps)say('Your spins refill. Hypnos puts your relics to sleep for 3 spins.',3600);paint(S.grid);if(tied.length)await forkEnd({freed:tied});hud();if(S.broke.length){await wait(900);await worn()}busy=false;hud();eagle();return}
 shutOff();busy=false;save();hud();await deadline()}
// baskets that just wore out
async function worn(){if(!S.broke.length)return;const l=S.broke.splice(0);sfx('break');dressMachine();webbed();paint(S.grid);save();say(`Worn out: ${l.map(id=>L.RELICS[id].n).join(', ')}.`,3400);await wait(1500)}
// ---------- double or nothing ----------
// three burning skulls land in a row, one after the other. Cerberus and a column of stone stay where they are
async function skulls(){const row=1+(Math.random()*2|0),g=S.grid.map((c,k)=>c.dog||S.held&&k%5===S.held.x?c:L.filler(S));let n=0;for(let c=0;c<5&&n<3;c++)if(c&&!g[c].dog&&!(S.held&&S.held.x===c)||c===0&&S.held&&S.held.x<4&&S.held.x>0){g[row*5+c]=BURNING;n++}
 webs=[];links=new Map();bud=-1;just=[];lever.userData.t=performance.now();sfx('lever',{pan:.35});const run=whirr();let hit=0;await roll(g,[0,1,2,3,4],620,330,c=>{if(g[row*5+c].i===SKULL){hit++;sfx('skull',{v:.6+hit*.22,rate:1.12-hit*.06,pan:-.5+c*.25});sfx('dread',{v:.5+hit*.25});shake=Math.max(shake,.25+hit*.22);buzz(20+hit*25);if(hit===2)say('Two skulls...',1500)}else sfx('stop'+(c+1),{pan:-.5+c*.25})});run.stop(.1);
 const t0=performance.now();while(performance.now()-t0<650){paint(g);await frame()}return g}
// Caduceus: Hades is turned away, the spin goes on as if nothing happened
async function saved(){const keep=links;const g=await skulls();sfx('slam',{v:.4});sfx('cad',{when:.15});say('Caduceus turns Hades away, then shatters.',3200);dressMachine();
 await overReels(620,(q,u)=>{paint(g);q.beginPath();q.rect(0,0,500,400);q.clip();g.forEach((c,k)=>{if(c.i!==SKULL)return;const[x,y]=tileAt(k);q.globalAlpha=u;q.drawImage(bare[0],x,y,100,100);q.globalAlpha=(1-u)*.8;q.fillStyle=calmer?'#a98a50':'#fff0b8';q.fillRect(x,y,100,100);q.globalAlpha=1-u;q.strokeStyle='#ffe27a';q.lineWidth=9*(1-u)+1;q.beginPath();q.arc(x+50,y+50,20+70*u,0,7);q.stroke()})});links=keep}
async function doom(d){
 shutOff();score='doom';SOUND.lower(.35,2);const board=await skulls();$('gloom').classList.add('on');sfx('howl',{when:.1});sfx('growl',{when:.5,v:.8});say('Three skulls. Double or nothing.',4000);torches.forEach((o,i)=>setTimeout(()=>{o.off=true;sfx('snuff',{v:.7,pan:[-.5,.5,.8][i]})},200+i*260));buzz([60,40,60,40,160]);
 const t0=performance.now();while(performance.now()-t0<1500){paint(board);await frame()}
 // everything you hold goes back into the mouth
 relicsDead=true;trinkets.concat(shelves).forEach(o=>o.visible=false);sfx('dead',{v:.6});say('Everything you hold goes in.',3000);sfx('gulp',{when:.1});const win_=$('win'),from=S.coins-unseen.coins,ms=1700,n=Math.min(64,14+Math.round(Math.log10(from+1)*9));swallow(n,ms*.72);grown=1;win_.style.color='#ff5a2e';win_.className='';
 for(let i=1;i<=24;i++){const u=i/24,left=Math.round(from*(1-u));unseen.coins=S.coins-left;tally(from*u);win_.textContent=fmt(from*u);if(i%2)sfx('coin',{v:.5,rate:1.1-u*.35,pan:rand(-.4,.4)});shake=Math.max(shake,.12);hud();await wait(ms/24)}punch(1.25);sfx('bite',{v:.9});buzz(70);await wait(500);
 say('No relics. One spin.',5000);sfx('lever',{pan:.35});const run=whirr();let hits=0;await roll(d.grid,[0,1,2,3,4],1615,155,c=>{sfx('stop'+(c+1),{v:1.2,pan:-.5+c*.25});buzz(20)},q=>{while(hits<4&&q>=hits*425)sfx('dread',{v:.8+hits++*.1})});run.stop(.1);
 paint(d.grid,d.win?d.wins.flatMap(w=>w.c):null);$('gloom').classList.remove('on');
 if(d.win){win_.style.color=WINCOL[6];say(d.times>2?'Tripled!':'Doubled!',3600);sfx('fin4');sfx('pour3',{when:.1});SOUND.lower(.2,3);rain(170,2300,1.15);party=performance.now()+2600;buzz([60,50,60,50,240]);torches.forEach(o=>o.off=false);const k=18;for(let i=1;i<=k;i++){const u=i/k,v=Math.round(d.stake*(1+u*(d.times-1)));unseen.coins=S.coins-v;win_.textContent=fmt(v);if(i%3===0)punch(1.12);hud();await wait(45)}punch(1.5);await wait(1500)}
 else{sfx('slam',{v:.7});sfx('take',{when:.2});buzz(220);shake=1;unseen.coins=0;win_.textContent=S.coins?fmt(S.coins):'0';hud();punch(.8);say(d.lost<d.stake?`Nothing. Zeus wrestles half of it back: ${fmt(S.coins)} coins.`:`Nothing. The machine keeps all ${fmt(d.lost)}.`,4200);await wait(2100);torches.forEach(o=>o.off=false)}
 relicsDead=false;score='play';dressMachine();noWin();const keep=painted[0];webbed();paint(keep);await roll(S.grid,[0,1,2,3,4],330,50,c=>sfx('stop'+(c+1),{v:.5,pan:-.5+c*.25}));hud()}
async function deadline(){
 busy=true;go('window');hud();say('Payment is due.');sfx('dread');sfx('growl',{when:.5,v:.8});await wait(1400);
 const found=L.openChest(S);if(found){sfx('chest');sfx('pour2',{when:.5});spill(18,.7);save();hud();say(`The Sunken Chest creaks open: +${fmt(found)} coins. Just enough.`,4000);await wait(2300)}
 if(S.coins>=L.debtOf(S)){busy=false;hud();say('Payment is due. Hand it over.');return}
 await death()}
async function death(){
 busy=true;teach('miss');go('window');hud();say('You came up short.');SOUND.hush(1.2);score='off';for(let i=0;i<5;i++){sfx('tap',{pan:-.3+i*.1,v:1+i*.12});await wait(220-i*30)}
 if(L.miss(S)==='phoenix'){sfx('phoenix');score='play';mutter('phoenix',1,true);buzz([30,40,120]);say('Phoenix Ash burns. He lets you off. Once.');dressMachine();dressShop();save();paint(S.grid);hud();if(S.broke.length){await wait(1500);await worn()}busy=false;hud();return}
 store.set(slot(),null);save();
 look.yaw=0;look.pitch=.04;document.body.classList.add('dying');say('');
 // lunge: the same arm leaves the ledge, the hand flies at you and clamps on
 hand.forEach(m=>m.visible=false);grip.visible=true;armTo(POSE.choke,260);sfx('grab');const t1=performance.now();let k=0;
 while(k<1){k=Math.min(1,(performance.now()-t1)/260);const r=1-k*k;grip.position.set(-.25*r,.16*r,-.95*r);grip.scale.set(1+.45*r,1,1);await wait(16)}
 sfx('choke');buzz([220,80,120,80,120,200,300]);
 const t0=performance.now();while(performance.now()-t0<2600){const k=(performance.now()-t0)/2600,sq=Math.min(1,k*5)*.09+Math.sin(k*42)*.012;
  grip.scale.set(1-sq,1,1);grip.position.set((Math.random()-.5)*.012,Math.sin(k*21)*.008+k*.025,0);
  $('fx').style.opacity=Math.min(1,Math.pow(k*1.2,2.4));R.domElement.style.transform=`translate(${(Math.random()-.5)*14*(1-k)}px,${(Math.random()-.5)*14*(1-k)}px)`;await wait(30)}
 await tartarus()}
// how the run went
const summary=()=>{const b=L.starSymbol(S),q=[['Debts paid',S.debt],['Spins',fmt(S.count)],['Biggest win',brief(S.big||0)],['Best symbol',b>=0?L.ICONS[b]:'none'],S.daily?['Daily',dayName(S.daily)]:['Seed',seedText(S.seed)],['God',S.god>=0?L.GODS[S.god].n:'nobody'],...(S.river?[['River',L.RIVERS[S.river-1][0]]]:[])];return `<div id="run">${q.map(([a,v])=>`<span>${a}</span><b>${v}</b>`).join('')}</div>${S.relics.length?`<div id="had">${S.relics.map(thumb).join('')}</div>`:''}${(S.news||[]).length?`<div class="quiet" style="max-width:620px">Unlocked this run: ${S.news.map(id=>L.RELICS[id].n).join(', ')}</div>`:''}${S.typed&&!S.daily?'<div class="quiet">The seed was typed in, so this one does not count for your best.</div>':''}`};
async function tartarus(){
 store.set(slot(),null);save();closeDay();shutOff();SOUND.hush(1);score='off';const b=$('black');b.style.display='flex';b.innerHTML='';await wait(900);sfx('tartarus');
 b.innerHTML=`<h1>Welcome to Tartarus</h1>${S.daily?dayCard(store.get('hades-daily')):''}${summary()}<div class="many"></div>`;b.lastChild.append(S.daily?press(...copyKnob):press('Try again',()=>newRun()),press('Main menu',()=>{b.style.display='none';vacate()}))}
// an empty room behind the title
function vacate(){resetRoom();busy=false;S=deal({});L.stock(S);dressShop();dressMachine();just=[];webbed();paint(S.grid);go('machine');toTitle()}
// ---------- the end he does not tell you about: say no to every deal, pay the last debt, and it is one spin each ----------
let film=null; // where the camera stands while something is shown to you
async function lastBet(){
 sfx('growl',{v:.8,rate:.85});const yes=await new Promise(ok=>page('One last spin','<div class="says" style="max-width:620px;font-size:26px">“Four times I held out my hand, and four times you said no. So we settle it like this. One spin each. Beat mine and my chair is yours.”</div><div class="quiet">No relics, just the reels. Lose, and you still walk into Elysium.</div>',[['Spin against him',()=>ok(true)],['Just let me go',()=>ok(false)]]));
 shutPanel();if(!yes){speak('Hm. I thought so.',.6,true);await wait(1700);return false}
 const d=L.duel(S),turns=d.turns.slice(-3),side=(k,v)=>{const b=$('duel').children[k];b.lastChild.textContent=v;b.classList.remove('best')};save();
 go('machine');document.body.classList.add('duel');hud();side(0,'');side(1,'');noWin();score='doom';SOUND.lower(.3,2);relicsDead=true;trinkets.concat(shelves).forEach(o=>o.visible=false);webs=[];links=new Map();bud=-1;just=[];paint(S.grid);$('gloom').classList.add('on');torches.forEach((o,i)=>setTimeout(()=>{o.off=true;sfx('snuff',{v:.7,pan:[-.5,.5,.8][i]})},200+i*260));await wait(1500);
 const turn=async(t,k)=>{lever.userData.t=performance.now();sfx('lever',{pan:.35});const run=whirr();let hits=0;await roll(t.grid,[0,1,2,3,4],k?1400:760,k?300:170,c=>{sfx('stop'+(c+1),{v:1.15,pan:-.5+c*.25});buzz(16)},k?q=>{while(hits<4&&q>=hits*360)sfx('dread',{v:.6+hits++*.1})}:null);run.stop(.1);
  let sum=0;for(const w of t.wins){sum+=Math.round(L.PAY[w.icon]*L.shape(w));paint(t.grid,w.c);side(k,fmt(sum));sfx('coin',{v:.9,rate:k?1.05:.8});await wait(300)}paint(t.grid,t.wins.length?t.wins.flatMap(w=>w.c):null);side(k,fmt(t.sum));if(!t.wins.length)sfx('dead',{v:.5})};
 for(const[i,t]of turns.entries()){side(0,'');side(1,'');say(i?'Even. Again.':'He goes first.',2600);await wait(i?900:1200);await turn(t.his,0);await wait(450);
  say(t.his.sum?`Beat ${fmt(t.his.sum)}.`:'Nothing. Any line beats him.',99000);const go_=new Promise(ok=>pullNow=ok);hud();$('spin').textContent='Spin';await go_;hud();say('');await turn(t.yours,1);await wait(t.yours.sum===t.his.sum?800:350)}
 $('duel').children[d.win?1:0].classList.add('best');
 if(d.win){sfx('fin4');sfx('thunder',{when:.15});shake=1;buzz([60,50,60,50,260]);rain(110,2200,1.1);party=performance.now()+2400;say('You beat him.',4000);await wait(1500);speak('No.',.9,true);await wait(2200)}
 else{sfx('slam',{v:.7});buzz(160);shake=.8;say('He wins this one.',3200);await wait(1300);speak('Close. Now go, before I change my mind.',.7,true);await wait(2600)}
 if(!d.win)relight();return d.win}
function relight(){document.body.classList.remove('duel');relicsDead=false;$('gloom').classList.remove('on');torches.forEach(o=>o.off=false);score='play';dressMachine();webbed();paint(S.grid)}
// his side of the window. The chair is still warm, and somebody new walks up to the machine
const guest=group(.45,0,5.2);guest.visible=false;let hood=null;if(GEO.soul){guest.scale.setScalar(1.13);P3('soul',0,0,0,guest);hood=P3('soul_hood',0,0,0,guest)}
async function throne(){if(!S.typed)store.set('hades-throne',true);const dim=$('dim'),him=[head,neck,skull,face,mane,bust];dim.classList.add('on');SOUND.hush(1);await wait(1100);$('voice').classList.remove('on');
 relight();SOUND.hush(.1);score='off';document.body.classList.add('film');him.forEach(o=>o.visible=false);embers.forEach(o=>o.visible=false);setPose(POSE.rest);film={p:[-6.12,2.02,-.60],t:[-3.2,1.12,-.42],fov:56};guest.position.set(.45,0,5.2);guest.rotation.set(0,Math.PI,0);if(hood)hood.rotation.y=0;guest.visible=true;
 say('You sit down. The chair is still warm.',5200);await wait(500);dim.classList.remove('on');sfx('growl',{v:.25,rate:.7});await wait(2600);
 const t0=performance.now(),ms=5200,from=[.45,5.2],to=[.10,1.28];let foot=0;for(;;){const u=Math.min(1,(performance.now()-t0)/ms),e=u<.85?u*1.06:.901+.099*(1-Math.pow(1-(u-.85)/.15,2)),x=u*9.2;guest.position.set(from[0]+(to[0]-from[0])*e,.016*Math.abs(Math.sin(x*Math.PI/2)),from[1]+(to[1]-from[1])*e);guest.rotation.z=.014*Math.sin(x*Math.PI/2);if(x>foot&&u<.97){foot++;sfx('step',{v:.35+u*.45,pan:.5-u*.25})}await frame();if(u===1)break}
 guest.rotation.z=0;await wait(1000);const r0=performance.now();for(;;){const u=Math.min(1,(performance.now()-r0)/2600),e=u*u*(3-2*u),w=Math.min(1,u*1.5),f=w*w*(3-2*w);guest.rotation.y=Math.PI+.42*f;if(hood)hood.rotation.y=.80*f;film={p:[-6.12+.5*e,2.02-.06*e,-.60+.06*e],t:[-3.2+3.3*e,1.12+.30*e,-.42+1.70*e],fov:56-27*e};await frame();if(u===1)break}
 await wait(300);say('');speak('Sit. You owe me.',.9,true);await wait(4200);dim.classList.add('on');await wait(1100);film=null;guest.visible=false;him.forEach(o=>o.visible=true);embers.forEach(o=>o.visible=true);document.body.classList.remove('film');$('voice').classList.remove('on');setTimeout(()=>dim.classList.remove('on'),700)}

async function payNow(){
 if(busy||!L.canPay(S))return;audio();busy=true;$('card').style.display='none';go('window');hud();await wait(900);
 sfx('arm',{pan:-.2});await armTo(POSE.give,950,.15,.08);say('Drop it in.');win.updateWorldMatrix(true,true);const palm=win.worldToLocal(wrist.localToWorld(V3(-.004,.055,.140)));
 const drops=[];for(let i=0;i<8;i++){const c=M(GEO.coin,SKIN.coin,palm.x+(Math.random()-.5)*.11,palm.y+.54,palm.z+(Math.random()-.5)*.08,win);c.userData.live=true;c.castShadow=!window.PHONE;c.rotation.set(-1.57+(Math.random()-.5)*.9,(Math.random()-.5)*.9,Math.random()*6);drops.push(c);
  for(let f=0;f<7;f++){c.position.y=palm.y+i*.003+.54*(1-(f/6)*(f/6));await wait(16)}sfx('drop'+(i+1),{pan:rand(-.15,.15)});sfx('coin',{when:.05,v:.5+i*.07,pan:rand(-.3,.3)});buzz(10)}sfx('pour1',{v:.9});
 await wait(300);for(let k=1;k<=8;k++){setPose(between(POSE.give,POSE.fist,k/8));if(k===5)drops.forEach(c=>win.remove(c));if(k===3)sfx('fist');await wait(30)}await wait(150);sfx('arm',{pan:-.4,rate:.9});await armTo(POSE.hold,520,0,.05);await armTo(POSE.rest,480,.05,.03,2.6);
 const tight=S.round===L.rounds(S)&&S.spins===0,early=S.round===1,r=L.pay(S);if(!r){busy=false;return hud()}dry=0;if(!r.escaped)mutter(tight?'tight':r.beat?'beat':early?'early':'paid',tight||r.beat?1:.5,tight||r.beat);
 sfx('teeth');if(r.teeth>5)sfx('teeth',{when:.22,rate:1.1});sfx('growl',{when:.7,v:.45,rate:.94});sfx('grind',{when:1.5,v:.6,pan:.5});say(`Paid ${fmt(r.paid)}. He tosses you ${r.teeth} teeth.`+(r.carry?` ${r.carry} spins carried over.`:''));dressShop();save();if(links.size)sfx('chain',{when:.3,v:.6});just=[];webbed();paint(S.grid);hud();
 if(r.escaped){const was=riverTop();teach('pay',r);let sat=false;if(L.defied(S)){await wait(1500);sat=await lastBet();if(sat)await throne()}busy=false;const fresh=!S.typed&&(S.river||0)>=was&&was<5;hud();return elysium(sat,fresh?L.RIVERS[Math.min(4,S.river||0)][0]:'')}SOUND.cue(S.debt,true);teach('pay',r);await wait(1700);
 if(r.back){sfx('chest');sfx('pour2',{when:.5});say(`The Sunken Chest opens: +${fmt(r.back)} coins.`);await wait(1700)}
 if(r.washed){sfx('wash');say(`A bottle washes up: +${fmt(r.washed.n)} ${r.washed.k}.`);await wait(1700)}
 if(S.broke.length)await worn();
 if(S.faded){dressMachine();sfx('pearl',{v:.7,rate:.8});say(`Lethe: ${L.RELICS[S.faded].n} forgets what it does until your spins refill.`,3800);await wait(1900)}
 if(L.has(S,'notch')){sfx('notch');say(`One more notch: every win pays ${xT(1+S.edge*L.has(S,'notch'))}.`);await wait(1300)}
 if(L.has(S,'torch')){eagle();await wait(1500)}
 if(r.gift){sfx('buy');dressMachine();teach('own');save();hud();const q=r.gift.id&&L.RELICS[r.gift.id];await new Promise(ok=>page('A present from Dionysus',q?`<div class="gift">${thumb(q.id)}<div><b>${q.n}</b><br>${q.t}</div></div>${r.gift.to==='jar'?'<div class="quiet">Your machine is full, so it is in your storage jar</div>':''}`:'<div>Your machine and your storage jar are both full, so he leaves you 2 teeth.</div>',[['Cheers',()=>{shutPanel();ok()}]]))}
 if(r.beat||L.foe(S)){hud();await foeNews(r.beat)}if(S.debt===14&&!S.endless)setTimeout(()=>mutter('final',1,true),1800);await onward(r.blind)}
function elysium(sat,opened){const first=!won()&&!S.typed;if(!S.typed){store.set('hades-won',true);S.open=true;save()}closeDay(sat?'throne':'won');if(S.daily){S.dead=true;store.set(slot(),null)}shutOff();SOUND.hush(.5);score='off';sfx('elysium');setTimeout(()=>{if(score==='off'&&!S.dead)score='play'},9000);rain(60,2600,1);
 const done=()=>{shutPanel();S.endless=true;save();SOUND.cue(S.debt,true)},p=page('',`<h1 style="margin:0;font-size:${sat?56:64}px;line-height:.9;font-weight:normal;color:#ffd23d">${sat?'The throne is yours':'Elysium'}</h1><div style="max-width:720px">${sat?'Hades is gone. Somebody has to collect the debts, and you said no to him every single time.':'Fifteen debts cleared. Hades lets you go.'}${first?' From now on the Key to the Underworld can turn up in his shop, and you can start a run with Hades himself on your side.':''}${opened?` The river ${opened} is open now, if you want it harder.`:''}</div>${S.daily?dayCard(store.get('hades-daily')):''}${summary()}`,S.daily?[copyKnob,['Main menu',()=>{shutPanel();vacate()}]]:[['Keep going: endless debts',()=>{done();if(S.offer)visit('oracle');else go('machine')}],['Main menu',()=>{done();toTitle()}]]);p.style.background='radial-gradient(#7a5a10,#0b0807)'}
$('spin').onclick=pull;const stare=()=>{if(busy)return;audio();picking=picking==='stone'?false:'stone';say(picking?'Tap a column to turn it to stone.':'');hud()};$('stare').onclick=stare;$('toss').onclick=tossShards;$('cut').onclick=()=>{if(!busy){audio();say('');pickCut();hud()}};
$('look').onclick=()=>{if(busy)return;audio();picking=picking==='eyes'?false:'eyes';say(picking?'Tap a column to spin it again.':'');hud()};$('pay').onclick=payNow;$('pick').onclick=()=>visit('oracle');$('hunt').onclick=()=>{if(!busy){audio();say('');pickPrey();hud()}};$('dice').onclick=()=>{if(!busy){audio();picking=false;say('');useDice();hud()}};$('seed').onclick=()=>{audio();eatSeed()};$('push').onclick=()=>{audio();pushDebt()};

// ---------- start ----------
// put the room back the way it was before he grabbed you
function resetRoom(){$('fx').style.opacity=0;R.domElement.style.transform='';hand.forEach(m=>m.visible=true);grip.visible=false;document.body.classList.remove('dying','duel','film');film=pullNow=null;setPose(POSE.rest);armLive(false);torches.forEach(t=>t.off=false)}
function start(saved,seed,god=-1,river=0,day){audio();shutPanel();score='play';S=saved?L.mend(saved):day?deal(L.daily(day)):deal({seed,god,river});if(!saved)L.stock(S);busy=false;sweepUp();bonesShow();relicsDead=false;unseen=null;
 $('title').style.display=$('black').style.display='none';resetRoom();SOUND.cue(S.debt);
 dressShop();dressMachine();just=[];webbed();paint(S.grid);noWin();go('machine');say('Drag to look, tap to walk.');save();
 if(stuck())say(STUCK,6000);else if(S.spins===0&&!L.canLook(S)){if(S.round===L.rounds(S))deadline();else finishRound()}else if(S.bid)onward();else if(S.offer)visit('oracle');if(!saved){const n=(store.get('hades-runs')||0)+1;store.set('hades-runs',n);dry=0;setTimeout(()=>{if(!S.dead&&!S.count)mutter(n<2?'first':store.get('hades-throne')&&Math.random()<.35?'throne':'start',1,true)},1500)}}
// the title: what is saved, and how far you ever got
function toTitle(){SOUND.cue((store.get('hades-run')||{debt:0}).debt);if(!S.dead&&S.count+S.debt+S.relics.length>0)save();$('cont').style.display=store.get('hades-run')?'':'none';const best=store.get('hades-best')||0;$('best').textContent=best?`Best: ${best} debt${best>1?'s':''} paid${won()?' · Elysium reached':''}${(book.n.river||0)>1?` · Crossed the ${L.RIVERS[book.n.river-2][0]}`:''}${store.get('hades-throne')?' · Took the throne':''}`:'';const q=store.get('hades-daily'),now=store.get('hades-day');$('daily').textContent=now&&now.daily===today()&&!(q&&q.done)?'Daily run: go on':q&&q.day===today()?`Daily run: ${q.won?'won':q.debts+' of 15'}`:'Daily run';$('title').style.display='flex';$('card').style.display='none';look.yaw=look.pitch=0;if(score==='off')score='play'}
const ending=()=>{const r=store.get('hades-run');return r&&(r.count||r.debt)?r:null};
$('cont').onclick=()=>{const r=store.get('hades-run');if(r)start(r)};
$('new').onclick=()=>{const r=ending();const fresh=()=>newRun();if(!r)return fresh();page('New run?',`<div>You still have a run going on debt ${r.debt+1}. A new one wipes it.</div>`,[['Start over',fresh],['Keep it',shutPanel]])};
$('sow').onclick=()=>{const p=page('Use a seed',`<input id="code" maxlength="14" placeholder="ABCD-EFGH" autocomplete="off" autocapitalize="characters" spellcheck="false"><div style="max-width:560px">The same seed gives you the same run: reels, shop, shards, all of it, as long as you start with the same god and river and have the same relics unlocked. A run from a typed seed does not count for your best and unlocks nothing.${ending()?' It also wipes the run you have going.':''}</div>`,[['Start',()=>{const t=L.cleanSeed($('code').value);if(t)newRun(t);else $('code').focus()}],['Back',shutPanel]]);$('code').onkeydown=e=>{if(e.key==='Enter')p.querySelector('.many button').click()}};
$('daily').onclick=openDaily;$('help2').onclick=()=>openHelp(0);S.count=0;toTitle();
$('anyway').onclick=()=>$('rot').classList.add('off');
// phones: whole screen and sideways, where the browser lets us
const whole=()=>{const e=document.documentElement;if(!window.PHONE||document.fullscreenElement||!e.requestFullscreen)return;try{e.requestFullscreen({navigationUI:'hide'}).then(()=>screen.orientation&&screen.orientation.lock?screen.orientation.lock('landscape'):0).catch(()=>{})}catch(e){}};
if(window.PHONE)$('rot').classList.add('off');[$('cont'),$('new'),$('sow'),$('daily')].forEach(b=>b.addEventListener('click',whole));
setInterval(()=>{const v=RENDER.speed;$('fps').textContent=showFps&&v?(v.fps||'..')+' fps'+(v.lines?' '+v.lines()+'p':'')+(v.moving?' · turning '+v.moving:''):''},1000);
FONT.then(()=>{hud();drumShow()});
paint(S.grid);dressShop();hud();

// shadows: each light that matters in this view redraws its shadow in turn, one per frame
const casters={machine:[lamp,torches[0].l,torches[1].l],window:[key,torches[0].l],shop:[shopL,torches[2].l]};let beatNo=0;
new Set(Object.values(casters).flat()).forEach(l=>{l.castShadow=true;l.shadow.mapSize.set(window.PHONE?512:1024,window.PHONE?512:1024);l.shadow.bias=-.0015;l.shadow.normalBias=.012;l.shadow.radius=3;l.shadow.camera.near=.08;l.shadow.camera.far=l.distance;l.shadow.autoUpdate=false;l.shadow.needsUpdate=true});R.shadowMap.autoUpdate=true;W.traverse(o=>{if(o.isLight)o.layers.enableAll()}); // same lights in every pass, or three.js rechecks every material
// phones: only the lamps that matter where you stand, always three with shadows and three without
const SETS=window.PHONE&&{machine:[lamp,torches[0].l,torches[1].l,back,back2,hl],window:[key,torches[0].l,lamp,back,back2,hl],shop:[shopL,torches[2].l,torches[1].l,back,back2,hl],grip:[key,torches[0].l,lamp,back,back2,gripLight]};
const nearest=()=>{const p=C.position;let best='machine',d=9e9;for(const k in VIEWS){const q=VIEWS[k].p,e=Math.hypot(p.x-q[0],p.z-q[2]);if(e<d){d=e;best=k}}return HOME[best]};
if(SETS){RENDER.lamps([lamp,key,hl,back,back2,gripLight,shopL,...torches.map(t=>t.l)]);RENDER.use(SETS.machine)}
function shade(){if(SETS)return RENDER.use(SETS[grip.visible?'grip':nearest()]);const c=casters[HOME[view]];c[beatNo++%c.length].shadow.needsUpdate=true}
let lastN=0;
// ---------- the way in ----------
// While the loading screen still covers everything the game looks at every place once, and at everything that is hidden now. A phone gets each thing ready the first time it is drawn, and that used to be a short freeze in the middle of a turn
let touring=true,fall=null;
const stand=(v,x=0)=>{C.position.set(v.p[0]+x,v.p[1],v.p[2]);C.rotation.set(v.pitch,v.yaw,0)};
window.TOUR=async tell=>{const{look,rest}=LOAD,step=k=>tell(.7+.3*k);await look();await RENDER.prepare(k=>tell(.58*k),LOAD);await reflect(0,1.75,.9,[mc],k=>{tell(.58+.12*k);return look()});await look();const sp=RENDER.speed,keys=Object.keys(VIEWS),hidden=[];sp.hold=true;let k=0;
 (function look(o){if(o.isLight)return;if(!o.visible)hidden.push(o);else o.children.forEach(look)})(W);const packs=[];for(let i=0;i<hidden.length;i+=8)packs.push(hidden.slice(i,i+8));const all=keys.length+packs.length,near=()=>{if(RENDER.life)RENDER.life.near=Math.max(0,Math.min(1,1-(Math.hypot(C.position.x+5.45,C.position.z+.6)-1.8)/3))},shoot=()=>{near();shade(0);RENDER.draw(0)};
 for(const p of packs){const wide=[];p.forEach(o=>{o.visible=true;o.traverse(q=>{if(q.frustumCulled){q.frustumCulled=false;wide.push(q)}})});stand(VIEWS.machine,k*.01);shoot();p.forEach(o=>o.visible=false);wide.forEach(q=>q.frustumCulled=true);step(++k/all);await look()}
 for(const n of keys){const v=VIEWS[n];stand(v,-.02);shoot();stand(v);for(let i=0;i<(window.PHONE?6:1);i++){shoot();if(i%3===2)await look()}await rest();step(++k/all)}
 sp.hold=false;fall=DROP[0]};
// then the camera drops from under the roof to the machine, lands a little too deep and comes back up
const DROP=[{y:5.2,z:2.05,pitch:-1.02},{y:1.38,z:1.60,pitch:-.13}],THUD=640;
window.ARRIVE=()=>{const t=$('title');touring=false;if(calmer){fall=null;stand(VIEWS.machine);return()=>setTimeout(drawAhead,900)}t.classList.add('wait');document.body.classList.add('film');const go=async(a,b,ms,e,q)=>{const t0=performance.now();for(;;){const u=Math.min(1,(performance.now()-t0)/ms),f=e(u),h=q(u);fall={y:a.y+(b.y-a.y)*f,z:a.z+(b.z-a.z)*f,pitch:a.pitch+(b.pitch-a.pitch)*h};await frame();if(u===1)return}},m={y:VIEWS.machine.p[1],z:VIEWS.machine.p[2],pitch:VIEWS.machine.pitch};
 return async()=>{await go(DROP[0],DROP[1],THUD,u=>u*u,u=>u*u*u*(u*(6*u-15)+10));shake=Math.max(shake,.55);sfx('slam',{v:.7});buzz(30);document.body.classList.remove('film');t.classList.remove('wait');await go(DROP[1],m,420,u=>1-Math.pow(1-u,3),u=>1-Math.pow(1-u,3));fall=null;document.body.classList.remove('film');setTimeout(drawAhead,600)}};
(function loop(n){requestAnimationFrame(loop);n=n||0;if(touring){lastN=n;return}if(window.PHONE&&n&&n-lastN<12)return; // no phone needs more than 60 a second
 const beats=Math.min(6,Math.max(.2,(n-lastN)/16.7)),ease=k=>1-Math.pow(1-k,beats);lastN=n; // the same speed however many frames there are
 if(lean&&!up('card','block'))lean=null;const v=VIEWS[view],p=lean||v.p;C.position.x+=(p[0]-C.position.x)*ease(.09);C.position.y+=(p[1]-C.position.y)*ease(.09);C.position.z+=(p[2]-C.position.z)*ease(.09);
 let dy=v.yaw+look.yaw-C.rotation.y;dy=Math.atan2(Math.sin(dy),Math.cos(dy));C.rotation.y+=dy*ease(.1);C.rotation.x+=(v.pitch+look.pitch-C.rotation.x)*ease(.1);
 if(window.PHONE&&Math.abs(dy)<.0016&&Math.abs(v.pitch+look.pitch-C.rotation.x)<.0016&&Math.hypot(p[0]-C.position.x,p[1]-C.position.y,p[2]-C.position.z)<.0025){C.position.set(...p);C.rotation.y=v.yaw+look.yaw;C.rotation.x=v.pitch+look.pitch}
 if(fall){C.position.set(v.p[0],fall.y,fall.z);C.rotation.set(fall.pitch,v.yaw,0)}
 torches.forEach((o,i)=>{const k=Math.sin(n/90+i*2)*.5+Math.sin(n/37+i)*.5;o.f.visible=!o.off;o.f.scale.y=1+k*.1;o.l.intensity=o.off?.08:.8+k*.12});
 lamp.intensity=torches[0].off?.25:.85+Math.sin(n/90)*.07+Math.sin(n/37)*.05+Math.random()*.04;
 const wild=n<party&&!calmer,chase=Math.floor(n/(wild?70:busy?60:220));orbT.value=n/1000;lights.forEach((b,i)=>{const on=(i+chase)%(wild?2:4)===0;b.material.emissiveIntensity=on?wild?2.6:1.5:.05;b.glow.visible=on;if(bulbs&&bulbs.userData.lit.array[i]!==Math.fround(b.material.emissiveIntensity)){bulbs.userData.lit.array[i]=b.material.emissiveIntensity;bulbs.userData.lit.needsUpdate=true}});
 const near=$('black').style.display==='flex'?0:Math.max(0,Math.min(1,1-(Math.hypot(C.position.x+5.45,C.position.z+.6)-1.8)/3));
 ambience(n,near);mood(n);looting(n);
 const br=Math.sin(n/1000/4.6*Math.PI*2);watching(n,ease,near,br);hounding(n,near);heat.value=window.PHONE?1:1+.30*br+.06*Math.sin(n/97);eyeFire.position.y=window.PHONE?(RENDER.life.rise||0)*2.4:0; // his arm stays on the stone, his shoulder goes with his chest
 fires.forEach(f=>f.uniforms.time.value=n/1000);candles.forEach(g=>g.children.forEach(q=>{if(q.userData.face)q.rotation.y=C.rotation.y-(g.userData.turn||0)}));
 embers.forEach((e,i)=>{e.position.y+=(.004+(i%4)*.0015)*beats;e.position.x+=Math.sin(n/200+i)*.002;if(e.position.y>2.6)e.position.set(Math.random()*1.5-.75,1.1,.05)});
 back.intensity=back2.intensity=1.5+Math.sin(n/90)*.3+Math.random()*.25;
 eyeGlow.color.setScalar(near>.6?2.2+(window.PHONE?0:Math.max(0,br)*.9):2.0);
 pillars.forEach((pl,i)=>{const u=pl.userData;u.glow.opacity=.6+Math.sin(n/300+i)*.3;});holding(n,ease,beats);
 const t=n-(lever.userData.t||-9e9);lever.rotation.x=t<500?Math.sin(t/500*Math.PI)*1.4:0;
 forging(n,beats);gripLight.intensity=grip.visible?.55:0;moonGlow.opacity=moonGlow.userData.full?.65+Math.sin(n/220)*.35:0;
 tapping(n);drumFingers(n);snoring(n);oracling(n,ease);drumming(n);flicker(n);rolling();stir(n);signs();const jolt=calmer?.004:.03,sx=(Math.random()-.5)*shake*jolt,sy=(Math.random()-.5)*shake*jolt;if(window.PHONE)Object.assign(RENDER.life,{veil:veil.visible,near,breath:br,eyes:Math.max(0,br)*.9,lamp:HOME[view]==='machine'?lamp:null,x:sx*.2,y:sy*.36});else{C.position.x+=sx;C.position.y+=sy}shake*=Math.pow(.88,beats);
 const F=film||window.__t&&__t.free;if(F){C.position.set(...F.p);C.lookAt(...F.t);C.fov=F.fov||30;C.updateProjectionMatrix()}shade(n);RENDER.draw(n/1000);if(F){C.rotation.set(0,v.yaw,0);RENDER.fit()}if(!window.PHONE){C.position.x-=sx;C.position.y-=sy}})();
window.__t={lastBet,throne,guest,anvil,swing,strike,stage,smith,openForge,openDaily,pickRiver,riverPic,newRun,closeDay,dayText,vacate,get film(){return film},set film(v){film=v},bargain,speak,mutter,TALK,onward,forkEnd,lash,bloomUp,gridT,VIEWS,animateWins,slam,gaze,hounds,heat,eyeFire,head,neck,skull,chest,bust,mane,face,cloak,hand,pin,HEAD,get view(){return view},get held(){return held},HOLD,pillars,look,visit,get busy(){return busy},get tempo(){return tempo},set tempo(t){tempo=t},roll,W,C,R,lights:{lamp,key,hl,back,back2,shopL,torches},reflect:()=>reflect(0,1.75,.9,[mc]),get S(){return S},animate,choose,takeShard,luckTurn,shards,sib,bonesShow,paintShard,get chosen(){return chosen},grip,spill,rain,payout,arm,between,POSE,setPose,armTo,upper,fore,wrist,fingers,doom,skulls,saved,go,payNow,foeNews,foeCard,pickGod,teach,book,swallow,finishRound,pull,death,dressShop,dressMachine,hud,paint,turnStone,boxNews,pickCut,get trinkets(){return trinkets},set S(v){S=v},STIR,emblem,openScroll,openHelp,openSettings,openWhy,showStore,showPillar,tellTile,tossShards,explain,elysium,tartarus,toTitle,start,pourOn,shutOff,stowShow,mark,tilePic,pithos,desk,thumb,get last(){return lastRes}};
})();
