// The last step for the phone copy: node tools/squeeze.js <folder> [0/4]      parts 0/4 to 3/4 can run side by side, half a minute
// 1. Triangles in an order a graphics chip likes, so it works out about half as many corners (tipsify: Sander, Nehab, Barczak 2007). The shape stays the same.
// 2. Places to a sixteen-thousandth of the shape (never coarser than .15 mm), pictures to a sixteenth of a dot, directions to a fifth of a degree. Light shapes, only seen while you turn, a bit less.
// Running it twice does no harm. The packing is the one boot.js reads, see pack_mesh in kit.py
const fs=require('fs'),z=require('zlib'),path=require('path'),P=path.join(process.argv[2],'models'),[part,parts]=(process.argv[3]||'0/1').split('/').map(Number),KEYS=['position','normal','uv','color','skinIndex','skinWeight'];
const files=fs.readdirSync(P).filter(f=>f.endsWith('.js')&&f!=='index.js'&&f!=='hair_tex.js').map(f=>[f,fs.statSync(path.join(P,f)).size]).sort((a,b)=>b[1]-a[1]||(a[0]<b[0]?-1:1)).map(a=>a[0]);
function read(u,base,h){const o=base+h.off,ix=new Uint32Array(h.x),A={};for(let i=0,next=0;i<h.x;i++){let v=0;for(let b=0;b<h.ix[1];b++)v|=u[o+b*h.x+i]<<8*b;ix[i]=next-v;if(!v)next++}
 for(const k of KEYS){const a=h[k];if(!a)continue;const c=a.c,q=new Int32Array(h.n*c);for(let j=0;j<c;j++)for(let i=0,t=0;i<h.n;i++){let v=0;for(let b=0;b<a.b;b++)v|=u[o+a.at+(b*c+j)*h.n+i]<<8*b;t+=(v>>>1)^-(v&1);q[i*c+j]=t}A[k]={...a,q}}return{n:h.n,ix,A}}
const miss=(ix,n)=>{const at=new Int32Array(n).fill(-99);let t=0,m=0;for(const v of ix)if(at[v]<0||t-at[v]>=16){at[v]=t++;m++}return m};
function order(ix,n,K=16){const T=ix.length/3,live=new Int32Array(n),off=new Int32Array(n+1),adj=new Int32Array(ix.length),C=new Int32Array(n),done=new Uint8Array(T),dead=[],out=new Uint32Array(ix.length);for(const v of ix)live[v]++;for(let i=0;i<n;i++)off[i+1]=off[i]+live[i];const p=off.slice(0,n);for(let t=0;t<T;t++)for(let j=0;j<3;j++)adj[p[ix[3*t+j]]++]=t;
 let f=0,s=K+1,i=0,w=0;while(f>=0){const N=[];for(let a=off[f];a<off[f+1];a++){const t=adj[a];if(done[t])continue;done[t]=1;for(let j=0;j<3;j++){const v=ix[3*t+j];out[w++]=v;dead.push(v);N.push(v);live[v]--;if(s-C[v]>K)C[v]=s++}}
  let best=-1,m=-1;for(const v of N)if(live[v]>0){const q=s-C[v]+2*live[v]<=K?s-C[v]:0;if(q>m){m=q;best=v}}while(best<0&&dead.length){const d=dead.pop();if(live[d]>0)best=d}while(best<0&&i<n){if(live[i]>0)best=i;i++}f=best}
 if(w!==ix.length)throw new Error('lost a triangle');return out}
const ints=(Z,n)=>{let mx=0;for(const v of Z)if(v>mx)mx=v;let b=1;while(mx>=2**(8*b))b++;const o=Buffer.alloc(Z.length*b);for(let p=0;p<b;p++)for(let i=0;i<Z.length;i++)o[p*Z.length+i]=Z[i]>>>8*p&255;return[o,b]};
function pack(h,m,ix,fine){const nw=new Int32Array(m.n).fill(-1),old=[];for(const v of ix)if(nw[v]<0){nw[v]=old.length;old.push(v)}const n=old.length,I=new Uint32Array(ix.length);let top=-1;for(let i=0;i<ix.length;i++){const v=nw[ix[i]];I[i]=top+1-v;if(v>top)top=v}
 let[b,w]=ints(I);const body=[b],e={n,x:ix.length,ix:[0,w]};let at=b.length;
 for(const k of KEYS){const a=m.A[k];if(!a)continue;const{q,...inf}=a,c=a.c;let f=1;if(k==='normal'){f=Math.min(1,fine.normal/a.oct);inf.oct=Math.round(a.oct*f)}
  else if(k==='position'||k==='uv'){let mx=1;for(const v of q)if(v>mx)mx=v;const r=mx*a.k,step=k==='uv'?1/fine.uv:Math.min(r/fine.position,.00015),M=Math.min(mx,Math.ceil(r/step-1e-6));f=M/mx;inf.k=r/M}
  const Z=new Uint32Array(n*c);for(let j=0;j<c;j++)for(let i=0,l=0;i<n;i++){const v=Math.round(q[old[i]*c+j]*f),d=v-l;l=v;Z[j*n+i]=d>=0?2*d:-2*d-1}[b,w]=ints(Z);e[k]={...inf,at,b:w};body.push(b);at+=b.length}
 const{name,kind}=h;return[{...e,name,...(kind?{kind}:{})},Buffer.concat(body)]}
let was=0,now=0,tris=0,w0=0,w1=0;
for(const f of files.filter((_,i)=>i%parts===part)){const q=path.join(P,f),t=fs.readFileSync(q,'latin1'),m=/^(MODEL\("[^"]+",|LITE\()"([^"]*)"/.exec(t),u=z.gunzipSync(Buffer.from(m[2],'base64')),hl=u.readUInt32LE(0),lite=f.startsWith('lite_'),head=[],body=[];let off=0;
 for(const h of JSON.parse(u.subarray(4,4+hl))){const g=read(u,4+hl,h),a=miss(g.ix,g.n);let o=order(g.ix,g.n);if(miss(o,g.n)>a)o=g.ix;const[e,b]=pack(h,g,o,lite?{position:8191,uv:4096,normal:510}:{position:16383,uv:16384,normal:1022});e.off=off;off+=b.length;head.push(e);body.push(b);tris+=h.x/3;w0+=a;w1+=miss(o,g.n)}
 const j=Buffer.from(JSON.stringify(head)),l=Buffer.alloc(4);l.writeUInt32LE(j.length);const gz=z.gzipSync(Buffer.concat([l,j,...body]),{level:9}).toString('base64'),out=m[1]+'"'+gz+'"'+t.slice(m[0].length);was+=t.length;now+=out.length;fs.writeFileSync(q+'.part',out,'latin1');fs.renameSync(q+'.part',q)}
console.log(`part ${part}: ${(was/1048576).toFixed(1)} -> ${(now/1048576).toFixed(1)} MB, corners per triangle ${(w0/tris).toFixed(2)} -> ${(w1/tris).toFixed(2)}`);