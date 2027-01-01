// unpack the Blender models and sprites, then start the game.
// models/index.js lists the files; each one calls MODEL(name, squeezed meshes, [pictures]), see pack_mesh in tools/kit.py. GEO holds shapes, SKIN their materials.
(function(){
const GEO=window.GEO={},SKIN=window.SKIN={},raw={},jobs=[],X=window.RENDER;
window.MODEL=(n,mesh,pics)=>{raw[n]=[mesh,pics]};
// the wheels (load.js) count to 68 for the files, to 78 for the light shapes, to 82 for pictures and sounds and to 97 while the game gets everything ready; 98, 99 and 100 stop a wheel each
const say=k=>LOAD.say(k*68),{rest}=LOAD;
// a file that does not arrive is asked for again, three more times
const file=(src,tries=3)=>new Promise((ok,fail)=>{const s=document.createElement('script');s.src=src;s.onload=()=>{s.remove();ok()};s.onerror=()=>{s.remove();if(tries)setTimeout(()=>file(src,tries-1).then(ok,fail),1200);else fail(new Error('missing '+src))};document.head.appendChild(s)});
const bytes=b=>{if(Uint8Array.fromBase64)return Uint8Array.fromBase64(b);const s=atob(b),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return u};
// some pages are not allowed to fetch data: links, those unpack by hand
let direct=true;const data=(b,type)=>{type=type||'application/octet-stream';const hand=()=>new Response(bytes(b),{headers:{'content-type':type}});return direct?fetch('data:'+type+';base64,'+b).catch(()=>{direct=false;return hand()}):Promise.resolve(hand())};
// straight to the graphics card, nothing kept in ordinary memory
const upload=(t,blob)=>createImageBitmap(blob,{premultiplyAlpha:'none',colorSpaceConversion:'none'}).then(b=>{t.image=b;t.needsUpdate=true;X.R.initTexture(t);t.image={width:b.width,height:b.height};b.close()});
const texture=colour=>{const t=new THREE.Texture();t.flipY=false;t.encoding=colour?THREE.sRGBEncoding:THREE.LinearEncoding;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=window.PHONE?4:8;return t},picture=(blob,colour)=>{const t=texture(colour);jobs.push(upload(t,blob));return t};
// a relic's pictures stay packed until it is in the shop or on the machine
const relics={};
// a phone reads every corner of every shape every frame: directions in 8 bytes instead of 12, places on the picture in 4 instead of 8
const slim=(k,a,w)=>{if(k==='normal'){const n=a.length/3,o=new Int16Array(n*4);for(let i=0;i<n;i++)for(let j=0;j<3;j++)o[i*4+j]=Math.round(a[i*3+j]*32767);return new THREE.BufferAttribute(o,4,true)}if(k==='uv'){let ok=true;for(const v of a)if(v<0||v>1){ok=false;break}if(ok)return new THREE.BufferAttribute(Uint16Array.from(a,v=>Math.round(v*65535)),2,true)}return new THREE.BufferAttribute(a,w)};
window.WAKE=n=>{const e=relics[n];if(!e)return null;return e.on||(e.on=Promise.all(e.tex.map((t,i)=>upload(t,e.blobs[i]))))};
window.REST=keep=>{for(const n in relics){const e=relics[n],was=e.on;if(!was||keep.has(n))continue;e.on=null;was.then(()=>{if(!e.on)e.tex.forEach(t=>{t.dispose();t.image=undefined;t.version=0})})}};
// if the graphics card forgets everything (phones do that in the background), start over from the saved run
X.R.domElement.addEventListener('webglcontextrestored',()=>location.reload());
const open=async b=>{const u=new Uint8Array(await new Response((await data(b)).body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()),hl=new DataView(u.buffer).getUint32(0,true);return[u,JSON.parse(new TextDecoder().decode(u.subarray(4,4+hl))),4+hl]};
const shape=(h,u,start)=>{const base=start+h.off,g=new THREE.BufferGeometry(),ix=h.n<65536?new Uint16Array(h.x):new Uint32Array(h.x);
  for(let i=0,next=0;i<h.x;i++){let v=0;for(let b=0;b<h.ix[1];b++)v|=u[base+b*h.x+i]<<8*b;ix[i]=next-v;if(!v)next++}g.setIndex(new THREE.BufferAttribute(ix,1));
  for(const k of['position','normal','uv','color','skinIndex','skinWeight']){const a=h[k];if(!a)continue;const c=a.c,o=base+a.at,oct=a.oct,out=new(k==='skinIndex'?Uint16Array:Float32Array)(h.n*(oct?3:c)),w=oct?3:c;
   for(let j=0;j<c;j++){const add=a.lo?a.lo[j]:0,mul=a.k||1;for(let i=0,t=0;i<h.n;i++){let v=0;for(let b=0;b<a.b;b++)v|=u[o+(b*c+j)*h.n+i]<<8*b;t+=(v>>>1)^-(v&1);out[i*w+j]=add+t*mul}}
   if(oct)for(let i=0;i<out.length;i+=3){let x=out[i]/oct*2-1,y=out[i+1]/oct*2-1;const z=1-Math.abs(x)-Math.abs(y);if(z<0){const q=x;x=(1-Math.abs(y))*(q<0?-1:1);y=(1-Math.abs(q))*(y<0?-1:1)}const l=Math.hypot(x,y,z);out[i]=x/l;out[i+1]=y/l;out[i+2]=z/l}
   g.setAttribute(k,window.PHONE?slim(k,out,w):new THREE.BufferAttribute(out,w))}
  if(g.attributes.uv)g.setAttribute('uv2',g.attributes.uv);return g};
async function unpack(name,[mesh,pics]){const[u,head,start]=await open(mesh);
 const blobs=await Promise.all(pics.map(async b=>(await data(b,b.startsWith('UklG')?'image/webp':'image/jpeg')).blob())),lazy=name.startsWith('relic_'),tex=blobs.map((b,i)=>lazy?texture(i===0):picture(b,i===0));if(lazy&&tex.length)relics[name]={tex,blobs,on:null};
 // relics glow by a hair, so they never drown in the shadows beside the machine
 for(const h of head){await rest();const g=shape(h,u,start);GEO[h.name]=g;const skinning=!!g.attributes.skinIndex;
  if(h.kind==='glow')SKIN[h.name]=new THREE.MeshBasicMaterial({vertexColors:true,fog:false,skinning,side:THREE.DoubleSide});
  else if(h.kind==='hair')SKIN[h.name]=SKIN.hair||(SKIN.hair=X.hairShade(new THREE.MeshStandardMaterial({map:picture(blobOf(MODEL.hair.map),true),normalMap:picture(blobOf(MODEL.hair.normal)),normalScale:new THREE.Vector2(.8,-.8),vertexColors:true,roughness:.5,side:THREE.DoubleSide,alphaTest:.4,alphaToCoverage:true})));
  else{const q=new THREE.MeshStandardMaterial({map:tex[0],aoMap:tex[1],roughnessMap:tex[1],metalnessMap:tex[1],normalMap:tex[2],normalScale:new THREE.Vector2(1,-1),roughness:1,metalness:1,skinning});if(lazy){q.emissive.setScalar(1);q.emissiveMap=tex[0];q.emissiveIntensity=.08}SKIN[h.name]=/skin$/.test(h.name)?X.skinShade(q):q}}}
// light versions of the shapes, for phones (tools/phone.py lite): phone.js shows them while the camera moves
const lites=[];window.LITE=b=>{lites.push(b)};
async function lighten(b,step){const[u,head,base]=await open(b);let n=0;for(const h of head){const g=GEO[h.name];step(n++/head.length);if(!g)continue;const q=shape(h,u,base);if(!g.boundingSphere)g.computeBoundingSphere();q.boundingSphere=g.boundingSphere;q.full=g;g.lite=q;await rest()}}
const blobOf=d=>new Blob([bytes(d.split(',')[1])],{type:'image/png'});
(async()=>{say(0);await file('models/index.js');const names=window.MODEL_LIST,all=names.length;let done=0;if(names.includes('hair_tex'))await file('models/hair_tex.js');
 // a few at a time, so a phone never holds every file in memory twice
 const queue=names.filter(n=>n!=='hair_tex'),worker=async()=>{while(queue.length){const n=queue.shift();await file('models/'+n+'.js');await unpack(n,raw[n]);delete raw[n];say(++done/all)}};await Promise.all([worker(),worker(),worker(),worker()]);
 // one after the other, each is six megabytes
 if(window.PHONE)for(let k=0;k<4;k++){await file('models/lite_'+k+'.js').catch(e=>console.warn(e.message));const b=lites.pop();if(b)await lighten(b,q=>LOAD.say(68+2.5*(k+q)))}
 LOAD.say(78);await Promise.all(jobs);LOAD.say(80);await Promise.all(Object.entries(window.SPRITES).map(([k,src])=>new Promise((ok,fail)=>{const im=new Image();im.onload=()=>{SPRITES[k]=im;ok()};im.onerror=fail;im.src=src})));
 // the game also runs without its sounds
 const sounds=n=>file('sounds/'+n+'.js').catch(e=>console.warn(e.message));await sounds('fx');LOAD.say(81);await file('game.js');LOAD.say(82);await TOUR(k=>LOAD.say(82+15*k));await LOAD.finish();await LOAD.open(ARRIVE())})().catch(e=>{LOAD.fail('Could not load. Check your internet and open it again. ('+e.message+')');throw e});
})();
