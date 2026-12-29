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

// breathing and crackling, louder the closer you stand to him
let amb;
function ambience(n,near){if(!AC)return;
 if(!amb){const buf=AC.createBuffer(1,AC.sampleRate*2,AC.sampleRate),d=buf.getChannelData(0);let last=0;for(let i=0;i<d.length;i++){last=last*.6+(Math.random()*2-1)*.4;d[i]=last*1.8}
  const G=(v,to)=>{const g=AC.createGain();g.gain.value=v;g.connect(to||AC.destination);return g},F=(type,f,q,to)=>{const x=AC.createBiquadFilter();x.type=type;x.frequency.value=f;x.Q.value=q;x.connect(to);return x},
   noise=to=>{const src=AC.createBufferSource();src.buffer=buf;src.loop=true;src.connect(to);src.start(0,Math.random())};
  const master=G(0),breath=G(0,master),air=F('bandpass',300,1.4,breath);noise(air);
  const growl=G(0,master),low=F('lowpass',380,3,growl);[52,78.5].forEach(f=>{const o=AC.createOscillator();o.type='sawtooth';o.frequency.value=f;o.connect(low);o.start()});
  const roar=G(0),rf=F('lowpass',420,.7,roar);noise(rf);
  amb={buf,master,breath,air,growl,roar,next:0}}
 const t=AC.currentTime,c=(n/1000)%4.6,hump=(a,b)=>c>a&&c<b?Math.sin((c-a)/(b-a)*Math.PI):0,inh=hump(0,1.7),ex=hump(2.1,4.3);
 amb.master.gain.setTargetAtTime(near*near,t,.3);
 amb.breath.gain.setTargetAtTime(inh*.3+ex*.55,t,.08);
 amb.air.frequency.setTargetAtTime(inh?330+inh*420:ex?260-ex*60:250,t,.1);
 amb.growl.gain.setTargetAtTime(ex*.11,t,.1);
 amb.roar.gain.setTargetAtTime(.008+near*near*.1*(.8+Math.random()*.4),t,.1);
 // pops and snaps
 if(t>amb.next){amb.next=t+.03+Math.random()*(near>.5?.16:.5);const src=AC.createBufferSource(),g=AC.createGain(),f=AC.createBiquadFilter();src.buffer=amb.buf;f.type='highpass';f.frequency.value=900+Math.random()*2600;
  g.gain.setValueAtTime((.015+near*near*.22)*Math.random(),t);g.gain.exponentialRampToValueAtTime(.001,t+.012+Math.random()*.03);src.connect(f);f.connect(g);g.connect(AC.destination);src.start(t,Math.random()*1.5,.06)}
 return inh+ex}

// ---------- renderer ----------
const R=new THREE.WebGLRenderer({antialias:false,powerPreference:'high-performance'});
R.setPixelRatio(1);R.setSize(innerWidth,innerHeight);R.domElement.style.imageRendering='pixelated';document.body.prepend(R.domElement);
// draw small, then scale up with dithering: the chunky retro look
const LOW=270,rt=new THREE.WebGLRenderTarget(480,LOW,{minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter});
const postScene=new THREE.Scene(),postCam=new THREE.OrthographicCamera(-1,1,1,-1,0,1);
const postMat=new THREE.ShaderMaterial({uniforms:{t:{value:rt.texture},res:{value:new THREE.Vector2(480,LOW)},time:{value:0}},
 vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',
 fragmentShader:`uniform sampler2D t;uniform vec2 res;uniform float time;varying vec2 v;
 float bayer(vec2 p){vec2 a=mod(p,4.);float x=mod(a.x,2.),y=mod(a.y,2.);float hi=mod(floor(a.x/2.)*2.+floor(a.y/2.)*3.,4.);float lo=mod(x*2.+y*3.,4.);return (lo*4.+hi)/16.;}
 void main(){vec2 p=floor(v*res);vec3 c=texture2D(t,(p+.5)/res).rgb;
  c=pow(c,vec3(.92));c*=vec3(1.02,1.0,.92);
  float n=fract(sin(dot(p+floor(time*12.),vec2(12.9898,78.233)))*43758.5453);
  c+=(n-.5)*.035;
  c=floor(c*24.+bayer(p))/24.;
  vec2 d=v-.5;c*=1.-dot(d,d)*1.25;
  gl_FragColor=vec4(c,1.);}`,depthTest:false,depthWrite:false});
postScene.add(new THREE.Mesh(new THREE.PlaneGeometry(2,2),postMat));
const W=new THREE.Scene();W.background=new THREE.Color(0x070605);W.fog=new THREE.Fog(0x070605,3.5,13);
const C=new THREE.PerspectiveCamera(58,innerWidth/innerHeight,.05,60);C.rotation.order='YXZ';
function fit(){C.aspect=innerWidth/innerHeight;C.fov=C.aspect<1?82:58;C.updateProjectionMatrix();R.setSize(innerWidth,innerHeight);const w=Math.round(LOW*C.aspect);rt.setSize(w,LOW);postMat.uniforms.res.value.set(w,LOW)}
addEventListener('resize',fit);fit();

