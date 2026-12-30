// Pure game rules. No DOM in here so it can be simulated.
(function(root){
const ICONS=['Boots','Grapes','Owl','Bow','Helmet','Trident','Bolt','Fork'];
const WEIGHT=[24,22,15,14,9,8,5,3];
const PAY=[50,50,75,75,100,100,150,250];
// tuned with thousands of simulated runs, shards included: someone playing well gets through all 15 about once in 20
const DEBTS=[1000,2000,3500,7000,18000,50000,130000,350000,1000000,2300000,5800000,13000000,28000000,58000000,120000000];
const GODS=[
 {n:'Hermes',c:0xffbe1a},{n:'Dionysus',c:0xa845e0},{n:'Athena',c:0xfff6dd},{n:'Artemis',c:0x8fe0a0},
 {n:'Ares',c:0xd4231c},{n:'Poseidon',c:0x2a6cff},{n:'Zeus',c:0xffe21f},{n:'Hades',c:0x2fe0c8}];
// [id,name,god(0-7, 8=cursed, 9=sigil),price,text]
const R=[
['sandal','Winged Sandal',0,2,'Boots show up more'],['bag',"Messenger's Bag",0,2,'Boots pay 3x'],['cad','Caduceus',0,3,'75% chance to block a forced double or nothing, then breaks'],['thief',"Thief's Glove",0,3,'+1 tooth every payment'],['feet','Quick Feet',0,3,'+1 spin each round'],['dice','Loaded Dice',0,3,'Bet your last win: 60% to double it, 40% to lose it. Recharges when your spins refill'],['scale',"Merchant's Scale",0,2,'Relics cost 1 less tooth'],
['vine','Ripe Vine',1,2,'Grapes show up more'],['wine','Wine Cup',1,3,'Grape wins keep growing until the debt is paid'],['drunk','Drunk Reels',1,4,'One column spins again'],['gcrown','Grape Crown',1,2,'2x2 blocks pay 3x'],['last','Last Call',1,2,'Last spin of a round pays 3x'],['mask','Theatre Mask',1,4,"Every spin, one random tile dresses up as the symbol you've got the most of"],['thyrsus','Thyrsus',1,4,'Every other spin, vines stretch a line of 3 into 4'],
['feather','Owl Feather',2,2,'Owls show up more'],['eyes','Owl Eyes',2,3,'Spin one column again, your pick. Recharges when your spins refill'],['aegis','Aegis',2,3,'A spin that wins nothing is free. Recharges when your spins refill'],['loom','Loom',2,2,'V shapes pay 3x'],['warplan','War Plan',2,3,'Sideways lines pay 2x'],['scroll','Wisdom Scroll',2,4,'Keep 2 shards per debt, not 1'],['web',"Arachne's Web",2,2,'After a win, 2 of its tiles get stuck and stay for your next spin'],
['quiver','Silver Quiver',3,2,'Bows show up more'],['moonarrow','Moon Arrow',3,3,'Diagonals pay 2x'],['mark',"Hunter's Mark",3,3,'Pick a symbol to hunt: it pays 2x until your spins refill'],['antlers','Stag Antlers',3,2,'4 or 5 in a row pays double'],['fullmoon','Full Moon',3,3,'Every 4th spin pays 3x. Watch the moon fill up'],['snare','Hunting Snare',3,3,'Every dead spin in a row adds +1x to your next win'],['hind','Golden Hind',3,4,'Now and then a golden deer runs across the reels. That spin is free and pays 2x'],
['warhelm','War Helm',4,2,'Helmets show up more'],['grip','Bloody Grip',4,3,'2x wins, 1 less spin a round'],['spear','Spear',4,3,'Up and down lines pay 3x'],['drum','War Drum',4,4,'Each win in a row adds +1x. A dead spin silences it'],['trophy','Trophy Rack',4,4,'+10% payout per relic'],['hammer','War Hammer',4,5,'Smashes winning tiles. New ones drop in and can win again'],['notch','Notched Sword',4,4,'+30% payout for every debt you pay while you own it'],
['shell','Sea Shell',5,2,'Tridents show up more'],['tide','Tide',5,4,'Rows slide over and check again'],['whirl','Whirlpool',5,3,'Reshuffles after a dead spin'],['pearl','Pearl',5,2,'Grows with every dead spin. Every 6th drops a tooth'],['kraken','Kraken Arm',5,5,'Slaps a copy of one column over its neighbour'],['chest','Sunken Chest',5,3,'Locks away a quarter of every win. Pay the debt and you get it back doubled'],['bottle','Message in a Bottle',5,3,'Every paid debt washes up teeth, spins or coins'],
['jar','Storm Jar',6,2,'Bolts show up more'],['thunder','Thunderclap',6,2,'After a dead spin, lightning respins one column'],['chain','Chain Lightning',6,4,'Every extra pattern in a spin pays 50% more'],['eagle','Eagle',6,4,'Bolts count as any symbol, one per pattern'],['wrath',"King's Wrath",6,3,'2 or more bolts doubles the spin'],['cloud','Storm Cloud',6,4,"Every 15 bolts you see, lightning turns a whole row into the symbol you've got the most of"],['wreath','Laurel Wreath',6,4,'Beat your best win on this debt and it pays 3x'],
['candle','Black Candle',7,2,'Now and then a whole column burns into forks'],['collar','Cerberus Collar',7,3,'Your first 3 forks give +1 spin each. Recharges when your spins refill'],['charon',"Charon's Coin",7,4,'Paying early gives +2 teeth'],['scrown','Stolen Crown',7,3,'Each fork on the board adds 50% to the spin'],['lantern','Soul Lantern',7,2,'Carry over 4 spins, not 2'],['pome','Pomegranate',7,3,"Eat a seed: +3 spins, but this debt goes up 10%. Six seeds, that's it"],['ledger',"Hades' Ledger",7,3,'Once per debt, push half of it onto the next one, plus 25%'],
['midas',"Midas' Finger",8,4,'5 random tiles turn Gold every spin, but payments give 1 less tooth'],['medusa',"Medusa's Head",8,3,'Turns one column to stone, your pick. It stays until your spins refill'],['pandora',"Pandora's Box",8,3,'One random gift and one random curse. Whatever comes out stays for good'],['rock',"Sisyphus' Rock",8,4,'Pay starts at half and climbs with every spin. Rolls back down when your spins refill'],['icarus','Icarus Wing',8,4,'5x payouts, debts 50% bigger'],
['mirror','Narcissus Mirror',8,4,'Works as a second copy of the relic before it. Cursed relics have no reflection'],['heel',"Achilles' Heel",8,4,'4x payouts, but one symbol pays nothing'],['thread',"Ariadne's Thread",8,3,'Sideways and diagonal lines wrap around the edges'],['phoenix','Phoenix Ash',8,4,'Survive one missed debt, then it burns up'],['scissors',"Fates' Scissors",8,3,'Cuts one common symbol off the reels for good, your pick'],
 ['horn',"Minotaur's Horn",8,3,'A minotaur walks the board. His tile pays nothing, but wins touching him pay 4x'],['branch',"Tantalus' Branch",8,4,"3x payouts, but you can't pay early"],['torch',"Prometheus' Torch",8,4,'3x payouts, but every time your spins refill an eagle knocks out one random relic until the next refill'],['hydra',"Hydra's Head",8,3,'Feed a relic to Hades and two random ones grow back, once each time your spins refill. Everything costs 1 more tooth'],
['nymph',"Nymph's Whisper",9,2,'Some symbols get an Echo: the win pays again on your next spin'],['siren',"Siren's Voice",9,4,'Echoes ring for 3 spins, not 1. Brings a few of its own'],['dust','Gold Dust',9,2,'Some symbols turn Gold: the win pays double'],['fleece','Golden Fleece',9,4,'Gold pays 3x. Brings a little of its own'],['jaw','Rotten Jaw',9,2,'Some symbols hold a tooth. Win with one to keep it'],['pliers','Iron Pliers',9,3,'Every tooth in a win counts twice. Brings a few of its own'],['tinder','Tinder Box',9,2,'Some symbols burn. Win with one and everything pays +0.5x until your spins refill'],['forge',"Hephaestus' Forge",9,4,'Burning symbols give +1x. Brings a few of its own']];
const RELICS={};R.forEach(a=>RELICS[a[0]]={id:a[0],n:a[1],g:a[2],p:a[3],t:a[4]});
const MORE=['sandal','vine','feather','quiver','warhelm','shell','jar'];
// extra weight each booster adds. Rare symbols need far more, or they only push out the common ones that win
const BOOST=[1.2,1.2,1.2,1.2,2.1,2.7,4.2,0];
// forks must stay the rarest symbol, so the Black Candle burns one whole column into forks now and then instead
const CANDLE=.04,HEADS=3;
// Golden Hind: how often she runs. War Hammer: how often one spin can fall again. Storm Cloud: bolts to fill it. Loaded Dice: how often they win.
// Hades' Ledger: what waiting costs. MINO: the Minotaur's tile, which is no symbol
const HIND=1/6,DROPS=6,CHARGE=15,LUCKY=.6,SEEDS=6,LATER=1.25,MINO=8;
// sigils: how often a symbol carries one, [the relic that gives it, the relic that strengthens it and brings half as many]
const SIGILS=[['echo',.07,'nymph','siren'],['gold',.07,'dust','fleece'],['tooth',.018,'jaw','pliers'],['ember',.052,'tinder','forge']],EMBER=.5;

// the Oracle's shards: pick one of three after every debt, they last the whole run and add up.
// i0 to i7: coins a symbol is worth on top. h v d block vee: added to what that line pays. luck: see lucky()
const SHARDS={i0:25,i1:25,i2:75,i3:75,i4:200,i5:200,i6:450,i7:2000,h:1,v:1,d:1,block:3,vee:21,luck:1};
const LINE_NAME={h:'Sideways lines',v:'Up and down lines',d:'Diagonals',block:'2x2 blocks',vee:'V shapes'};
const up=(s,id)=>(s.shards&&s.shards[id]||0)*SHARDS[id],luckOf=s=>up(s,'luck');
const isIcon=id=>id[0]==='i'&&id.length===2,pays=i=>`${ICONS[i]} ${i<2?'pay':'pays'}`,num=n=>n.toLocaleString('en-US');
const shardName=id=>id==='luck'?'Luck':isIcon(id)?ICONS[id[1]]:LINE_NAME[id],shardGain=(id,n=1)=>'+'+num(SHARDS[id]*n)+(id==='luck'||isIcon(id)?'':'x');
const shardText=(id,n=1)=>id==='luck'?`+${n} luck`:`${isIcon(id)?pays(+id[1]):LINE_NAME[id]+' pay'} ${shardGain(id,n)}`;
// what picking it would change for you
function shardNews(s,id){const n=SHARDS[id];if(id==='luck')return `Every spin, ${luckOf(s)?luckOf(s)+1+' tiles copy':'1 tile copies'} the one next to ${luckOf(s)?'them':'it'}.`;if(isIcon(id)){const p=payOf(s,+id[1]);return `${pays(+id[1])} ${num(p+n)}, up from ${num(p)}.`}
 const p=shapeOf(s,{kind:id,len:3});return `${LINE_NAME[id]} pay ${num(p+n)}x, up from ${num(p)}x.`}

// patterns: list of cell index sets on a 5 wide x 4 tall grid (index = y*5+x)
const at=(x,y)=>y*5+x;
function patterns(wrap){
 const P=[];
 const line=(kind,x,y,dx,dy,len,w)=>{const c=[];for(let i=0;i<len;i++){let X=x+dx*i,Y=y+dy*i;if(w)X=(X+10)%5;if(X<0||X>4||Y<0||Y>3)return;c.push(at(X,Y))}P.push({kind,len,c})};
 for(let len=5;len>=3;len--)for(let y=0;y<4;y++)for(let x=0;x<5;x++){
  line('h',x,y,1,0,len,wrap&&len<5);line('v',x,y,0,1,len);line('d',x,y,1,1,len,wrap&&len<5);line('d',x,y,-1,1,len,wrap&&len<5)}
 for(let y=0;y<3;y++)for(let x=0;x<3;x++){ // V and upside down V
  P.push({kind:'vee',len:5,c:[at(x,y),at(x+1,y+1),at(x+2,y),at(x+1,y),at(x+1,y+1)].slice(0,3)});}
 for(let y=0;y<2;y++){P.push({kind:'vee',len:5,c:[at(0,y),at(1,y+1),at(2,y+2),at(3,y+1),at(4,y)]});P.push({kind:'vee',len:5,c:[at(0,y+2),at(1,y+1),at(2,y),at(3,y+1),at(4,y+2)]})}
 for(let y=0;y<3;y++)for(let x=0;x<4;x++)P.push({kind:'block',len:4,c:[at(x,y),at(x+1,y),at(x,y+1),at(x+1,y+1)]});
 return P.filter(p=>!(p.kind==='vee'&&p.c.length===3));
}
const PN=patterns(false),PW=patterns(true);

const rnd=n=>Math.random()*n|0;
function newState(){return {v:1,coins:0,teeth:4,debt:0,round:1,spins:8,total:0,roundWin:0,relics:[],slots:8,shop:[],refreshed:false,streak:0,push:0,ember:0,count:0,shards:{},offer:null,owed:0,looked:true,eyesUsed:0,aegisUsed:0,hunt:-1,rings:[],pearl:0,removed:-1,heel:-1,pandora:null,evil:null,held:null,medusaUsed:false,collarUsed:0,endless:false,dead:false,lastWin:0,diceUsed:0,web:[],mino:-1,snare:0,notch:0,chest:0,charge:0,best:0,eaten:0,swell:0,due:0,next:0,pushes:0,asleep:null,hydraUsed:false,grid:Array.from({length:20},()=>({i:rnd(4),s:null}))}}
const cursed=id=>!!RELICS[id]&&RELICS[id].g===8;
// Narcissus Mirror: the nearest relic before it that is not cursed, or failing that the nearest one after it
function reflected(s){const r=s.relics,m=r.indexOf('mirror');if(m<0)return null;for(let i=m-1;i>=0;i--)if(!cursed(r[i]))return r[i];for(let i=m+1;i<r.length;i++)if(!cursed(r[i]))return r[i];return null}
// how many copies of a relic are at work: your own, the mirror's and Pandora's
// The one Prometheus' eagle knocked out does nothing
function has(s,id){let n=s.relics.includes(id)&&s.asleep!==id?1:0;if(n&&reflected(s)===id)n++;if(s.pandora===id)n++;return n}
// Pandora's Box: a gift you do not own yet that does something on its own, and a curse to go with it. Drawn once, when you buy it, and kept for good
const LATE=['thief','charon','lantern','cad','pearl','scroll','notch','chest','bottle','pome'],owns=(s,id)=>s.relics.includes(id)||s.pandora===id;
function openBox(s){const own=s.relics,gifts=R.map(a=>a[0]).filter(i=>!cursed(i)&&!own.includes(i)&&!LATE.includes(i)&&(i!=='trophy'||own.length>3));
 s.pandora=gifts.length?gifts[rnd(gifts.length)]:null;const k=['slow','blight','leak'][rnd(3)],i=[0,1,2,3,4,5].filter(i=>i!==s.removed&&!(own.includes('heel')&&i===s.heel));s.evil={k,i:k==='blight'?i[rnd(i.length)]:-1};
 const more=(s.pandora==='feet')-(s.pandora==='grip')-(k==='slow');s.spins=Math.max(Math.min(1,s.spins),s.spins+more)} // they count from now on, not from the next refill
const evil=(s,k)=>s.relics.includes('pandora')&&!!s.evil&&s.evil.k===k,LEAK=.05;
const evilText=s=>!s.evil?'':s.evil.k==='slow'?'1 less spin':s.evil.k==='blight'?ICONS[s.evil.i]+' pays nothing':'dead spins cost 5% of your coins';
// symbols that pay nothing right now
const barren=(s,i)=>(i===s.heel&&has(s,'heel')>0)||(evil(s,'blight')&&s.evil.i===i);
// Sisyphus' Rock: half pay on the first spin, then half as much again on top each time
const rockPay=n=>.5*Math.max(1,n);
function debtOf(s){let d=s.debt<DEBTS.length?DEBTS[s.debt]:DEBTS[DEBTS.length-1]*Math.pow(2,s.debt-DEBTS.length+1);if(has(s,'icarus'))d=Math.round(d*1.5);return Math.round(d*(1+.1*(s.swell||0)))+(s.due||0)} // swell: seeds eaten, due: what Hades' Ledger moved here or away
function perRound(s){return Math.max(3,8+has(s,'feet')-has(s,'grip')-(evil(s,'slow')?1:0))}

function cell(s,plain){
 const w=WEIGHT.map((v,i)=>i===s.removed?0:v*(plain?1:1+BOOST[i]*has(s,MORE[i])));
 let r=Math.random()*w.reduce((a,b)=>a+b),i=0;while((r-=w[i])>0)i++;
 let sig=null;if(!plain){let q=Math.random();for(const[k,p,a,b]of SIGILS)if((q-=p*(has(s,a)+has(s,b)/2))<0){sig=k;break}}
 return {i,s:sig};
}
function column(s,g,x,plain){for(let y=0;y<4;y++)g[at(x,y)]=cell(s,plain)}

// find winning patterns; bigger ones swallow smaller ones of the same kind
function find(s,g,plain){
 const list=(!plain&&has(s,'thread'))?PW:PN,wild=(!plain&&has(s,'eagle'))?6:-1,wins=[];
 if(g.every(c=>c.i===g[0].i))wins.push({kind:'full',len:20,c:g.map((_,i)=>i),icon:g[0].i});
 for(const p of list){
  let icon=-1,ok=true;for(const k of p.c){const v=g[k].i;if(v===MINO){ok=false;break}if(v===wild)continue;if(icon<0)icon=v;else if(v!==icon){ok=false;break}}
  if(!ok)continue;if(icon<0)icon=wild;
  if(wild>=0&&icon!==wild&&p.c.filter(k=>g[k].i===wild).length>has(s,'eagle'))continue; // Eagle: one stand-in per pattern
  if(wins.some(w=>w.kind===p.kind&&w.icon===icon&&p.c.every(k=>w.c.includes(k))))continue;
  wins.push({kind:p.kind,len:p.len,c:p.c,icon});
 }
 return wins;
}
// what a line pays for its shape alone, times what its symbol is worth
const shape=w=>w.kind==='full'?100:w.kind==='block'?2:w.kind==='vee'?7:w.len===3?1:w.len===4?3:10;
// the same with your shards added
const payOf=(s,i)=>PAY[i]+up(s,'i'+i),shapeOf=(s,w)=>shape(w)+(w.kind==='full'?0:up(s,w.kind)),value=(s,w)=>payOf(s,w.icon)*shapeOf(s,w);
// what your relics do to a shape and to a symbol. The LINES page shows these too
function shapeBoost(s,w){let m=1;const k=w.kind;
 if(k==='block')m*=1+2*has(s,'gcrown');
 if(k==='vee')m*=1+2*has(s,'loom');
 if(k==='h')m*=1+has(s,'warplan');
 if(k==='d')m*=1+has(s,'moonarrow');
 if(k==='v')m*=1+2*has(s,'spear');
 if(w.len>=4&&(k==='h'||k==='v'||k==='d'))m*=1+has(s,'antlers');
 return m}
const iconBoost=(s,i)=>(i===0?1+2*has(s,'bag'):1)*(i===s.hunt?1+has(s,'mark'):1);
// every place a line can sit right now
const lines=s=>[...(has(s,'thread')?PW:PN),{kind:'full',len:20,c:Array.from({length:20},(_,k)=>k)}];

// the eight tiles round each tile, and Minotaur's Horn: a win that touches him
const ROUND=[...Array(20)].map((_,k)=>[...Array(20).keys()].filter(j=>j!==k&&Math.abs(j%5-k%5)<2&&Math.abs((j/5|0)-(k/5|0))<2));
const touch=(s,w)=>s.mino>=0&&has(s,'horn')&&w.c.some(k=>ROUND[s.mino].includes(k))?4:1;
// base: what a win pays with your shards alone, v: with what your relics do to that win. mult is for the whole board
function score(s,g,info){
 const out={wins:[],total:0,teeth:0,spins:0};
 find(s,g).filter(w=>info.col===undefined||w.c.some(k=>k%5===info.col)).forEach(w=>{
  if(barren(s,w.icon))return;
  const base=value(s,w);let v=base,m=iconBoost(s,w.icon)*shapeBoost(s,w)*touch(s,w);const n=out.wins.length;
  if(w.icon===1&&has(s,'wine')){s.grapes=(s.grapes||0)+1;m*=1+.25*s.grapes*has(s,'wine')}
  if(has(s,'chain'))m*=1+.5*n*has(s,'chain');
  const sig=k=>w.c.filter(c=>g[c].s===k).length;
  const gold=sig('gold'),echo=sig('echo'),tooth=sig('tooth'),ember=w.c.filter(k=>g[k].s==='ember'&&!g[k].lit&&(g[k].lit=1)).length; // a burning tile catches once a spin
  m*=1+gold*(1+has(s,'fleece'));
  s.ember+=EMBER*ember*(1+has(s,'forge'));
  out.teeth+=tooth*(1+has(s,'pliers'));
  v=Math.round(v*m);
  out.wins.push({c:w.c,base,v,echo,icon:w.icon,kind:w.kind,len:w.len});out.total+=v;
 });
 let m=1+s.ember;
 m*=1+has(s,'grip');
 if(has(s,'scrown'))m*=1+.5*has(s,'scrown')*g.filter(c=>c.i===7).length;
 m*=1+.1*has(s,'trophy')*s.relics.length;
 if(has(s,'drum'))m*=drumBeat(s);
 if(has(s,'rock'))m*=rockPay(s.push);
 if(has(s,'icarus'))m*=5;
 if(has(s,'heel'))m*=4;
 if(has(s,'branch'))m*=3;
 if(has(s,'torch'))m*=3;
 m*=1+(s.snare||0)*has(s,'snare');
 m*=1+.3*(s.notch||0)*has(s,'notch');
 if(info.hind)m*=2;
 if(info.fell)m*=has(s,'hammer'); // a second hammer hits the falling ones twice as hard
 if(info.last)m*=1+2*has(s,'last');
 if(s.count%4===0)m*=1+2*has(s,'fullmoon');
 if(g.filter(c=>c.i===6).length>=2)m*=1+has(s,'wrath');
 out.mult=m;out.total=Math.round(out.total*m);
 // Echo: what this win paid rings out again on the next spin, or the next three with the Siren
 out.wins.forEach(w=>{if(w.echo)(s.rings=s.rings||[]).push({v:Math.round(w.v*w.echo*m),n:1+2*has(s,'siren'),c:w.c,i:w.icon})});return out;
}

// Luck: each point turns one tile into a copy of the tile next to it. It never touches a line that already wins, nor stone.
// Every pair of neighbours is as likely one way round as the other, so rare symbols stay rare (the common ones gain a little, their winning lines are left alone)
const SIDE=[...Array(20)].flatMap((_,k)=>[[k%5>0,-1],[k%5<4,1],[k>4,-5],[k<15,5]].filter(q=>q[0]).map(q=>[k,k+q[1]]));
function lucky(s,g,fixed){const n=luckOf(s),out=[];for(let j=0;j<n;j++){const safe=new Set(find(s,g).flatMap(w=>w.c)),o=SIDE.filter(([k,f])=>g[k].i!==g[f].i&&g[f].i!==MINO&&!safe.has(k)&&!fixed.has(k));if(!o.length)break;const[k,f]=o[rnd(o.length)];g[k]={...g[k],i:g[f].i};out.push([k,f,g[k].i])}return out}
const PEARL=6;
// Cerberus Collar: three heads, each eats one fork and gives a spin back
function feedDogs(s,cells){if(!has(s,'collar'))return 0;const n=Math.min(HEADS-(+s.collarUsed||0),cells.filter(c=>c.i===7).length);s.collarUsed=(+s.collarUsed||0)+n;return n*has(s,'collar')}
// what the plain rules say a board is worth, without spending anything
const worth=(s,g)=>find(s,g).reduce((a,w)=>barren(s,w.icon)?a:a+value(s,w)*iconBoost(s,w.icon)*shapeBoost(s,w)*touch(s,w),0);
// the symbol you have the most of, never one that pays nothing. A tie goes to the one worth more
function most(s,g){const n=Array(8).fill(0);g.forEach(c=>{if(c.i!==MINO)n[c.i]++});let b=-1;n.forEach((k,i)=>{if(k&&!barren(s,i)&&(b<0||k>n[b]||k===n[b]&&payOf(s,i)>payOf(s,b)))b=i});return b}
// Thyrsus: the best tile to add to a straight line of 3. [tile, the one it grows from, symbol]
function stretch(s,g,fixed){let top=worth(s,g),best=null;for(const w of find(s,g)){if(w.len!==3||barren(s,w.icon))continue;
  for(const p of has(s,'thread')?PW:PN){if(p.len!==4||p.kind!==w.kind||!w.c.every(k=>p.c.includes(k)))continue;const j=p.c.findIndex(k=>!w.c.includes(k)),k=p.c[j];if(fixed.has(k))continue;const h=g.slice();h[k]={...h[k],i:w.icon};const v=worth(s,h);if(v>top){top=v;best=[k,p.c[j?j-1:1],w.icon]}}}return best}
// Minotaur's Horn: one step a spin, to any tile that is free
function walk(s,fixed){const free=(s.mino>=0?ROUND[s.mino]:[...Array(20).keys()]).filter(k=>!fixed.has(k));if(free.length)s.mino=free[rnd(free.length)];else if(fixed.has(s.mino))s.mino=[...Array(20).keys()].filter(k=>!fixed.has(k))[0]}
// Arachne's Web: two tiles of the best win that are still there when the reels stop. They hang there through the next spin
function snag(s,board,steps,stone){const n=2*has(s,'web');s.web=[];if(n)for(let j=steps.length-1;j>=0&&!s.web.length;j--)for(const w of steps[j].wins.slice().sort((a,b)=>b.v-a.v)){const c=w.c.filter(k=>board[k].i===w.icon&&k%5!==stone);if(c.length){s.web=c.slice(0,n).map(k=>({k,i:w.icon}));break}}return s.web.map(q=>q.k)}
// War Hammer: the smashed tiles go, what was above them falls, new ones drop in. from: the tile each one was, or how many rows above the reels it started
function fall(s,board,hit,held){const b=board.slice(),from={},gone=new Set(hit);for(let x=0;x<5;x++){const free=[0,1,2,3].map(y=>at(x,y)).filter(k=>!held.has(k)),keep=free.filter(k=>!gone.has(k)),n=free.length-keep.length;free.forEach((k,j)=>{b[k]=j<n?cell(s):board[keep[j-n]];from[k]=j<n?j-n:keep[j-n]})}return{grid:b,from}}
// Laurel Wreath and Hunting Snare look at the whole spin. rings: the echoes this spin started
function settle(s,steps,rings){const raw=steps.reduce((a,t)=>a+t.total,0),crown=has(s,'wreath')&&raw>(s.best||0)?1+2*has(s,'wreath'):1;
 if(crown>1){steps.forEach(t=>{t.total*=crown;t.mult*=crown});rings.forEach(q=>q.v*=crown)}s.best=Math.max(s.best||0,raw);if(raw>0)s.snare=0;return{raw,crown}}
// Sunken Chest keeps a quarter
function bank(s,total){const locked=has(s,'chest')?Math.floor(total/4):0;s.chest=(s.chest||0)+locked;s.coins+=total-locked;s.roundWin+=total-locked;if(total>0)s.lastWin=total-locked;return locked}
// one pull. returns the list of boards shown (some relics re-check the board)
function spin(s){
 if(s.spins<1||s.dead)return null;
 const hind=has(s,'hind')>0&&Math.random()<HIND*has(s,'hind');if(hind)s.spins++;
 s.spins--;s.count++;s.push=(s.push||0)+1;
 const info={last:s.spins===0,hind},old=s.rings||[];s.rings=[];
 const g=[];for(let x=0;x<5;x++)column(s,g,x);
 // fixed: tiles nothing below can spin, cover or slide. Medusa's stone column, what hangs in Arachne's web, and the Minotaur
 const kept=s.held?s.held.x:-1,free=[0,1,2,3,4].filter(x=>x!==kept),any=()=>free[rnd(free.length)],fixed=new Set();if(s.held)for(let y=0;y<4;y++){g[at(kept,y)]={...s.held.cells[y]};fixed.add(at(kept,y))}
 const hung=has(s,'web')?(s.web||[]).filter(q=>!fixed.has(q.k)&&q.i!==s.removed):[];hung.forEach(q=>{g[q.k]={i:q.i,s:null};fixed.add(q.k)});
 if(has(s,'horn')){walk(s,fixed);g[s.mino]={i:MINO,s:null};fixed.add(s.mino)}
 const again=(b,x)=>{for(let y=0;y<4;y++)if(!fixed.has(at(x,y)))b[at(x,y)]=cell(s)};
 let candle=null;if(Math.random()<CANDLE*has(s,'candle')){const x=any();candle={x,grid:g.map(c=>({...c}))};for(let y=0;y<4;y++)if(!fixed.has(at(x,y)))g[at(x,y)]={...g[at(x,y)],i:7}}
 const slaps=[];for(let k=has(s,'kraken');k>0;k--){const a=rnd(4),from=a===kept?a:a+1===kept?a+1:a+rnd(2),to=from===a?a+1:a;slaps.push({from,to,grid:g.map(c=>({...c}))});for(let y=0;y<4;y++)if(!fixed.has(at(to,y))&&g[at(from,y)].i!==MINO)g[at(to,y)]={...g[at(from,y)]}}
 // Midas: plain tiles first, so he does not spoil another sigil
 if(has(s,'midas'))g.map((c,k)=>[c.s?1:0,Math.random(),k]).filter(q=>g[q[2]].i!==MINO).sort((a,b)=>a[0]-b[0]||a[1]-b[1]).slice(0,5).forEach(q=>g[q[2]].s='gold');
 // what changes tiles before anything is counted, in the order you see it: storm, mask, luck, vines. to: [tile, the one it came from or -1, its new symbol]
 const pre=[],alter=(kind,to,more)=>{pre.push({kind,grid:g.map(c=>({...c})),to,...more});to.forEach(([k,,i])=>g[k]={...g[k],i})};
 if(has(s,'cloud')){s.charge=(s.charge||0)+has(s,'cloud')*g.filter(c=>c.i===6).length;const i=most(s,g);
  if(s.charge>=CHARGE&&i>=0){s.charge=Math.min(CHARGE-1,s.charge-CHARGE);let row=0,top=-1;for(let y=0;y<4;y++){const h=g.slice();for(let x=0;x<5;x++)if(!fixed.has(at(x,y)))h[at(x,y)]={...h[at(x,y)],i};const v=worth(s,h);if(v>top){top=v;row=y}}
   alter('storm',[0,1,2,3,4].map(x=>at(x,row)).filter(k=>!fixed.has(k)&&g[k].i!==i).map(k=>[k,-1,i]),{row})}}
 for(let j=has(s,'mask');j>0;j--){const i=most(s,g),safe=new Set(find(s,g).flatMap(w=>w.c)),o=g.map((_,k)=>k).filter(k=>g[k].i!==i&&!fixed.has(k)&&!safe.has(k));if(i>=0&&o.length)alter('mask',[[o[rnd(o.length)],-1,i]])}
 {const was=g.map(c=>({...c})),to=lucky(s,g,fixed);if(to.length)pre.push({kind:'luck',grid:was,to})}
 if(s.count%2===0)for(let j=has(s,'thyrsus');j>0;j--){const q=stretch(s,g,fixed);if(q)alter('vine',[q])}
 const steps=[];
 const run=(b,label,more)=>{const r=score(s,b,{...info,...more});steps.push({grid:b.map(c=>({...c})),label,...r});return r};
 let r=run(g,'');let board=g;
 const loose=board.map((_,k)=>k).filter(k=>!fixed.has(k));
 for(let k=has(s,'whirl');k>0&&!r.wins.length;k--){board=[...board];for(let i=loose.length-1;i>0;i--){const a=loose[i],b=loose[rnd(i+1)];[board[a],board[b]]=[board[b],board[a]]}r=run(board,'Whirlpool')}
 for(let k=has(s,'thunder');k>0&&!r.wins.length;k--){const x=any();board=[...board];again(board,x);r=run(board,'Thunderclap');steps[steps.length-1].bolt=x}
 for(let k=has(s,'drunk');k>0;k--){board=[...board];again(board,any());r=run(board,'Drunk reels')}
 for(let k=has(s,'tide');k>0;k--){const b=[...board];for(let y=0;y<4;y++){const l=[0,1,2,3,4].map(x=>at(x,y)).filter(k=>!fixed.has(k));l.forEach((k,i)=>b[l[(i+1)%l.length]]=board[k])}board=b;r=run(board,'Tide')}
 // the web catches first, then the hammer smashes what is left of the wins, over and over
 const caught=snag(s,board,steps,kept);
 if(has(s,'hammer')){const held=new Set([...fixed,...caught]);for(let k=0;k<DROPS&&r.wins.length;k++){const hit=[...new Set(r.wins.flatMap(w=>w.c))].filter(c=>!held.has(c));if(!hit.length)break;const q=fall(s,board,hit,held);board=q.grid;r=run(board,'War Hammer',{fell:true});Object.assign(steps[steps.length-1],{smash:hit,from:q.from})}}
 s.grid=board;const{raw,crown}=settle(s,steps,s.rings);
 let total=0,teeth=0,extra=0;steps.forEach(t=>{total+=t.total;teeth+=t.teeth;extra+=t.spins});
 teeth=Math.min(teeth,6);extra+=feedDogs(s,g);
 const echoes=old.map(q=>({v:q.v,c:q.c,i:q.i}));old.forEach(q=>{total+=q.v;q.n--});s.rings=old.filter(q=>q.n>0).concat(s.rings);
 if(!total&&has(s,'snare'))s.snare=Math.min(10,(s.snare||0)+1);
 // the pearl grows on every dead spin and pays out when it is full
 let pearl=false;if(total===0&&has(s,'pearl')){s.pearl=(s.pearl||0)+has(s,'pearl');if(s.pearl>=PEARL){s.pearl-=PEARL;teeth++;pearl=true}}
 const locked=bank(s,total);s.teeth+=teeth;s.spins+=extra;
 if(total>0)s.streak++;else s.streak=0;
 let shield=false,leak=0;if(total===0&&!hind&&+(s.aegisUsed||0)<has(s,'aegis')){s.aegisUsed=+(s.aegisUsed||0)+1;shield=true;s.spins++}
 if(total===0&&!shield&&evil(s,'leak')){leak=Math.round(s.coins*LEAK);s.coins-=leak}
 s.looked=false;
 return {steps,total,teeth,extra,shield,slaps,pearl,candle,leak,echoes,pre,hind,locked,crown:raw&&crown>1?crown:0,hung:hung.map(q=>q.k),caught};
}

// Owl Eyes: after a spin, pick a column to spin again. Only patterns through that column pay.
const canLook=s=>!s.dead&&!s.looked&&+(s.eyesUsed||0)<has(s,'eyes');
function secondLook(s,x){
 if(!canLook(s)||(s.held&&s.held.x===x))return null;s.eyesUsed=+(s.eyesUsed||0)+1;
 const g=s.grid.map(c=>({...c})),hung=new Set((s.web||[]).map(q=>q.k)),n=(s.rings=s.rings||[]).length;for(let y=0;y<4;y++){const k=at(x,y);if(!hung.has(k)&&g[k].i!==MINO)g[k]=cell(s)}
 const r=score(s,g,{last:s.spins===0,col:x}),{crown}=settle(s,[r],s.rings.slice(n)),teeth=Math.min(r.teeth,6);r.spins+=feedDogs(s,[0,1,2,3].map(y=>g[at(x,y)]));
 s.grid=g;const locked=bank(s,r.total);s.teeth+=teeth;s.spins+=r.spins;if(has(s,'web')&&!hung.size)snag(s,g,[r],s.held?s.held.x:-1);
 return {steps:[{grid:g,label:'',...r}],total:r.total,teeth,extra:r.spins,locked,crown:r.total&&crown>1?crown:0};
}

// Hunter's Mark: choose one symbol, once per refill of your spins
const canHunt=s=>!s.dead&&!(s.hunt>=0)&&has(s,'mark')>0;
function hunt(s,i){if(!canHunt(s)||!ICONS[i]||i===s.removed)return false;s.hunt=i;return true}
// Medusa's Head: turn a column of the board you are looking at to stone, once per refill of your spins. Stone loses its sigils
const canFreeze=s=>!s.dead&&!s.medusaUsed&&!s.held&&s.spins>0&&has(s,'medusa')>0;
function freeze(s,x){if(!canFreeze(s)||!(x>=0&&x<5))return false;
 if(s.mino>=0&&s.mino%5===x&&s.grid[s.mino].i===MINO){const to=s.mino+(x<4?1:-1);[s.grid[s.mino],s.grid[to]]=[s.grid[to],s.grid[s.mino]];s.mino=to;s.web=(s.web||[]).filter(q=>q.k!==to)} // the Minotaur steps aside
 s.held={x,cells:[0,1,2,3].map(y=>({i:s.grid[at(x,y)].i,s:null}))};s.medusaUsed=true;for(let y=0;y<4;y++)s.grid[at(x,y)]={...s.held.cells[y]};return true}
// Fates' Scissors: one of the four common symbols goes for good. Not one that already pays nothing for Achilles, that would lift his curse
const canCut=s=>!s.dead&&!(s.removed>=0)&&s.relics.includes('scissors'),cuttable=(s,i)=>i>=0&&i<4&&!(s.relics.includes('heel')&&i===s.heel);
function cut(s,i){if(!canCut(s)||!cuttable(s,i))return false;s.removed=i;if(s.hunt===i)s.hunt=-1;if(s.evil&&s.evil.i===i)s.evil={k:'leak',i:-1};return true}
// Full Moon: quarters lit, 1 to 4. At 4 the next spin is the big one
const moonLit=s=>s.count%4+1;
// War Drum: what the next win is multiplied by
const drumBeat=s=>1+Math.min(10,s.streak)*Math.max(1,has(s,'drum'));

// Loaded Dice: put your last win on the table again
const canBet=s=>!s.dead&&(s.diceUsed||0)<has(s,'dice')&&s.lastWin>0&&s.coins>0;
function bet(s){if(!canBet(s))return null;const stake=Math.min(s.lastWin,s.coins),win=Math.random()<LUCKY;s.diceUsed=(s.diceUsed||0)+1;s.coins+=win?stake:-stake;s.roundWin=Math.max(0,s.roundWin+(win?stake:-stake));s.lastWin=win?stake*2:0;return{stake,win}}
// Pomegranate: spins now, a bigger debt later. The last seed eats the relic
const seeds=s=>SEEDS-(s.eaten||0),canEat=s=>!s.dead&&has(s,'pome')>0&&seeds(s)>0;
function eat(s){if(!canEat(s))return 0;const n=3*has(s,'pome');s.eaten=(s.eaten||0)+1;s.swell=(s.swell||0)+1;s.spins+=n;if(!seeds(s)){shatter(s,'pome');s.eaten=0}return n}
// Hades' Ledger: half of what you owe moves to the next debt. Not from the very last one, he is not stupid
const canPush=s=>!s.dead&&(s.pushes||0)<has(s,'ledger')&&(s.endless||s.debt<DEBTS.length-1);
function pushOn(s){if(!canPush(s))return null;const half=Math.floor(debtOf(s)/2),later=Math.round(half*LATER);s.due=(s.due||0)-half;s.next=(s.next||0)+later;s.pushes=(s.pushes||0)+1;return{half,later}}
// Sunken Chest: if you come up short and it holds enough, it gives back what it has, not doubled
function openChest(s){const d=debtOf(s),c=s.chest||0;if(!c||s.coins>=d||s.coins+c<d)return 0;s.coins+=c;s.chest=0;return c}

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
function buy(s,k){const it=s.shop[k],r=it&&RELICS[it.id];if(!r||s.teeth<price(s,r.id)||s.relics.length>=s.slots)return false;s.teeth-=price(s,r.id);s.relics.push(r.id);it.id=null;gain(s,r);return true}
// Merchant's Scale takes a tooth off, Hydra's Head puts one on
const extra=s=>has(s,'hydra'),price=(s,id)=>Math.max(1,RELICS[id].p-has(s,'scale'))+extra(s),restock=s=>2+extra(s);
function gain(s,r){
 if(r.id==='heel'){const i=[0,1,2,3,4,5].filter(i=>i!==s.removed&&!(evil(s,'blight')&&i===s.evil.i));s.heel=i[rnd(i.length)]}
 if(r.id==='rock')s.push=0;
 if(r.id==='pandora')openBox(s);
 if(r.id==='feet')s.spins++;
 if(r.id==='grip')s.spins=Math.max(1,s.spins-1)}
// Hades does not take cursed relics back
function feed(s,k){const id=s.relics[k];if(!id||cursed(id))return 0;const t=Math.max(1,Math.floor(RELICS[id].p/2));s.relics.splice(k,1);s.teeth+=t;if(s.asleep===id)s.asleep=null;
 if(!owns(s,id)){if(id==='chest'){s.coins+=s.chest||0;s.chest=0}if(id==='notch')s.notch=0;if(id==='cloud')s.charge=0;if(id==='web')s.web=[];if(id==='snare')s.snare=0}
 // Hydra's Head: two new ones grow where it was, if there is room
 s.grew=[];if(has(s,'hydra')&&!s.hydraUsed){s.hydraUsed=true;for(let j=0;j<2&&s.relics.length<s.slots;j++){const o=R.filter(a=>a[2]!==8&&a[0]!==id&&!owns(s,a[0])&&!s.shop.some(q=>q.id===a[0]));if(!o.length)break;const n=o[rnd(o.length)][0];s.relics.push(n);s.grew.push(n);gain(s,RELICS[n])}}
 return t}
function refresh(s){if(s.refreshed||s.teeth<restock(s))return false;s.teeth-=restock(s);s.refreshed=true;stock(s);return true}
const slotPrice=s=>(s.slots-7)*3+extra(s);
function buySlot(s){const p=slotPrice(s);if(s.slots>=12||s.teeth<p)return false;s.teeth-=p;s.slots++;return true}

// your spins refill: what relics used up comes back. The pillars only change when a debt is settled, or for teeth (refresh)
function newRound(s){s.roundWin=0;s.ember=0;s.streak=0;s.refreshed=false;s.medusaUsed=false;s.collarUsed=0;s.held=null;s.eyesUsed=0;s.looked=true;s.aegisUsed=0;s.hunt=-1;s.push=0;s.diceUsed=0;s.hydraUsed=false;
 // Prometheus' Torch: the eagle comes back for another one. Never a cursed relic, those would be glad of the rest
 const last=s.asleep;s.asleep=null;if(has(s,'torch')){const o=s.relics.filter(id=>!cursed(id)),q=o.length>1?o.filter(id=>id!==last):o;if(q.length)s.asleep=q[rnd(q.length)]}}
const donChance=s=>.015+.005*s.debt;
// after a round: does Hades force double or nothing? 'forced' | 'blocked' (Caduceus, which breaks) | null
function donRoll(s){if(s.roundWin<=0||Math.random()>=donChance(s))return null;if(Math.random()<Math.pow(.25,has(s,'cad')))return 'forced';
 shatter(s,'cad');return 'blocked'} // one use: blocking destroys it
// remove a single-use relic (or end Pandora's loan of it)
function shatter(s,id){const k=s.relics.indexOf(id);if(k>=0)s.relics.splice(k,1);else s.pandora=null}
// call when a round's spins hit zero. 'round' | 'deadline'
function endRound(s){if(s.round<3){s.round++;newRound(s);s.spins=perRound(s);return 'round'}return 'deadline'}
// Hades' spin: no relics, no sigils. Two or more patterns wins.
function doubleOrNothing(s){const g=[];for(let x=0;x<5;x++)column(s,g,x,true);const wins=find(s,g,true),win=wins.length>=1,stake=Math.min(s.roundWin,s.coins);
 if(win)s.coins+=stake;else s.coins-=stake;
 s.grid=g;return {grid:g,wins,win,stake}}

function teethFor(s){const early=!(s.round===3&&s.spins===0),untouched=s.round===1&&s.spins>=perRound(s)&&s.roundWin===0;
 const mult=!early?1:untouched?4:s.round===1?3:s.round===2?2:1;
 return {mult,teeth:Math.max(0,2*mult+has(s,'thief')+(mult>1?2*has(s,'charon'):0)-(has(s,'midas')?1:0)),early}}
// three different shards, never one for a symbol that is cut or cursed. Luck is worth two or three of the others, so it is the rare one: about one offer in three has it
function deal(s){const out=[],pool={i:[0,1,2,3,4,5,6,7].filter(i=>i!==s.removed&&!barren(s,i)).map(i=>'i'+i),l:['h','v','d','block','vee'],u:['luck']};while(out.length<3){const q=Math.random(),o=pool[q<.47?'i':q<.87?'l':'u'].filter(id=>!out.includes(id));if(o.length)out.push(o[rnd(o.length)])}return out}
function take(s,k){const id=s.offer&&s.offer[k];if(!id)return null;s.shards=s.shards||{};s.shards[id]=(s.shards[id]||0)+1;s.offer=null;s.owed=Math.max(0,(s.owed||1)-1);if(s.owed)s.offer=deal(s);return id}
// she owes you a shard for every debt, also when you have not picked the last one yet. Runs saved before she was here get theirs now
function owe(s,n=1){s.owed=(s.owed||0)+n;if(s.owed&&!s.offer)s.offer=deal(s)}
function mend(s){if(!s.shards){s.shards={};owe(s,s.debt)}return s}
// Tantalus' Branch: not before your last spin is gone
const canPay=s=>!s.dead&&s.coins>=debtOf(s)&&!(has(s,'branch')&&teethFor(s).early);
function pay(s){const d=debtOf(s);if(!canPay(s))return null;const t=teethFor(s);
 const unused=s.spins+(3-s.round)*perRound(s),carry=t.early?Math.min(unused,2+2*has(s,'lantern')):0;
 const back=(s.chest||0)*(1+has(s,'chest')),two=has(s,'scroll'),sea=has(s,'bottle');
 s.coins+=back-d;s.chest=0;s.teeth+=t.teeth;s.debt++;s.grapes=0;s.round=1;s.due=s.next||0;s.next=s.swell=s.pushes=s.best=s.lastWin=0;if(owns(s,'notch'))s.notch=(s.notch||0)+1;newRound(s);stock(s);s.spins=perRound(s)+carry;owe(s,1+two);
 // Message in a Bottle: 2 teeth, 3 spins, or a fifth of the next debt
 let washed=null;if(sea){const k=['teeth','spins','coins'][rnd(3)],n=k==='teeth'?2*sea:k==='spins'?3*sea:Math.round(debtOf(s)*.2)*sea;s[k]+=n;washed={k,n}}
 return {paid:d,teeth:t.teeth,carry,back,washed,escaped:s.debt===DEBTS.length&&!s.endless}}
function miss(s){const k=s.relics.indexOf('phoenix');if(k>=0){s.relics.splice(k,1);s.round=1;newRound(s);stock(s);s.spins=perRound(s);return 'phoenix'}s.dead=true;return 'dead'}

// coins still ringing for the next spin
const ringing=s=>(s.rings||[]).reduce((a,q)=>a+q.v,0);
const api={MINO,CHARGE,SEEDS,LUCKY,price,restock,canBet,bet,seeds,canEat,eat,canPush,pushOn,openChest,canPay,owns,most,SHARDS,shardText,shardName,shardGain,shardNews,mend,luckOf,payOf,shapeOf,deal,take,cell,lines,shape,shapeBoost,iconBoost,SIGILS,EMBER,ringing,cursed,reflected,evil,evilText,barren,rockPay,canFreeze,freeze,canCut,cuttable,cut,PEARL,HEADS,drumBeat,canHunt,hunt,moonLit,canLook,secondLook,ICONS,PAY,DEBTS,GODS,RELICS,newState,stock,spin,buy,feed,refresh,buySlot,slotPrice,endRound,doubleOrNothing,donChance,donRoll,teethFor,pay,miss,debtOf,perRound,find,has};
if(typeof module!=='undefined')module.exports=api;else root.L=api;
})(this);
