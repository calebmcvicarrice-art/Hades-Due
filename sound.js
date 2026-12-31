// plays the sounds and the music made by tools/sounds.py. Sounds come in through SOUND.pack() from sounds/fx.js, songs from sounds/music.js and sounds/song_*.js.
window.SOUND=(function(){
const Ctx=window.AudioContext||window.webkitAudioContext,Off=window.OfflineAudioContext||window.webkitOfflineAudioContext;
const read=()=>{try{return JSON.parse(localStorage.getItem('hades-sound'))||{}}catch(e){return {}}};
const set=Object.assign({fx:.8,music:.6,buzz:true},read()),keep=()=>{try{localStorage.setItem('hades-sound',JSON.stringify(set))}catch(e){}};
const buf={},meta={},takes={},last={},count={};let AC=null,fx,hall,mus,duck,dim,out,live=0,song=null;
// unpacked ahead of the first tap, so nothing stutters when the game starts
const bench=Off?new Off(1,1,44100):null,bytes=b=>{const s=atob(b),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return u.buffer};
const unpack=d=>new Promise((ok,no)=>{const p=bench.decodeAudioData(d,ok,no);if(p&&p.catch)p.catch(no)});
// the songs: a name to show and the file it lives in. Only the one that plays is kept in memory
const SONGS={pit:['Down in the Pit','music'],ferry:['The Ferryman','song_ferry'],feast:['Feast of Dionysus','song_feast'],gates:['Gates of Tartarus','song_gates']},tracks={};let cur=null,coming=null,debt=0;
// what MP3 does to the start of a sound: a sliver of silence. Skip it, or every hit lands late
function lead(b){const d=b.getChannelData(0),e=b.numberOfChannels>1?b.getChannelData(1):d;let at=0;while(at<d.length&&Math.abs(d[at])<.004&&Math.abs(e[at])<.004)at++;return Math.max(0,at/b.sampleRate-.0008)}
function pack(m,files,id){if(m.bar)return packSong(m,files,id||'pit');Object.assign(meta,m);const todo=Object.keys(files);
 return(async()=>{for(const k of todo){try{const b=await unpack(bytes(files[k]));buf[k]={b,at:meta[k][2]?0:lead(b)};const g=k.replace(/\d$/,'');if(g!==k&&!/^stop$/.test(g))(takes[g]=takes[g]||[]).push(k)}catch(e){console.warn('sound '+k,e)}delete files[k]}})()}
async function packSong(m,files,id){const t={info:m,buf:{}};for(const k of Object.keys(files)){try{t.buf[k]=await unpack(bytes(files[k]))}catch(e){console.warn('song '+k,e)}delete files[k]}if(coming!==id)return;tracks[id]=t;begin(id)}
// ---------- the desk ----------
function start(){if(!Ctx)return;if(!AC){try{AC=new Ctx({latencyHint:'interactive'})}catch(e){return}
  // the squeezer only touches the loudest moments, so a pile of wins never crackles
  const squeeze=AC.createDynamicsCompressor();squeeze.threshold.value=-7;squeeze.knee.value=6;squeeze.ratio.value=8;squeeze.attack.value=.002;squeeze.release.value=.16;out=G(.95,AC.destination);squeeze.connect(out);
  fx=G(set.fx,squeeze);dim=AC.createBiquadFilter();dim.type='lowpass';dim.frequency.value=18000;dim.Q.value=.3;mus=G(set.music,squeeze);duck=G(1,mus);dim.connect(duck);
  // a stone hall: noise that dies away, the high notes first
  const n=AC.sampleRate*1.9|0,ir=AC.createBuffer(2,n,AC.sampleRate);for(let c=0;c<2;c++){const d=ir.getChannelData(c);let lo=0,mid=0,sum=0;for(let i=0;i<n;i++){const t=i/AC.sampleRate,w=Math.random()*2-1;lo+=(w-lo)*.06;mid+=(w-mid)*.32;d[i]=t<.011?0:lo*2.4*Math.exp(-3.4*t)+(mid-lo)*1.1*Math.exp(-4.6*t)+(w-mid)*.42*Math.exp(-9*t);sum+=d[i]*d[i]}const k=1/Math.sqrt(sum);for(let i=0;i<n;i++)d[i]*=k}
  hall=AC.createConvolver();hall.normalize=false;hall.buffer=ir;const back=G(.9,fx);hall.connect(back);if(want)music(want)}
 if(AC.state==='suspended'&&!document.hidden)AC.resume()}
const G=(v,to)=>{const g=AC.createGain();g.gain.value=v;g.connect(to);return g},ease=(p,v,s)=>p.setTargetAtTime(v,AC.currentTime,s);
document.addEventListener('visibilitychange',()=>{if(AC)document.hidden?AC.suspend():AC.resume()});
const pick=n=>{const t=takes[n];if(!t)return n;let k;do k=t[Math.random()*t.length|0];while(t.length>1&&k===last[n]);return last[n]=k};
// v: louder or softer than it was made, rate: pitch, pan: -1 left to 1 right, when: seconds from now
function play(name,o){o=o||{};count[name]=(count[name]||0)+1;if(!AC||AC.state!=='running'||live>44)return null;const k=pick(name),s=buf[k];if(!s)return null;const m=meta[k],t=AC.currentTime+(o.when||0),q=AC.createBufferSource(),g=G(m[0]*(o.v===undefined?1:o.v),fx);
 q.buffer=s.b;q.playbackRate.value=o.rate||1;let to=g;if(o.pan&&AC.createStereoPanner){to=AC.createStereoPanner();to.pan.value=o.pan;to.connect(g)}q.connect(to);if(m[1]){const w=G(m[1],hall);g.connect(w)}live++;q.onended=()=>{live--;g.disconnect()};q.start(t,s.at);
 return{stop(f){try{g.gain.cancelScheduledValues(AC.currentTime);ease(g.gain,0,(f||.1)/3);q.stop(AC.currentTime+(f||.1)*1.5)}catch(e){}}}}
function looped(name,v,to,when,rate,b,len){const s=b?{b}:buf[name],m=meta[name],pad=.1,q=AC.createBufferSource(),g=G(v,to||fx);q.buffer=s.b;q.playbackRate.value=rate||1;q.loop=true;q.loopStart=pad;q.loopEnd=pad+(len||m[2]);q.connect(g);q.start(when||0,pad);
 return{g,q,stop(f){try{ease(g.gain,0,(f||.1)/3);q.stop(AC.currentTime+(f||.1)*1.6)}catch(e){}}}}
function loop(name,v,rate){count[name]=(count[name]||0)+1;if(!AC||AC.state!=='running'||!buf[name])return{stop(){}};return looped(name,meta[name][0]*(v===undefined?1:v),null,0,rate)}
// ---------- music ----------
// a bed that loops, a drum part locked to it, and tunes dropped in every four bars, never the same one twice in a row
let want=null;
function music(w){want=w;if(!AC||!w)return;const T=tracks[cur];if(!T||!T.buf.base||!T.buf.tense)return;const m=T.info;if(!song){const t=AC.currentTime+Math.max(.12,rest-AC.currentTime);song={T,t,base:looped('base',0,dim,t,1,T.buf.base,m.base[2]),tense:looped('tense',0,dim,t,1,T.buf.tense,m.tense[2]),tune:G(0,dim),next:0,was:''}}
 const s=w.slow||.8;ease(song.base.g.gain,m.base[0]*w.base,s);ease(song.tense.g.gain,m.tense[0]*w.tense,s);ease(song.tune.gain,w.tune,s);ease(dim.frequency,w.dull||18000,s*.6)}
// one song goes, a breath, the next one starts
let rest=0;
function begin(id){const old=cur;coming=null;if(old===id&&song)return;cur=id;if(song){const s=song;song=null;[s.base,s.tense].forEach(q=>q.stop(1.8));ease(s.tune.gain,0,.5);rest=AC.currentTime+1.5}if(old&&old!==id)delete tracks[old];if(want)music(want)}
function change(id){if(!id||id===(coming||cur))return;coming=id;if(tracks[id])return begin(id);const t=document.createElement('script');t.src='sounds/'+SONGS[id][1]+'.js';t.onload=()=>t.remove();t.onerror=()=>{t.remove();if(coming===id)coming=null};document.head.appendChild(t)}
// a new song for every debt. The last three always get the Gates
const LAST=n=>n>11&&n<15,fits=n=>LAST(n)?['gates']:n>14?Object.keys(SONGS):['pit','ferry','feast'],other=l=>{const o=l.filter(k=>k!==(coming||cur));return o[Math.random()*o.length|0]};
function cue(n,fresh){debt=n;const now=coming||cur;if(!now||!fits(n).includes(now)||fresh&&!LAST(n))change(other(fits(n)))}
const skip=()=>change(other(LAST(debt)||debt>14?Object.keys(SONGS):fits(debt)));
function hush(f){want=null;if(!song)return;const s=song;song=null;[s.base,s.tense].forEach(q=>q.stop(f||.6));ease(s.tune.gain,0,(f||.6)/3)}
function lower(v,s){if(!AC)return;const p=duck.gain,t=AC.currentTime;p.cancelScheduledValues(t);p.setTargetAtTime(v,t,.05);p.setTargetAtTime(1,t+s,.5)}
function tick(){if(!song||!AC||AC.state!=='running')return;const{info,buf}=song.T,four=info.bar*4,now=AC.currentTime-song.t;if(now<song.next*four-.5)return;const n=song.next++,at=song.t+n*four;if(at<AC.currentTime)return;
 if(n<1||Math.random()<.34)return;const kind=info.blocks[n%info.blocks.length],list=Object.keys(buf).filter(k=>k.startsWith('tune'+kind)&&k!==song.was),k=list[Math.random()*list.length|0];if(!k)return;song.was=k;count[k]=(count[k]||0)+1;
 const q=AC.createBufferSource(),g=G(info[k][0],song.tune);q.buffer=buf[k];q.connect(g);q.onended=()=>g.disconnect();q.start(at,info.pad)}
setInterval(tick,120);
// a short shake of the phone, where it can
const buzz=p=>{if(set.buzz&&navigator.vibrate&&navigator.maxTouchPoints)try{navigator.vibrate(p)}catch(e){}};
function volume(k,v){set[k]=typeof v==='number'?Math.max(0,Math.min(1,Math.round(v*10)/10)):v;keep();if(AC){ease(fx.gain,set.fx,.03);ease(mus.gain,set.music,.03)}}
return{pack,start,play,loop,music,cue,skip,change,get song(){const k=coming||cur;return k?SONGS[k][0]:''},hush,lower,buzz,volume,set,count,get ctx(){return AC},get out(){return out},get on(){return !!AC&&AC.state==='running'},get ready(){return Object.keys(buf).length},has:n=>!!(buf[n]||takes[n])}})();
