// The renderer: a 720 line picture with reflections, shadows, glow, and a little dithering for the retro feel.
// Everything is lit in linear light, so colours written as hex must go through hex() / mat() / basic().
window.RENDER=(function(){
// window.PHONE is set by the light copy that tools/phone.py makes
let LINES=720;
const R=new THREE.WebGLRenderer({antialias:false,powerPreference:'high-performance'});
R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;R.shadowMap.autoUpdate=false;document.body.prepend(R.domElement);
const W=new THREE.Scene(),C=new THREE.PerspectiveCamera(58,innerWidth/innerHeight,.05,60);C.rotation.order='YXZ';
const hex=(c,h)=>c.setHex(h).convertSRGBToLinear();
// phones: where the screen will not turn sideways, the page turns itself. at() gives a touch in the game's own directions
const turned=()=>!!window.PHONE&&innerHeight>innerWidth,size=()=>turned()?[innerHeight,innerWidth]:[innerWidth,innerHeight],at=e=>turned()?{x:e.clientY,y:innerWidth-e.clientX}:{x:e.clientX,y:e.clientY};

// ---------- speed: where a lamp cannot reach, or a face looks away from it, skip that lamp with all its shadow lookups ----------
{const K=THREE.ShaderChunk,swap=(k,a,b)=>{if(K[k].split(a).length<2)console.warn('three.js changed: '+k);K[k]=K[k].replace(a,b)},call='getPointDirectLightIrradiance( pointLight, geometry, directLight );',end='RE_Direct( directLight, geometry, material, reflectedLight );';
 if(R.capabilities.isWebGL2)swap('shadowmap_pars_fragment','unpackRGBAToDepth( texture2D( depths, uv ) )','unpackRGBAToDepth( textureLod( depths, uv, 0. ) )');
 swap('lights_fragment_begin',call,call+'\nif(max(directLight.color.r,max(directLight.color.g,directLight.color.b))>.0004&&dot(geometry.normal,directLight.direction)>-LIGHT_WRAP){');swap('lights_fragment_begin',end,end+'}');
 // soft shadow edges from a few samples, turned differently in every pixel: the film grain hides the pattern
 {const k='shadowmap_pars_fragment',from=K[k].indexOf('vec2 offset = vec2( - 1, 1 )',K[k].indexOf('float getPointShadow')),end='* ( 1.0 / 9.0 );',to=K[k].indexOf(end,from);
  if(from<0||to<0)console.warn('three.js changed: point shadows');else K[k]=K[k].slice(0,from)+`float a=6.2832*fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715))));vec3 u=normalize(abs(bd3D.y)<.9?cross(bd3D,vec3(0.,1.,0.)):cross(bd3D,vec3(1.,0.,0.))),w=cross(bd3D,u);
  vec2 k=vec2(cos(a),sin(a))*shadowRadius*texelSize.y*1.7;vec3 A=u*k.x+w*k.y,B=w*k.x-u*k.y;
  #define TAP(q) texture2DCompare(shadowMap,cubeToUV(bd3D+q,texelSize.y),dp)
  #ifdef FEW_TAPS
  return (TAP(A*.8)+TAP(-A*.35))*.5;
  #else
  return (TAP(A)+TAP(B*.62)+TAP(-A*.38)+TAP(-B*.85))*.25;
  #endif`+K[k].slice(to+end.length)}
 K.lights_fragment_begin='#ifndef LIGHT_WRAP\n#define LIGHT_WRAP 0.\n#endif\n'+K.lights_fragment_begin}

// ---------- the picture ----------
const G2=R.capabilities.isWebGL2,half={type:THREE.HalfFloatType,format:THREE.RGBAFormat,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter};
// phones that can draw into it get a format with half the bytes a pixel: same range, no see-through part, and nobody reads that from this picture
const slim=(()=>{if(!window.PHONE||!G2)return false;const g=R.getContext();if(!g.getExtension('EXT_color_buffer_float'))return false;const t=g.createTexture(),f=g.createFramebuffer();g.bindTexture(g.TEXTURE_2D,t);g.texImage2D(g.TEXTURE_2D,0,g.R11F_G11F_B10F,4,4,0,g.RGB,g.HALF_FLOAT,null);g.bindFramebuffer(g.FRAMEBUFFER,f);g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,t,0);
 const ok=g.checkFramebufferStatus(g.FRAMEBUFFER)===g.FRAMEBUFFER_COMPLETE;g.bindFramebuffer(g.FRAMEBUFFER,null);g.bindTexture(g.TEXTURE_2D,null);g.deleteFramebuffer(f);g.deleteTexture(t);R.resetState();
 // three.js asks for this format with four channels, which no phone accepts
 if(ok){const make=g.texImage2D.bind(g);g.texImage2D=(...q)=>{if(q[2]===g.R11F_G11F_B10F)q[6]=g.RGB;return make(...q)}}return ok})(),small=t=>{if(slim)t.texture.internalFormat='R11F_G11F_B10F';return t};
const main=G2&&!window.PHONE?new THREE.WebGLMultisampleRenderTarget(16,16,half):small(new THREE.WebGLRenderTarget(16,16,half));
const target=o=>new THREE.WebGLRenderTarget(16,16,Object.assign({},half,{depthBuffer:false},o)),near=small(target()),near2=small(target()),far=small(target()),far2=small(target()),flat=target({type:THREE.UnsignedByteType});
if(window.PHONE)main.depthTexture=new THREE.DepthTexture(16,16,THREE.UnsignedIntType);
const quad=new THREE.Mesh(new THREE.PlaneGeometry(2,2)),stage=new THREE.Scene(),flatCam=new THREE.OrthographicCamera(-1,1,1,-1,0,1);stage.add(quad);quad.frustumCulled=false;
const shader=(uniforms,body)=>new THREE.ShaderMaterial({uniforms,depthTest:false,depthWrite:false,vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'varying vec2 v;'+body});
const bright=shader({t:{value:null},px:{value:new THREE.Vector2()}},`uniform sampler2D t;uniform vec2 px;
 vec3 s(vec2 o){vec3 c=min(texture2D(t,v+o*px).rgb,vec3(12.));float l=max(c.r,max(c.g,c.b));return c*max(l-.85,0.)/max(l,1e-4);}
 void main(){gl_FragColor=vec4((s(vec2(-1,-1))+s(vec2(1,-1))+s(vec2(-1,1))+s(vec2(1,1)))*.25,1.);}`);
const blur=shader({t:{value:null},d:{value:new THREE.Vector2()}},`uniform sampler2D t;uniform vec2 d;
 void main(){vec3 c=texture2D(t,v).rgb*.227;c+=(texture2D(t,v+d*1.385).rgb+texture2D(t,v-d*1.385).rgb)*.3162;c+=(texture2D(t,v+d*3.231).rgb+texture2D(t,v-d*3.231).rgb)*.0703;gl_FragColor=vec4(c,1.);}`);
const grade=shader({t:{value:null},a:{value:null},b:{value:null},res:{value:new THREE.Vector2()},time:{value:0},exposure:{value:1}},`uniform sampler2D t,a,b;uniform vec2 res;uniform float time,exposure;
 float bayer(vec2 p){vec2 q=mod(p,4.);float x=mod(q.x,2.),y=mod(q.y,2.);float hi=mod(floor(q.x/2.)*2.+floor(q.y/2.)*3.,4.);float lo=mod(x*2.+y*3.,4.);return (lo*4.+hi)/16.;}
 vec3 film(vec3 c){vec3 k=vec3(.55);vec3 h=k+(1.-k)*(1.-exp(-(c-k)/(1.-k)));return mix(c,h,step(k,c));}
 #ifdef SMOOTH
 vec3 q(vec2 o){return texture2D(t,v+o/res).rgb;}float lum(vec3 c){float l=dot(max(c,0.),vec3(.35,.5,.15));return sqrt(l/(1.+l));}
 vec3 scene(){vec3 m=q(vec2(0.));float a=lum(q(vec2(-.5,-.5))),b=lum(q(vec2(.5,-.5))),c=lum(q(vec2(-.5,.5))),d=lum(q(vec2(.5,.5))),e=lum(m),lo=min(e,min(min(a,b),min(c,d))),hi=max(e,max(max(a,b),max(c,d)));if(hi-lo<max(.045,hi*.11))return m;
  vec2 k=vec2(c+d-a-b,a+c-b-d);k=clamp(k/(min(abs(k.x),abs(k.y))+max((a+b+c+d)*.03,.008)),-6.,6.);vec3 f=.5*(q(k*-.1667)+q(k*.1667)),g=f*.5+.25*(q(k*-.5)+q(k*.5));float l=lum(g);return l<lo||l>hi?f:g;}
 #else
 vec3 scene(){return texture2D(t,v).rgb;}
 #endif
 void main(){vec2 p=floor(v*res);vec3 c=scene()+texture2D(a,v).rgb*.42+texture2D(b,v).rgb*.5;
  float l=max(c.r,max(c.g,c.b));c=film(c*exposure);c=mix(c,vec3(1.),clamp((l-2.5)*.06,0.,.55)*step(2.5,l));
  c=pow(max(c,0.),vec3(1./2.2));c=mix(c,c*c*(3.-2.*c),.22);c*=vec3(1.015,1.,.955);
  c+=(fract(sin(dot(p+floor(time*12.),vec2(12.9898,78.233)))*43758.5453)-.5)*.022;
  vec2 d=v-.5;c*=1.-dot(d,d)*.95;c=floor(c*44.+bayer(p))/44.;gl_FragColor=vec4(c,1.);}`);
if(window.PHONE)grade.defines={SMOOTH:''};
// stretch the 720 lines to the real screen: sharp, but every line keeps the same width
const nudge=new THREE.Vector2(),show=shader({nudge:{value:nudge},t:{value:flat.texture},res:{value:new THREE.Vector2()},k:{value:1}},`uniform sampler2D t;uniform vec2 res,nudge;uniform float k;
 void main(){vec2 p=(v+nudge)*res;if(k>1.){vec2 c=fract(p)-.5;float r=.5-.5/k;vec2 f=(c-clamp(c,-r,r))*k+.5;p=floor(p)+f;}gl_FragColor=vec4(texture2D(t,p/res).rgb,1.);}`);
// a phone skips that: its page is exactly as big as the picture, and the browser does the stretching
if(window.PHONE){grade.uniforms.nudge={value:nudge};grade.vertexShader='uniform vec2 nudge;varying vec2 v;void main(){v=uv+nudge;gl_Position=vec4(position.xy,0.,1.);}'}
const sizes=[[main,1],...(window.PHONE?[]:[[flat,1]]),[near,4],[near2,4],[far,12],[far2,12]];
function fit(){const [vw,vh]=size(),a=vw/vh,b=document.body;b.classList.toggle('turned',turned());b.style.cssText=turned()?`position:absolute;left:0;top:0;width:${vw}px;height:${vh}px;transform-origin:0 0;transform:translateX(${vh}px) rotate(90deg)`:'';C.aspect=a;C.fov=a<1?82:58;C.updateProjectionMatrix();const h=a<1?Math.round(LINES/a):LINES,w=Math.round(h*a),s=(r,k)=>r.setSize(Math.ceil(w/k),Math.ceil(h/k));sizes.forEach(q=>s(...q));
 if(window.PHONE){R.setPixelRatio(1);R.setSize(w,h,false);const c=R.domElement.style;c.width=vw+'px';c.height=vh+'px'}else{R.setPixelRatio(Math.min(devicePixelRatio||1,3));R.setSize(vw,vh)}
 grade.uniforms.res.value.set(w,h);show.uniforms.res.value.set(w,h);show.uniforms.k.value=vh*R.getPixelRatio()/h;bright.uniforms.px.value.set(1/w,1/h)}
addEventListener('resize',fit);fit();
const pass=(m,to)=>{quad.material=m;R.setRenderTarget(to);R.render(stage,flatCam)},soften=(a,b)=>{[[a,b,1,0],[b,a,0,1]].forEach(([s,d,x,y])=>{blur.uniforms.t.value=s.texture;blur.uniforms.d.value.set(x/s.width,y/s.height);pass(blur,d)})};
// shapes first, light second: whatever is hidden behind something else never gets lit. Layer 1 holds solid things, layer 2 hair (see M in game.js)
const shape=o=>new THREE.MeshBasicMaterial(Object.assign({colorWrite:false,polygonOffset:true,polygonOffsetFactor:1,polygonOffsetUnits:2},o)),solid=shape();let strands=null;const hairShape=()=>strands||(strands=shape({map:SKIN.hair.map,alphaTest:SKIN.hair.alphaTest,alphaToCoverage:!window.PHONE,side:SKIN.hair.side,skinning:SKIN.hair.skinning}));
function shapes(){const bg=W.background,sm=R.shadowMap,go=(layer,m)=>{C.layers.set(layer);W.overrideMaterial=m;R.render(W,C);W.background=null;R.autoClear=false;W.autoUpdate=false};
 sm.autoUpdate=false;go(1,solid);if(window.SKIN&&SKIN.hair)go(2,hairShape());
 C.layers.set(0);W.overrideMaterial=null;sm.autoUpdate=true;return()=>{W.background=bg;R.autoClear=W.autoUpdate=true}}
// phone.js changes the number of lines when a phone cannot keep up, or easily can
const speed={fps:0,lines:()=>LINES,set(n){if(n!==LINES){LINES=n;fit()}}};let seen=0,sum=0,count=0;
function pace(){const n=performance.now(),d=n-seen;seen=n;if(d>400){sum=count=0;return}sum+=d;if(++count<50)return;const ms=sum/count;sum=count=0;speed.fps=Math.round(1000/ms)}
function draw(time){pace();R.setRenderTarget(main);const done=shapes();R.render(W,C);done();post(time)}
// phones make the small glow and the wide glow in turn: both are soft, so nobody sees that one of them is a frame old
let beat=0;function post(time,moving){beat^=1;if(!window.PHONE||beat||moving){bright.uniforms.t.value=main.texture;pass(bright,near);soften(near,near2)}if(!window.PHONE||!beat){blur.uniforms.t.value=near.texture;blur.uniforms.d.value.set(1/near.width,0);pass(blur,far);soften(far,far2);soften(far,far2)}
 const u=grade.uniforms;u.t.value=main.texture;u.a.value=near.texture;u.b.value=far.texture;u.time.value=time;if(window.PHONE)return pass(grade,null);pass(grade,flat);pass(show,null)}

// ---------- materials ----------
const flatHex=o=>{const p=Object.assign({},o);['color','emissive'].forEach(k=>{if(typeof p[k]==='number')p[k]=hex(new THREE.Color(),p[k])});return p};
const mat=o=>{const p=flatHex(o),s=p.shininess===undefined?6:p.shininess;delete p.shininess;delete p.specular;return new THREE.MeshStandardMaterial(Object.assign({roughness:Math.max(.25,.95-s/110),metalness:0},p))},basic=o=>new THREE.MeshBasicMaterial(flatHex(o));
const patch=(m,name,code)=>{m.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <lights_physical_pars_fragment>','#include <lights_physical_pars_fragment>\n#define LIGHT_WRAP .45\n'+code+`\n#undef RE_Direct\n#define RE_Direct ${name}\n`);if(name==='RE_Hair')s.fragmentShader=s.fragmentShader.replace('#include <lights_fragment_begin>',`{vec3 a=dFdx(-vViewPosition),b=dFdy(-vViewPosition);vec2 c=dFdx(vUv),d=dFdy(vUv);vec3 T=b*c.x-a*d.x;hairT=normalize(T+normal*1e-4);hairT=normalize(hairT+normal*(texture2D(map,vUv).g-.45)*.55);}\n#include <lights_fragment_begin>`)};m.customProgramCacheKey=()=>name;if(name==='RE_Hair')m.defines.FEW_TAPS='';return m};
// skin: light bleeds a little red past the shadow edge
const skinShade=m=>patch(m,'RE_Skin',`void RE_Skin(const in IncidentLight l,const in GeometricContext g,const in PhysicalMaterial m,inout ReflectedLight r){RE_Direct_Physical(l,g,m,r);float n=dot(g.normal,l.direction);r.directDiffuse+=(clamp((n+.45)/1.45,0.,1.)-clamp(n,0.,1.))*l.color*m.diffuseColor*vec3(.62,.2,.13);}`);
// hair: highlights run across the strands
const hairShade=m=>patch(m,'RE_Hair',`vec3 hairT;void RE_Hair(const in IncidentLight l,const in GeometricContext g,const in PhysicalMaterial m,inout ReflectedLight r){float n=clamp((dot(g.normal,l.direction)+.3)/1.3,0.,1.);r.directDiffuse+=n*l.color*m.diffuseColor;
 vec3 h=normalize(l.direction+g.viewDir);float t=dot(hairT,h),t2=dot(normalize(hairT+g.normal*.16),h);float a=pow(max(0.,1.-t*t),46.),b=pow(max(0.,1.-t2*t2),11.);r.directSpecular+=n*l.color*(a*vec3(.10)+b*(m.diffuseColor*.9+.012));}`);

// ---------- reflections: photograph the room once, blur it for rough metal ----------
// look: waits a moment between the six sides, so the loading screen keeps going
let env=null;async function reflect(x,y,z,hide,look){const rt=new THREE.WebGLCubeRenderTarget(256,{type:THREE.HalfFloatType,format:THREE.RGBAFormat}),cam=new THREE.CubeCamera(.1,30,rt);cam.position.set(x,y,z);W.add(cam);hide.forEach(o=>o.visible=false);if(look){cam.updateMatrixWorld();
  // the shadows first, one lamp at a time, seen by a camera that sees nothing
  const blind=new THREE.PerspectiveCamera(10,1,.01,.02),due=[];W.traverse(l=>{if(l.isLight&&l.castShadow&&l.visible&&l.shadow.needsUpdate){due.push(l);l.shadow.needsUpdate=false}});for(const l of due){l.shadow.needsUpdate=true;R.setRenderTarget(rt,0);R.render(W,blind);await look(0)}
  for(let i=0;i<6;i++){R.setRenderTarget(rt,i);R.render(W,cam.children[i]);await look(i/6)}R.setRenderTarget(null)}else cam.update(R,W);hide.forEach(o=>o.visible=true);W.remove(cam);
 const p=new THREE.PMREMGenerator(R),e=p.fromCubemap(rt.texture);if(env)env.dispose();env=e;W.environment=e.texture;p.dispose();rt.dispose()}
// The graphics card has to build a program for every kind of material, and it used to do all of them in one go, with the whole page waiting. So: ask for all of them first without waiting for an answer, let it work on the side, and only then look at the results.
// It starts with an empty reflection, or every program would have to be built again as soon as the real one is there
async function prepare(step,{rest,look}){const gl=R.getContext(),side=gl.getExtension('KHR_parallel_shader_compile'),list=[],seen=new Set(),add=(m,o)=>{const k=m&&m.uuid+!!o.isInstancedMesh+!!o.isSkinnedMesh;if(m&&!seen.has(k)){seen.add(k);list.push(o)}};
 if(!env){const rt=new THREE.WebGLCubeRenderTarget(16,{type:THREE.HalfFloatType,format:THREE.RGBAFormat}),p=new THREE.PMREMGenerator(R);for(let i=0;i<6;i++){R.setRenderTarget(rt,i);R.clear()}R.setRenderTarget(null);env=p.fromCubemap(rt.texture);W.environment=env.texture;p.dispose();rt.dispose();await look()}
 W.traverse(o=>{if(!o.isLight&&o.material&&!Array.isArray(o.material))add(o.material,o)});for(const n in SKIN)if(GEO[n])add(SKIN[n],{material:SKIN[n],geometry:GEO[n],isMesh:true});
 const one=Object.create(W),errors=R.debug.checkShaderErrors,ask=gl.getProgramParameter,build=o=>{one.traverse=f=>f(o);R.setRenderTarget(main);R.compile(one,C);R.setRenderTarget(null)},had=new Set(R.info.programs);R.debug.checkShaderErrors=false;
 try{if(side)gl.getProgramParameter=(p,k)=>k===gl.ACTIVE_UNIFORMS?0:ask.call(gl,p,k);let n=0,k=R.info.programs.length;for(const o of list){build(o);if(!side&&R.info.programs.length>k){k=R.info.programs.length;await look()}else await rest();step((side?.15:1)*++n/list.length)}}finally{delete gl.getProgramParameter}
 if(side){const made=R.info.programs.filter(p=>!had.has(p)),t=performance.now();let left=made.length;while(left&&performance.now()-t<40000){await new Promise(r=>setTimeout(r,40));left=made.filter(p=>!gl.getProgramParameter(p.program,side.COMPLETION_STATUS_KHR)).length;step(.15+.75*(1-left/made.length))}
  for(const p of made){const u=p.getUniforms(),q=new u.constructor(gl,p.program);u.seq=q.seq;u.map=q.map;await rest()}let n=0;for(const o of list){R.properties.get(o.material).currentProgram=undefined;build(o);await rest();step(.9+.1*++n/list.length)}}
 R.debug.checkShaderErrors=errors}
const shadows=()=>{R.shadowMap.needsUpdate=true};
return{R,W,C,fit,at,size,draw,mat,basic,hex,skinShade,hairShade,reflect,prepare,shadows,grade,speed,kit:{main,pass,shader,post,half,sizes,nudge,solid,hairShape}}})();
