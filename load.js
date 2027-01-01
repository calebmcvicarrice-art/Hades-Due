// The loading screen: three wheels like the machine's. They spin until 98%, then one stops at 98, one at 99 and one at 100, always on the same god's symbol.
// Then the screen splits along the winning line. Spinning is left to the browser's own animations, so it goes on while the game unpacks itself.
window.LOAD=(function(){
const $=id=>document.getElementById(id),root=$('load'),text=$('loading'),HUE=['#ffbe1a','#c45cff','#fff6e0','#5ee88a','#ff3b2a','#3d8bff','#fbff4a','#2ff0d0'],GOD=['Hermes','Dionysus','Athena','Artemis','Ares','Poseidon','Zeus','Hades'],N=8,ROWS=N*2+3,CELL=168,SHOWN=1.5,SPEED=15; // SPEED: symbols a second
const god=Math.random()*N|0,wait=ms=>new Promise(r=>setTimeout(r,ms));let calm=false;try{calm=!!JSON.parse(localStorage.getItem('hades-calm'))}catch(e){}
if(window.PHONE)$('rot').classList.add('off');
const y=p=>`translateY(${(-p+(SHOWN-1)/2)/ROWS*100}%)`,reels=[...root.querySelectorAll('.reel')].map((el,i)=>{const strip=el.firstElementChild;
 // every wheel has its own order, or the three would spin as one
 const order=[...Array(N).keys()];for(let k=N-1;k;k--){const j=Math.random()*(k+1)|0;[order[k],order[j]]=[order[j],order[k]]}const a=order.indexOf(god),b=2+(Math.random()*3|0);[order[a],order[b]]=[order[b],order[a]];
 const ms=N/SPEED*1000,spin=strip.animate([{transform:y(N+1)},{transform:y(1)}],{duration:ms,iterations:Infinity,delay:-i*ms*.37});return{el,strip,order,spin,ms}});
const canvas=()=>{const c=document.createElement('canvas');c.width=CELL;c.height=CELL*ROWS;return[c,c.getContext('2d')]};
const pics=Promise.all([...Array(N).keys()].map(i=>new Promise(ok=>{const im=new Image();im.onload=()=>ok(im);im.onerror=()=>ok(null);im.src=SPRITES['s'+i]})));
const painted=pics.then(pic=>reels.forEach(r=>{const[c,g]=canvas(),[b,h]=canvas();
 for(let k=0;k<ROWS;k++){const i=r.order[k%N],t=k*CELL,bg=g.createLinearGradient(0,0,CELL,0);[[0,'#0d0805'],[.16,'#2a1c13'],[.5,'#4a3524'],[.84,'#2a1c13'],[1,'#0d0805']].forEach(q=>bg.addColorStop(...q));g.fillStyle=bg;g.fillRect(0,t,CELL,CELL);
  const glow=g.createRadialGradient(CELL/2,t+CELL/2,6,CELL/2,t+CELL/2,CELL/2);glow.addColorStop(0,HUE[i]);glow.addColorStop(1,'rgba(0,0,0,0)');g.globalAlpha=.3;g.fillStyle=glow;g.fillRect(0,t,CELL,CELL);g.globalAlpha=1;g.fillStyle='rgba(0,0,0,.55)';g.fillRect(0,t+CELL-2,CELL,2);g.fillStyle='rgba(222,166,84,.42)';g.fillRect(0,t+CELL-4,CELL,2);
  if(pic[i]){g.save();g.imageSmoothingQuality='high';g.shadowColor='rgba(0,0,0,.9)';g.shadowBlur=12;g.shadowOffsetX=3;g.shadowOffsetY=6;g.drawImage(pic[i],CELL*.055,t+CELL*.045,CELL*.89,CELL*.89);g.restore()}}
 // what a fast wheel looks like: the same picture smeared up and down
 for(let k=-9;k<=9;k++){h.globalAlpha=1/(k+10);h.drawImage(c,0,k*5)}b.className='smear';r.strip.append(c,b)}));
// say: how far it really is. The number walks there one by one, so it never stands still and then jumps
let shown=0,goal=0,broken=false;
const put=n=>{if(!broken){shown=n;text.textContent='Loading '+n+'%'}},say=k=>{goal=Math.max(goal,Math.min(97,k))},walk=setInterval(()=>{if(shown<Math.floor(goal))put(shown+(goal-shown>16?2:1))},45);
// work is cut into small pieces with one of these in between. rest: let the page breathe if it has been busy for a while. look: let a picture through, for work that keeps the graphics card busy
const door=new MessageChannel(),queue=[];door.port1.onmessage=()=>queue.shift()();let since=performance.now();
const rest=async(ms=8)=>{if(performance.now()-since<ms)return;await new Promise(r=>{queue.push(r);door.port2.postMessage(0)});since=performance.now()},look=async()=>{await new Promise(r=>{const t=setTimeout(r,40);requestAnimationFrame(()=>{clearTimeout(t);setTimeout(r)})});since=performance.now()};
const fail=t=>{broken=true;text.textContent=t;root.classList.add('broken');reels.forEach(r=>r.spin.pause())};
// where a wheel stands now, in symbols, counting down
const where=r=>N+1-((r.spin.currentTime%r.ms+r.ms)%r.ms)/r.ms*N,mod=x=>(x%N+N)%N;
// it lands exactly when it is told to: it runs on for a moment, then slows down onto the symbol, a little too far and back
async function stop(r,n,at){const goal=r.order.indexOf(god),slow=2.1/SPEED*1000,left=at-performance.now(),far=(()=>{let best=5,e=9;for(let k=3.5;k<10.8;k+=.1){const w=left-k*slow;if(w<0)break;const q=Math.abs(mod(where(r)-w/1000*SPEED-goal-k+N/2)-N/2);if(q<e){e=q;best=k}}return best})();
 await wait(left-far*slow);const p=goal+far+mod(where(r)-goal-far+N/2)-N/2,ms=Math.max(250,at-performance.now());
 const a=r.strip.animate([{transform:y(p),easing:'cubic-bezier(.26,.55,.5,1)'},{transform:y(goal-.15),offset:.8,easing:'cubic-bezier(.4,0,.4,1)'},{transform:y(goal)}],{duration:ms/.8,fill:'forwards'});r.spin.cancel();setTimeout(()=>r.el.classList.add('slow'),ms*.35);await wait(ms);put(98+n);r.el.classList.add('hit');try{SOUND.play('stop'+(n+2),{pan:-.3+n*.3})}catch(e){}await wait(ms*.25+20);r.strip.style.transform=y(goal);a.cancel()}
async function finish(){await painted;say(97);while(shown<97)await wait(30);clearInterval(walk);root.style.setProperty('--hue',HUE[god]);const t=performance.now()+1550;await Promise.all(reels.map((r,i)=>stop(r,i,t+i*580)));await wait(120);text.textContent=GOD[god];root.classList.add('won');await wait(680)}// two halves of the same picture, moved apart. Calm: it only fades
async function open(through){if(calm){through();root.style.transition='opacity .6s';root.style.opacity=0;await wait(620);return root.remove()}
 const kids=[...root.children],halves=['top','bottom'].map(k=>{const d=document.createElement('div');d.className='half '+k;kids.forEach(n=>{const q=n.cloneNode(true),from=n.querySelectorAll('canvas');q.querySelectorAll('canvas').forEach((c,i)=>c.getContext('2d').drawImage(from[i],0,0));d.append(q)});return d});
 kids.forEach(n=>n.remove());root.append(...halves);root.classList.add('open');root.style.pointerEvents='none';
 const t={duration:900,easing:'cubic-bezier(.55,.05,.7,.65)',fill:'forwards'},moves=[halves[0].animate([{transform:'none'},{transform:'translateY(-4px)',offset:.16},{transform:'translateY(-56%)'}],t),halves[1].animate([{transform:'none'},{transform:'translateY(4px)',offset:.16},{transform:'translateY(56%)'}],t)];
 // the gap is wide enough to fall through
 (function peek(){if(moves[0].currentTime>=430||moves[0].playState==='finished')through();else requestAnimationFrame(peek)})();await Promise.all(moves.map(a=>a.finished.catch(()=>{})));root.remove()}
put(0);return{say,fail,finish,open,god,rest,look}})();