function canvas(w,h,draw){const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');if(draw)draw(g,w,h);const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.userData={c,g};t.magFilter=THREE.NearestFilter;return t}
const mat=o=>new THREE.MeshPhongMaterial(Object.assign({flatShading:true,shininess:6},o)),basic=o=>new THREE.MeshBasicMaterial(o);
const clay=mat({color:0xc96a32}),ink=mat({color:0x1d1612}),bronze=mat({color:0xa87a2c}),rust=mat({color:0x6e3a20}),stone=mat({color:0x4a4240}),bone=mat({color:0xd8ccb0}),skin=mat({color:0x6d6a78});
function M(geo,m,x,y,z,p){const o=new THREE.Mesh(geo,m);o.position.set(x,y,z);(p||W).add(o);return o}
const box=(a,b,c)=>new THREE.BoxGeometry(a,b,c),cyl=(a,b,h,n)=>new THREE.CylinderGeometry(a,b,h,n||12),ball=r=>new THREE.SphereGeometry(r,14,10),cone=(r,h,n)=>new THREE.ConeGeometry(r,h,n||10),ring=(r,t)=>new THREE.TorusGeometry(r,t,8,20),plane=(a,b)=>new THREE.PlaneGeometry(a,b);
function group(x,y,z,p){const g=new THREE.Group();g.position.set(x,y,z);(p||W).add(g);return g}

// ---------- room ----------
function meander(g,y,w){g.strokeStyle=INK;g.lineWidth=7;for(let x=0;x<w;x+=64){g.beginPath();[[0,48],[54,48],[54,0],[10,0],[10,32],[38,32],[38,16],[24,16]].forEach(p=>g.lineTo(x+p[0],y+p[1]));g.stroke()}}
function warrior(g,x,y){g.fillStyle=g.strokeStyle=INK;g.beginPath();g.arc(x,y,20,0,7);g.fill();g.fillRect(x-4,y-36,30,10);g.beginPath();[[-22,22],[22,22],[10,100],[-10,100]].forEach(p=>g.lineTo(x+p[0],y+p[1]));g.fill();g.lineWidth=11;g.beginPath();g.moveTo(x-6,y+95);g.lineTo(x-30,y+160);g.moveTo(x+6,y+95);g.lineTo(x+32,y+160);g.moveTo(x+40,y-40);g.lineTo(x+40,y+160);g.stroke();g.beginPath();g.arc(x-30,y+55,32,0,7);g.fill();g.strokeStyle=CLAY;g.lineWidth=4;g.beginPath();g.arc(x-30,y+55,20,0,7);g.stroke()}
const speckle=(g,w,h,n,a)=>{for(let i=0;i<n;i++){g.fillStyle=Math.random()<.5?'rgba(0,0,0,'+a+')':'rgba(255,200,150,'+a/3+')';g.fillRect(Math.random()*w,Math.random()*h,2+Math.random()*3,2+Math.random()*3)}};
const px=(g,c,x,y,w,h)=>{g.fillStyle=c;g.fillRect(x|0,y|0,w|0,h|0)};
const grime=(g,w,h,n)=>{for(let i=0;i<n;i++)px(g,Math.random()<.6?'rgba(0,0,0,.35)':'rgba(190,170,130,.14)',Math.random()*w,Math.random()*h,1+Math.random()*2,1+Math.random()*2)};
const wallT=canvas(128,128,(g,w,h)=>{px(g,'#16110e',0,0,w,h);
 for(let row=0;row<6;row++)for(let x=-(row%2)*20;x<w;){const bw=30+Math.random()*16|0,v=52+Math.random()*30|0,y=row*21.4;px(g,`rgb(${v+8},${v},${v-8})`,x+1,y+1,bw-2,20);px(g,'rgba(255,230,190,.12)',x+1,y+1,bw-2,2);px(g,'rgba(0,0,0,.35)',x+1,y+17,bw-2,4);x+=bw}
 grime(g,w,h,900);for(let i=0;i<9;i++){const x=Math.random()*w;px(g,'rgba(40,55,25,.35)',x,0,2+Math.random()*5,20+Math.random()*80)}});wallT.repeat.set(5,2);
const floorT=canvas(128,128,(g,w,h)=>{px(g,'#1b130d',0,0,w,h);
 for(let row=0;row<6;row++)for(let x=-(row%2)*14;x<w;x+=28){if(Math.random()<.18)continue;const v=34+Math.random()*26|0;px(g,`rgb(${v+6},${v},${v-6})`,x+1,row*21.4+1,25+Math.random()*2,18+Math.random()*2)}
 grime(g,w,h,1300);for(let i=0;i<8;i++)px(g,'rgba(70,42,22,.55)',Math.random()*w,Math.random()*h,8+Math.random()*18,5+Math.random()*10)});floorT.repeat.set(5,4);
const rustT=canvas(64,64,(g,w,h)=>{px(g,'#6a5a48',0,0,w,h);for(let i=0;i<260;i++)px(g,['#4a3a2c','#8a4a22','#7a6a55','#3a2a1e','#9a5a2a'][Math.random()*5|0],Math.random()*w,Math.random()*h,1+Math.random()*4,1+Math.random()*3);for(let i=0;i<7;i++)px(g,'rgba(30,15,8,.5)',Math.random()*w,Math.random()*h,1,8+Math.random()*24)});
// cracked black-figure pottery panel
const panelT=hero=>canvas(96,128,(g,w,h)=>{px(g,'#8a4a24',0,0,w,h);px(g,INK,0,0,w,6);px(g,INK,0,h-6,w,6);
 for(let x=2;x<w;x+=12){[10,h-18].forEach(y=>{px(g,INK,x,y,10,2);px(g,INK,x+8,y,2,8);px(g,INK,x+2,y+6,8,2);px(g,INK,x+2,y+3,4,2)})}
 g.fillStyle=g.strokeStyle=INK;g.lineWidth=4;
 g.beginPath();g.arc(48,42,9,0,7);g.fill();g.beginPath();[[36,52],[60,52],[56,86],[40,86]].forEach(p=>g.lineTo(p[0],p[1]));g.fill();
 g.beginPath();g.moveTo(43,84);g.lineTo(34,106);g.moveTo(53,84);g.lineTo(66,106);g.moveTo(38,58);g.lineTo(24,70);g.moveTo(58,58);g.lineTo(74,48);g.stroke();
 if(hero){g.beginPath();g.arc(24,72,13,0,7);g.fill();g.fillRect(74,26,3,82);g.fillRect(42,28,18,5)}else{g.beginPath();g.arc(74,42,9,0,7);g.fill();g.beginPath();g.moveTo(60,30);g.lineTo(74,38);g.lineTo(84,26);g.stroke()}
 grime(g,w,h,420);g.strokeStyle='rgba(15,10,8,.8)';g.lineWidth=1;g.beginPath();let x=Math.random()*w,y=0;while(y<h){g.lineTo(x,y);x+=Math.random()*18-9;y+=6+Math.random()*10}g.stroke()});
const wm=mat({map:wallT});
const seg=(a,b)=>new THREE.PlaneGeometry(a,b,8,4);
M(seg(14,4.4),wm,0,2.2,-2.6);M(seg(14,4.4),wm,0,2.2,6).rotation.y=Math.PI;
M(seg(11,4.4),wm,-5.5,2.2,.5).rotation.y=Math.PI/2;M(seg(11,4.4),wm,7,2.2,.5).rotation.y=-Math.PI/2;
[[-2.15,1],[2.15,0]].forEach(([x,h])=>{M(box(1.08,1.42,.08),mat({map:rustT,color:0x776a60}),x,1.65,-2.56);M(plane(.94,1.28),mat({map:panelT(h)}),x,1.65,-2.51)});
M(plane(14,11),mat({map:floorT}),0,0,.5).rotation.x=-Math.PI/2;
M(plane(14,11),mat({color:0x0d0a08}),0,4.4,.5).rotation.x=Math.PI/2;
// chains
[[-1.75,-1.7],[1.85,-1.9]].forEach(([x,z])=>{for(let i=0;i<15;i++){const l=M(ring(.05,.014),mat({color:0x4a423a,shininess:30}),x,4.35-i*.085,z);l.rotation.y=i%2?Math.PI/2:0}});
W.add(new THREE.AmbientLight(0x8a9a80,.34));
// Greek torches: wooden shaft, bronze cup, layered flame
const wood=mat({color:0x5a3518}),flames=[[.16,.5,0xd4380c],[.11,.38,0xff8a1f],[.06,.26,0xffe27a]];
const torches=[[-2.12,-2.42],[2.12,-2.42],[6.8,1.5]].map(([x,z])=>{
 M(box(.12,.24,.06),ink,x,2.42,z-.1);M(cyl(.045,.028,.55,8),wood,x,2.52,z);M(cyl(.12,.06,.14,8),bronze,x,2.84,z);M(ring(.12,.018),bronze,x,2.91,z).rotation.x=Math.PI/2;
 const f=group(x,2.9,z);flames.forEach(([r,h,c],k)=>M(cone(r,h,7),basic({color:c,fog:false}),0,h/2,k*.05,f));
 const l=new THREE.PointLight(0xff7a2a,1,6.5);l.position.set(x*.93,2.95,z+.5);W.add(l);return{f,l}});
// firelight on the machine, as if from a torch above the player
const lamp=new THREE.PointLight(0xffb060,1.1,5.5,1.4);lamp.position.set(0,2.75,.45);W.add(lamp);

// ---------- slot machine ----------
const mc=group(0,0,-1.2);
// aged bronze with verdigris and dents
const patT=canvas(96,96,(g,w,h)=>{px(g,'#7a5a2c',0,0,w,h);for(let i=0;i<500;i++)px(g,['#5c421f','#8e6c34','#6b4a22','#a8823e','#4a3418'][Math.random()*5|0],Math.random()*w,Math.random()*h,1+Math.random()*5,1+Math.random()*4);
 for(let i=0;i<26;i++){const x=Math.random()*w,y=Math.random()*h;px(g,'rgba(60,120,95,.55)',x,y,2+Math.random()*7,2+Math.random()*4);px(g,'rgba(60,120,95,.3)',x+1,y,2,6+Math.random()*16)}
 for(let i=0;i<40;i++){const x=Math.random()*w,y=Math.random()*h;px(g,'rgba(20,10,4,.6)',x,y,2+Math.random()*6,1);px(g,'rgba(255,220,150,.35)',x,y+1,2+Math.random()*6,1)}});
patT.repeat.set(.9,.9);
const bz=mat({map:patT,shininess:45,specular:0x886633}),bzD=mat({map:patT,color:0x6a5a48,shininess:30}),brass=mat({color:0xb08a35,shininess:50,specular:0x55401c});
const rr=(p,x0,y0,x1,y1,r)=>{p.moveTo(x0+r,y0);p.lineTo(x1-r,y0);p.quadraticCurveTo(x1,y0,x1,y0+r);p.lineTo(x1,y1-r);p.quadraticCurveTo(x1,y1,x1-r,y1);p.lineTo(x0+r,y1);p.quadraticCurveTo(x0,y1,x0,y1-r);p.lineTo(x0,y0+r);p.quadraticCurveTo(x0,y0,x0+r,y0);return p};
const slab=(shape,depth,bev,m,z,x,y)=>M(new THREE.ExtrudeGeometry(shape,{depth,bevelEnabled:true,bevelThickness:bev,bevelSize:bev,bevelSegments:1,curveSegments:8}),m,x||0,y||0,z,mc);
// thick casing with an arched top and a deep hole for the drums
const shell=new THREE.Shape();shell.moveTo(-1.1,.55);shell.lineTo(1.1,.55);shell.quadraticCurveTo(1.22,1.3,1.1,2.12);shell.quadraticCurveTo(1.15,2.3,.86,2.32);shell.quadraticCurveTo(.55,2.74,0,2.76);shell.quadraticCurveTo(-.55,2.74,-.86,2.32);shell.quadraticCurveTo(-1.15,2.3,-1.1,2.12);shell.quadraticCurveTo(-1.22,1.3,-1.1,.55);
shell.holes.push(rr(new THREE.Path(),-.9,.65,.9,2.07,.09));
slab(shell,.3,.05,bz,.08);
const lip=rr(new THREE.Shape(),-.96,.59,.96,2.13,.12);lip.holes.push(rr(new THREE.Path(),-.88,.67,.88,2.05,.07));slab(lip,.04,.02,brass,.43);
M(box(2.06,1.7,.4),bzD,0,1.4,-.17,mc);
// five curved drums, each showing one column of the reel canvas
const gridT=canvas(250,200);gridT.userData.g.scale(.5,.5);
const drumMat=basic({map:gridT,vertexColors:true});
for(let c=0;c<5;c++){const geo=new THREE.PlaneGeometry(.322,1.42,1,14),p=geo.attributes.position,uv=geo.attributes.uv,col=[];
 for(let k=0;k<p.count;k++){const t=p.getY(k)/.71;p.setZ(k,Math.cos(t*1.25)*.2);uv.setX(k,(c+uv.getX(k))/5);const l=1.05-Math.pow(Math.abs(t),2.6)*.68;col.push(l,l*.96,l*.88)}
 geo.setAttribute('color',new THREE.Float32BufferAttribute(col,3));geo.computeVertexNormals();M(geo,drumMat,(c-2)*.35,1.36,.09,mc)}
M(box(1.8,1.45,.02),ink,0,1.36,.075,mc);
for(let c=0;c<6;c++){const x=(c-2.5)*.35;M(box(.024,1.42,.1),bzD,x,1.36,.27,mc)}
// pointers either side of the drums
[-1,1].forEach(d=>{M(cone(.055,.12,4),basic({color:0xc8321e}),d*.9,1.36,.47,mc).rotation.z=d*Math.PI/2});
// rivets and fire-gem lights around the window
for(let i=0;i<9;i++)[.595,2.125].forEach(y=>M(ball(.026),brass,-.88+i*.22,y,.49,mc));
const lights=[];[-1.04,1.04].forEach(x=>{for(let i=0;i<7;i++){const y=.76+i*.205;M(ring(.038,.014),brass,x,y,.44,mc);lights.push(M(ball(.032),basic({color:0x553311}),x,y,.44,mc))}});
// marquee: what you owe
const signT=canvas(160,44);
const sf=rr(new THREE.Shape(),-.55,2.2,.55,2.52,.09);slab(sf,.06,.025,brass,.42);
M(plane(1,.275),basic({map:signT}),0,2.36,.515,mc);
function marquee(n,label){const g=signT.userData.g;px(g,'#120a06',0,0,160,44);g.textAlign='center';g.fillStyle='#8a5a30';g.font='bold 11px monospace';g.fillText(label,80,13);g.fillStyle='#ffb43c';g.font='bold 27px monospace';g.fillText(n,80,37);for(let y=0;y<44;y+=3)px(g,'rgba(0,0,0,.3)',0,y,160,1);signT.needsUpdate=true}
M(ball(.11),brass,0,2.66,.42,mc);[-1,1].forEach(d=>{M(cone(.04,.2,6),brass,d*.11,2.76,.42,mc).rotation.z=-d*.6;M(ball(.022),basic({color:0x2fe0c8}),d*.045,2.68,.52,mc)});
// coin mouth with teeth, tray under it
slab(rr(new THREE.Shape(),-.62,.14,.62,.56,.16),.4,.04,bz,.02);
M(box(.62,.2,.04),basic({color:0x080403}),0,.36,.47,mc);
for(let i=0;i<7;i++){M(cone(.028,.08,4),bone,-.24+i*.08,.435,.5,mc).rotation.x=Math.PI;if(i<6)M(cone(.025,.06,4),bone,-.2+i*.08,.29,.5,mc)}
M(box(.86,.04,.32),brass,0,.14,.6,mc);M(box(.9,.09,.05),brass,0,.19,.77,mc);[-.45,.45].forEach(x=>M(box(.05,.09,.32),brass,x,.19,.6,mc));
const gold=mat({color:0xd8ac30,emissive:0x2a1a00,shininess:80});for(let i=0;i<18;i++){const c=M(cyl(.045,.045,.014,8),gold,(Math.random()-.5)*.7,.17+Math.random()*.04,.58+Math.random()*.13,mc);c.rotation.set(Math.random()*.6,0,Math.random()*.6)}
// lion paws and plinth
M(box(2.3,.14,.9),mat({map:rustT,color:0x4a4038}),0,.07,-.05,mc);
[-.92,.92].forEach(x=>{M(cyl(.13,.19,.4,7),bzD,x,.34,.12,mc);const q=M(ball(.2),bz,x,.2,.24,mc);q.scale.set(1,.6,1.1);[-.1,0,.1].forEach(t=>M(ball(.065),brass,x+t,.16,.43,mc))});
// pipe down the left, lever on the right
[[-1.27,1.7,1.1],[-1.27,.75,.5]].forEach(a=>M(cyl(.055,.055,a[2],8),bzD,a[0],a[1],0,mc));[2.25,1.15,.55].forEach(y=>M(ring(.07,.022),brass,-1.27,y,0,mc).rotation.x=Math.PI/2);
M(cyl(.2,.2,.16,10),bzD,1.24,1.1,.15,mc).rotation.z=Math.PI/2;M(cyl(.1,.1,.2,8),brass,1.26,1.1,.15,mc).rotation.z=Math.PI/2;
const lever=group(1.34,1.1,.15,mc);M(cyl(.045,.065,.82,8),brass,.03,.42,0,lever);M(ring(.06,.022),bzD,.03,.8,0,lever).rotation.x=Math.PI/2;M(ball(.15),mat({color:0xa01c10,shininess:90,specular:0xffaa88,flatShading:false}),.03,.93,0,lever);

// pottery icons, drawn once
function drawIcon(g,i,col,bg){g.fillStyle=g.strokeStyle=col;g.lineCap='round';g.lineJoin='round';g.lineWidth=7;
 const P=(pts)=>{g.beginPath();pts.forEach(p=>g.lineTo(p[0],p[1]));g.fill()},O=(x,y,r)=>{g.beginPath();g.arc(x,y,r,0,7);g.fill()},S_=(pts)=>{g.beginPath();pts.forEach(p=>g.lineTo(p[0],p[1]));g.stroke()};
 if(i===0){P([[34,22],[56,22],[58,58],[82,66],[82,80],[34,80]]);S_([[34,30],[12,18]]);S_([[34,42],[12,34]]);S_([[34,54],[16,50]])}
 if(i===1){[[34,38],[50,38],[66,38],[42,54],[58,54],[50,70]].forEach(p=>O(p[0],p[1],10));S_([[50,26],[56,12],[72,14]])}
 if(i===2){g.beginPath();g.ellipse(50,55,28,34,0,0,7);g.fill();P([[24,30],[26,8],[44,24]]);P([[76,30],[74,8],[56,24]]);g.fillStyle=bg;O(39,42,11);O(61,42,11);g.fillStyle=col;O(39,42,5);O(61,42,5)}
 if(i===3){g.beginPath();g.arc(30,50,40,-1.2,1.2);g.stroke();g.lineWidth=3;S_([[44,13],[44,87]]);g.lineWidth=6;S_([[14,50],[88,50]]);P([[94,50],[76,40],[76,60]])}
 if(i===4){g.beginPath();g.arc(50,48,28,Math.PI,0);g.fill();P([[22,48],[78,48],[76,86],[60,86],[56,62],[44,62],[40,86],[24,86]]);g.lineWidth=10;g.beginPath();g.arc(50,34,28,3.6,5.8);g.stroke()}
 if(i===5){S_([[50,90],[50,12]]);S_([[24,16],[26,42],[74,42],[76,16]]);P([[50,4],[42,18],[58,18]]);P([[24,8],[16,22],[32,22]]);P([[76,8],[68,22],[84,22]])}
 if(i===6)P([[62,6],[24,56],[46,56],[34,94],[80,40],[56,40]]);
 if(i===7){g.lineWidth=9;S_([[50,92],[50,46]]);S_([[28,8],[30,40],[50,48],[70,40],[72,8]]);P([[28,2],[20,20],[36,20]]);P([[72,2],[64,20],[80,20]]);O(50,92,7)}
}
const SIG={echo:['#2a6cff','E'],gold:['#ffd23d','G'],tooth:['#f4ecd8','T'],ember:['#ff4a1f','+']};
// Hermes, Dionysus, Athena, Artemis, Ares, Poseidon, Zeus, Hades
const HUE=['#ffbe1a','#c45cff','#fff6e0','#7ee89a','#ff3b2a','#3d8bff','#fbff4a','#2ff0d0'];
const tiles=[];for(let i=0;i<8;i++){const c=document.createElement('canvas');c.width=c.height=100;const g=c.getContext('2d'),bg='#261b13';px(g,bg,0,0,100,100);
 g.save();g.translate(4,6);drawIcon(g,i,'#000000','#000000');g.restore();
 if(i===6){g.save();g.strokeStyle='#3d6bff';g.lineWidth=11;g.lineJoin='round';g.beginPath();[[62,6],[24,56],[46,56],[34,94],[80,40],[56,40]].forEach(p=>g.lineTo(p[0],p[1]));g.closePath();g.stroke();g.restore()}
 drawIcon(g,i,HUE[i],bg);grime(g,100,100,35);tiles.push(c)}
function paint(grid,hi,blur){const g=gridT.userData.g;g.fillStyle='#261b13';g.fillRect(0,0,500,400);
 for(let k=0;k<20;k++){const x=k%5*100,y=(k/5|0)*100,c=grid[k],spinning=blur&&k%5>=blur.done;
  g.globalAlpha=hi&&!hi.includes(k)?.35:1;
  if(spinning){const o=(performance.now()*.9+k%5*37)%100,n=(performance.now()*.009|0)+k;g.save();g.beginPath();g.rect(x,y,100,100);g.clip();g.drawImage(tiles[n%8],x+4,y+o+4,92,92);g.drawImage(tiles[(n+3)%8],x+4,y+o-96,92,92);g.restore()}
  else g.drawImage(tiles[c.i],x,y,100,100);
  if(!spinning&&c.s){const[col,ch]=SIG[c.s];g.strokeStyle=col;g.lineWidth=7;g.strokeRect(x+7,y+7,86,86);g.fillStyle=col;g.beginPath();g.arc(x+80,y+80,15,0,7);g.fill();g.fillStyle=INK;g.font='bold 22px Georgia';g.textAlign='center';g.fillText(ch,x+80,y+88)}
  if(hi&&hi.includes(k)){g.strokeStyle='#fff3b0';g.lineWidth=6;g.strokeRect(x+3,y+3,94,94)}
  g.globalAlpha=1}
 gridT.needsUpdate=true}

// ---------- Hades' window (left wall) ----------
const win=group(-5.45,0,-.6);win.rotation.y=Math.PI/2;
M(plane(1.7,1.5),basic({color:0x050303}),0,1.85,.01,win);
[[0,2.66,2,.14],[0,1.04,2,.14],[-.92,1.85,.14,1.76],[.92,1.85,.14,1.76]].forEach(a=>M(box(a[2],a[3],.55),stone,a[0],a[1],.1,win));
// green hellfire behind him: flat flame tongues in three layers
const glowM=c=>basic({color:c,fog:false,side:THREE.DoubleSide});
const tongue=(w,h,lean)=>{const p=new THREE.Shape();p.moveTo(-w,0);p.quadraticCurveTo(-w*1.1,h*.35,-w*.3,h*.55);p.quadraticCurveTo(-w*.55,h*.75,lean,h);p.quadraticCurveTo(w*.15,h*.65,w*.6,h*.6);p.quadraticCurveTo(w*1.2,h*.3,w,0);return new THREE.ShapeGeometry(p,6)};
const hellfire=[];[[0x0a4a22,1,.022],[0x17a048,.72,.028],[0x52d860,.36,.034]].forEach(([c,k,z],layer)=>{const m=glowM(c);
 [-.72,-.55,-.38,-.18,.02,.22,.4,.56,.72].forEach((x,i)=>{const h=(.75+((i*7+layer*3)%5)*.17+(Math.abs(x)>.35?.3:0))*k,f=M(tongue(.15*(.5+k*.5),h,(i%2?.07:-.07)),m,x+layer*.02,1.11,z,win);hellfire.push(f)})});
const embers=[];for(let i=0;i<14;i++)embers.push(M(box(.018,.018,.005),glowM(0xaaff90),Math.random()*1.5-.75,1.1+Math.random()*1.4,.05,win));
const hades=group(0,0,.06,win);
const flesh=mat({color:0x5f6e66,shininess:18,specular:0x335544}),shade=mat({color:0x252c2a}),hair=mat({color:0x161c1e,shininess:40,specular:0x2a5548}),iron=mat({color:0x2a2622,shininess:60,specular:0x667755}),black=basic({color:0x010201}),fang=mat({color:0xb8b090});
const head=group(.06,1.93,0,hades);head.scale.setScalar(1.18);head.rotation.z=-.05;
const skull=M(new THREE.IcosahedronGeometry(.3,1),flesh,0,.02,0,head);skull.scale.set(.9,1.15,.55);
// gaunt jaw and hollow cheeks
M(cyl(.17,.09,.2,6),flesh,0,-.22,.03,head).scale.z=.7;
[-1,1].forEach(d=>{M(cone(.07,.24,4),shade,d*.14,-.12,.13,head).rotation.z=Math.PI+d*.35;
 M(box(.17,.045,.07),flesh,d*.15,-.02,.15,head).rotation.z=d*.42;
 // deep sockets, slit eyes, heavy angry brow
 const so=M(ball(.085),black,d*.115,.065,.125,head);so.scale.set(1.15,.75,.5);
 M(box(.25,.085,.12),flesh,d*.135,.155,.16,head).rotation.z=d*.4;
 M(box(.23,.028,.13),hair,d*.14,.19,.168,head).rotation.z=d*.46});
const eyes=[-1,1].map(d=>{const e=M(box(.095,.028,.01),basic({color:0xd8ff6a,fog:false}),d*.11,.068,.186,head);e.rotation.z=d*.34;M(box(.012,.028,.01),black,d*.11,.068,.193,head);return e});
M(cone(.05,.25,4),flesh,0,-.005,.2,head).rotation.x=-.12;
// snarl full of teeth
M(box(.2,.085,.04),black,0,-.19,.15,head);
for(let k=0;k<6;k++){const x=-.075+k*.03,long=k===1||k===4;M(cone(.013,long?.075:.04,4),fang,x,-.155-(long?.012:0),.178,head).rotation.x=Math.PI;if(k<5)M(cone(.012,.035,4),fang,x+.015,-.222,.175,head)}
// moustache, braided beard, curls
[-1,1].forEach(d=>{M(cone(.04,.34,5),hair,d*.15,-.24,.18,head).rotation.z=Math.PI-d*.7});
[[-.21,.3,-.3],[-.13,.44,-.14],[-.045,.56,-.04],[.045,.56,.04],[.13,.44,.14],[.21,.3,.3]].forEach(([x,h,a])=>{const b=M(cone(.06,h,5),hair,x,-.28-h/2,.08,head);b.rotation.z=Math.PI+a;M(new THREE.DodecahedronGeometry(.045),hair,x,-.28,.11,head)});
[-1,1].forEach(d=>{[[.25,.12,.42,.12],[.29,.02,.5,.22],[.27,-.12,.46,.1],[.33,.08,.62,.34],[.21,.2,.34,.2]].forEach(([x,y,h,a],n)=>M(cone(.055,h,5),hair,d*x,y-h/2+.08,.04+n*.012,head).rotation.z=Math.PI+d*a);M(cone(.09,.55,5),hair,d*.36,-.2,-.02,head).rotation.z=Math.PI-d*.3});
// crown of jagged iron
M(box(.52,.075,.1),iron,0,.27,.11,head);
[[-.24,.2,.35],[-.16,.34,.18],[-.075,.22,.08],[0,.44,0],[.075,.22,-.08],[.16,.34,-.18],[.24,.2,-.35]].forEach(([x,h,a])=>M(cone(.035,h,4),iron,x,.3+h/2,.1,head).rotation.z=a);
[-.14,0,.14].forEach(x=>M(new THREE.OctahedronGeometry(.028),basic({color:0x3dff8a,fog:false}),x,.27,.175,head));
// hulking shoulders and cloak
const chest=group(.06,0,0,hades);
M(cyl(.3,.75,.5,6),hair,0,1.24,-.02,chest).scale.z=.35;
[-1,1].forEach(d=>{const p=M(new THREE.DodecahedronGeometry(.23),mat({color:0x100e0c,shininess:2,specular:0x000000}),d*.52,1.4,.03,chest);p.scale.z=.6;[0,1,2].forEach(k=>M(cone(.035,.24-k*.04,4),fang,d*(.52+k*.12),1.6-k*.06,.08,chest).rotation.z=-d*(.3+k*.4))});
const barM=mat({color:0x3a2416,shininess:30});
for(let x=-.7;x<=.75;x+=.28)M(cyl(.026,.026,1.5,8),barM,x+.02,1.85,.36,win);
M(cyl(.03,.03,1.7,8),barM,0,2.34,.36,win).rotation.z=Math.PI/2;
const hl=new THREE.PointLight(0x8dffb0,.75,1.9);hl.position.set(.1,1.45,.95);win.add(hl);
const back=new THREE.PointLight(0x22ff66,.6,2.6);back.position.set(-.35,1.9,.3);win.add(back);
// arm and clawed hand, parked behind the bars
const ARM_A=.55,arm=group(-1,1.35,-1.1,win);arm.rotation.y=ARM_A;
const soft=mat({color:0x66746a,shininess:14,specular:0x2a4434});
// one bone: thick at the joints, skinny in between, faceted
const bone_=(p,len,ra,rb)=>{const g=new THREE.Group();p.add(g);const mid=Math.min(ra,rb)*.62;
 M(cyl(mid,ra*.82,len*.5,6),soft,0,len*.25,0,g);M(cyl(rb*.82,mid,len*.5,6),soft,0,len*.75,0,g);return g};
const knob=(r,x,y,z,p)=>M(new THREE.DodecahedronGeometry(r),soft,x,y,z,p);
const orb=(r,m,x,y,z,p,sx,sy,sz)=>{const o=M(new THREE.SphereGeometry(r,16,12),m,x,y,z,p);o.scale.set(sx||1,sy||1,sz||1);return o};
M(cyl(.07,.16,1.9,7),soft,0,0,-.85,arm).rotation.x=Math.PI/2;
M(cyl(.128,.14,.28,18),iron,0,0,-.3,arm).rotation.x=Math.PI/2;
const hand=group(0,0,.15,arm);M(cyl(.125,.07,.24,6),soft,0,0,-.02,hand).rotation.x=Math.PI/2;hand.children[0].scale.set(1,1,.34);
[-.102,-.035,.035,.1].forEach(x=>{const t=M(cyl(.012,.009,.23,5),soft,x*.7,.03,-.01,hand);t.rotation.set(Math.PI/2,0,0);t.rotation.z=-x*1.5;knob(.033,x,.004,.1,hand)});
const joint=(p,x,y,z,w,l)=>{const g=group(x,y,z,p);bone_(g,l,w*.46,w*.4).rotation.x=Math.PI/2;knob(w*.52,0,0,0,g);return g};
const digit=(x,z,l,yaw)=>{const a=joint(hand,x,0,z,.062,l),b=joint(a,0,0,l,.053,l*.85),c=joint(b,0,0,l*.85,.043,l*.6);M(cone(.016,.13,5),iron,0,0,l*.6+.06,c).rotation.x=Math.PI/2;a.rotation.y=yaw;return[a,b,c]};
const fingers=[digit(-.102,.1,.12,-.12),digit(-.035,.11,.14,-.04),digit(.035,.11,.135,.04),digit(.1,.1,.11,.14),digit(.12,-.04,.11,.8)];
const curl=k=>fingers.forEach(f=>f.forEach((g,n)=>g.rotation.x=k*(n?.8:.6)));
arm.visible=false;
W.add(C);const grip=group(0,0,0,C);grip.visible=false;
const V=a=>new THREE.Vector3(...a),UP=V([0,1,0]);
function limb(pts,r0,r1,claw){const c=pts.map(V),n=c.length-1;
 for(let k=0;k<n;k++){const d=c[k+1].clone().sub(c[k]),ra=r0+(r1-r0)*k/n,rb=r0+(r1-r0)*(k+1)/n,o=bone_(grip,d.length(),ra,rb);o.position.copy(c[k]);o.quaternion.setFromUnitVectors(UP,d.normalize());knob(ra,c[k].x,c[k].y,c[k].z,grip)}
 knob(r1*.95,c[n].x,c[n].y,c[n].z,grip);
 if(claw){const d=c[n].clone().sub(c[n-1]).normalize(),o=M(cone(r1*.85,.11,5),iron,0,0,0,grip);o.position.copy(c[n]).addScaledVector(d,.055);o.quaternion.setFromUnitVectors(UP,d)}}
// forearm from your left, palm across the throat, four fingers round one side, thumb round the other
limb([[-1.3,-.34,-1.75],[-.6,-.36,-1],[-.14,-.37,-.52]],.13,.05);
M(cyl(.085,.092,.16,7),iron,-.45,-.36,-.85,grip).quaternion.setFromUnitVectors(UP,V([.66,-.01,.75]).normalize());
M(new THREE.DodecahedronGeometry(.085),soft,-.05,-.37,-.45,grip).scale.set(1.3,.65,.6);
[0,1,2,3].forEach(n=>{const y=-.085-n*.06,r=.025-n*.0015;limb([[-.07,-.33-n*.016,-.45],[-.25-n*.006,y-.065,-.46],[-.345+n*.008,y,-.37],[-.27+n*.012,y+.018,-.25]],r*1.15,r*.7,true)});
limb([[.03,-.35,-.45],[.21,-.29,-.46],[.325,-.17,-.38],[.265,-.095,-.26]],.036,.022,true);
grip.traverse(o=>{if(o.isMesh){o.frustumCulled=false}});
const gripLight=new THREE.PointLight(0x8dffb0,.55,1.3);gripLight.position.set(.15,.15,-.15);grip.add(gripLight);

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
const SPOTS=[[-.8,2.55,.3],[.8,2.55,.3],[-.45,2.72,.25],[.45,2.72,.25],[-1.4,1.9,.2],[-1.4,1.45,.2],[-1.4,.95,.2],[1.32,.65,.3],[-.72,2.36,.55],[.72,2.36,.55],[-.78,.36,.5],[.78,.36,.5]];
let trinkets=[];
function dressMachine(){trinkets.forEach(t=>mc.remove(t));trinkets=S.relics.map((id,i)=>{const p=SPOTS[i%12],e=emblem(L.RELICS[id].g,mc,p[0],p[1],p[2],1);e.userData={kind:'relic',k:i};return e})}

// ---------- camera ----------
const VIEWS={machine:{p:[0,1.56,1.86],yaw:0,pitch:-.068},window:{p:[-3.7,1.78,-.6],yaw:Math.PI/2,pitch:-.02},shop:{p:[2.3,1.9,0],yaw:-Math.PI/2,pitch:-.2}};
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
function hud(){const d=L.debtOf(S);marquee(fmt(d),S.coins>=d?'PAY UP':'YOU OWE');$('hud').innerHTML=`<span>Debt ${S.debt+1}${S.endless?'':'/15'}: <b>${fmt(d)}</b></span><span>Coins <b>${fmt(S.coins)}</b></span><span>Teeth <b>${S.teeth}</b></span><span>Round <b>${S.round}/3</b></span><span>Spins <b>${S.spins}</b></span>`;
 $('spin').disabled=busy||S.spins<1;$('spin').textContent=view==='machine'?'SPIN':'BACK';if(view!=='machine')$('spin').disabled=busy;
 const t=L.teethFor(S);$('pay').textContent=`Pay Hades (+${t.teeth} teeth)`;$('pay').style.display=S.coins>=d&&!S.dead?'':'none';$('pay').disabled=busy}
let sayT;const say=t=>{$('msg').textContent=t;clearTimeout(sayT);if(t)sayT=setTimeout(()=>{$('msg').textContent=''},2600)};
function save(){store.set('hades-run',S.dead?null:S);const best=Math.max(store.get('hades-best')||0,S.debt);store.set('hades-best',best)}

// ---------- tapping fingers when you're in trouble ----------
let nextTap=0,tapStep=0,shake=0;
function tapping(n){const d=L.debtOf(S);if(busy||S.dead||S.round!==3||S.spins>2||S.coins>=d){return}
 if(n>nextTap){tap();tapStep++;const short=1-S.coins/d;nextTap=n+(tapStep%4===0?900-short*600:240-short*130)}}

// ---------- spinning ----------
async function animate(res){
 const first=res.steps[0];lever.userData.t=performance.now();tone(120,.25,'sawtooth',.08,50);
 for(let f=0;f<=20;f++){const done=Math.max(0,Math.floor((f-8)/2.4));paint(first.grid,null,{done});if(f%3===0)tone(300+f*8,.03,'square',.04);await wait(48)}
 let shown=0,pitch=1;
 for(const step of res.steps){paint(step.grid);if(step.label){say(step.label);await wait(450)}
  const big=step.wins.length>8;
  for(const w of step.wins){for(let k=0;k<Math.min(w.times,6);k++){paint(step.grid,w.c);shown+=w.v*(k===0?1:1)*step.mult;$('win').textContent='+'+fmt(shown);coin(pitch);shake=Math.min(1,shake+.35);pitch=Math.min(3,pitch*1.07);if(k)say('AGAIN!');await wait(big?90:260)}}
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
async function armTo(z,ms){const from=arm.position.z,fromX=arm.position.x,toX=fromX+(z-from)*Math.tan(ARM_A),t0=performance.now();arm.visible=true;let k=0;while(k<1){await wait(16);k=Math.min(1,(performance.now()-t0)/ms);const e=k*k*(3-2*k);arm.position.z=from+(z-from)*e;arm.position.x=fromX+(toX-fromX)*e}}
async function death(){
 busy=true;go('window');hud();say('You came up short.');for(let i=0;i<5;i++){tap();await wait(220-i*30)}
 if(L.miss(S)==='phoenix'){say('Phoenix Ash burns. He lets you off. Once.');dressMachine();dressShop();save();busy=false;hud();return}
 store.set('hades-run',null);store.set('hades-best',Math.max(store.get('hades-best')||0,S.debt));
 look.yaw=0;look.pitch=.04;document.body.classList.add('dying');say('');
 // lunge: the hand flies in from the bars and clamps on
 grip.visible=true;const t1=performance.now();let k=0;
 while(k<1){k=Math.min(1,(performance.now()-t1)/260);const r=1-k*k;grip.position.set(-.25*r,.16*r,-.95*r);grip.scale.set(1+.45*r,1,1);await wait(16)}
 clang();choke();
 const t0=performance.now();while(performance.now()-t0<2600){const k=(performance.now()-t0)/2600,sq=Math.min(1,k*5)*.09+Math.sin(k*42)*.012;
  grip.scale.set(1-sq,1,1);grip.position.set((Math.random()-.5)*.012,Math.sin(k*21)*.008+k*.025,0);
  $('fx').style.opacity=Math.min(1,Math.pow(k*1.2,2.4));R.domElement.style.transform=`translate(${(Math.random()-.5)*14*(1-k)}px,${(Math.random()-.5)*14*(1-k)}px)`;await wait(30)}
 const b=$('black');b.style.display='flex';b.innerHTML='';await wait(900);
 b.innerHTML=`<div>WELCOME TO TARTARUS</div><div style="font-size:14px;color:#f0c08a">Debts paid: ${S.debt}</div><button>Try again</button>`;
 b.querySelector('button').onclick=()=>{start(null)}}
async function payNow(){
 if(busy)return;audio();busy=true;$('card').style.display='none';go('window');hud();await wait(900);
 hand.rotation.z=0;hand.scale.x=-1;curl(-.55);arm.position.set(-1.08,1.4,-1.1);await armTo(.62,800);say('Drop it in.');
 const drops=[];for(let i=0;i<8;i++){const c=M(cyl(.045,.045,.012),mat({color:0xffd23d,emissive:0x553300}),.05+(Math.random()-.5)*.16,2,.72+Math.random()*.08,win);drops.push(c);
  for(let f=0;f<7;f++){c.position.y=2-.54*(f/6)*(f/6);await wait(16)}coin(1+i*.08)}
 await wait(300);for(let k=1;k<=8;k++){curl(-.55-k*.1);if(k===5)drops.forEach(c=>win.remove(c));await wait(30)}tap();await wait(150);await armTo(-1.1,600);arm.visible=false;
 const r=L.pay(S);if(!r){busy=false;return hud()}
 say(`Paid ${fmt(r.paid)}. He tosses you ${r.teeth} teeth.`+(r.carry?` ${r.carry} spins carried over.`:''));dressShop();save();busy=false;hud();
 if(r.escaped)elysium()}
function elysium(){const p=$('panel');p.innerHTML='<h1 style="color:#ffd23d">ELYSIUM</h1><div>Fifteen debts cleared. Hades releases you.</div><button>Go back for endless mode</button>';p.style.background='radial-gradient(#7a5a10,#0b0807)';p.style.display='flex';[1,1.25,1.5,2].forEach((f,i)=>setTimeout(()=>coin(f),i*200));
 p.querySelector('button').onclick=()=>{S.endless=true;store.set('hades-won',true);save();p.style.display='none';p.style.background='';go('machine')}}
$('spin').onclick=pull;$('pay').onclick=payNow;

// ---------- start ----------
function start(saved){audio();S=saved||L.newState();if(!saved)L.stock(S);busy=false;
 $('title').style.display=$('black').style.display='none';$('fx').style.opacity=0;R.domElement.style.transform='';arm.visible=false;grip.visible=false;document.body.classList.remove('dying');arm.position.z=-1.1;torches.forEach(t=>t.off=false);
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
 torches.forEach((o,i)=>{const k=Math.sin(n/90+i*2)*.5+Math.sin(n/37+i)*.5;o.f.visible=!o.off;o.f.scale.y=1+k*.18;o.f.scale.x=1-k*.07;o.f.rotation.z=Math.sin(n/130+i*4)*.07;o.l.intensity=o.off?.08:.8+k*.12});
 lamp.intensity=torches[0].off?.25:.85+Math.sin(n/90)*.07+Math.sin(n/37)*.05+Math.random()*.04;
 const chase=Math.floor(n/(busy?60:220));lights.forEach((b,i)=>b.material.color.setHex((i+chase)%4===0?0xffd060:0x4a2a10));
 const near=$('black').style.display==='flex'?0:Math.max(0,Math.min(1,1-(Math.hypot(C.position.x+5.45,C.position.z+.6)-1.8)/3));
 ambience(n,near);
 const br=Math.sin(n/1000/4.6*Math.PI*2);chest.scale.y=1+br*.02;head.position.y=1.93+br*.018;
 hellfire.forEach((f,i)=>{f.scale.y=1+Math.sin(n/140+i*1.7)*.16+Math.sin(n/61+i*.9)*.09;f.rotation.z=Math.sin(n/230+i*2.3)*.09});
 embers.forEach((e,i)=>{e.position.y+=.004+(i%4)*.0015;e.position.x+=Math.sin(n/200+i)*.002;if(e.position.y>2.6)e.position.set(Math.random()*1.5-.75,1.1,.05)});
 back.intensity=.55+Math.sin(n/90)*.12+Math.random()*.1;
 eyes.forEach(e=>e.scale.y=near>.6?1+Math.max(0,br)*.45:1);
 pillars.forEach((pl,i)=>{const u=pl.userData;u.glow.opacity=.6+Math.sin(n/300+i)*.3;if(u.top){u.top.rotation.y=n/900;u.top.position.y=1.5+Math.sin(n/500+i)*.04}});
 const t=n-(lever.userData.t||-9e9);lever.rotation.x=t<500?Math.sin(t/500*Math.PI)*1.4:0;
 tapping(n);const sx=(Math.random()-.5)*shake*.03,sy=(Math.random()-.5)*shake*.03;C.position.x+=sx;C.position.y+=sy;shake*=.88;
 postMat.uniforms.time.value=n/1000;R.setRenderTarget(rt);R.render(W,C);R.setRenderTarget(null);R.render(postScene,postCam);C.position.x-=sx;C.position.y-=sy})();
window.__t={get S(){return S},get audio(){return amb&&{AC,amb}},curl,arm,go,payNow,death,don,dressShop,dressMachine,hud};
})();
