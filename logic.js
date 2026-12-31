// Pure game rules. No DOM in here so it can be simulated.
(function(root){
const ICONS=['Boots','Grapes','Owl','Bow','Helmet','Trident','Bolt','Fork'];
const WEIGHT=[24,22,15,14,9,8,5,3];
const PAY=[50,50,75,75,100,100,150,250];
// tuned with thousands of simulated runs, shards included: someone playing well gets through all 15 about once in 20
const DEBTS=[1000,2000,4500,11000,35000,110000,360000,1200000,4000000,13000000,40000000,120000000,330000000,800000000,2000000000];
const GODS=[
 {n:'Hermes',c:0xffbe1a},{n:'Dionysus',c:0xa845e0},{n:'Athena',c:0xfff6dd},{n:'Artemis',c:0x8fe0a0},
 {n:'Ares',c:0xd4231c},{n:'Poseidon',c:0x2a6cff},{n:'Zeus',c:0xffe21f},{n:'Hades',c:0x2fe0c8}];
// [id,name,god(0-7, 8=cursed, 9=sigil),price,text]
const R=[
['sandal','Winged Sandal',0,2,'Boots show up more'],['bag',"Messenger's Bag",0,2,'Boots lines go off 3 times'],['cad','Caduceus',0,3,'75% chance to block a forced double or nothing, then breaks'],['thief',"Thief's Glove",0,3,'+1 tooth every payment'],['feet','Quick Feet',0,3,'+1 spin each round'],['dice','Loaded Dice',0,3,'Bet your last win: 60% to double it, 40% to lose it. Recharges when your spins refill'],['scale',"Merchant's Scale",0,2,'Relics cost 1 less tooth'],
['vine','Ripe Vine',1,2,'Grapes show up more'],['wine','Wine Cup',1,3,'Grape wins keep growing until the debt is paid'],['drunk','Drunk Reels',1,4,'One column spins again'],['gcrown','Grape Crown',1,2,'2x2 blocks pay 3x'],['last','Last Call',1,2,'Last spin of a round pays 3x'],['mask','Theatre Mask',1,4,"Every spin, one random tile dresses up as the symbol you've got the most of"],['thyrsus','Thyrsus',1,4,'Every other spin, vines stretch a line of 3 into 4'],
['feather','Owl Feather',2,2,'Owls show up more'],['eyes','Owl Eyes',2,3,'Spin one column again, your pick. Recharges when your spins refill'],['aegis','Aegis',2,3,'A spin that wins nothing is free. Recharges when your spins refill'],['loom','Loom',2,2,'V shapes pay 3x'],['warplan','War Plan',2,3,'Sideways lines pay 2x'],['scroll','Wisdom Scroll',2,4,'The Oracle lays out 4 shards and you keep 2'],['web',"Arachne's Web",2,2,'After a win, 2 of its tiles get stuck and stay for your next spin'],
['quiver','Silver Quiver',3,2,'Bows show up more'],['moonarrow','Moon Arrow',3,3,'Diagonals pay 2x'],['mark',"Hunter's Mark",3,3,'Pick a symbol to hunt: it pays 2x until your spins refill'],['antlers','Stag Antlers',3,2,'4 or 5 in a row pays double'],['fullmoon','Full Moon',3,3,'Every 4th spin pays 3x. Watch the moon fill up'],['snare','Hunting Snare',3,3,'Every dead spin in a row adds +1x to your next win'],['hind','Golden Hind',3,4,'Now and then a golden deer runs across the reels. That spin is free and pays 2x'],
['warhelm','War Helm',4,2,'Helmets show up more'],['grip','Bloody Grip',4,3,'2x wins, 1 less spin a round'],['spear','Spear',4,3,'Up and down lines pay 3x'],['drum','War Drum',4,4,'Each win in a row adds +1x. A dead spin silences it, unless another relic goes off'],['trophy','Trophy Rack',4,4,'+10% payout per relic'],['hammer','War Hammer',4,5,'Smashes winning tiles. New ones drop in and can win again'],['notch','Notched Sword',4,4,'+20% payout for every debt you pay while you own it. Up to +40% if you pay early'],
['shell','Sea Shell',5,2,'Tridents show up more'],['tide','Tide',5,4,'Rows slide over and check again'],['whirl','Whirlpool',5,3,'Reshuffles after a dead spin'],['pearl','Pearl',5,2,'Grows with every dead spin. Every 6th drops a tooth'],['kraken','Kraken Arm',5,5,'Slaps a copy of one column over its neighbour'],['chest','Sunken Chest',5,3,'Locks away a quarter of every win. Pay the debt and you get it back doubled'],['bottle','Message in a Bottle',5,3,'Every paid debt washes up teeth, spins or coins'],
['jar','Storm Jar',6,2,'Bolts show up more'],['thunder','Thunderclap',6,2,'After a dead spin, lightning respins one column'],['chain','Chain Lightning',6,4,'Every extra pattern in a spin pays 50% more'],['eagle','Eagle',6,4,'Bolts count as any symbol, one per pattern'],['wrath',"King's Wrath",6,3,'2 or more bolts doubles the spin'],['cloud','Storm Cloud',6,4,"Every 15 bolts you see, lightning turns a whole row into the symbol you've got the most of"],['wreath','Laurel Wreath',6,4,'Beat your best win on this debt and it pays 3x'],
['candle','Black Candle',7,2,'Now and then a whole column burns into forks'],['collar','Cerberus Collar',7,3,'Your first 3 forks give +1 spin each. Recharges when your spins refill'],['charon',"Charon's Coin",7,4,'Paying early gives +2 teeth'],['scrown','Stolen Crown',7,3,'Each fork on the board adds 50% to the spin'],['lantern','Soul Lantern',7,2,'Carry over 4 spins, not 2'],['pome','Pomegranate',7,3,"Eat a seed: +3 spins, but this debt goes up 10%. Six seeds, that's it"],['ledger',"Hades' Ledger",7,3,'Once per debt, push half of it onto the next one, plus 25%'],
['midas',"Midas' Finger",8,4,'2 tiles turn Golden every spin, but payments give 1 less tooth'],['medusa',"Medusa's Head",8,3,'Turns one column to stone, your pick. It stays until your spins refill'],['pandora',"Pandora's Box",8,3,'One random gift and one random curse. Whatever comes out stays for good'],['rock',"Sisyphus' Rock",8,4,'Pay starts at half and climbs with every spin. Rolls back down when your spins refill'],['icarus','Icarus Wing',8,4,'5x payouts, debts 50% bigger'],
['mirror','Narcissus Mirror',8,4,'Works as a second copy of the relic before it. Cursed relics have no reflection'],['heel',"Achilles' Heel",8,4,'4x payouts, but one symbol pays nothing'],['thread',"Ariadne's Thread",8,3,'Sideways and diagonal lines wrap around the edges'],['phoenix','Phoenix Ash',8,4,'Survive one missed debt, then it burns up'],['scissors',"Fates' Scissors",8,3,'Cuts one common symbol off the reels for good, your pick'],
 ['horn',"Minotaur's Horn",8,3,'A minotaur walks the board. His tile pays nothing, but wins touching him pay 4x'],['branch',"Tantalus' Branch",8,4,"3x payouts, but you can't pay early"],['torch',"Prometheus' Torch",8,4,'3x payouts, but every time your spins refill an eagle knocks out one random relic until the next refill'],['hydra',"Hydra's Head",8,3,'Feed a relic to Hades and two random ones grow back, once each time your spins refill. Everything costs 1 more tooth'],
['nymph',"Nymph's Whisper",9,2,'Some symbols get a Repeat: win with one and the line goes off again'],['siren',"Siren's Voice",9,4,'Every Repeat goes off twice. Brings a few of its own'],['dust','Gold Dust',9,2,'Now and then a symbol turns Golden: win with one and that symbol pays more for good'],['fleece','Golden Fleece',9,4,'Golden raises symbols twice as much. Brings a few of its own'],['jaw','Rotten Jaw',9,2,'Some symbols hold a tooth. Win with one to keep it'],['pliers','Iron Pliers',9,3,'Every tooth in a win counts twice. Brings a few of its own'],['tinder','Tinder Box',9,2,'Some symbols burn. Win with one and everything pays +0.5x until your spins refill'],['forge',"Hephaestus' Forge",9,4,'Burning symbols give +1x. Brings a few of its own'],
 // the 47 from January 2027. First the ones that belong to one symbol, see the lists below
['clapper','Foot Clapper',0,3,''],['gboots','Golden Boot',0,4,''],['hides','Hides',0,3,''],
['fruit','Fruit Basket',1,3,''],['tambour','Tambourine',1,3,''],['ggrapes','Golden Grapes',1,4,''],['jars','Wine Jars',1,3,''],
['nest','Owl Nest',2,3,''],['whistle','Owl Whistle',2,3,''],['gowl','Golden Owl',2,4,''],['oil','Olive Oil',2,3,''],
['bowrack','Bow Rack',3,3,''],['lyre',"Apollo's Lyre",3,3,''],['gbow','Golden Bow',3,4,''],['timber','Timber',3,3,''],
['armour','Armour Crate',4,3,''],['trumpet','War Trumpet',4,3,''],['ghelm','Golden Helmet',4,4,''],['ingots','Bronze Ingots',4,3,''],
['creel','Fishing Creel',5,3,''],['bell',"Ship's Bell",5,3,''],['gtrident','Golden Trident',5,4,''],['salt','Sack of Salt',5,3,''],
['cyclops',"Cyclops' Crate",6,3,''],['gong',"Dodona's Gong",6,3,''],['gbolt','Golden Bolt',6,4,''],['marble','Marble Blocks',6,3,''],
['bonerack','Bone Rack',7,3,''],['chimes','Bone Chimes',7,3,''],['gfork','Golden Fork',7,4,''],['ore','Silver Ore',7,3,''],
['find','Lucky Find',0,3,'30% of your debt in coins, right away. Takes no slot'],['nepenthe','Nepenthe',1,3,'If a spin has just one win, it turns into your best-paying symbol. Never forks'],['spill','Spilled Wine',1,3,'4 or more in a row makes every line pay +20% until your spins refill'],
['star',"Pythagoras' Star",2,4,'Everything pays +1x, and another +0.25x for good after any spin with 5 or more wins'],['vase','Painted Vase',2,3,'5 in a row doubles every line until your spins refill'],['ostrakon','Ostrakon',2,3,'Your most common symbol shows up even more'],
['necklace','Tooth Necklace',3,3,"Every line pays +1x for each 5 teeth you're holding"],['cadmus',"Cadmus' Teeth",4,2,'Gives 4 teeth. Takes no slot'],['blood','First Blood',4,3,'Every line goes off twice on the first spin after a refill'],
['antik','Antikythera Machine',5,4,'35% chance every line in a spin goes off twice'],['steam',"Hero's Steam Engine",6,3,'2 dead spins in a row make every symbol worth more for good'],['ixion',"Ixion's Wheel",6,3,'2 dead spins in a row make every line pay more for good'],
['beetle','Dung Beetle',7,3,'Feed Hades a relic and every symbol is worth 25% more for good. Relics that break count too'],['key','Key to the Underworld',7,5,'Forks show up as often as owls'],
['necro','Scroll of the Dead',8,3,'Every line pays 3x, but Hades forces double or nothing twice as often'],['chisel',"Mason's Chisel",9,4,'Some tiles are Carved: win with one and every line pays more for good']];
// one relic of each kind for every symbol, in the order of ICONS. Boots have no basket, the Messenger's Bag does that job
const BASKET=[null,'fruit','nest','bowrack','armour','creel','cyclops','bonerack'],REPEAT=['clapper','tambour','whistle','lyre','trumpet','bell','gong','chimes'],GOLDEN=['gboots','ggrapes','gowl','gbow','ghelm','gtrident','gbolt','gfork'],TITHE=['hides','jars','oil','timber','ingots','salt','marble','ore'];
// what a Golden tile adds to its symbol, what share of the debt a Tribute tile pays, and how many refills a basket lasts
const GROW=[10,10,15,15,20,20,30,500],SHARE=[.02,.02,.04,.04,.05,.05,.06,.11],LASTS=9;
const ONE=['Boots','Grape','Owl','Bow','Helmet','Trident','Bolt','Fork'],MANY=['boots','grapes','owls','bows','helmets','tridents','bolts','forks'],Cap=w=>w[0].toUpperCase()+w.slice(1);
R.forEach(a=>{if(a[4])return;const id=a[0];let i;if((i=BASKET.indexOf(id))>=0)a[4]=`${ONE[i]} lines go off twice. Worn out after your spins refill ${LASTS} times`;
 else if((i=REPEAT.indexOf(id))>=0)a[4]=`${Cap(MANY[i])} get a Repeat more often: win with one and the line goes off again`;
 else if((i=GOLDEN.indexOf(id))>=0)a[4]=`${Cap(MANY[i])} turn Golden more often. Each one in a win makes ${MANY[i]} pay +${GROW[i]} for good`;
 else if((i=TITHE.indexOf(id))>=0)a[4]=`Some ${MANY[i]} carry Tribute: each one in a win pays ${Math.round(SHARE[i]*100)}% of your debt in coins`});
const RELICS={};R.forEach(a=>RELICS[a[0]]={id:a[0],n:a[1],g:a[2],p:a[3],t:a[4]});
const MORE=['sandal','vine','feather','quiver','warhelm','shell','jar'];
// these are used up the moment you buy them and never take a slot
const INSTANT=new Set(['find','cadmus']);
// which symbols a relic is good for, for the filter of the Great Scroll
const HELPS={bag:[0],wine:[1],cloud:[6],eagle:[6],wrath:[6],candle:[7],collar:[7],scrown:[7],key:[7]};[MORE,BASKET,REPEAT,GOLDEN,TITHE].forEach(l=>l.forEach((id,i)=>{if(id)HELPS[id]=[i]}));
// extra weight each booster adds. Rare symbols need far more, or they only push out the common ones that win
const BOOST=[.9,1,1.4,2,2.8,3.7,4.4,0];
// forks must stay the rarest symbol, so the Black Candle burns one whole column into forks now and then instead
const CANDLE=.04,HEADS=3;
// Golden Hind: how often she runs. War Hammer: how often one spin can fall again. Storm Cloud: bolts to fill it. Loaded Dice: how often they win.
// Hades' Ledger: what waiting costs. MINO: the Minotaur's tile, which is no symbol
const HIND=1/6,DROPS=6,CHARGE=15,LUCKY=.6,SEEDS=6,LATER=1.25,MINO=8;
// special tiles: how often any symbol carries one, [the relic that gives it, the relic that strengthens it and brings half as many]
const SIGILS=[['repeat',.07,'nymph','siren'],['golden',.022,'dust','fleece'],['tooth',.018,'jaw','pliers'],['ember',.052,'tinder','forge'],['carved',.024,'chisel',null]],EMBER=.5;
// and how much more often one symbol does with its own relic: Repeat, Golden, Tribute
const OFTEN=[.13,.13,.14,.14,.18,.18,.22,.30],GILD=[.02,.02,.035,.035,.07,.07,.14,.30],PAID=[.05,.05,.05,.05,.08,.08,.12,.25];
// what the relics that grow add each time: a Carved tile and a wheel to every line, an engine and a beetle to every symbol, spilled wine until the spins refill, a star to everything
const CARVE=.10,WHEEL=.8,ENGINE=.8,CRUMB=.25,PUDDLE=.2,GEARS=.35,STARRY=.25;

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

// every run has a code. Reels, shop, shards, dice and the rest each draw from a stream of their own that starts from it, and where they are is saved with the run
const LETTERS='ABCDEFGHJKLMNPQRSTUVWXYZ23456789',STREAMS=['reel','shop','oracle','fate','hades','dice'];
const newSeed=()=>Array.from({length:8},()=>LETTERS[Math.random()*32|0]).join(''),cleanSeed=t=>String(t||'').toUpperCase().replace(/[^A-Z0-9]/g,'').slice(0,12);
function sow(seed){let h=1779033703^seed.length;for(let i=0;i<seed.length;i++){h=Math.imul(h^seed.charCodeAt(i),3432918353);h=h<<13|h>>>19}const o={};for(const k of STREAMS){h=Math.imul(h^h>>>16,2246822507);h=Math.imul(h^h>>>13,3266489909);h^=h>>>16;o[k]=h|0;h=h+0x9E3779B9|0}return o}
const draw=(s,k)=>{let t=s.rng[k]=s.rng[k]+0x6D2B79F5|0;t=Math.imul(t^t>>>15,1|t);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296},rnd=(s,k,n)=>draw(s,k)*n|0;
// o: seed (a typed code), key: Hades has been beaten before, so the Key can turn up
function newState(o={}){const seed=cleanSeed(o.seed)||newSeed(),rng=sow(seed);return {v:2,seed,typed:!!cleanSeed(o.seed),open:!!o.key,rng,coins:0,teeth:4,debt:0,round:1,spins:8,total:0,roundWin:0,relics:[],spare:[],slots:8,shop:[],restocks:0,streak:0,push:0,ember:0,count:0,shards:{},offer:null,keep:0,queue:[],looked:true,eyesUsed:0,aegisUsed:0,hunt:-1,pearl:0,removed:-1,heel:-1,pandora:null,evil:null,held:null,medusaUsed:false,collarUsed:0,endless:false,dead:false,lastWin:0,diceUsed:0,web:[],mino:-1,snare:0,edge:0,chest:0,charge:0,best:0,eaten:0,swell:0,due:0,next:0,pushes:0,asleep:null,hydraUsed:false,
 grow:Array(8).fill(0),carved:0,wheel:0,engine:0,crumbs:0,star:0,puddle:0,vased:false,fresh:true,first:false,dry:0,cold:0,life:{},broke:[],gripped:false,big:0,wins:0,made:Array(8).fill(0),grid:Array.from({length:20},()=>({i:rnd({rng},'reel',4),s:null}))}}
const cursed=id=>!!RELICS[id]&&RELICS[id].g===8;
// Narcissus Mirror: the nearest relic before it that is not cursed, or failing that the nearest one after it
function reflected(s){const r=s.relics,m=r.indexOf('mirror');if(m<0)return null;for(let i=m-1;i>=0;i--)if(!cursed(r[i]))return r[i];for(let i=m+1;i<r.length;i++)if(!cursed(r[i]))return r[i];return null}
// how many copies of a relic are at work: your own, the mirror's and Pandora's
// The one Prometheus' eagle knocked out does nothing
function has(s,id){let n=s.relics.includes(id)&&s.asleep!==id?1:0;if(n&&reflected(s)===id)n++;if(s.pandora===id)n++;return n}
// Pandora's Box: a gift you do not own yet that does something on its own, and a curse to go with it. Drawn once, when you buy it, and kept for good
const LATE=['thief','charon','lantern','cad','pearl','scroll','notch','chest','bottle','pome','beetle','key',...INSTANT,...BASKET.filter(Boolean)],owns=(s,id)=>s.relics.includes(id)||s.pandora===id,holds=(s,id)=>owns(s,id)||s.spare.includes(id);
function openBox(s){const own=s.relics,gifts=R.map(a=>a[0]).filter(i=>!cursed(i)&&!own.includes(i)&&!s.spare.includes(i)&&!LATE.includes(i)&&(i!=='trophy'||own.length>3));
 s.pandora=gifts.length?gifts[rnd(s,'fate',gifts.length)]:null;const k=['slow','blight','leak'][rnd(s,'fate',3)],i=[0,1,2,3,4,5].filter(i=>i!==s.removed&&!(own.includes('heel')&&i===s.heel));s.evil={k,i:k==='blight'?i[rnd(s,'fate',i.length)]:-1};
 const more=(s.pandora==='feet')-(s.pandora==='grip')-(k==='slow');s.spins=Math.max(Math.min(1,s.spins),s.spins+more)} // they count from now on, not from the next refill
const evil=(s,k)=>s.relics.includes('pandora')&&!!s.evil&&s.evil.k===k,LEAK=.05;
const evilText=s=>!s.evil?'':s.evil.k==='slow'?'1 less spin':s.evil.k==='blight'?ICONS[s.evil.i]+' pays nothing':'dead spins cost 5% of your coins';
// symbols that pay nothing right now
const barren=(s,i)=>(i===s.heel&&has(s,'heel')>0)||(evil(s,'blight')&&s.evil.i===i);
// Sisyphus' Rock: half pay on the first spin, then half as much again on top each time
const rockPay=n=>.5*Math.max(1,n);
function debtOf(s){let d=s.debt<DEBTS.length?DEBTS[s.debt]:DEBTS[DEBTS.length-1]*Math.pow(2,s.debt-DEBTS.length+1);if(has(s,'icarus'))d=Math.round(d*1.5);return Math.round(d*(1+.1*(s.swell||0)))+(s.due||0)} // swell: seeds eaten, due: what Hades' Ledger moved here or away
function perRound(s){return Math.max(3,8+has(s,'feet')-has(s,'grip')-(evil(s,'slow')?1:0))}

// how often each symbol lands right now, and how often it comes as a special tile. plain: without any relics
function odds(s,plain){
 const w=WEIGHT.map((v,i)=>i===s.removed?0:(i===7&&!plain&&has(s,'key')?WEIGHT[2]:v)*(plain?1:1+BOOST[i]*has(s,MORE[i])));
 if(!plain&&has(s,'ostrakon')){const i=top(w);w[i]+=WEIGHT[i]*BOOST[i]*has(s,'ostrakon')}
 const all=plain?[]:SIGILS.map(([k,p,a,b])=>[k,p*(has(s,a)+(b?has(s,b)/2:0))]);
 return{w,sum:w.reduce((a,b)=>a+b),sig:plain?null:w.map((_,i)=>[...all.map(([k,p])=>[k,p+(k==='repeat'?OFTEN[i]*has(s,REPEAT[i]):k==='golden'?GILD[i]*has(s,GOLDEN[i]):0)]),['tribute',PAID[i]*has(s,TITHE[i])]].filter(q=>q[1]>0))}}
const top=w=>{let i=0;for(let k=1;k<7;k++)if(w[k]>w[i])i=k;return i},common=s=>{const w=odds(s).w;return top(w)};
function cell(s,o,draw_){let r=draw_()*o.sum,i=0;while((r-=o.w[i])>0&&i<7)i++;
 let sig=null;if(o.sig&&o.sig[i].length){let q=draw_();for(const[k,p]of o.sig[i])if((q-=p)<0){sig=k;break}}
 return {i,s:sig}}
// what rolls past on the reels before they stop: only for show, so it leaves the seed alone
const filler=s=>cell(s,odds(s,true),Math.random);
const reel=s=>()=>draw(s,'reel');
function column(s,g,x,o,luck){for(let y=0;y<4;y++)g[at(x,y)]=cell(s,o,luck)}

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
// the same with your shards added, and all that relics raised for good
const payOf=(s,i)=>PAY[i]*(1+ENGINE*(s.engine||0)+CRUMB*(s.crumbs||0))+up(s,'i'+i)+(s.grow?s.grow[i]:0),shapeOf=(s,w)=>shape(w)*(1+CARVE*(s.carved||0)+WHEEL*(s.wheel||0))+(w.kind==='full'?0:up(s,w.kind)),value=(s,w)=>Math.round(payOf(s,w.icon)*shapeOf(s,w));
// what your relics do to a shape and to a symbol. The LINES page shows these too
const teethUp=s=>has(s,'necklace')*Math.floor(s.teeth/5);
const lineBoost=s=>(1+PUDDLE*(s.puddle||0)*has(s,'spill'))*(1+(s.vased?has(s,'vase'):0))*(1+teethUp(s))*(1+2*has(s,'necro'));
function shapeBoost(s,w){let m=lineBoost(s);const k=w.kind;
 if(k==='block')m*=1+2*has(s,'gcrown');
 if(k==='vee')m*=1+2*has(s,'loom');
 if(k==='h')m*=1+has(s,'warplan');
 if(k==='d')m*=1+has(s,'moonarrow');
 if(k==='v')m*=1+2*has(s,'spear');
 if(w.len>=4&&(k==='h'||k==='v'||k==='d'))m*=1+has(s,'antlers');
 return m}
const iconBoost=(s,i)=>i===s.hunt?1+has(s,'mark'):1;
// how many times a line of this symbol goes off, before any special tile
const goesOff=(s,i)=>1+(i===0?2*has(s,'bag'):has(s,BASKET[i]));
// every place a line can sit right now
const lines=s=>[...(has(s,'thread')?PW:PN),{kind:'full',len:20,c:Array.from({length:20},(_,k)=>k)}];

// the eight tiles round each tile, and Minotaur's Horn: a win that touches him
const ROUND=[...Array(20)].map((_,k)=>[...Array(20).keys()].filter(j=>j!==k&&Math.abs(j%5-k%5)<2&&Math.abs((j/5|0)-(k/5|0))<2));
const touch=(s,w)=>s.mino>=0&&has(s,'horn')&&w.c.some(k=>ROUND[s.mino].includes(k))?4:1;
// base: what a win pays with your shards and all you raised for good, v: with what your relics do to that win. mult is for the whole board.
// A line can go off more than once: every time is a win of its own in the list (go: 0 for the first). It pays first, then Golden and Carved tiles raise things, so the next time pays more.
// f and parts say where it came from, [relic, times], for the page that explains a win
const MOST=40;
function score(s,g,info){
 const out={wins:[],total:0,teeth:0,spins:0,trib:0,parts:[]};let n=0;
 find(s,g).filter(w=>info.col===undefined||w.c.some(k=>k%5===info.col)).forEach(w=>{
  if(barren(s,w.icon))return;const i=w.icon;
  const sig=k=>w.c.filter(c=>g[c].s===k),repeat=sig('repeat'),golden=sig('golden'),carved=sig('carved').length,paid=sig('tribute'),ember=sig('ember').filter(k=>!g[k].lit&&(g[k].lit=1)).length; // a burning tile catches once a spin
  s.ember+=EMBER*ember*(1+has(s,'forge'));
  out.teeth+=sig('tooth').length*(1+has(s,'pliers'));
  const goes=Math.min(MOST,goesOff(s,i)+repeat.length*(1+has(s,'siren'))+(info.gears||0)+(info.first?has(s,'blood'):0)),link=has(s,'chain')?1+.5*n*has(s,'chain'):1;
  for(let go=0;go<goes;go++){
   const base=value(s,w),f=[];let m=1;const by=(id,x)=>{if(x!==1){m*=x;f.push([id,x])}};
   by('mark',iconBoost(s,i));by('shape',shapeBoost(s,w));by('horn',touch(s,w));by('chain',link);
   if(i===1&&has(s,'wine')){s.grapes=(s.grapes||0)+1;by('wine',1+.25*s.grapes*has(s,'wine'))}
   const v=Math.round(base*m),e={c:w.c,base,v,icon:i,kind:w.kind,len:w.len,go,goes,f};
   if(golden.length){const up_=golden.length*GROW[i]*(1+has(s,'fleece'));s.grow[i]+=up_;e.up=up_}
   if(carved){s.carved+=carved;e.carved=carved}
   if(paid.length){e.trib=paid.reduce((a,k)=>a+Math.round(SHARE[i]*debtOf(s)),0);out.trib+=e.trib}
   out.wins.push(e);out.total+=v}
  n++;
  // Spilled Wine and the Painted Vase raise the lines that come after this one
  if(w.kind!=='block'&&w.kind!=='vee'){if(w.len>=4&&has(s,'spill'))s.puddle=(s.puddle||0)+1;if(w.len>=5&&has(s,'vase'))s.vased=true}
 });
 let m=1;const by=(id,x)=>{if(x!==1){m*=x;out.parts.push([id,x])}};
 by('ember',1+s.ember);
 by('grip',1+has(s,'grip'));
 if(has(s,'scrown'))by('scrown',1+.5*has(s,'scrown')*g.filter(c=>c.i===7).length);
 by('trophy',1+.1*has(s,'trophy')*s.relics.length);
 if(has(s,'star'))by('star',1+(1+STARRY*(s.star||0))*has(s,'star'));
 if(has(s,'drum'))by('drum',drumBeat(s));
 if(has(s,'rock'))by('rock',rockPay(s.push));
 if(has(s,'icarus'))by('icarus',5);
 if(has(s,'heel'))by('heel',4);
 if(has(s,'branch'))by('branch',3);
 if(has(s,'torch'))by('torch',3);
 by('snare',1+(s.snare||0)*has(s,'snare'));
 by('notch',1+(s.edge||0)*has(s,'notch'));
 if(info.hind)by('hind',2);
 if(info.fell)by('hammer',has(s,'hammer')); // a second hammer hits the falling ones twice as hard
 if(info.last)by('last',1+2*has(s,'last'));
 if(s.count%4===0)by('fullmoon',1+2*has(s,'fullmoon'));
 if(g.filter(c=>c.i===6).length>=2)by('wrath',1+has(s,'wrath'));
 out.mult=m;out.total=Math.round(out.total*m);return out}

// Luck: each point turns one tile into a copy of the tile next to it. It never touches a line that already wins, nor stone.
// Every pair of neighbours is as likely one way round as the other, so rare symbols stay rare (the common ones gain a little, their winning lines are left alone)
const SIDE=[...Array(20)].flatMap((_,k)=>[[k%5>0,-1],[k%5<4,1],[k>4,-5],[k<15,5]].filter(q=>q[0]).map(q=>[k,k+q[1]]));
function lucky(s,g,fixed){const n=luckOf(s),out=[];for(let j=0;j<n;j++){const safe=new Set(find(s,g).flatMap(w=>w.c)),o=SIDE.filter(([k,f])=>g[k].i!==g[f].i&&g[f].i!==MINO&&!safe.has(k)&&!fixed.has(k));if(!o.length)break;const[k,f]=o[rnd(s,'reel',o.length)];g[k]={...g[k],i:g[f].i};out.push([k,f,g[k].i])}return out}
const PEARL=6;
// Cerberus Collar: three heads, each eats one fork and gives a spin back
function feedDogs(s,cells){if(!has(s,'collar'))return 0;const n=Math.min(HEADS-(+s.collarUsed||0),cells.filter(c=>c.i===7).length);s.collarUsed=(+s.collarUsed||0)+n;return n*has(s,'collar')}
// what the plain rules say a board is worth, without spending anything
const worth=(s,g)=>find(s,g).reduce((a,w)=>barren(s,w.icon)?a:a+value(s,w)*iconBoost(s,w.icon)*shapeBoost(s,w)*touch(s,w)*goesOff(s,w.icon),0);
// the symbol you have the most of, never one that pays nothing. A tie goes to the one worth more
function most(s,g){const n=Array(8).fill(0);g.forEach(c=>{if(c.i!==MINO)n[c.i]++});let b=-1;n.forEach((k,i)=>{if(k&&!barren(s,i)&&(b<0||k>n[b]||k===n[b]&&payOf(s,i)>payOf(s,b)))b=i});return b}
// Thyrsus: the best tile to add to a straight line of 3. [tile, the one it grows from, symbol]
function stretch(s,g,fixed){let top=worth(s,g),best=null;for(const w of find(s,g)){if(w.len!==3||barren(s,w.icon))continue;
  for(const p of has(s,'thread')?PW:PN){if(p.len!==4||p.kind!==w.kind||!w.c.every(k=>p.c.includes(k)))continue;const j=p.c.findIndex(k=>!w.c.includes(k)),k=p.c[j];if(fixed.has(k))continue;const h=g.slice();h[k]={...h[k],i:w.icon};const v=worth(s,h);if(v>top){top=v;best=[k,p.c[j?j-1:1],w.icon]}}}return best}
// Minotaur's Horn: one step a spin, to any tile that is free
function walk(s,fixed){const free=(s.mino>=0?ROUND[s.mino]:[...Array(20).keys()]).filter(k=>!fixed.has(k));if(free.length)s.mino=free[rnd(s,'reel',free.length)];else if(fixed.has(s.mino))s.mino=[...Array(20).keys()].filter(k=>!fixed.has(k))[0]}
// Arachne's Web: two tiles of the best win that are still there when the reels stop. They hang there through the next spin
function snag(s,board,steps,stone){const n=2*has(s,'web');s.web=[];if(n)for(let j=steps.length-1;j>=0&&!s.web.length;j--)for(const w of steps[j].wins.slice().sort((a,b)=>b.v-a.v)){const c=w.c.filter(k=>board[k].i===w.icon&&k%5!==stone);if(c.length){s.web=c.slice(0,n).map(k=>({k,i:w.icon}));break}}return s.web.map(q=>q.k)}
// War Hammer: the smashed tiles go, what was above them falls, new ones drop in. from: the tile each one was, or how many rows above the reels it started
function fall(s,board,hit,held,o){const b=board.slice(),from={},gone=new Set(hit);for(let x=0;x<5;x++){const free=[0,1,2,3].map(y=>at(x,y)).filter(k=>!held.has(k)),keep=free.filter(k=>!gone.has(k)),n=free.length-keep.length;free.forEach((k,j)=>{b[k]=j<n?cell(s,o,reel(s)):board[keep[j-n]];from[k]=j<n?j-n:keep[j-n]})}return{grid:b,from}}
// Laurel Wreath and Hunting Snare look at the whole spin
function settle(s,steps){const raw=steps.reduce((a,t)=>a+t.total,0),crown=has(s,'wreath')&&raw>(s.best||0)?1+2*has(s,'wreath'):1;
 if(crown>1)steps.forEach(t=>{t.total*=crown;t.mult*=crown;t.parts.push(['wreath',crown])});s.best=Math.max(s.best||0,raw);if(raw>0)s.snare=0;return{raw,crown}}
const NEAR=[.40,.67,.94];
function mendLine(s,g,fixed){const n=(s.cold||0)-3;if(n<0||s.debt>4||s.endless||draw(s,'reel')>=NEAR[Math.min(2,n)]||find(s,g).length)return;const o=[];
 for(const p of PN){if(p.len!==3||p.kind==='vee')continue;const v=p.c.map(k=>g[k].i);for(let j=0;j<3;j++){const a=v[(j+1)%3],k=p.c[j];if(a===v[(j+2)%3]&&a!==v[j]&&a<4&&!barren(s,a)&&!fixed.has(k))o.push([k,a])}}
 while(o.length){const[k,i]=o.splice(rnd(s,'reel',o.length),1)[0],h=g.slice();h[k]={i,s:null};const w=find(s,h);if(w.length===1&&w[0].len===3){g[k]=h[k];return}}}
// Nepenthe: the symbol that pays best, never forks
const richest=s=>{let b=-1,v=0;for(let i=0;i<7;i++){if(i===s.removed||barren(s,i))continue;const p=payOf(s,i)*iconBoost(s,i)*goesOff(s,i);if(p>v){v=p;b=i}}return b};
// what a spin adds to the story of the run
function tell(s,steps,sum){s.big=Math.max(s.big||0,sum);steps.forEach(t=>t.wins.forEach(w=>{s.wins++;s.made[w.icon]+=Math.round(w.v*t.mult)+(w.trib||0)}))}
// Sunken Chest keeps a quarter
function bank(s,total){const locked=has(s,'chest')?Math.floor(total/4):0;s.chest=(s.chest||0)+locked;s.coins+=total-locked;s.roundWin+=total-locked;if(total>0)s.lastWin=total-locked;return locked}
// Antikythera Machine: does it turn this time?
const gears=s=>{let n=0;for(let j=has(s,'antik');j>0;j--)if(draw(s,'reel')<GEARS)n++;return n};
// one pull. returns the list of boards shown (some relics re-check the board)
function spin(s){
 if(s.spins<1||s.dead)return null;
 const hind=has(s,'hind')>0&&draw(s,'reel')<HIND*has(s,'hind');if(hind)s.spins++;
 s.spins--;s.count++;s.push=(s.push||0)+1;
 const luck=reel(s),o=odds(s),info={last:s.spins===0,hind,first:!!s.fresh,gears:gears(s)};s.first=info.first;s.fresh=false;
 const g=[];for(let x=0;x<5;x++)column(s,g,x,o,luck);
 // fixed: tiles nothing below can spin, cover or slide. Medusa's stone column, what hangs in Arachne's web, and the Minotaur
 const kept=s.held?s.held.x:-1,free=[0,1,2,3,4].filter(x=>x!==kept),any=()=>free[rnd(s,'reel',free.length)],fixed=new Set();if(s.held)for(let y=0;y<4;y++){g[at(kept,y)]={...s.held.cells[y]};fixed.add(at(kept,y))}
 const hung=has(s,'web')?(s.web||[]).filter(q=>!fixed.has(q.k)&&q.i!==s.removed):[];hung.forEach(q=>{g[q.k]={i:q.i,s:null};fixed.add(q.k)});
 if(has(s,'horn')){walk(s,fixed);g[s.mino]={i:MINO,s:null};fixed.add(s.mino)}
 mendLine(s,g,fixed);
 const again=(b,x)=>{for(let y=0;y<4;y++)if(!fixed.has(at(x,y)))b[at(x,y)]=cell(s,o,luck)};
 let candle=null;if(has(s,'candle')&&draw(s,'reel')<CANDLE*has(s,'candle')){const x=any();candle={x,grid:g.map(c=>({...c}))};for(let y=0;y<4;y++)if(!fixed.has(at(x,y)))g[at(x,y)]={...g[at(x,y)],i:7}}
 const slaps=[];for(let k=has(s,'kraken');k>0;k--){const a=rnd(s,'reel',4),from=a===kept?a:a+1===kept?a+1:a+rnd(s,'reel',2),to=from===a?a+1:a;slaps.push({from,to,grid:g.map(c=>({...c}))});for(let y=0;y<4;y++)if(!fixed.has(at(to,y))&&g[at(from,y)].i!==MINO)g[at(to,y)]={...g[at(from,y)]}}
 // Midas: plain tiles first, so he does not spoil another special one
 for(let j=2*has(s,'midas');j>0;j--){const l=g.map((_,k)=>k).filter(k=>g[k].i!==MINO&&!g[k].s);if(l.length)g[l[rnd(s,'reel',l.length)]].s='golden'}
 // what changes tiles before anything is counted, in the order you see it: storm, mask, luck, vines. to: [tile, the one it came from or -1, its new symbol]
 const pre=[],alter=(kind,to,more)=>{pre.push({kind,grid:g.map(c=>({...c})),to,...more});to.forEach(([k,,i])=>g[k]={...g[k],i})};
 if(has(s,'cloud')){s.charge=(s.charge||0)+has(s,'cloud')*g.filter(c=>c.i===6).length;const i=most(s,g);
  if(s.charge>=CHARGE&&i>=0){s.charge=Math.min(CHARGE-1,s.charge-CHARGE);let row=0,top=-1;for(let y=0;y<4;y++){const h=g.slice();for(let x=0;x<5;x++)if(!fixed.has(at(x,y)))h[at(x,y)]={...h[at(x,y)],i};const v=worth(s,h);if(v>top){top=v;row=y}}
   alter('storm',[0,1,2,3,4].map(x=>at(x,row)).filter(k=>!fixed.has(k)&&g[k].i!==i).map(k=>[k,-1,i]),{row})}}
 for(let j=has(s,'mask');j>0;j--){const i=most(s,g),safe=new Set(find(s,g).flatMap(w=>w.c)),o=g.map((_,k)=>k).filter(k=>g[k].i!==i&&!fixed.has(k)&&!safe.has(k));if(i>=0&&o.length)alter('mask',[[o[rnd(s,'reel',o.length)],-1,i]])}
 {const was=g.map(c=>({...c})),to=lucky(s,g,fixed);if(to.length)pre.push({kind:'luck',grid:was,to})}
 if(s.count%2===0)for(let j=has(s,'thyrsus');j>0;j--){const q=stretch(s,g,fixed);if(q)alter('vine',[q])}
 const steps=[];
 // Nepenthe looks at every board until something has won
 const cure=b=>{if(!has(s,'nepenthe')||steps.some(t=>t.wins.length))return null;const w=find(s,b).filter(w=>!barren(s,w.icon));if(w.length!==1||w[0].icon===7||w[0].c.some(k=>s.held&&k%5===kept))return null;
  const i=richest(s),was=w[0].icon;if(i<0||i===was||payOf(s,i)*iconBoost(s,i)*goesOff(s,i)<=payOf(s,was)*iconBoost(s,was)*goesOff(s,was))return null;const grid=b.map(c=>({...c})),to=w[0].c.filter(k=>b[k].i!==i).map(k=>[k,-1,i]);to.forEach(([k])=>b[k]={...b[k],i});return{grid,to}};
 const run=(b,label,more)=>{const c=cure(b),r=score(s,b,{...info,...more});steps.push({grid:b.map(c=>({...c})),label,...r,...(c?{cure:c}:{})});return r};
 let r=run(g,'');let board=g;
 const loose=board.map((_,k)=>k).filter(k=>!fixed.has(k));
 for(let k=has(s,'whirl');k>0&&!r.wins.length;k--){board=[...board];for(let i=loose.length-1;i>0;i--){const a=loose[i],b=loose[rnd(s,'reel',i+1)];[board[a],board[b]]=[board[b],board[a]]}r=run(board,'Whirlpool')}
 for(let k=has(s,'thunder');k>0&&!r.wins.length;k--){const x=any();board=[...board];again(board,x);r=run(board,'Thunderclap');steps[steps.length-1].bolt=x}
 for(let k=has(s,'drunk');k>0;k--){board=[...board];again(board,any());r=run(board,'Drunk reels')}
 for(let k=has(s,'tide');k>0;k--){const b=[...board];for(let y=0;y<4;y++){const l=[0,1,2,3,4].map(x=>at(x,y)).filter(k=>!fixed.has(k));l.forEach((k,i)=>b[l[(i+1)%l.length]]=board[k])}board=b;r=run(board,'Tide')}
 // the web catches first, then the hammer smashes what is left of the wins, over and over
 const caught=snag(s,board,steps,kept);
 if(has(s,'hammer')){const held=new Set([...fixed,...caught]);for(let k=0;k<DROPS&&r.wins.length;k++){const hit=[...new Set(r.wins.flatMap(w=>w.c))].filter(c=>!held.has(c));if(!hit.length)break;const q=fall(s,board,hit,held,o);board=q.grid;r=run(board,'War Hammer',{fell:true});Object.assign(steps[steps.length-1],{smash:hit,from:q.from})}}
 s.grid=board;const{raw,crown}=settle(s,steps);
 let total=0,teeth=0,extra=0,trib=0;const wins=steps.reduce((a,t)=>a+t.wins.length,0);steps.forEach(t=>{total+=t.total;teeth+=t.teeth;extra+=t.spins;trib+=t.trib});
 const grew=has(s,'star')&&wins>4;if(grew)s.star=(s.star||0)+1;
 teeth=Math.min(teeth,6);extra+=feedDogs(s,g);
 if(!total&&has(s,'snare'))s.snare=Math.min(10,(s.snare||0)+1);
 // the pearl grows on every dead spin and pays out when it is full
 let pearl=false;if(total===0&&has(s,'pearl')){s.pearl=(s.pearl||0)+has(s,'pearl');if(s.pearl>=PEARL){s.pearl-=PEARL;teeth++;pearl=true}}
 const locked=bank(s,total);s.coins+=trib;s.roundWin+=trib;s.teeth+=teeth;s.spins+=extra;tell(s,steps,total+trib);
 // two dead spins in a row wind up the engine and the wheel
 let steam=0,ixion=0;if(total>0)s.dry=s.cold=0;else{s.cold=(s.cold||0)+1;s.dry=(s.dry||0)+1;if(s.dry>1){s.dry=0;steam=has(s,'steam');ixion=has(s,'ixion');s.engine+=steam;s.wheel+=ixion}}
 let shield=false,leak=0;if(total===0&&!hind&&+(s.aegisUsed||0)<has(s,'aegis')){s.aegisUsed=+(s.aegisUsed||0)+1;shield=true;s.spins++}
 if(total===0&&!shield&&evil(s,'leak')){leak=Math.round(s.coins*LEAK);s.coins-=leak}
 // War Drum: a dead spin silences it, unless something else on the machine went off
 if(total>0)s.streak++;else if(!(steps.length>1||candle||slaps.length||pre.some(p=>p.kind!=='luck')||hind||shield||pearl||steam||ixion))s.streak=0;
 s.looked=false;
 return {steps,total,trib,teeth,extra,shield,slaps,pearl,candle,leak,pre,hind,locked,grew,steam,ixion,gears:info.gears,first:info.first&&has(s,'blood')>0,crown:raw&&crown>1?crown:0,hung:hung.map(q=>q.k),caught};
}

// Owl Eyes: after a spin, pick a column to spin again. Only patterns through that column pay.
const canLook=s=>!s.dead&&!s.looked&&+(s.eyesUsed||0)<has(s,'eyes');
function secondLook(s,x){
 if(!canLook(s)||(s.held&&s.held.x===x))return null;s.eyesUsed=+(s.eyesUsed||0)+1;
 const g=s.grid.map(c=>({...c})),hung=new Set((s.web||[]).map(q=>q.k)),o=odds(s);for(let y=0;y<4;y++){const k=at(x,y);if(!hung.has(k)&&g[k].i!==MINO)g[k]=cell(s,o,reel(s))}
 const r=score(s,g,{last:s.spins===0,col:x,first:s.first,gears:gears(s)}),{crown}=settle(s,[r]),teeth=Math.min(r.teeth,6);r.spins+=feedDogs(s,[0,1,2,3].map(y=>g[at(x,y)]));
 s.grid=g;const locked=bank(s,r.total);s.coins+=r.trib;s.roundWin+=r.trib;s.teeth+=teeth;s.spins+=r.spins;tell(s,[r],r.total+r.trib);if(r.total>0)s.cold=s.dry=0;if(has(s,'web')&&!hung.size)snag(s,g,[r],s.held?s.held.x:-1);
 return {steps:[{grid:g,label:'',...r}],total:r.total,trib:r.trib,teeth,extra:r.spins,locked,crown:r.total&&crown>1?crown:0};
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
function bet(s){if(!canBet(s))return null;const stake=Math.min(s.lastWin,s.coins),win=draw(s,'dice')<LUCKY;s.diceUsed=(s.diceUsed||0)+1;s.coins+=win?stake:-stake;s.roundWin=Math.max(0,s.roundWin+(win?stake:-stake));s.lastWin=win?stake*2:0;return{stake,win}}
// Pomegranate: spins now, a bigger debt later. The last seed eats the relic
const seeds=s=>SEEDS-(s.eaten||0),canEat=s=>!s.dead&&has(s,'pome')>0&&seeds(s)>0;
function eat(s){if(!canEat(s))return 0;const n=3*has(s,'pome');s.eaten=(s.eaten||0)+1;s.swell=(s.swell||0)+1;s.spins+=n;if(!seeds(s)){shatter(s,'pome');s.eaten=0}return n}
// Hades' Ledger: half of what you owe moves to the next debt. Not from the very last one, he is not stupid
const canPush=s=>!s.dead&&(s.pushes||0)<has(s,'ledger')&&(s.endless||s.debt<DEBTS.length-1);
function pushOn(s){if(!canPush(s))return null;const half=Math.floor(debtOf(s)/2),later=Math.round(half*LATER);s.due=(s.due||0)-half;s.next=(s.next||0)+later;s.pushes=(s.pushes||0)+1;return{half,later}}
// Sunken Chest: if you come up short and it holds enough, it gives back what it has, not doubled
function openChest(s){const d=debtOf(s),c=s.chest||0;if(!c||s.coins>=d||s.coins+c<d)return 0;s.coins+=c;s.chest=0;return c}

// the pillars lean towards the gods whose relics you already have: they come first, and can take two of the five
const LEAN=.8,RARE=1/3;
function pull(s,k,pool){const w=pool.map(a=>a[0]==='key'?RARE:1);let r=draw(s,k)*w.reduce((a,b)=>a+b,0),i=0;while((r-=w[i])>0&&i<pool.length-1)i++;return pool[i][0]}
// the Key only turns up once you have beaten Hades. Another one is drawn in its place, so a code gives the same shop to everybody
function oneOf(s,k,pool){if(!pool.length)return null;const id=pull(s,k,pool),rest=pool.filter(a=>a[0]!=='key');return id!=='key'||s.open?id:rest.length?pull(s,k,rest):null}
function stock(s){
 const own=new Set([...s.relics,...s.spare]),used=new Set(),gods=GODS.map((_,g)=>{const n=[...own].filter(id=>RELICS[id].g===g).length;return{w:1+LEAN*Math.min(4,n),left:n?2:1}});
 s.shop=[0,1,2,3,4].map(()=>{let r=draw(s,'shop')*gods.reduce((a,q)=>a+(q.left?q.w:0),0),g=-1;gods.forEach((q,i)=>{if(!q.left||r<0&&g>=0)return;g=i;r-=q.w});gods[g].left--;
  const special=draw(s,'shop')<.3,free=a=>!own.has(a[0])&&!used.has(a[0]);
  let pool=R.filter(a=>(special?a[2]>7:a[2]===g)&&free(a));if(!pool.length)pool=R.filter(free);
  const id=oneOf(s,'shop',pool);if(id)used.add(id);return {god:g,id}})}
// spare: straight into the storage jar
function buy(s,k,spare){const it=s.shop[k],r=it&&RELICS[it.id];if(!r||s.teeth<price(s,r.id))return false;const now=INSTANT.has(r.id);if(!now&&(spare?!canStow(s,r.id):s.relics.length>=s.slots))return false;
 s.teeth-=price(s,r.id);it.id=null;if(BASKET.includes(r.id))s.life[r.id]=LASTS;
 if(r.id==='find')s.coins+=Math.round(debtOf(s)*.3);else if(r.id==='cadmus')s.teeth+=4;else if(spare)s.spare.push(r.id);else{s.relics.push(r.id);gain(s,r)}return true}
// the storage jar: up to 3 relics that do nothing while they are in it. Never a cursed one, or you could hide from the curse
const SPARES=3,canStow=(s,id)=>!!id&&!cursed(id)&&s.spare.length<SPARES;
// Bloody Grip takes its spin also when it comes out of the jar halfway
const wear=(s,id)=>{if(id==='grip'&&!s.gripped){s.gripped=true;if(s.spins>1)s.spins--}};
function stow(s,k){const id=s.relics[k];if(s.dead||!canStow(s,id))return false;s.relics.splice(k,1);s.spare.push(id);return true}
function bring(s,j){const id=s.spare[j];if(s.dead||!id||s.relics.length>=s.slots)return false;s.spare.splice(j,1);s.relics.push(id);wear(s,id);return true}
function swap(s,j,k){const a=s.spare[j],b=s.relics[k];if(s.dead||!a||!b||cursed(b))return false;s.spare[j]=b;s.relics[k]=a;wear(s,a);return true}
// Merchant's Scale takes a tooth off, Hydra's Head puts one on
const extra=s=>has(s,'hydra'),price=(s,id)=>Math.max(1,RELICS[id].p-has(s,'scale'))+extra(s),restock=s=>2+2*(s.restocks||0)+extra(s);
function gain(s,r){
 if(r.id==='heel'){const i=[0,1,2,3,4,5].filter(i=>i!==s.removed&&!(evil(s,'blight')&&i===s.evil.i));s.heel=i[rnd(s,'fate',i.length)]}
 if(r.id==='rock')s.push=0;
 if(r.id==='pandora')openBox(s);
 if(r.id==='feet')s.spins++;
 if(r.id==='grip'){s.gripped=true;s.spins=Math.max(1,s.spins-1)}
 if(BASKET.includes(r.id)&&!s.life[r.id])s.life[r.id]=LASTS}
// Dung Beetle: whatever is fed to Hades, breaks or runs out makes every symbol worth more
const crumble=s=>{s.crumbs+=has(s,'beetle')};
// Hades does not take cursed relics back
function feed(s,k,spare){const from=spare?s.spare:s.relics,id=from[k];if(!id||cursed(id))return 0;const t=Math.max(1,Math.floor(RELICS[id].p/2));from.splice(k,1);s.teeth+=t;if(s.asleep===id)s.asleep=null;crumble(s);delete s.life[id];
 if(!holds(s,id)){if(id==='chest'){s.coins+=s.chest||0;s.chest=0}if(id==='notch')s.edge=0;if(id==='star')s.star=0;if(id==='cloud')s.charge=0;if(id==='web')s.web=[];if(id==='snare')s.snare=0}
 // Hydra's Head: two new ones grow where it was, if there is room
 s.grew=[];if(has(s,'hydra')&&!s.hydraUsed){s.hydraUsed=true;for(let j=0;j<2&&s.relics.length<s.slots;j++){const n=oneOf(s,'fate',R.filter(a=>a[2]!==8&&a[0]!==id&&!INSTANT.has(a[0])&&!holds(s,a[0])&&!s.shop.some(q=>q.id===a[0])));if(!n)break;s.relics.push(n);s.grew.push(n);gain(s,RELICS[n])}}
 return t}
// as often as you like, but dearer every time until your spins refill
function refresh(s){if(s.dead||s.teeth<restock(s))return false;s.teeth-=restock(s);s.restocks=(s.restocks||0)+1;stock(s);return true}
const slotPrice=s=>(s.slots-7)*3+extra(s);
function buySlot(s){const p=slotPrice(s);if(s.slots>=12||s.teeth<p)return false;s.teeth-=p;s.slots++;return true}

// your spins refill: what relics used up comes back. The pillars only change when a debt is settled, or for teeth (refresh)
function newRound(s){s.roundWin=0;s.ember=0;s.streak=0;s.restocks=0;s.puddle=0;s.vased=false;s.fresh=true;s.medusaUsed=false;s.collarUsed=0;s.held=null;s.eyesUsed=0;s.looked=true;s.aegisUsed=0;s.hunt=-1;s.push=0;s.diceUsed=0;s.hydraUsed=false;s.gripped=has(s,'grip')>0;
 // baskets wear out, but not the ones in the storage jar. broke: which ones just did
 s.relics.filter(id=>BASKET.includes(id)).forEach(id=>{s.life[id]=(s.life[id]||LASTS)-1;if(s.life[id]<1){delete s.life[id];shatter(s,id);s.broke.push(id)}});
 // Prometheus' Torch: the eagle comes back for another one. Never a cursed relic, those would be glad of the rest
 const last=s.asleep;s.asleep=null;if(has(s,'torch')){const o=s.relics.filter(id=>!cursed(id)),q=o.length>1?o.filter(id=>id!==last):o;if(q.length)s.asleep=q[rnd(s,'fate',q.length)]}}
const donChance=s=>(.015+.005*s.debt)*(1+has(s,'necro'));
// after a round: does Hades force double or nothing? 'forced' | 'blocked' (Caduceus, which breaks) | null
function donRoll(s){if(s.roundWin<=0||draw(s,'hades')>=donChance(s))return null;if(draw(s,'hades')<Math.pow(.25,has(s,'cad')))return 'forced';
 shatter(s,'cad');return 'blocked'} // one use: blocking destroys it
// remove a single-use relic (or end Pandora's loan of it)
function shatter(s,id){const k=s.relics.indexOf(id);if(k>=0){s.relics.splice(k,1);crumble(s)}else s.pandora=null}
// call when a round's spins hit zero. 'round' | 'deadline'
function endRound(s){if(s.round<3){s.round++;newRound(s);s.spins=perRound(s);return 'round'}return 'deadline'}
// Hades' spin: no relics, no sigils. Two or more patterns wins.
function doubleOrNothing(s){const g=[],o=odds(s,true);for(let x=0;x<5;x++)column(s,g,x,o,()=>draw(s,'hades'));const wins=find(s,g,true),win=wins.length>=1,stake=Math.min(s.roundWin,s.coins);
 if(win)s.coins+=stake;else s.coins-=stake;
 s.grid=g;return {grid:g,wins,win,stake}}

function teethFor(s){const early=!(s.round===3&&s.spins===0),untouched=s.round===1&&s.spins>=perRound(s)&&s.roundWin===0;
 const mult=!early?1:untouched?4:s.round===1?3:s.round===2?2:1;
 return {mult,teeth:Math.max(0,2*mult+has(s,'thief')+(mult>1?2*has(s,'charon'):0)-(has(s,'midas')?1:0)),early}}
// three different shards, never one for a symbol that is cut or cursed. Luck is worth two or three of the others, so it is the rare one: about one offer in three has it
function deal(s,n=3){const out=[],pool={i:[0,1,2,3,4,5,6,7].filter(i=>i!==s.removed&&!barren(s,i)).map(i=>'i'+i),l:['h','v','d','block','vee'],u:['luck']};while(out.length<n){const q=draw(s,'oracle'),o=pool[q<.47?'i':q<.87?'l':'u'].filter(id=>!out.includes(id));if(o.length)out.push(o[rnd(s,'oracle',o.length)])}return out}
function take(s,k){const id=s.offer&&s.offer[k];if(!id)return null;s.shards[id]=(s.shards[id]||0)+1;s.keep--;s.offer=s.keep>0&&s.offer.length>1?s.offer.filter((_,j)=>j!==k):null;ask(s);return id}
// other shards on the table, for teeth. Never the same ones again
const tossPrice=s=>5+extra(s),canToss=s=>!s.dead&&!!s.offer&&s.teeth>=tossPrice(s);
function toss(s){if(!canToss(s))return false;s.teeth-=tossPrice(s);const was=s.offer.slice().sort().join(),n=s.offer.length;do s.offer=deal(s,n);while(s.offer.slice().sort().join()===was);return true}
// she owes you a shard for every debt, also when you have not picked the last one yet. queue: [how many she lays out, how many you keep]
const ask=s=>{if(!s.offer&&s.queue.length){const[n,k]=s.queue.shift();s.offer=deal(s,n);s.keep=k}};
function owe(s,n=3,k=1){s.queue.push([n,k]);ask(s)}
// runs saved by an older version: they get a code, what they had is turned into what replaced it
function mend(s){if(s.v>=2)return s;const n=newState(),old={...s};for(const k in n)if(s[k]===undefined)s[k]=n[k];s.v=2;s.typed=false;s.open=false;
 s.edge=.3*(old.notch||0);s.coins+=(old.rings||[]).reduce((a,q)=>a+q.v,0);s.keep=s.offer?1:0;s.queue=[];const wait=old.shards?Math.max(0,(old.owed||0)-(s.offer?1:0)):s.debt;for(let j=0;j<wait;j++)owe(s);
 s.grid.forEach(c=>c.s={echo:'repeat',gold:'golden'}[c.s]||c.s);['rings','owed','refreshed','notch'].forEach(k=>delete s[k]);return s}
// Tantalus' Branch: not before your last spin is gone
const canPay=s=>!s.dead&&s.coins>=debtOf(s)&&!(has(s,'branch')&&teethFor(s).early);
function pay(s){const d=debtOf(s);if(!canPay(s))return null;const t=teethFor(s);
 const unused=s.spins+(3-s.round)*perRound(s),carry=t.early?Math.min(unused,2+2*has(s,'lantern')):0;
 const back=(s.chest||0)*(1+has(s,'chest')),two=has(s,'scroll'),sea=has(s,'bottle'),early=[.4,.3,.2][s.round-1]; // Notched Sword: more for every refill you did not need
 s.coins+=back-d;s.chest=0;s.teeth+=t.teeth;s.debt++;s.grapes=0;s.round=1;s.due=s.next||0;s.next=s.swell=s.pushes=s.best=s.lastWin=0;if(owns(s,'notch'))s.edge+=early;newRound(s);stock(s);s.spins=perRound(s)+carry;owe(s,3+two,1+two);
 // Message in a Bottle: 2 teeth, 3 spins, or a fifth of the next debt
 let washed=null;if(sea){const k=['teeth','spins','coins'][rnd(s,'fate',3)],n=k==='teeth'?2*sea:k==='spins'?3*sea:Math.round(debtOf(s)*.2)*sea;s[k]+=n;washed={k,n}}
 return {paid:d,teeth:t.teeth,carry,back,washed,escaped:s.debt===DEBTS.length&&!s.endless}}
function miss(s){const k=s.relics.indexOf('phoenix');if(k>=0){s.relics.splice(k,1);crumble(s);s.round=1;newRound(s);stock(s);s.spins=perRound(s);return 'phoenix'}s.dead=true;return 'dead'}

// the symbol that made you the most coins this run
const star=s=>{let b=-1;(s.made||[]).forEach((v,i)=>{if(v>0&&(b<0||v>s.made[b]))b=i});return b};
const api={BASKET,REPEAT,GOLDEN,TITHE,GROW,SHARE,LASTS,HELPS,INSTANT,SPARES,CARVE,WHEEL,ENGINE,CRUMB,PUDDLE,STARRY,OFTEN,GILD,PAID,newSeed,cleanSeed,odds,filler,common,richest,goesOff,lineBoost,teethUp,canStow,stow,bring,swap,holds,tossPrice,canToss,toss,starSymbol:star,WEIGHT,BOOST,R,MINO,CHARGE,SEEDS,LUCKY,price,restock,canBet,bet,seeds,canEat,eat,canPush,pushOn,openChest,canPay,owns,most,SHARDS,shardText,shardName,shardGain,shardNews,mend,luckOf,payOf,shapeOf,deal,take,lines,shape,shapeBoost,iconBoost,SIGILS,EMBER,cursed,reflected,evil,evilText,barren,rockPay,canFreeze,freeze,canCut,cuttable,cut,PEARL,HEADS,drumBeat,canHunt,hunt,moonLit,canLook,secondLook,ICONS,PAY,DEBTS,GODS,RELICS,newState,stock,spin,buy,feed,refresh,buySlot,slotPrice,endRound,doubleOrNothing,donChance,donRoll,teethFor,pay,miss,debtOf,perRound,find,has};
if(typeof module!=='undefined')module.exports=api;else root.L=api;
})(this);
