// Pure game rules. No DOM in here so it can be simulated.
(function(root){
const ICONS=['Boots','Grapes','Owl','Bow','Helmet','Trident','Bolt','Fork'];
const WEIGHT=[24,22,15,14,9,8,5,3];
const PAY=[50,50,75,75,100,100,150,250];
const DEBTS=[500,1200,2500,5000,10000,20000,40000,80000,160000,320000,640000,1300000,2500000,5000000,10000000];
const GODS=[
 {n:'Hermes',c:0xc9d4e0},{n:'Dionysus',c:0xa845e0},{n:'Athena',c:0xfff6dd},{n:'Artemis',c:0x8fe0a0},
 {n:'Ares',c:0xd4231c},{n:'Poseidon',c:0x2a6cff},{n:'Zeus',c:0xffe21f},{n:'Hades',c:0x2fe0c8}];
// [id,name,god(0-7, 8=cursed, 9=sigil),price,text]
const R=[
['sandal','Winged Sandal',0,2,'Boots show up more'],['bag',"Messenger's Bag",0,2,'Boots pay 3x'],['cad','Caduceus',0,3,'10% of spins are free'],['thief',"Thief's Glove",0,3,'+1 tooth every payment'],['feet','Quick Feet',0,3,'+1 spin each round'],
['vine','Ripe Vine',1,2,'Grapes show up more'],['wine','Wine Cup',1,3,'Grape wins keep growing'],['drunk','Drunk Reels',1,4,'One column spins again'],['gcrown','Grape Crown',1,2,'2x2 blocks pay 3x'],['last','Last Call',1,2,'Last spin of a round pays 3x'],
['feather','Owl Feather',2,2,'Owls show up more'],['eyes','Owl Eyes',2,2,'See the next first column'],['aegis','Aegis',2,3,'Saves one failed double or nothing'],['loom','Loom',2,2,'V shapes pay 3x'],['warplan','War Plan',2,3,'Sideways lines pay 2x'],
['quiver','Silver Quiver',3,2,'Bows show up more'],['moonarrow','Moon Arrow',3,3,'Diagonals pay 2x'],['mark',"Hunter's Mark",3,2,'One random tile gets Gold'],['antlers','Stag Antlers',3,2,'5 in a row pays double'],['fullmoon','Full Moon',3,3,'Every 4th spin pays 3x'],
['warhelm','War Helm',4,2,'Helmets show up more'],['grip','Bloody Grip',4,3,'2x wins, 1 less spin a round'],['spear','Spear',4,3,'Up and down lines pay 3x'],['drum','War Drum',4,4,'Win streaks add +1x'],['trophy','Trophy Rack',4,4,'+10% payout per relic'],
['shell','Sea Shell',5,2,'Tridents show up more'],['tide','Tide',5,4,'Rows slide over and check again'],['whirl','Whirlpool',5,3,'Reshuffles after a dead spin'],['pearl','Pearl',5,2,'Trident wins can drop teeth'],['kraken','Kraken Arm',5,3,'Copies a column sideways'],
['jar','Storm Jar',6,2,'Bolts show up more'],['thunder','Thunderclap',6,3,'Rerolls a column after a dead spin'],['chain','Chain Lightning',6,4,'Each pattern boosts the next'],['eagle','Eagle',6,4,'Bolts count as any icon'],['wrath',"King's Wrath",6,3,'3+ bolts doubles the spin'],
['candle','Black Candle',7,2,'Forks show up more'],['collar','Cerberus Collar',7,3,'Fork win: +3 spins, once a round'],['charon',"Charon's Coin",7,3,'Paying early gives +2 teeth'],['scrown','Stolen Crown',7,3,'Fork wins pay 2x'],['lantern','Soul Lantern',7,2,'Carry over 4 spins, not 2'],
['midas',"Midas' Finger",8,4,'3 random tiles get Gold'],['medusa',"Medusa's Head",8,3,'Once a round, holds a winning column'],['pandora',"Pandora's Box",8,3,'A random effect each round'],['rock',"Sisyphus' Rock",8,4,'Payouts grow until a dead spin'],['icarus','Icarus Wing',8,4,'5x payouts, debts 50% bigger'],
['mirror','Narcissus Mirror',8,4,'Copies the relic before it'],['heel',"Achilles' Heel",8,4,'4x payouts, one icon pays nothing'],['thread',"Ariadne's Thread",8,3,'Sideways lines wrap around'],['phoenix','Phoenix Ash',8,4,'Survive one missed debt'],['scissors',"Fates' Scissors",8,3,'Removes one common icon for good'],
['nymph',"Nymph's Whisper",9,2,'More Echo sigils'],['siren',"Siren's Voice",9,4,'Echo pays twice more'],['dust','Gold Dust',9,2,'More Gold sigils'],['fleece','Golden Fleece',9,4,'Gold is 3x'],['jaw','Rotten Jaw',9,2,'More Tooth sigils'],['pliers','Iron Pliers',9,3,'Tooth sigils drop 2'],['tinder','Tinder Box',9,2,'More Ember sigils'],['forge',"Hephaestus' Forge",9,4,'Ember gives +2x']];
const RELICS={};R.forEach(a=>RELICS[a[0]]={id:a[0],n:a[1],g:a[2],p:a[3],t:a[4]});
const MORE=['sandal','vine','feather','quiver','warhelm','shell','jar','candle'];

// patterns: list of cell index sets on a 5 wide x 4 tall grid (index = y*5+x)
const at=(x,y)=>y*5+x;
function patterns(wrap){
 const P=[];
 const line=(kind,x,y,dx,dy,len,w)=>{const c=[];for(let i=0;i<len;i++){let X=x+dx*i,Y=y+dy*i;if(w)X%=5;if(X<0||X>4||Y<0||Y>3)return;c.push(at(X,Y))}P.push({kind,len,c})};
 for(let len=5;len>=3;len--)for(let y=0;y<4;y++)for(let x=0;x<5;x++){
  line('h',x,y,1,0,len,wrap&&len<5);line('v',x,y,0,1,len);line('d',x,y,1,1,len);line('d',x,y,-1,1,len)}
 for(let y=0;y<3;y++)for(let x=0;x<3;x++){ // V and upside down V
  P.push({kind:'vee',len:5,c:[at(x,y),at(x+1,y+1),at(x+2,y),at(x+1,y),at(x+1,y+1)].slice(0,3)});}
 for(let y=0;y<2;y++){P.push({kind:'vee',len:5,c:[at(0,y),at(1,y+1),at(2,y+2),at(3,y+1),at(4,y)]});P.push({kind:'vee',len:5,c:[at(0,y+2),at(1,y+1),at(2,y),at(3,y+1),at(4,y+2)]})}
 for(let y=0;y<3;y++)for(let x=0;x<4;x++)P.push({kind:'block',len:4,c:[at(x,y),at(x+1,y),at(x,y+1),at(x+1,y+1)]});
 return P.filter(p=>!(p.kind==='vee'&&p.c.length===3));
}
const PN=patterns(false),PW=patterns(true);

const rnd=n=>Math.random()*n|0;
function newState(){return {v:1,coins:0,teeth:4,debt:0,round:1,spins:8,total:0,roundWin:0,relics:[],slots:8,shop:[],refreshed:false,streak:0,rock:0,ember:0,count:0,aegisUsed:false,removed:-1,heel:-1,pandora:null,held:null,medusaUsed:false,collarUsed:false,next:null,endless:false,dead:false,grid:Array.from({length:20},()=>({i:rnd(4),s:null}))}}
function has(s,id){let n=s.relics.includes(id)?1:0;const m=s.relics.indexOf('mirror');if(m>0&&s.relics[m-1]===id)n++;if(s.pandora===id)n++;return n}
function debtOf(s){let d=s.debt<DEBTS.length?DEBTS[s.debt]:DEBTS[DEBTS.length-1]*Math.pow(2,s.debt-DEBTS.length+1);if(has(s,'icarus'))d=Math.round(d*1.5);return d}
function perRound(s){return Math.max(3,8+has(s,'feet')-has(s,'grip'))}

function cell(s,plain){
 const w=WEIGHT.map((v,i)=>i===s.removed?0:v*(plain?1:1+1.2*has(s,MORE[i])));
 let r=Math.random()*w.reduce((a,b)=>a+b),i=0;while((r-=w[i])>0)i++;
 let sig=null;if(!plain){const c=[['echo',.02+.05*has(s,'nymph')],['gold',.02+.05*has(s,'dust')],['tooth',.006+.012*has(s,'jaw')],['ember',.012+.04*has(s,'tinder')]];let q=Math.random();for(const[k,p]of c){if((q-=p)<0){sig=k;break}}}
 return {i,s:sig};
}
function column(s,g,x,plain){for(let y=0;y<4;y++)g[at(x,y)]=cell(s,plain)}

// find winning patterns; bigger ones swallow smaller ones of the same kind
function find(s,g,plain){
 const list=(!plain&&has(s,'thread'))?PW:PN,wild=(!plain&&has(s,'eagle'))?6:-1,wins=[];
 if(g.every(c=>c.i===g[0].i))wins.push({kind:'full',len:20,c:g.map((_,i)=>i),icon:g[0].i});
 for(const p of list){
  let icon=-1,ok=true;for(const k of p.c){const v=g[k].i;if(v===wild)continue;if(icon<0)icon=v;else if(v!==icon){ok=false;break}}
  if(!ok)continue;if(icon<0)icon=wild;
  if(wins.some(w=>w.kind===p.kind&&w.icon===icon&&p.c.every(k=>w.c.includes(k))))continue;
  wins.push({kind:p.kind,len:p.len,c:p.c,icon});
 }
 return wins;
}
function value(w){if(w.kind==='full')return PAY[w.icon]*100;if(w.kind==='block')return PAY[w.icon]*2;if(w.kind==='vee')return PAY[w.icon]*7;return PAY[w.icon]*(w.len===3?1:w.len===4?3:10)}

function score(s,g,info){
 const out={wins:[],total:0,teeth:0,spins:0};
 find(s,g).forEach((w,n)=>{
  if(w.icon===s.heel&&has(s,'heel'))return;
  let v=value(w),m=1;
  if(w.icon===0&&has(s,'bag'))m*=1+2*has(s,'bag');
  if(w.icon===1&&has(s,'wine')){s.grapes=(s.grapes||0)+1;m*=1+.25*s.grapes*has(s,'wine')}
  if(w.kind==='block'&&has(s,'gcrown'))m*=3;
  if(w.kind==='vee'&&has(s,'loom'))m*=3;
  if(w.kind==='h'&&has(s,'warplan'))m*=1+has(s,'warplan');
  if(w.kind==='d'&&has(s,'moonarrow'))m*=1+has(s,'moonarrow');
  if(w.kind==='v'&&has(s,'spear'))m*=1+2*has(s,'spear');
  if(w.len===5&&has(s,'antlers'))m*=2;
  if(w.icon===7&&has(s,'scrown'))m*=1+has(s,'scrown');
  if(has(s,'chain'))m*=1+.25*n*has(s,'chain');
  const sig=k=>w.c.filter(c=>g[c].s===k).length;
  const gold=sig('gold'),echo=sig('echo'),ember=sig('ember'),tooth=sig('tooth');
  m*=1+gold*(has(s,'fleece')?2:1);
  s.ember+=ember*(1+has(s,'forge'));
  out.teeth+=tooth*(1+has(s,'pliers'));
  if(w.icon===5&&has(s,'pearl')&&Math.random()<.3)out.teeth++;
  if(w.icon===7&&has(s,'collar')&&!s.collarUsed){s.collarUsed=true;out.spins+=3}
  const times=1+echo*(1+2*has(s,'siren'));
  v=Math.round(v*m);
  out.wins.push({c:w.c,v,times,icon:w.icon,kind:w.kind,len:w.len});out.total+=v*times;
 });
 let m=1+s.ember;
 if(has(s,'grip'))m*=2;
 if(has(s,'trophy'))m*=1+.1*s.relics.length;
 if(has(s,'drum'))m*=1+Math.min(10,s.streak);
 if(has(s,'rock'))m*=1+.2*s.rock;
 if(has(s,'icarus'))m*=5;
 if(has(s,'heel'))m*=4;
 if(info.last&&has(s,'last'))m*=3;
 if(s.count%4===0&&has(s,'fullmoon'))m*=3;
 if(has(s,'wrath')&&g.filter(c=>c.i===6).length>=3)m*=2;
 out.mult=m;out.total=Math.round(out.total*m);return out;
}

// one pull. returns the list of boards shown (some relics re-check the board)
function spin(s){
 if(s.spins<1||s.dead)return null;
 const free=has(s,'cad')&&Math.random()<.1;if(!free)s.spins--;s.count++;
 const info={last:s.spins===0};
 const g=[];for(let x=0;x<5;x++)column(s,g,x);
 if(s.next){for(let y=0;y<4;y++)g[at(0,y)]=s.next[y];s.next=null}
 if(s.held){for(let y=0;y<4;y++)g[at(s.held.x,y)]=s.held.cells[y];s.held=null}
 if(has(s,'kraken')){const a=rnd(4),f=Math.random()<.5,from=f?a:a+1,to=f?a+1:a;for(let y=0;y<4;y++)g[at(to,y)]={...g[at(from,y)]}}
 const golds=has(s,'mark')+3*has(s,'midas');for(let k=0;k<golds;k++)g[rnd(20)].s='gold';
 const steps=[];
 const run=(b,label)=>{const r=score(s,b,info);steps.push({grid:b.map(c=>({...c})),label,...r});return r};
 let r=run(g,free?'Free spin!':'');let board=g;
 if(!r.wins.length&&has(s,'whirl')){board=[...board];for(let i=19;i>0;i--){const j=rnd(i+1);[board[i],board[j]]=[board[j],board[i]]}r=run(board,'Whirlpool')}
 if(!r.wins.length&&has(s,'thunder')){board=[...board];column(s,board,rnd(5));r=run(board,'Thunderclap')}
 if(has(s,'drunk')){board=[...board];column(s,board,rnd(5));run(board,'Drunk reels')}
 if(has(s,'tide')){const b=[];for(let y=0;y<4;y++)for(let x=0;x<5;x++)b[at((x+1)%5,y)]=board[at(x,y)];board=b;run(board,'Tide')}
 s.grid=board;
 let total=0,teeth=0,extra=0;steps.forEach(t=>{total+=t.total;teeth+=t.teeth;extra+=t.spins});
 teeth=Math.min(teeth,6);
 s.coins+=total;s.roundWin+=total;s.teeth+=teeth;s.spins+=extra;
 if(total>0){s.streak++;s.rock++}else{s.streak=0;s.rock=0}
 if(has(s,'medusa')&&!s.medusaUsed&&total>0){const w=steps.map(t=>t.wins).flat()[0],x=w.c[0]%5;s.held={x,cells:[0,1,2,3].map(y=>({...board[at(x,y)]}))};s.medusaUsed=true}
 if(has(s,'eyes'))s.next=[0,1,2,3].map(()=>cell(s));
 return {steps,total,teeth,extra,free};
}

function stock(s){
 const own=new Set(s.relics);
 const gods=[0,1,2,3,4,5,6,7].sort(()=>Math.random()-.5).slice(0,5);
 const used=new Set();
 s.shop=gods.map(g=>{
  const special=Math.random()<.3;
  let pool=R.filter(a=>(special?a[2]>7:a[2]===g)&&!own.has(a[0])&&!used.has(a[0]));
  if(!pool.length)pool=R.filter(a=>!own.has(a[0])&&!used.has(a[0]));
  const id=pool.length?pool[rnd(pool.length)][0]:null;if(id)used.add(id);return {god:g,id};
 });
}
function buy(s,k){const it=s.shop[k],r=it&&RELICS[it.id];if(!r||s.teeth<r.p||s.relics.length>=s.slots)return false;s.teeth-=r.p;s.relics.push(r.id);it.id=null;
 if(r.id==='scissors'&&s.removed<0)s.removed=rnd(4);
 if(r.id==='heel')s.heel=rnd(6);
 if(r.id==='feet')s.spins++;
 if(r.id==='grip')s.spins=Math.max(1,s.spins-1);
 return true}
function feed(s,k){const id=s.relics[k];if(!id)return 0;const t=Math.max(1,Math.floor(RELICS[id].p/2));s.relics.splice(k,1);s.teeth+=t;return t}
function refresh(s){if(s.refreshed||s.teeth<2)return false;s.teeth-=2;s.refreshed=true;stock(s);return true}
const slotPrice=s=>(s.slots-7)*3;
function buySlot(s){const p=slotPrice(s);if(s.slots>=12||s.teeth<p)return false;s.teeth-=p;s.slots++;return true}

function newRound(s){s.roundWin=0;s.ember=0;s.streak=0;s.refreshed=false;s.medusaUsed=false;s.collarUsed=false;s.held=null;
 const ids=R.map(a=>a[0]).filter(i=>!['pandora','mirror','phoenix','scissors','heel','icarus'].includes(i)&&!s.relics.includes(i));
 s.pandora=null;if(s.relics.includes('pandora'))s.pandora=ids[rnd(ids.length)];stock(s)}
const donChance=s=>.015+.005*s.debt;
// call when a round's spins hit zero. 'round' | 'deadline'
function endRound(s){if(s.round<3){s.round++;newRound(s);s.spins=perRound(s);return 'round'}return 'deadline'}
// Hades' spin: no relics, no sigils. Two or more patterns wins.
function doubleOrNothing(s){const g=[];for(let x=0;x<5;x++)column(s,g,x,true);const wins=find(s,g,true),win=wins.length>=1,stake=Math.min(s.roundWin,s.coins);let saved=false;
 if(win)s.coins+=stake;else if(has(s,'aegis')&&!s.aegisUsed){s.aegisUsed=true;saved=true}else s.coins-=stake;
 s.grid=g;return {grid:g,wins,win,stake,saved}}

function teethFor(s){const early=!(s.round===3&&s.spins===0),untouched=s.round===1&&s.spins>=perRound(s)&&s.roundWin===0;
 const mult=!early?1:untouched?4:s.round===1?3:s.round===2?2:1;
 return {mult,teeth:2*mult+has(s,'thief')+(mult>1?2*has(s,'charon'):0),early}}
function pay(s){const d=debtOf(s);if(s.coins<d||s.dead)return null;const t=teethFor(s);
 const unused=s.spins+(3-s.round)*perRound(s),carry=t.early?Math.min(unused,has(s,'lantern')?4:2):0;
 s.coins-=d;s.teeth+=t.teeth;s.debt++;s.round=1;newRound(s);s.spins=perRound(s)+carry;
 return {paid:d,teeth:t.teeth,carry,escaped:s.debt===DEBTS.length&&!s.endless}}
function miss(s){const k=s.relics.indexOf('phoenix');if(k>=0){s.relics.splice(k,1);s.round=1;newRound(s);s.spins=perRound(s);return 'phoenix'}s.dead=true;return 'dead'}

const api={ICONS,PAY,DEBTS,GODS,RELICS,newState,stock,spin,buy,feed,refresh,buySlot,slotPrice,endRound,doubleOrNothing,donChance,teethFor,pay,miss,debtOf,perRound,find,has};
if(typeof module!=='undefined')module.exports=api;else root.L=api;
})(this);
