// Pure game rules. No DOM in here so it can be simulated.
(function(root){
const ICONS=['Boots','Grapes','Owl','Bow','Helmet','Trident','Bolt','Fork'];
const WEIGHT=[24,22,15,14,9,8,5,3];
const PAY=[50,50,75,75,100,100,150,500];
// tuned with thousands of simulated runs, shards included: someone playing well gets through all 15 about once in 20
const DEBTS=[1000,2000,4500,11000,35000,110000,400000,1500000,6000000,22000000,76000000,250000000,800000000,2200000000,6000000000];
const GODS=[
 {n:'Hermes',c:0xffbe1a},{n:'Dionysus',c:0xa845e0},{n:'Athena',c:0xfff6dd},{n:'Artemis',c:0x8fe0a0},
 {n:'Ares',c:0xd4231c},{n:'Poseidon',c:0x2a6cff},{n:'Zeus',c:0xffe21f},{n:'Hades',c:0x2fe0c8}];
// harder runs: every time you reach Elysium the next river opens. They add up, so the fifth has all five
const RIVERS=[['Styx','Every debt is 25% bigger'],
 ['Acheron','Somebody comes for every second debt, and it can be anybody from the start. Beating them gives 2 fewer teeth'],
 ['Cocytus','You start without teeth, and the tip jar costs 1 more'],
 ['Phlegethon','The skulls come half again as often, and no debt is safe from them'],
 ['Lethe',"You can't see who is coming, and on every second debt one relic forgets what it does until your spins refill"]],HARD={loot:2,tax:0,jar:1,fire:1.5,fade:'second'};
// who Hades sends after you: every third debt somebody makes it harder, and beating them pays extra teeth. The last debt is Hades himself.
// [id, name, what they do]. The first one of a run is one of the first three, those are the kind ones
const FOES=[['charon','Charon','You get 2 lots of spins, not 3, with 4 more spins in each'],
 ['furies','The Furies','Every dead spin makes this debt 2% bigger'],
 ['thanatos','Thanatos','The shop is shut until you pay'],
 ['sphinx','The Sphinx','One kind of line pays nothing'],
 ['cerberus','Cerberus','He lies on the first or last column. He changes sides when your spins refill'],
 ['sirens','The Sirens','Your best symbol pays half'],
 ['hypnos','Hypnos','Your relics sleep for the first 3 spins after every refill'],
 ['hades','Hades','Double or nothing comes 3 times as often']],KIND=3,AWAY=5,SPOILS=3,STING=.2,NAPS=3;
// double or nothing: how often a spin turns into it, and how many debts are safe from it
const DOOM=.015,SAFE=2;
// the god you start with: [what you get, what they do for you], in the order of GODS
const PATRON=[[['thief'],'Your first shop restock of every debt costs 1 tooth'],
 [['wine'],'Every 3rd debt you pay, he hands you a random relic'],
 [['feather'],'Save one pillar: its relic stays when the shop restocks'],
 [['quiver'],'Every debt she names a symbol. Win with it 5 times for 2 teeth'],
 [['warhelm'],'Trouble comes every 2nd debt, not every 3rd. Beating it pays 4 teeth'],
 [['shell'],"Coins you're holding grow 10% every time your spins refill"],
 [['thunder'],'Losing double or nothing only takes half your coins'],
 [['candle'],'You also get a random cursed relic, and you can feed him cursed ones']],BOUNTY=5;
// [id,name,god(0-7, 8=cursed, 9=sigil),price,text]
const R=[
['sandal','Winged Sandal',0,2,'Boots show up more'],['bag',"Messenger's Bag",0,2,'Boots lines go off 3 times'],['cad','Caduceus',0,3,'75% chance to block a forced double or nothing, then breaks'],['thief',"Thief's Glove",0,3,'+1 tooth every payment'],['feet','Quick Feet',0,3,'+1 spin each round'],['dice','Loaded Dice',0,3,'Bet your last win: double it or lose it'],['scale',"Merchant's Scale",0,2,'Relics cost 1 less tooth'],
['vine','Ripe Vine',1,2,'Grapes show up more'],['wine','Wine Cup',1,3,'Grape wins keep growing until you pay'],['drunk','Drunk Reels',1,4,'One column spins again'],['gcrown','Grape Crown',1,2,'2x2 blocks pay 3x'],['last','Last Call',1,2,'Last spin of a round pays 3x'],['mask','Theatre Mask',1,4,'Every spin, one tile turns into your most common symbol'],['thyrsus','Thyrsus',1,4,'Every other spin, vines stretch a line of 3 into 4'],
['feather','Owl Feather',2,2,'Owls show up more'],['eyes','Owl Eyes',2,3,'Spin one column again, once per refill'],['aegis','Aegis',2,3,'Your first dead spin after a refill is free'],['loom','Loom',2,2,'V shapes pay 3x'],['warplan','War Plan',2,3,'Sideways lines pay 2x'],['scroll','Wisdom Scroll',2,4,'The Oracle lays out 4 shards and you keep 2'],['web',"Arachne's Web",2,2,'After a win, 2 of its tiles stay for your next spin'],
['quiver','Silver Quiver',3,2,'Bows show up more'],['moonarrow','Moon Arrow',3,3,'Diagonals pay 2x'],['mark',"Hunter's Mark",3,3,'Pick a symbol to hunt: it pays 2x until your spins refill'],['antlers','Stag Antlers',3,2,'4 or 5 in a row pays double'],['fullmoon','Full Moon',3,3,'Every 4th spin pays 3x'],['snare','Hunting Snare',3,3,'Every dead spin in a row adds +1x to your next win'],['hind','Golden Hind',3,4,'Now and then a spin is free and pays 2x'],
['warhelm','War Helm',4,2,'Helmets show up more'],['grip','Bloody Grip',4,3,'2x wins, 1 less spin a round'],['spear','Spear',4,3,'Up and down lines pay 3x'],['drum','War Drum',4,4,'Each win in a row adds +1x'],['trophy','Trophy Rack',4,4,'+10% payout per relic'],['hammer','War Hammer',4,5,'Smashes winning tiles, and new ones drop in'],['notch','Notched Sword',4,4,'Every debt you pay adds +20% payout, more if early'],
['shell','Sea Shell',5,2,'Tridents show up more'],['tide','Tide',5,4,'Rows slide over and check again'],['whirl','Whirlpool',5,3,'Reshuffles after a dead spin'],['pearl','Pearl',5,2,'Grows with every dead spin. Every 6th drops a tooth'],['kraken','Kraken Arm',5,5,'Slaps a copy of one column over its neighbour'],['chest','Sunken Chest',5,3,'Holds back a quarter of every win, doubled when you pay'],['bottle','Message in a Bottle',5,3,'Every paid debt washes up teeth, spins or coins'],
['jar','Storm Jar',6,2,'Bolts show up more'],['thunder','Thunderclap',6,2,'After a dead spin, lightning respins one column'],['chain','Chain Lightning',6,4,'Every extra pattern in a spin pays 50% more'],['eagle','Eagle',6,4,'Bolts count as any symbol, one per pattern'],['wrath',"King's Wrath",6,3,'2 or more bolts doubles the spin'],['cloud','Storm Cloud',6,4,'Every 15 bolts, a whole row turns into one symbol'],['wreath','Laurel Wreath',6,4,'Beat your best win on this debt and it pays 3x'],
['candle','Black Candle',7,2,'Now and then a whole column burns into forks'],['collar','Cerberus Collar',7,3,'Your first 3 forks give +1 spin each'],['charon',"Charon's Coin",7,4,'Paying early gives +2 teeth'],['scrown','Stolen Crown',7,3,'Each fork on the board adds +1.5x to the spin'],['lantern','Soul Lantern',7,2,'Carry over 4 spins, not 2'],['pome','Pomegranate',7,3,'Eat a seed: +3 spins, but this debt grows 10%'],['ledger',"Hades' Ledger",7,3,'Push half this debt onto the next one, plus 25%'],
['midas',"Midas' Finger",8,4,'Golden tiles every spin, but 1 less tooth when you pay'],['medusa',"Medusa's Head",8,3,'Pick a column to freeze until your spins refill'],['pandora',"Pandora's Box",8,3,'One random gift and one random curse for this run'],['rock',"Sisyphus' Rock",8,4,'Pay starts at half and climbs with every spin'],['icarus','Icarus Wing',8,4,'5x payouts, debts 50% bigger'],
['mirror','Narcissus Mirror',8,4,'Copies the relic before it'],['heel',"Achilles' Heel",8,4,'4x payouts, but one symbol pays nothing'],['thread',"Ariadne's Thread",8,3,'Sideways and diagonal lines wrap around the edges'],['phoenix','Phoenix Ash',8,4,'Survive one missed debt, then it burns up'],['scissors',"Fates' Scissors",8,3,'Cut one common symbol off the reels for this run'],
 ['horn',"Minotaur's Horn",8,3,'Wins touching the minotaur pay 4x. His tile pays nothing'],['branch',"Tantalus' Branch",8,4,"3x payouts, but you can't pay early"],['torch',"Prometheus' Torch",8,4,'3x payouts, but every refill knocks out one relic'],['hydra',"Hydra's Head",8,3,'Feed Hades a relic and two grow back. Prices go up by 1'],
['nymph',"Nymph's Whisper",9,2,'Some tiles get a Repeat: their line goes off again'],['siren',"Siren's Voice",9,4,'Every Repeat goes off twice'],['dust','Gold Dust',9,2,'Golden tiles make their symbol worth more for this run'],['fleece','Golden Fleece',9,4,'Golden tiles count double'],['jaw','Rotten Jaw',9,2,'Some tiles hold a tooth. Win with one to keep it'],['pliers','Iron Pliers',9,3,'Every tooth in a win counts twice'],['tinder','Tinder Box',9,2,'Burning tiles make everything pay more until a refill'],['forge',"Hephaestus' Forge",9,4,'Burning tiles count double'],
 // the 47 from January 2027. First the ones that belong to one symbol, see the lists below
['clapper','Foot Clapper',0,3,''],['gboots','Golden Boot',0,4,''],['hides','Hides',0,3,''],
['fruit','Fruit Basket',1,3,''],['tambour','Tambourine',1,3,''],['ggrapes','Golden Grapes',1,4,''],['jars','Wine Jars',1,3,''],
['nest','Owl Nest',2,3,''],['whistle','Owl Whistle',2,3,''],['gowl','Golden Owl',2,4,''],['oil','Olive Oil',2,3,''],
['bowrack','Bow Rack',3,3,''],['lyre',"Apollo's Lyre",3,3,''],['gbow','Golden Bow',3,4,''],['timber','Timber',3,3,''],
['armour','Armour Crate',4,3,''],['trumpet','War Trumpet',4,3,''],['ghelm','Golden Helmet',4,4,''],['ingots','Bronze Ingots',4,3,''],
['creel','Fishing Creel',5,3,''],['bell',"Ship's Bell",5,3,''],['gtrident','Golden Trident',5,4,''],['salt','Sack of Salt',5,3,''],
['cyclops',"Cyclops' Crate",6,3,''],['gong',"Dodona's Gong",6,3,''],['gbolt','Golden Bolt',6,4,''],['marble','Marble Blocks',6,3,''],
['bonerack','Bone Rack',7,3,''],['chimes','Bone Chimes',7,3,''],['gfork','Golden Fork',7,4,''],['ore','Silver Ore',7,3,''],
['find','Lucky Find',0,3,'30% of your debt in coins, right away. Takes no slot'],['nepenthe','Nepenthe',1,3,'A lone win turns into your best-paying symbol'],['spill','Spilled Wine',1,3,'4 in a row makes every line pay +20% until a refill'],
['star',"Pythagoras' Star",2,4,'Everything pays +1x, and more after 5 wins in one spin'],['vase','Painted Vase',2,3,'5 in a row doubles every line until your spins refill'],['ostrakon','Ostrakon',2,3,'Your most common symbol shows up even more'],
['necklace','Tooth Necklace',3,3,'Every line pays +1x for each 5 teeth you hold'],['cadmus',"Cadmus' Teeth",4,2,'Gives 4 teeth. Takes no slot'],['blood','First Blood',4,3,'Every line goes off twice on the first spin after a refill'],
['antik','Antikythera Machine',5,4,'35% chance every line in a spin goes off twice'],['steam',"Hero's Steam Engine",6,3,'2 dead spins in a row make every symbol worth more for this run'],['ixion',"Ixion's Wheel",6,3,'2 dead spins in a row make every line pay more for this run'],
['beetle','Dung Beetle',7,3,'Feed Hades a relic: every symbol is worth more for this run'],['key','Key to the Underworld',7,5,'Forks show up as often as owls'],
['shackles',"Titan's Shackles",7,4,'Chains 2 forks in place while they keep winning'],['whip',"Furies' Whip",7,3,'Forks can turn the tile next to them into a fork'],['asphodel','Asphodel',7,3,'Every 2nd winning spin grows a fork for your next spin'],['miasma','Miasma',7,4,'Chains a fork. Chained forks can spread when they win'],
['necro','Scroll of the Dead',8,3,'Lines pay 3x, but double or nothing comes twice as often'],['chisel',"Mason's Chisel",9,4,'Carved tiles make every line pay more for this run']];
// one relic of each kind for every symbol, in the order of ICONS. Boots have no basket, the Messenger's Bag does that job
const BASKET=[null,'fruit','nest','bowrack','armour','creel','cyclops','bonerack'],REPEAT=['clapper','tambour','whistle','lyre','trumpet','bell','gong','chimes'],GOLDEN=['gboots','ggrapes','gowl','gbow','ghelm','gtrident','gbolt','gfork'],TITHE=['hides','jars','oil','timber','ingots','salt','marble','ore'];
// what a Golden tile adds to its symbol, what share of the debt a Tribute tile pays, and how many refills a basket lasts
const GROW=[10,10,15,15,20,20,30,2000],SHARE=[.02,.02,.04,.04,.05,.05,.06,.11],LASTS=9;
const num=n=>n.toLocaleString('en-US');
const ONE=['Boots','Grape','Owl','Bow','Helmet','Trident','Bolt','Fork'],MANY=['boots','grapes','owls','bows','helmets','tridents','bolts','forks'],Cap=w=>w[0].toUpperCase()+w.slice(1);
R.forEach(a=>{if(a[4])return;const id=a[0];let i;if((i=BASKET.indexOf(id))>=0)a[4]=`${ONE[i]} lines go off twice. Wears out after ${LASTS} refills`;
 else if((i=REPEAT.indexOf(id))>=0)a[4]=`More ${MANY[i]} with a Repeat: their line goes off again`;
 else if((i=GOLDEN.indexOf(id))>=0)a[4]=`More Golden ${MANY[i]}: each makes ${MANY[i]} pay +${num(GROW[i])} for this run`;
 else if((i=TITHE.indexOf(id))>=0)a[4]=`Some ${MANY[i]} pay ${Math.round(SHARE[i]*100)}% of your debt when they win`});
// made on the anvil out of exactly these two relics, from two gods. They are never in the shop, so they are not in R. [id, name, the two relics, what it does]
const FUSE=10,FUSED=[['skywalk','Stormwalkers',['sandal','jar'],'Boots and bolts count as the same symbol'],
 ['krater','Bottomless Krater',['spill','vase'],'Every 4 or 5 in a row makes all lines pay more for this run'],
 ['drowned','Drowned King',['chest','scrown'],'Forks boost the spin. Double or nothing pays 3x'],
 ['belt',"Hippolyta's Belt",['quiver','warhelm'],'More bows and helmets. Long lines pay the short ones too'],
 ['tempest','Eye of the Storm',['thunder','whirl'],'Win in all 3 directions in one spin and it pays 3x']];
const RELICS={};R.forEach(a=>RELICS[a[0]]={id:a[0],n:a[1],g:a[2],p:a[3],t:a[4]});FUSED.forEach(a=>RELICS[a[0]]={id:a[0],n:a[1],g:10,p:FUSE,t:a[3],of:a[2]});
// the card says it short. What the Great Scroll says is in DEEP, with the numbers. The user asked for it that way: nothing complicated on a card
const DEEP={
 dice:'Bet your last win: 60% to double it, 40% to lose it. Ready again when your spins refill',wine:'On every debt, the first grape win pays +25%, the next +50%, then +75% and so on. It starts over when you pay',mask:'Every spin, one random tile dresses up as the symbol there is the most of. It never breaks up a win',thyrsus:'Every 2nd spin, vines stretch a line of 3 into 4. They pick the one that pays best',
 eyes:'After a spin, pick one column to spin again. Only wins through that column pay. Ready again when your spins refill',aegis:'The first spin that wins nothing gives you the spin back. Ready again when your spins refill',web:'After a win, 2 of its tiles get stuck and stay for your next spin',fullmoon:'Every 4th spin pays 3x. Watch the moon fill up',
 snare:'Every dead spin in a row adds +1x to your next win, up to +10x. A win empties it',hind:'About 1 spin in 6, a golden deer runs across the reels. That spin is free and pays 2x',drum:'Each win in a row adds +1x, up to +10x. A dead spin silences it, unless another relic goes off',trophy:'+10% payout for every relic on your machine, this one too',
 hammer:'Smashes winning tiles. New ones drop in and can win again, up to 6 times a spin',notch:'Every debt you pay while you own it makes everything pay +20%. Pay with 1 refill left and it is +30%, with 2 left +40%',chest:'Locks away a quarter of every win. Pay the debt and you get it back doubled',chain:'The 2nd win in a spin pays +50%, the 3rd +100%, the 4th +150% and so on',
 cloud:'Every 15 bolts you see, lightning turns a whole row into the symbol there is the most of. It picks the row that pays best',candle:'About 1 spin in 12, a whole column burns into forks',collar:'The first 3 forks after every refill give +1 spin each',lantern:'When you pay early, up to 4 unused spins carry over to the next debt, not 2',
 pome:'Eat a seed: +3 spins, but this debt goes up 10%. It has 6 seeds, then it is gone',ledger:'Once per debt, push half of it onto the next one, plus 25%',midas:'2 tiles turn Golden every spin, but payments give 1 less tooth',medusa:'Turns one column to stone, your pick. It stays until your spins refill',
 pandora:'One random gift and one random curse. Whatever comes out stays for this run',rock:'The first spin pays half, the next one normal, then 1.5x, 2x and so on. It rolls back down when your spins refill',mirror:'Works as a second copy of the relic before it. Cursed and fused relics have no reflection',scissors:'Cuts one symbol off the reels for this run, your pick: boots, grapes, owls or bows',
 horn:'A minotaur walks the board. His tile pays nothing, but wins touching him pay 4x',torch:'3x payouts, but every time your spins refill an eagle knocks out one random relic until the next refill',hydra:'Feed a relic to Hades and two random ones grow back, once each time your spins refill. Everything costs 1 more tooth',nymph:'About 1 tile in 14 gets a Repeat. Win with one and the line goes off again',
 siren:'Every Repeat goes off twice. Brings a few of its own',dust:'About 1 tile in 45 turns Golden. Each one in a win makes its symbol pay more for this run: +10 for boots and grapes, +15 for owls and bows, +20 for helmets and tridents, +30 for bolts, +2,000 for forks',fleece:'Golden tiles raise their symbol twice as much. Brings a few of its own',jaw:'About 1 tile in 55 holds a tooth. Win with one to keep it',
 pliers:'Every tooth in a win counts twice. Brings a few of its own',tinder:'About 1 tile in 19 burns. Each one in a win makes everything pay +0.5x until your spins refill',forge:'Burning tiles give +1x, not +0.5x. Brings a few of its own',nepenthe:'If a spin has just one win, it turns into your best-paying symbol. Never forks',
 spill:'Each line of 4 or 5 in a row makes every line after it pay +20%. It adds up, and starts over when your spins refill',star:'Everything pays +1x, and another +0.1x for this run after any spin with 5 or more wins',vase:'Once you get 5 in a row, every line after it pays double until your spins refill',necklace:"Every line pays +1x for each 5 teeth you're holding",
 steam:'Every 2 dead spins in a row add 80% of its normal worth to every symbol for this run',ixion:'Every 2 dead spins in a row add 80% of its normal pay to every line for this run',beetle:'Feed Hades a relic and every symbol is worth 25% more for this run. Relics that break count too',shackles:'Chains the first 2 forks that land. They stay for as long as they win again with a new fork',
 whip:'Every fork that lands has a 25% chance to whip a tile next to it into a fork',asphodel:'Every 2nd winning spin, a winning tile grows into a fork for your next spin',miasma:'When a chained fork wins again, it has a 10% chance to turn the closest tile into a chained fork. Chains 1 fork of its own',necro:'Every line pays 3x, but Hades forces double or nothing twice as often',
 chisel:'About 1 tile in 40 is Carved. Each one in a win makes every line pay 10% more for this run',skywalk:'Boots and bolts count as the same symbol. Mixed lines pay 70% of what bolts pay',krater:'4 in a row adds +3% to what every line pays, and 5 in a row adds +10%. It lasts for this run',drowned:'Each fork on the board adds +1.75x to the whole spin, and winning a double or nothing triples your coins',
 belt:'Bows and helmets show up more, and lines of 4 and 5 also pay every shorter line inside them',tempest:'Win sideways, up and down and diagonally in one spin and it all pays 3x'};
const MORE=['sandal','vine','feather','quiver','warhelm','shell','jar'];
// these are used up the moment you buy them and never take a slot
const INSTANT=new Set(['find','cadmus']);
// which symbols a relic is good for, for the filter of the Great Scroll
const HELPS={bag:[0],wine:[1],cloud:[6],eagle:[6],wrath:[6],candle:[7],collar:[7],scrown:[7],key:[7],shackles:[7],whip:[7],asphodel:[7],miasma:[7],skywalk:[0,6],belt:[3,4],drowned:[7]};[MORE,BASKET,REPEAT,GOLDEN,TITHE].forEach(l=>l.forEach((id,i)=>{if(id)HELPS[id]=[i]}));
// extra weight each booster adds. Rare symbols need far more, or they only push out the common ones that win
const BOOST=[.9,1,1.4,2,2.8,3.7,4.4,0];
// forks must stay the rarest symbol, so the Black Candle burns one whole column into forks now and then instead, and two in a row are enough for a line
const CANDLE=.08,HEADS=3;
// forks that help each other: how many the Shackles hold, how often the Whip lands, how many winning spins an Asphodel needs, how often the Miasma spreads
const CUFFS=2,LASH=.25,BLOOM=2,SPREAD=.1;
// Golden Hind: how often she runs. War Hammer: how often one spin can fall again. Storm Cloud: bolts to fill it. Loaded Dice: how often they win.
// Hades' Ledger: what waiting costs. MINO: the Minotaur's tile, which is no symbol
const HIND=1/6,DROPS=6,CHARGE=15,LUCKY=.6,SEEDS=6,LATER=1.25,MINO=8;
// special tiles: how often any symbol carries one, [the relic that gives it, the relic that strengthens it and brings half as many]
const SIGILS=[['repeat',.07,'nymph','siren'],['golden',.022,'dust','fleece'],['tooth',.018,'jaw','pliers'],['ember',.052,'tinder','forge'],['carved',.024,'chisel',null]],EMBER=.5;
// and how much more often one symbol does with its own relic: Repeat, Golden, Tribute
const OFTEN=[.13,.13,.14,.14,.18,.18,.22,.60],GILD=[.02,.02,.035,.035,.07,.07,.14,.30],PAID=[.05,.05,.05,.05,.08,.08,.12,.50];
// what the relics that grow add each time: a Carved tile and a wheel to every line, an engine and a beetle to every symbol, spilled wine until the spins refill, a star to everything
const BLESS=.5,CARVE=.10,WHEEL=.8,ENGINE=.8,CRUMB=.25,PUDDLE=.2,BREW=.03,VINTAGE=.1,KING=1.75,BELT=.6,EYE=3,MIXED=.7,GEARS=.35,STARRY=.1;

{const p=x=>Math.round(x*100)+'%';const say=(l,f)=>l.forEach((id,i)=>{if(id)DEEP[id]=f(i)});
 say(MORE,i=>{const all=WEIGHT.reduce((a,b)=>a+b,0),x=(1+BOOST[i])*all/(all+WEIGHT[i]*BOOST[i]);return`${Cap(MANY[i])} show up about ${+x.toFixed(1)}x as often`});
 say(BASKET,i=>`Every ${ONE[i].toLowerCase()} line goes off twice. It wears out after your spins refill ${LASTS} times`);
 say(REPEAT,i=>`${Cap(MANY[i])} get an extra ${p(OFTEN[i])} chance to carry a Repeat. Win with one and the line goes off again`);
 say(GOLDEN,i=>`${Cap(MANY[i])} get an extra ${p(GILD[i])} chance to turn Golden. Each one in a win makes ${MANY[i]} pay +${num(GROW[i])} for this run`);
 say(TITHE,i=>`${Cap(MANY[i])} have ${PAID[i]===.08?'an':'a'} ${p(PAID[i])} chance to carry Tribute. Each one in a win pays ${p(SHARE[i])} of your debt in coins`)}
for(const id in RELICS)RELICS[id].d=DEEP[id]||RELICS[id].t;

// the Oracle's shards: pick one of three after every debt, they last the whole run and add up.
// i0 to i7: coins a symbol is worth on top. h v d block vee: added to what that line pays. luck: see lucky()
const SHARDS={i0:25,i1:25,i2:75,i3:75,i4:200,i5:200,i6:450,i7:3000,h:1,v:1,d:1,block:3,vee:21,luck:1};
const LINE_NAME={h:'Sideways lines',v:'Up and down lines',d:'Diagonals',block:'2x2 blocks',vee:'V shapes'};
const up=(s,id)=>(s.shards&&s.shards[id]||0)*SHARDS[id],luckOf=s=>up(s,'luck');
const isIcon=id=>id[0]==='i'&&id.length===2,pays=i=>`${ICONS[i]} ${i<2?'pay':'pays'}`;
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
 // two in a row, for forks only: find() skips these for every other symbol
 for(let y=0;y<4;y++)for(let x=0;x<5;x++){line('h',x,y,1,0,2,wrap);line('v',x,y,0,1,2);line('d',x,y,1,1,2,wrap);line('d',x,y,-1,1,2,wrap)}
 return P.filter(p=>!(p.kind==='vee'&&p.c.length===3));
}
const PN=patterns(false),PW=patterns(true);

// every run has a code. Reels, shop, shards, dice and the rest each draw from a stream of their own that starts from it, and where they are is saved with the run
const LETTERS='ABCDEFGHJKLMNPQRSTUVWXYZ23456789',STREAMS=['reel','shop','oracle','fate','hades','dice','foe','lock','deal'];
const newSeed=()=>Array.from({length:8},()=>LETTERS[Math.random()*32|0]).join(''),cleanSeed=t=>String(t||'').toUpperCase().replace(/[^A-Z0-9]/g,'').slice(0,12);
function sow(seed){let h=1779033703^seed.length;for(let i=0;i<seed.length;i++){h=Math.imul(h^seed.charCodeAt(i),3432918353);h=h<<13|h>>>19}const o={};for(const k of STREAMS){h=Math.imul(h^h>>>16,2246822507);h=Math.imul(h^h>>>13,3266489909);h^=h>>>16;o[k]=h|0;h=h+0x9E3779B9|0}return o}
const draw=(s,k)=>{let t=s.rng[k]=s.rng[k]+0x6D2B79F5|0;t=Math.imul(t^t>>>15,1|t);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296},rnd=(s,k,n)=>draw(s,k)*n|0;
// o: river (0 to 5, how hard), daily (which day, for the daily run), seed (a typed code), key: Hades has been beaten before, so the Key can turn up, locked: relics that are still to be unlocked, god: who you start with
function newState(o={}){const seed=cleanSeed(o.seed)||newSeed(),rng=sow(seed);return begin({v:2,seed,typed:!!cleanSeed(o.seed),open:!!o.key,rng,coins:0,teeth:4,debt:0,round:1,spins:8,total:0,roundWin:0,relics:[],spare:[],slots:8,shop:[],restocks:0,streak:0,push:0,ember:0,count:0,shards:{},offer:null,keep:0,queue:[],looked:true,eyesUsed:0,aegisUsed:0,hunt:-1,pearl:0,removed:-1,heel:-1,pandora:null,evil:null,held:null,medusaUsed:false,collarUsed:0,endless:false,dead:false,lastWin:0,diceUsed:0,web:[],mino:-1,snare:0,edge:0,chest:0,charge:0,best:0,eaten:0,swell:0,due:0,next:0,pushes:0,asleep:null,hydraUsed:false,
 grow:Array(8).fill(0),carved:0,wheel:0,engine:0,crumbs:0,star:0,puddle:0,brew:0,vased:false,nailed:[],buds:0,sprout:-1,fresh:true,first:false,dry:0,cold:0,life:{},broke:[],gripped:false,big:0,wins:0,made:Array(8).fill(0),grid:Array.from({length:20},()=>({i:rnd({rng},'reel',4),s:null})),
 god:-1,locked:(o.locked||[]).slice(),foe:null,calm:-1,charm:-1,nap:false,naps:0,hold:-1,kept:null,bounty:null,haggled:false,sea:0,
 river:Math.max(0,Math.min(5,o.river|0)),faded:null,daily:o.daily||null,bid:null,dealt:[],taken:0,refused:0,pact:null,bless:0,blind:0,duel:null,lure:Array(8).fill(0)},o)}
// the god you picked gives you a relic instead of half your teeth
function begin(s,o){if(s.river>2)s.teeth=0;send(s);if(!(o.god>=0))return s;s.god=o.god;s.foe=null;send(s);s.teeth=s.river>2?0:2;const get=id=>{s.relics.push(id);gain(s,RELICS[id])};PATRON[s.god][0].forEach(get);
 if(s.god===7){const l=R.filter(a=>a[2]===8&&!hid(s,a[0]));if(l.length)get(l[rnd(s,'fate',l.length)][0])}post(s);return s}
// Artemis names a symbol, never one that is cut or cursed
function post(s){if(s.god!==3)return;const o=[0,1,2,3].filter(i=>i!==s.removed&&!barren(s,i));s.bounty={i:o[rnd(s,'fate',o.length)],n:0}}
// which debts somebody comes for, who is on you right now ('' for nobody), and who comes next
const LAST=DEBTS.length-1,foeOn=(s,d)=>d!==s.calm&&(d===LAST||(d+1)%(s.god===4||s.river>1?2:3)===0),foe=s=>s.foe&&foeOn(s,s.debt)?s.foe.id:'',whenFoe=s=>{let d=s.debt;while(!foeOn(s,d))d++;return d};
function send(s){const d=whenFoe(s),o=FOES.slice(0,d<3&&!(s.river>1)?KIND:7).map(f=>f[0]).filter(x=>!s.foe||x!==s.foe.id),id=d===LAST?'hades':o[rnd(s,'foe',o.length)];s.foe={id,k:id==='sphinx'?['h','v','d'][rnd(s,'foe',3)]:null}}
const foeName=id=>FOES.find(f=>f[0]===id)[1],foeText=s=>s.foe.id==='sphinx'?LINE_NAME[s.foe.k]+' pay nothing':s.foe.id==='sirens'&&foe(s)&&s.charm>=0?`${ICONS[s.charm]} ${s.charm<2?'pay':'pays'} half`:FOES.find(f=>f[0]===s.foe.id)[2];
// somebody else instead, for teeth, as long as they are not here yet. Nobody sends Hades away
const awayPrice=s=>AWAY+extra(s),canAway=s=>!s.dead&&!!s.foe&&!foe(s)&&s.foe.id!=='hades'&&s.teeth>=awayPrice(s);
function sendAway(s){if(!canAway(s))return false;s.teeth-=awayPrice(s);send(s);return true}
// how often your spins come back in this debt, counting the first lot
// extra teeth for beating somebody
const lootOf=s=>SPOILS+(s.god===4?1:0)-(s.river>1?HARD.loot:0);
const rounds=s=>(foe(s)==='charon'?2:3)-(s.pact==='double'?1:0);
// the Sphinx and the Sirens: lines that pay nothing, a symbol that pays half
const muted=(s,kind)=>foe(s)==='sphinx'&&s.foe.k===kind,lull=(s,i)=>foe(s)==='sirens'&&i===s.charm?.5:1;
// the column Cerberus lies on, never the one Medusa turned to stone
const dogAt=s=>{if(foe(s)!=='cerberus')return-1;const x=s.round%2?0:4;return s.held&&s.held.x===x?4-x:x};
// he gets up, and lies down again on the other side
function kennel(s){const o=odds(s,true),x=dogAt(s);s.grid.forEach((c,k)=>{if(c.dog)s.grid[k]=cell(s,o,()=>draw(s,'foe'))});if(x>=0)for(let y=0;y<4;y++)s.grid[at(x,y)]={i:MINO,s:null,dog:1}}
const cursed=id=>!!RELICS[id]&&RELICS[id].g===8,dull=id=>!!RELICS[id]&&(RELICS[id].g===8||RELICS[id].g===10);
// Narcissus Mirror: the nearest relic before it that is not cursed or fused, or failing that the nearest one after it
function reflected(s){const r=s.relics,m=r.indexOf('mirror');if(m<0)return null;for(let i=m-1;i>=0;i--)if(!dull(r[i]))return r[i];for(let i=m+1;i<r.length;i++)if(!dull(r[i]))return r[i];return null}
// how many copies of a relic are at work: your own, the mirror's and Pandora's
// The one Prometheus' eagle knocked out does nothing, and while Hypnos has them asleep none of them do
function has(s,id){if(s.nap)return 0;let n=s.relics.includes(id)&&s.asleep!==id&&s.faded!==id?1:0;if(n&&reflected(s)===id)n++;if(s.pandora===id)n++;return n}
// Pandora's Box: a gift you do not own yet that does something on its own, and a curse to go with it. Drawn once, when you buy it, and kept for good
const LATE=['thief','charon','lantern','cad','pearl','scroll','notch','chest','bottle','pome','beetle','key',...INSTANT,...BASKET.filter(Boolean)],owns=(s,id)=>s.relics.includes(id)||s.pandora===id,holds=(s,id)=>owns(s,id)||s.spare.includes(id);
function openBox(s){const own=s.relics,gifts=R.map(a=>a[0]).filter(i=>!cursed(i)&&!own.includes(i)&&!s.spare.includes(i)&&!LATE.includes(i)&&!hid(s,i)&&(i!=='trophy'||own.length>3));
 s.pandora=gifts.length?gifts[rnd(s,'fate',gifts.length)]:null;const k=['slow','blight','leak'][rnd(s,'fate',3)],i=[0,1,2,3,4,5].filter(i=>i!==s.removed&&!(own.includes('heel')&&i===s.heel));s.evil={k,i:k==='blight'?i[rnd(s,'fate',i.length)]:-1};
 const more=(s.pandora==='feet')-(s.pandora==='grip')-(k==='slow');s.spins=Math.max(Math.min(1,s.spins),s.spins+more)} // they count from now on, not from the next refill
const evil=(s,k)=>s.relics.includes('pandora')&&!!s.evil&&s.evil.k===k,LEAK=.05;
const evilText=s=>!s.evil?'':s.evil.k==='slow'?'1 less spin':s.evil.k==='blight'?ICONS[s.evil.i]+' pays nothing':'dead spins cost 5% of your coins';
// symbols that pay nothing right now
const barren=(s,i)=>(i===s.heel&&has(s,'heel')>0)||(evil(s,'blight')&&s.evil.i===i);
// Sisyphus' Rock: half pay on the first spin, then half as much again on top each time
const rockPay=n=>.5*Math.max(1,n);
function debtOf(s){let d=s.debt<DEBTS.length?DEBTS[s.debt]:DEBTS[DEBTS.length-1]*Math.pow(2,s.debt-DEBTS.length+1);if(s.river>0)d=Math.round(d*1.25);if(has(s,'icarus'))d=Math.round(d*1.5);return Math.round(d*(1+.1*(s.swell||0)))+(s.due||0)} // swell: seeds eaten, due: what Hades' Ledger moved here or away
function perRound(s){return Math.max(3,8+has(s,'feet')-has(s,'grip')-(evil(s,'slow')?1:0)-(s.pact==='tired'?1:0))+(foe(s)==='charon'?4:0)}

// how often each symbol lands right now, and how often it comes as a special tile. plain: without any relics
function odds(s,plain){
 const w=WEIGHT.map((v,i)=>i===s.removed?0:(i===7&&!plain&&has(s,'key')?WEIGHT[2]:v)*(plain?1:1+BOOST[i]*(has(s,MORE[i])+(i===3||i===4?BELT*has(s,'belt'):0))));
 if(!plain&&has(s,'ostrakon')){const i=top(w);w[i]+=WEIGHT[i]*BOOST[i]*has(s,'ostrakon')}
 // deals with Hades: exactly that much more often than without them, whatever else is on the machine. The symbols without a deal make room
 if(!plain&&s.lure&&s.lure.some(n=>n)){const t=w.reduce((a,b)=>a+b),up=w.map((v,i)=>v*Math.pow(1+LURE,s.lure[i])),sum=f=>w.reduce((a,_,i)=>a+(s.lure[i]?f[i]:0),0),was=sum(w),now=sum(up),fit=Math.min(1,.9*t/now);if(was<t)w.forEach((v,i)=>w[i]=s.lure[i]?up[i]*fit:v*(t-now*fit)/(t-was))}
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
 // Stormwalkers: boots and bolts are one symbol, and a line with both is a bolt line. Hippolyta's Belt: a long straight line does not swallow the short ones in it
 const kin=!plain&&has(s,'skywalk')>0,pair=i=>i===0||i===6,same=(a,b)=>a===b||kin&&pair(a)&&pair(b),belt=!plain&&has(s,'belt')>0;
 if(g.every(c=>c.i===g[0].i))wins.push({kind:'full',len:20,c:g.map((_,i)=>i),icon:g[0].i});else if(kin&&g.every(c=>pair(c.i)))wins.push({kind:'full',len:20,c:g.map((_,i)=>i),icon:6,mix:1});
 for(const p of list){
  let icon=-1,ok=true,mix=0;if(kin&&p.len>2&&p.c.every(k=>pair(g[k].i))&&p.c.some(k=>g[k].i===0)){const b=p.c.some(k=>g[k].i===6);icon=b?6:0;mix=b?1:0}else for(const k of p.c){const v=g[k].i;if(v===MINO){ok=false;break}if(v===wild)continue;if(icon<0)icon=v;else if(v!==icon){ok=false;break}}
  if(!ok)continue;if(icon<0)icon=wild;if(p.len===2&&icon!==7)continue;
  if(icon===7&&p.c.every(k=>g[k].n))continue; // n: a fork held over from the last spin. Those need a new one to win again
  if(!mix&&wild>=0&&icon!==wild&&p.c.filter(k=>g[k].i===wild).length>has(s,'eagle'))continue; // Eagle: one stand-in per pattern
  if(wins.some(w=>w.kind===p.kind&&same(w.icon,icon)&&p.c.every(k=>w.c.includes(k))&&!(belt&&p.len<w.len&&p.kind!=='vee'&&p.kind!=='block')))continue;
  wins.push(mix?{kind:p.kind,len:p.len,c:p.c,icon,mix}:{kind:p.kind,len:p.len,c:p.c,icon});
 }
 return wins;
}
// what a line pays for its shape alone, times what its symbol is worth
const shape=w=>w.kind==='full'?100:w.kind==='block'?2:w.kind==='vee'?7:w.len===2?.5:w.len===3?1:w.len===4?3:10;
// the same with your shards added, and all that relics raised for good
const payOf=(s,i)=>PAY[i]*(1+ENGINE*(s.engine||0)+CRUMB*(s.crumbs||0)+BLESS*(s.bless||0))+up(s,'i'+i)+(s.grow?s.grow[i]:0),shapeOf=(s,w)=>shape(w)*(1+CARVE*(s.carved||0)+WHEEL*(s.wheel||0))+(w.kind==='full'?0:up(s,w.kind)),value=(s,w)=>Math.round(payOf(s,w.icon)*shapeOf(s,w));
// what your relics do to a shape and to a symbol. The LINES page shows these too
const teethUp=s=>has(s,'necklace')*Math.floor(s.teeth/5);
// what the krater holds (brew) is never emptied, unlike the wine and the vase
const lineBoost=s=>(1+PUDDLE*(s.puddle||0)*has(s,'spill'))*(1+(s.vased?has(s,'vase'):0))*(1+(s.brew||0)*has(s,'krater'))*(1+teethUp(s))*(1+2*has(s,'necro'));
function shapeBoost(s,w){let m=lineBoost(s);const k=w.kind;if(muted(s,k))return 0;
 if(k==='block')m*=1+2*has(s,'gcrown');
 if(k==='vee')m*=1+2*has(s,'loom');
 if(k==='h')m*=1+has(s,'warplan');
 if(k==='d')m*=1+has(s,'moonarrow');
 if(k==='v')m*=1+2*has(s,'spear');
 if(w.len>=4&&(k==='h'||k==='v'||k==='d'))m*=1+has(s,'antlers');
 return m}
const hunted=(s,i)=>i===s.hunt?1+has(s,'mark'):1,iconBoost=(s,i)=>hunted(s,i)*lull(s,i);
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
  if(barren(s,w.icon)||muted(s,w.kind))return;const i=w.icon;
  const sig=k=>w.c.filter(c=>g[c].s===k),repeat=sig('repeat'),golden=sig('golden'),carved=sig('carved').length,paid=sig('tribute'),ember=sig('ember').filter(k=>!g[k].lit&&(g[k].lit=1)).length; // a burning tile catches once a spin
  s.ember+=EMBER*ember*(1+has(s,'forge'));
  out.teeth+=sig('tooth').length*(1+has(s,'pliers'));
  const goes=Math.min(MOST,goesOff(s,i)+(w.mix?goesOff(s,0)-1:0)+repeat.length*(1+has(s,'siren'))+(info.gears||0)+(info.first?has(s,'blood'):0)),link=has(s,'chain')?1+.5*n*has(s,'chain'):1;
  for(let go=0;go<goes;go++){
   const base=w.mix?Math.round(value(s,w)*MIXED):value(s,w),f=[];let m=1;const by=(id,x)=>{if(x!==1){m*=x;f.push([id,x])}};
   by('mark',Math.max(hunted(s,i),w.mix?hunted(s,0):1));by('foe',lull(s,i));by('shape',shapeBoost(s,w));by('horn',touch(s,w));by('chain',link);
   if(i===1&&has(s,'wine')){s.grapes=(s.grapes||0)+1;by('wine',1+.25*s.grapes*has(s,'wine'))}
   const v=Math.round(base*m),e={c:w.c,base,v,icon:i,kind:w.kind,len:w.len,go,goes,f};
   if(golden.length){const up_=golden.length*GROW[i]*(1+has(s,'fleece'));s.grow[i]+=up_;e.up=up_}
   if(carved){s.carved+=carved;e.carved=carved}
   if(paid.length){e.trib=paid.reduce((a,k)=>a+Math.round(SHARE[i]*debtOf(s)),0);out.trib+=e.trib}
   out.wins.push(e);out.total+=v}
  n++;
  // Spilled Wine, the Painted Vase and the Krater raise the lines that come after this one
  if(w.kind!=='block'&&w.kind!=='vee'){if(w.len>=4&&has(s,'spill'))s.puddle=(s.puddle||0)+1;if(w.len>=5&&has(s,'vase'))s.vased=true;if(w.len>=4&&has(s,'krater'))s.brew=(s.brew||0)+(w.len>=5?VINTAGE:BREW)}
 });
 let m=1;const by=(id,x)=>{if(x!==1){m*=x;out.parts.push([id,x])}};
 if(s.pact==='double')by('pact',2);
 if(has(s,'tempest')&&['h','v','d'].every(k=>out.wins.some(w=>w.kind===k)))by('tempest',EYE);
 by('ember',1+s.ember);
 by('grip',1+has(s,'grip'));
 if(has(s,'scrown'))by('scrown',1+1.5*has(s,'scrown')*g.filter(c=>c.i===7).length);
 if(has(s,'drowned'))by('drowned',1+KING*g.filter(c=>c.i===7).length);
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
function stretch(s,g,fixed){let top=worth(s,g),best=null;for(const w of find(s,g)){if(w.len!==3||barren(s,w.icon)||muted(s,w.kind))continue;
  for(const p of has(s,'thread')?PW:PN){if(p.len!==4||p.kind!==w.kind||!w.c.every(k=>p.c.includes(k)))continue;const j=p.c.findIndex(k=>!w.c.includes(k)),k=p.c[j];if(fixed.has(k))continue;const h=g.slice();h[k]={...h[k],i:w.icon};const v=worth(s,h);if(v>top){top=v;best=[k,p.c[j?j-1:1],w.icon]}}}return best}
// Minotaur's Horn: one step a spin, to any tile that is free
function walk(s,fixed){const free=(s.mino>=0?ROUND[s.mino]:[...Array(20).keys()]).filter(k=>!fixed.has(k));if(free.length)s.mino=free[rnd(s,'reel',free.length)];else if(fixed.has(s.mino))s.mino=[...Array(20).keys()].filter(k=>!fixed.has(k))[0]}
// Arachne's Web: two tiles of the best win that are still there when the reels stop. They hang there through the next spin
function snag(s,board,steps,stone){const n=2*has(s,'web');s.web=[];if(n)for(let j=steps.length-1;j>=0&&!s.web.length;j--)for(const w of steps[j].wins.slice().sort((a,b)=>b.v-a.v)){const c=w.c.filter(k=>board[k].i===w.icon&&k%5!==stone);if(c.length){s.web=c.slice(0,n).map(k=>({k,i:w.icon}));break}}return s.web.map(q=>q.k)}
// War Hammer: the smashed tiles go, what was above them falls, new ones drop in. from: the tile each one was, or how many rows above the reels it started
function fall(s,board,hit,held,o){const b=board.slice(),from={},gone=new Set(hit);for(let x=0;x<5;x++){const free=[0,1,2,3].map(y=>at(x,y)).filter(k=>!held.has(k)),keep=free.filter(k=>!gone.has(k)),n=free.length-keep.length;free.forEach((k,j)=>{b[k]=j<n?cell(s,o,reel(s)):board[keep[j-n]];from[k]=j<n?j-n:keep[j-n]})}return{grid:b,from}}
// Titan's Shackles and Miasma: chained forks, {k: the tile, x: the Miasma made it (it needs no chain of its own), ill: and it has not been counted yet, so it is a new fork}
const cuffs=s=>CUFFS*has(s,'shackles')+has(s,'miasma');
// a chained fork that won stays, any other is let go. Free chains go to forks that just landed. chained: the ones there were, nothing for a second look (that never lets go)
const forkWon=(steps,k)=>steps.some(t=>t.wins.some(w=>w.icon===7&&w.c.includes(k)));
function chainUp(s,b,steps,ill,chained){const max=cuffs(s),old=s.nailed||[];if(!max){s.nailed=[];return[]}const was=old.filter(q=>b[q.k].i===7&&(!chained||chained.includes(q.k)&&forkWon(steps,q.k))).map(q=>chained&&q.ill?{k:q.k,x:1}:q),no=new Set([...old.map(q=>q.k),...ill.map(q=>q[0])]),free=b.map((_,k)=>k).filter(k=>b[k].i===7&&!no.has(k)),now=[];
 for(let n=max-was.filter(q=>!q.x).length;n>0&&free.length;n--)now.push(free.splice(rnd(s,'reel',free.length),1)[0]);
 s.nailed=[...was,...ill.map(([k])=>({k,x:1,ill:1})),...now.map(k=>({k}))];return now}
// the closest tiles: the four that share a side, and the corners only if those are all taken
const beside=(k,ok)=>{const a=SIDE.filter(q=>q[0]===k).map(q=>q[1]).filter(ok);return a.length?a:ROUND[k].filter(ok)};
// Miasma: only forks that were chained before this spin. [the new one, the one it came from]
function spread(s,b,steps,chained,taken){const n=has(s,'miasma'),out=[];if(n)for(const k of chained){if(b[k].i!==7||!forkWon(steps,k))continue;for(let j=n;j>0;j--)if(draw(s,'reel')<SPREAD){const o=beside(k,q=>b[q].i<7&&!taken.has(q));if(o.length){const q=o[rnd(s,'reel',o.length)];b[q]={i:7,s:null};out.push([q,k])}}}return out}
// Laurel Wreath and Hunting Snare look at the whole spin
function settle(s,steps){const raw=steps.reduce((a,t)=>a+t.total,0),crown=has(s,'wreath')&&raw>(s.best||0)?1+2*has(s,'wreath'):1;
 if(crown>1)steps.forEach(t=>{t.total*=crown;t.mult*=crown;t.parts.push(['wreath',crown])});s.best=Math.max(s.best||0,raw);if(raw>0)s.snare=0;return{raw,crown}}
const NEAR=[.40,.67,.94];
function mendLine(s,g,fixed){const n=(s.cold||0)-3;if(n<0||s.debt>4||s.endless||draw(s,'reel')>=NEAR[Math.min(2,n)]||find(s,g).length)return;const o=[];
 for(const p of PN){if(p.len!==3||p.kind==='vee'||muted(s,p.kind))continue;const v=p.c.map(k=>g[k].i);for(let j=0;j<3;j++){const a=v[(j+1)%3],k=p.c[j];if(a===v[(j+2)%3]&&a!==v[j]&&a<4&&!barren(s,a)&&!fixed.has(k))o.push([k,a])}}
 while(o.length){const[k,i]=o.splice(rnd(s,'reel',o.length),1)[0],h=g.slice();h[k]={i,s:null};const w=find(s,h);if(w.length===1&&w[0].len===3){g[k]=h[k];return}}}
// Nepenthe: the symbol that pays best, never forks
const richest=s=>{let b=-1,v=0;for(let i=0;i<7;i++){if(i===s.removed||barren(s,i))continue;const p=payOf(s,i)*iconBoost(s,i)*goesOff(s,i);if(p>v){v=p;b=i}}return b};
// what a spin adds to the story of the run
function tell(s,steps,sum){s.big=Math.max(s.big||0,sum);steps.forEach(t=>t.wins.forEach(w=>{s.wins++;s.made[w.icon]+=Math.round(w.v*t.mult)+(w.trib||0);if(s.bounty&&w.icon===s.bounty.i&&++s.bounty.n===BOUNTY)s.teeth+=2}))}
// Sunken Chest keeps a quarter
function bank(s,total){const locked=has(s,'chest')?Math.floor(total/4):0;s.chest=(s.chest||0)+locked;s.coins+=total-locked;s.roundWin+=total-locked;if(total>0)s.lastWin=total-locked;return locked}
// Antikythera Machine: does it turn this time?
const gears=s=>{let n=0;for(let j=has(s,'antik');j>0;j--)if(draw(s,'reel')<GEARS)n++;return n};
// one pull. returns the list of boards shown (some relics re-check the board)
// any spin can turn into double or nothing. Caduceus may turn Hades away, and breaks. That spin is gone, but nothing that counts your spins moves on
function spin(s){
 if(s.spins<1||s.dead)return null;let doom='';
 if((s.debt>=SAFE||s.river>3)&&s.coins>0&&draw(s,'hades')<donChance(s))doom=draw(s,'hades')<Math.pow(.25,has(s,'cad'))?'forced':'blocked';
 if(doom==='forced'){s.spins--;return{doom:doubleOrNothing(s),steps:[],total:0,trib:0,teeth:0,extra:0}}if(doom)shatter(s,'cad');
 s.nap=s.naps>0;try{const r=reels(s);r.blocked=doom==='blocked';r.slept=s.nap;return r}finally{if(s.nap)s.naps--;s.nap=false}}
function reels(s){const brew=s.brew||0;
 const hind=has(s,'hind')>0&&draw(s,'reel')<HIND*has(s,'hind');if(hind)s.spins++;
 s.spins--;s.count++;s.push=(s.push||0)+1;
 const luck=reel(s),o=odds(s),info={last:s.spins===0,hind,first:!!s.fresh,gears:gears(s)};s.first=info.first;s.fresh=false;
 const g=[];for(let x=0;x<5;x++)column(s,g,x,o,luck);
 // fixed: tiles nothing below can spin, cover or slide. Medusa's stone column, Cerberus, what hangs in Arachne's web, and the Minotaur
 const kept=s.held?s.held.x:-1,dog=dogAt(s),free=[0,1,2,3,4].filter(x=>x!==kept&&x!==dog),any=()=>free[rnd(s,'reel',free.length)],fixed=new Set();if(s.held)for(let y=0;y<4;y++){g[at(kept,y)]={...s.held.cells[y],n:0};fixed.add(at(kept,y))}
 if(dog>=0)for(let y=0;y<4;y++){g[at(dog,y)]={i:MINO,s:null,dog:1};fixed.add(at(dog,y))}
 const hung=has(s,'web')?(s.web||[]).filter(q=>!fixed.has(q.k)&&q.i!==s.removed):[];hung.forEach(q=>{g[q.k]={i:q.i,s:null,n:q.i===7?1:0};fixed.add(q.k)});
 // chained forks are where they were, and what the Asphodel grew comes up
 const chained=cuffs(s)?(s.nailed||[]).filter(q=>!fixed.has(q.k)).map(q=>{g[q.k]={i:7,s:null,n:q.ill?0:1};fixed.add(q.k);return q.k}):[];
 const bloom=has(s,'asphodel')&&s.sprout>=0&&!fixed.has(s.sprout)?s.sprout:-1;if(bloom>=0)g[bloom]={...g[bloom],i:7};s.sprout=-1;
 if(has(s,'horn')){walk(s,fixed);g[s.mino]={i:MINO,s:null};fixed.add(s.mino)}
 mendLine(s,g,fixed);
 const again=(b,x)=>{for(let y=0;y<4;y++)if(!fixed.has(at(x,y)))b[at(x,y)]=cell(s,o,luck)};
 let candle=null;if(has(s,'candle')&&draw(s,'reel')<CANDLE*has(s,'candle')){const x=any();candle={x,grid:g.map(c=>({...c}))};for(let y=0;y<4;y++)if(!fixed.has(at(x,y)))g[at(x,y)]={...g[at(x,y)],i:7}}
 const slaps=[];for(let k=has(s,'kraken');k>0;k--){const a=dog===0?1+rnd(s,'reel',3):rnd(s,'reel',dog===4?3:4),from=a===kept?a:a+1===kept?a+1:a+rnd(s,'reel',2),to=from===a?a+1:a;slaps.push({from,to,grid:g.map(c=>({...c}))});for(let y=0;y<4;y++)if(!fixed.has(at(to,y))&&g[at(from,y)].i!==MINO)g[at(to,y)]={...g[at(from,y)],n:0}}
 // Midas: plain tiles first, so he does not spoil another special one
 for(let j=2*has(s,'midas');j>0;j--){const l=g.map((_,k)=>k).filter(k=>g[k].i!==MINO&&!g[k].s);if(l.length)g[l[rnd(s,'reel',l.length)]].s='golden'}
 // what changes tiles before anything is counted, in the order you see it: storm, mask, luck, vines. to: [tile, the one it came from or -1, its new symbol]
 const pre=[],alter=(kind,to,more)=>{pre.push({kind,grid:g.map(c=>({...c})),to,...more});to.forEach(([k,,i])=>g[k]={...g[k],i})};
 for(let j=has(s,'whip');j>0;j--){const to=[],hit=new Set();g.forEach((c,k)=>{if(c.i!==7||fixed.has(k)||draw(s,'reel')>=LASH)return;const o=beside(k,q=>g[q].i<7&&!fixed.has(q)&&!hit.has(q));if(o.length){const q=o[rnd(s,'reel',o.length)];hit.add(q);to.push([q,k,7])}});if(to.length)alter('whip',to)}
 if(has(s,'cloud')){s.charge=(s.charge||0)+has(s,'cloud')*g.filter(c=>c.i===6).length;const i=most(s,g);
  if(s.charge>=CHARGE&&i>=0){s.charge=Math.min(CHARGE-1,s.charge-CHARGE);let row=0,top=-1;for(let y=0;y<4;y++){const h=g.slice();for(let x=0;x<5;x++)if(!fixed.has(at(x,y)))h[at(x,y)]={...h[at(x,y)],i};const v=worth(s,h);if(v>top){top=v;row=y}}
   alter('storm',[0,1,2,3,4].map(x=>at(x,row)).filter(k=>!fixed.has(k)&&g[k].i!==i).map(k=>[k,-1,i]),{row})}}
 for(let j=has(s,'mask');j>0;j--){const i=most(s,g),safe=new Set(find(s,g).flatMap(w=>w.c)),o=g.map((_,k)=>k).filter(k=>g[k].i!==i&&!fixed.has(k)&&!safe.has(k));if(i>=0&&o.length)alter('mask',[[o[rnd(s,'reel',o.length)],-1,i]])}
 {const was=g.map(c=>({...c})),to=lucky(s,g,fixed);if(to.length)pre.push({kind:'luck',grid:was,to})}
 if(s.count%2===0)for(let j=has(s,'thyrsus');j>0;j--){const q=stretch(s,g,fixed);if(q)alter('vine',[q])}
 const steps=[];
 // Nepenthe looks at every board until something has won
 const cure=b=>{if(!has(s,'nepenthe')||steps.some(t=>t.wins.length))return null;const w=find(s,b).filter(w=>!barren(s,w.icon)&&!muted(s,w.kind));if(w.length!==1||w[0].icon===7||w[0].c.some(k=>s.held&&k%5===kept))return null;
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
 // the Miasma spreads once everything is counted: what it takes only wins from the next spin on
 board=board.slice();const ill=spread(s,board,steps,chained,new Set([...fixed].filter(k=>!chained.includes(k)))),nailed=chainUp(s,board,steps,ill,chained),freed=chained.filter(k=>!s.nailed.some(q=>q.k===k));s.grid=board;let bud=-1;
 if(has(s,'asphodel')&&steps.some(t=>t.wins.length)&&(s.buds=(s.buds||0)+has(s,'asphodel'))>=BLOOM){const o=[...new Set(steps[steps.length-1].wins.concat(...steps.map(t=>t.wins)).flatMap(w=>w.c))].filter(k=>board[k].i<7&&!(s.held&&k%5===kept));if(o.length){s.buds=0;s.sprout=bud=o[rnd(s,'reel',o.length)]}}
 const{raw,crown}=settle(s,steps);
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
 // the Furies feed on spins that win nothing
 const stung=!total&&!shield&&!hind&&foe(s)==='furies';if(stung)s.swell=(s.swell||0)+STING;
 // War Drum: a dead spin silences it, unless something else on the machine went off
 if(total>0)s.streak++;else if(!(steps.length>1||candle||slaps.length||pre.some(p=>p.kind!=='luck')||hind||shield||pearl||steam||ixion))s.streak=0;
 s.looked=false;
 return {steps,total,trib,teeth,extra,shield,slaps,pearl,candle,leak,pre,hind,locked,grew,steam,ixion,brewed:(s.brew||0)-brew,gears:info.gears,first:info.first&&has(s,'blood')>0,crown:raw&&crown>1?crown:0,hung:hung.map(q=>q.k),caught,chained,nailed,freed,ill,bloom,bud,stung};
}

// Owl Eyes: after a spin, pick a column to spin again. Only patterns through that column pay.
const canLook=s=>!s.dead&&!s.looked&&+(s.eyesUsed||0)<has(s,'eyes');
function secondLook(s,x){
 if(!canLook(s)||(s.held&&s.held.x===x)||x===dogAt(s))return null;s.eyesUsed=+(s.eyesUsed||0)+1;
 const g=s.grid.map(c=>({...c})),hung=new Set((s.web||[]).map(q=>q.k)),o=odds(s);if(cuffs(s))(s.nailed||[]).forEach(q=>hung.add(q.k));hung.forEach(k=>{if(g[k].i===7)g[k].n=1});for(let y=0;y<4;y++){const k=at(x,y);if(!hung.has(k)&&g[k].i!==MINO)g[k]=cell(s,o,reel(s))}
 const r=score(s,g,{last:s.spins===0,col:x,first:s.first,gears:gears(s)}),{crown}=settle(s,[r]),teeth=Math.min(r.teeth,6);r.spins+=feedDogs(s,[0,1,2,3].map(y=>g[at(x,y)]));
 s.grid=g;const locked=bank(s,r.total);s.coins+=r.trib;s.roundWin+=r.trib;s.teeth+=teeth;s.spins+=r.spins;tell(s,[r],r.total+r.trib);if(r.total>0)s.cold=s.dry=0;if(has(s,'web')&&!(s.web||[]).length)snag(s,g,[r],s.held?s.held.x:-1);const nailed=chainUp(s,g,[r],[]);
 return {steps:[{grid:g,label:'',...r}],total:r.total,trib:r.trib,teeth,extra:r.spins,locked,nailed,crown:r.total&&crown>1?crown:0};
}

// Hunter's Mark: choose one symbol, once per refill of your spins
const canHunt=s=>!s.dead&&!(s.hunt>=0)&&has(s,'mark')>0;
function hunt(s,i){if(!canHunt(s)||!ICONS[i]||i===s.removed)return false;s.hunt=i;return true}
// Medusa's Head: turn a column of the board you are looking at to stone, once per refill of your spins. Stone loses its sigils
const canFreeze=s=>!s.dead&&!s.medusaUsed&&!s.held&&s.spins>0&&has(s,'medusa')>0;
function freeze(s,x){const dog=dogAt(s);if(!canFreeze(s)||!(x>=0&&x<5)||x===dog)return false;
 if(s.mino>=0&&s.mino%5===x&&s.grid[s.mino].i===MINO){const to=s.mino+(x<4&&x+1!==dog?1:-1);[s.grid[s.mino],s.grid[to]]=[s.grid[to],s.grid[s.mino]];s.mino=to;s.web=(s.web||[]).filter(q=>q.k!==to)} // the Minotaur steps aside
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

// the pillars lean towards the gods whose relics you already have: they come first, and can take two of the five. Hades is picked two thirds as often as the others, forks are the rare build
const LEAN=.8,RARE=1/3,SHY=2/3;
function pull(s,k,pool){const w=pool.map(a=>a[0]==='key'?RARE:1);let r=draw(s,k)*w.reduce((a,b)=>a+b,0),i=0;while((r-=w[i])>0&&i<pool.length-1)i++;return pool[i][0]}
// relics you have not unlocked yet, and the Key until you have beaten Hades. Another one is drawn in their place from a stream of its own, so a code gives everybody the same shop apart from those
const hid=(s,id)=>s.locked.includes(id)||(id==='key'&&!s.open);
function oneOf(s,k,pool){if(!pool.length)return null;const id=pull(s,k,pool);if(!hid(s,id))return id;const rest=pool.filter(a=>!hid(s,a[0]));return rest.length?pull(s,'lock',rest):null}
// Athena keeps one pillar as it is. Thanatos shuts the lot, what she kept comes back when he is gone
function stock(s){const k=s.hold;let h=k>=0?s.shop[k]&&s.shop[k].id?{...s.shop[k]}:s.kept:null;s.kept=null;if(h&&holds(s,h.id))h=null;
 const own=new Set([...s.relics,...s.spare]),used=new Set(h?[h.id]:[]),gods=GODS.map((_,g)=>{const n=[...own].filter(id=>RELICS[id].g===g).length+(s.god===g);return{w:(g===7?SHY:1)*(1+LEAN*Math.min(4,n)),left:n?2:1}});
 s.shop=[0,1,2,3,4].map(()=>{let r=draw(s,'shop')*gods.reduce((a,q)=>a+(q.left?q.w:0),0),g=-1;gods.forEach((q,i)=>{if(!q.left||r<0&&g>=0)return;g=i;r-=q.w});gods[g].left--;
  const special=draw(s,'shop')<.3,free=a=>!own.has(a[0])&&!used.has(a[0]);
  let pool=R.filter(a=>(special?a[2]>7:a[2]===g)&&free(a));if(!pool.length)pool=R.filter(free);
  const id=oneOf(s,'shop',pool)||oneOf(s,'lock',R.filter(free));if(id)used.add(id);return {god:g,id}});
 if(h)s.shop[k]=h;else s.hold=-1;if(shutShop(s)){s.kept=h&&{...h};s.shop.forEach(q=>q.id=null)}}
const shutShop=s=>foe(s)==='thanatos'||s.pact==='shut',canHold=(s,k)=>s.god===2&&!!s.shop[k]&&!!s.shop[k].id;
function hold(s,k){if(!canHold(s,k))return false;s.hold=s.hold===k?-1:k;return true}
// spare: straight into the storage jar
function buy(s,k,spare){const it=s.shop[k],r=it&&RELICS[it.id];if(!r||s.teeth<price(s,r.id))return false;const now=INSTANT.has(r.id);if(!now&&(spare?!canStow(s,r.id):s.relics.length>=s.slots))return false;
 s.teeth-=price(s,r.id);it.id=null;if(s.hold===k)s.hold=-1;if(BASKET.includes(r.id))s.life[r.id]=LASTS;
 if(r.id==='find')s.coins+=Math.round(debtOf(s)*.3);else if(r.id==='cadmus')s.teeth+=4;else if(spare)s.spare.push(r.id);else{s.relics.push(r.id);gain(s,r)}return true}
// the storage jar: up to 3 relics that do nothing while they are in it. Never a cursed one, or you could hide from the curse
const SPARES=3,canStow=(s,id)=>!!id&&!cursed(id)&&s.spare.length<SPARES;
// Bloody Grip takes its spin also when it comes out of the jar halfway
const wear=(s,id)=>{if(id==='grip'&&!s.gripped){s.gripped=true;if(s.spins>1)s.spins--}};
function stow(s,k){const id=s.relics[k];if(s.dead||!canStow(s,id))return false;s.relics.splice(k,1);s.spare.push(id);return true}
function bring(s,j){const id=s.spare[j];if(s.dead||!id||s.relics.length>=s.slots)return false;s.spare.splice(j,1);s.relics.push(id);wear(s,id);return true}
function swap(s,j,k){const a=s.spare[j],b=s.relics[k];if(s.dead||!a||!b||cursed(b))return false;s.spare[j]=b;s.relics[k]=a;wear(s,a);return true}
// Merchant's Scale takes a tooth off, Hydra's Head puts one on
const extra=s=>has(s,'hydra')+(s.river>2?HARD.tax:0),price=(s,id)=>Math.max(1,RELICS[id].p-has(s,'scale'))+extra(s),cheap=s=>s.god===0&&!s.haggled,restock=s=>(cheap(s)?1:2+2*(s.restocks||0))+extra(s)+(s.river>2?HARD.jar:0);
function gain(s,r){
 if(r.id==='heel'){const i=[0,1,2,3,4,5].filter(i=>i!==s.removed&&!(evil(s,'blight')&&i===s.evil.i));s.heel=i[rnd(s,'fate',i.length)]}
 if(r.id==='rock')s.push=0;
 if(r.id==='pandora')openBox(s);
 if(r.id==='feet')s.spins++;
 if(r.id==='grip'){s.gripped=true;s.spins=Math.max(1,s.spins-1)}
 if(BASKET.includes(r.id)&&!s.life[r.id])s.life[r.id]=LASTS}
// Dung Beetle: whatever is fed to Hades, breaks or runs out makes every symbol worth more
const crumble=s=>{s.crumbs+=has(s,'beetle')};
// what a relic had gathered goes with it
function gone(s,id){delete s.life[id];if(s.faded===id)s.faded=null;if(holds(s,id))return;if(id==='chest'){s.coins+=s.chest||0;s.chest=0}if(id==='notch')s.edge=0;if(id==='star')s.star=0;if(id==='cloud')s.charge=0;if(id==='web')s.web=[];if(id==='snare')s.snare=0;if(id==='medusa')s.held=null;if(id==='pandora')s.pandora=s.evil=null;if(id==='heel')s.heel=-1;if(id==='torch')s.asleep=null;
  if(id==='horn'&&s.mino>=0){if(s.grid[s.mino].i===MINO)s.grid[s.mino]=cell(s,odds(s,true),()=>draw(s,'fate'));s.mino=-1}}
// the anvil: the two relics it asks for go in, both are gone, and what they make takes the place of the first. They can come from the machine or the storage jar
const forgeable=(s,k)=>{return FUSED[k][2].map(id=>holds(s,id)?[id]:[])},canFuse=(s,k)=>!s.dead&&!!FUSED[k]&&!holds(s,FUSED[k][0])&&s.teeth>=FUSE&&forgeable(s,k).every(l=>l.length);
function fuse(s,k,a,b){if(!canFuse(s,k))return null;const l=forgeable(s,k);if(!l[0].includes(a)||!l[1].includes(b))return null;const id=FUSED[k][0];let at_=-1;s.teeth-=FUSE;
 [a,b].forEach(x=>{const i=s.relics.indexOf(x);if(i>=0){s.relics.splice(i,1);at_=at_<0?i:Math.min(at_,i)}else s.spare.splice(s.spare.indexOf(x),1);if(s.asleep===x)s.asleep=null;gone(s,x)});
 const to=at_>=0||s.relics.length<s.slots?'rack':'jar';if(to==='jar')s.spare.push(id);else s.relics.splice(at_<0?s.relics.length:at_,0,id);return{id,to}}
// Hades does not take cursed relics back, unless he is your god
const canFeed=(s,id)=>!!id&&(!cursed(id)||s.god===7);
function feed(s,k,spare){const from=spare?s.spare:s.relics,id=from[k];if(!canFeed(s,id))return 0;const t=Math.max(1,Math.floor(RELICS[id].p/2));from.splice(k,1);s.teeth+=t;if(s.asleep===id)s.asleep=null;crumble(s);gone(s,id);
 // Hydra's Head: two new ones grow where it was, if there is room
 s.grew=[]; if(has(s,'hydra')&&!s.hydraUsed){s.hydraUsed=true;for(let j=0;j<2&&s.relics.length<s.slots;j++){const n=oneOf(s,'fate',R.filter(a=>a[2]!==8&&a[0]!==id&&!INSTANT.has(a[0])&&!holds(s,a[0])&&!s.shop.some(q=>q.id===a[0])));if(!n)break;s.relics.push(n);s.grew.push(n);gain(s,RELICS[n])}}
 return t}
// as often as you like, but dearer every time until your spins refill
function refresh(s){if(s.dead||shutShop(s)||s.teeth<restock(s))return false;s.teeth-=restock(s);if(cheap(s))s.haggled=true;else s.restocks=(s.restocks||0)+1;stock(s);return true}
const slotPrice=s=>(s.slots-7)*3+extra(s);
function buySlot(s){const p=slotPrice(s);if(s.slots>=12||s.teeth<p)return false;s.teeth-=p;s.slots++;return true}

// your spins refill: what relics used up comes back. The pillars only change when a debt is settled, or for teeth (refresh)
function newRound(s,same){s.puddle=0;s.vased=false;s.nailed=[];s.ember=0;s.streak=0;s.held=null;s.hunt=-1;s.push=0;s.roundWin=0;s.restocks=0;s.fresh=true;s.medusaUsed=false;s.collarUsed=0;s.eyesUsed=0;s.looked=true;s.aegisUsed=0;s.diceUsed=0;s.hydraUsed=false;s.gripped=has(s,'grip')>0;s.naps=foe(s)==='hypnos'?NAPS:0;
 // baskets wear out, but not the ones in the storage jar. broke: which ones just did
 s.relics.filter(id=>BASKET.includes(id)).forEach(id=>{s.life[id]=(s.life[id]||LASTS)-1;if(s.life[id]<1){delete s.life[id];shatter(s,id);s.broke.push(id)}});
 // Prometheus' Torch: the eagle comes back for another one. Never a cursed relic, those would be glad of the rest
 const last=s.asleep;s.asleep=null;if(has(s,'torch')){const o=s.relics.filter(id=>!cursed(id)),q=o.length>1?o.filter(id=>id!==last):o;if(q.length)s.asleep=q[rnd(s,'fate',q.length)]}
 // Lethe: one relic forgets itself, another one than last time. Never a cursed one
 {const was=s.faded;s.faded=null;if(s.river>4&&(HARD.fade==='all'||HARD.fade==='first'&&!same||HARD.fade==='second'&&!same&&s.debt%2===0||HARD.fade==='late'&&same&&s.round===rounds(s))){const o=s.relics.filter(id=>!cursed(id)&&id!==s.asleep),q=o.length>1?o.filter(id=>id!==was):o;if(q.length>1||q.length&&s.relics.length>1)s.faded=q[rnd(s,'deal',q.length)]}}}
const donChance=s=>DOOM*(1+has(s,'necro'))*(foe(s)==='hades'?3:1)*(s.pact==='loan'?3:s.pact==='storm'?2:1)*(s.river>3?HARD.fire:1);
// remove a single-use relic (or end Pandora's loan of it)
function shatter(s,id){const k=s.relics.indexOf(id);if(k>=0){s.relics.splice(k,1);crumble(s)}else s.pandora=null}
// call when a round's spins hit zero. 'round' | 'deadline'
// sea: what Poseidon added
function endRound(s){if(s.round<rounds(s)){s.round++;s.sea=s.god===5?Math.round(s.coins*.1):0;s.coins+=s.sea;newRound(s,true);kennel(s);s.spins=perRound(s);return 'round'}return 'deadline'}
// Hades' spin: no relics, no special tiles, for everything you hold. Any line doubles it. The board you had stays as it was
function doubleOrNothing(s){const g=[],o=odds(s,true);for(let x=0;x<5;x++)column(s,g,x,o,()=>draw(s,'hades'));const wins=find(s,g,true),win=wins.length>0,stake=s.coins,times=has(s,'drowned')?3:2,lost=win?0:s.god===6?Math.ceil(stake/2):stake;
 if(win)s.coins+=stake*(times-1);else{s.coins-=lost;s.lastWin=0}return{grid:g,wins,win,stake,lost,times}}

// ---------- deals ----------
// after debts 4, 7, 10 and 13 Hades offers you something for something. What he offers is drawn when you pay, so closing the game does not change it
const PACTS=['gold','teeth','slot','double','loan','bless','bite','more0','more1','more2','more3','more4','more5','more6','more7'],LURE=.15,dealOn=d=>d>3&&(d-4)%3===0;
const evils=s=>R.filter(a=>a[2]===8&&!hid(s,a[0])&&!holds(s,a[0])&&!s.shop.some(q=>q.id===a[0])).map(a=>a[0]);
// more0 to more7: one symbol lands 15% more often for the rest of the run. Each has a price of its own, in the order of ICONS: [what it says, whether you can pay it, paying it]
const TOLL=[[()=>'1 less spin per refill until you pay this debt',s=>perRound(s)>4,s=>{s.pact='tired';s.spins=Math.max(1,s.spins-1)}],
 [()=>'5 teeth',s=>s.teeth>4,s=>{s.teeth-=5}],
 [()=>'The Oracle gives you nothing for your next debt',()=>true,s=>{s.blind++}],
 [()=>'The shop is shut until you pay this debt',s=>!shutShop(s),s=>{const h=s.hold>=0&&s.shop[s.hold];s.pact='shut';s.kept=h&&h.id?{...h}:null;s.shop.forEach(q=>q.id=null)}],
 [s=>`This debt is 20% bigger: +${num(Math.round((debtOf(s)-(s.due||0))/(1+.1*(s.swell||0))*.2))}`,()=>true,s=>{s.swell=(s.swell||0)+2}],
 [s=>`Half your coins: ${num(Math.ceil(s.coins/2))}`,s=>s.coins>=debtOf(s)*.05,s=>{s.coins-=Math.ceil(s.coins/2)}],
 [()=>'Skulls come twice as often until you pay',()=>true,s=>{s.pact='storm'}],
 [s=>`Half your teeth: ${Math.ceil(s.teeth/2)}`,s=>s.teeth>3,s=>{s.teeth-=Math.ceil(s.teeth/2)}]];
const lured=id=>/^more\d$/.test(id)?+id[4]:-1,lureText=(s,i)=>`${Cap(MANY[i])} show up ${Math.round((Math.pow(1+LURE,s.lure[i])-1)*100)}% more often`;
// he knows what you are after: how many of your relics and shards are about this symbol
const lean=(s,i)=>s.relics.reduce((a,id)=>a+((HELPS[id]||[]).includes(i)?1:0),s.shards['i'+i]||0);
// never one that gives you next to nothing, or that you could not pay for
const fits=(s,id)=>{const some=s.coins>=debtOf(s)*.05,i=lured(id);if(i>=0)return i!==s.removed&&!barren(s,i)&&TOLL[i][1](s);return id==='gold'?some&&s.teeth>1:id==='bite'?some&&s.teeth>2:id==='slot'?s.slots<12&&evils(s).length>0:id==='double'?rounds(s)>2:true};
function tempt(s){const all=PACTS.filter(id=>fits(s,id));let o=all.filter(id=>!s.dealt.includes(id));if(!o.length){s.dealt=[];o=all}o=o.flatMap(id=>Array(lured(id)<0?2:1+Math.min(2,lean(s,lured(id)))).fill(id));const id=o[rnd(s,'deal',o.length)];s.bid={id};if(id==='slot'){const l=evils(s);s.bid.r=l[rnd(s,'deal',l.length)]}}
// [what you get, what it costs you], with the real numbers
function bidText(s){const b=s.bid,d=debtOf(s);if(!b)return null;const i=lured(b.id);if(i>=0)return[`${Cap(MANY[i])} show up 15% more often for this run`,TOLL[i][0](s)];return b.id==='gold'?[`Your coins doubled: +${num(s.coins)}`,`All ${s.teeth} of your teeth`]:b.id==='teeth'?['10 teeth',`This debt is 30% bigger: +${num(Math.round((d-(s.due||0))/(1+.1*(s.swell||0))*.3))}`]:b.id==='slot'?['One more relic slot for this run',`It comes with ${RELICS[b.r].n} in it. ${RELICS[b.r].t}`]:b.id==='double'?['Everything pays double until you pay this debt','Your spins refill one time less']:b.id==='loan'?[`Half of this debt in coins, right now: +${num(Math.round(d/2))}`,'Skulls come 3 times as often until you pay']:b.id==='bless'?['Every symbol is worth 50% more for this run','The Oracle gives you nothing for the next 2 debts']:[`Your teeth doubled: +${s.teeth}`,`All your coins: ${num(s.coins)}`]}
function shake(s){const b=s.bid;if(!b||s.dead)return null;s.bid=null;s.taken++;s.dealt.push(b.id);const i=lured(b.id);
 if(i>=0){TOLL[i][2](s);s.lure[i]++}else if(b.id==='gold'){s.coins*=2;s.teeth=0}else if(b.id==='teeth'){s.teeth+=10;s.swell=(s.swell||0)+3}else if(b.id==='slot'){s.slots++;s.relics.push(b.r);gain(s,RELICS[b.r])}else if(b.id==='double')s.pact='double';else if(b.id==='loan'){s.coins+=Math.round(debtOf(s)/2);s.pact='loan'}else if(b.id==='bless'){s.bless++;s.blind=2}else{s.teeth*=2;s.coins=0}return b}
function refuse(s){const b=s.bid;if(!b)return null;s.bid=null;s.refused++;s.dealt.push(b.id);return b}
// say no to all four and he wants one last bet when you have paid everything: a spin each, no relics, no shards. The bigger one wins, and a draw goes again
const defied=s=>!s.taken&&s.refused>3,plainly=(s,g)=>find(s,g,true).reduce((a,w)=>a+Math.round(PAY[w.icon]*shape(w)),0);
function duel(s){if(s.duel)return s.duel;const turns=[],o=odds({...s,removed:-1},true),go=()=>{const g=[];for(let x=0;x<5;x++)column(s,g,x,o,()=>draw(s,'hades'));return{grid:g,wins:find(s,g,true),sum:plainly(s,g)}};for(;;){const his=go(),yours=go();turns.push({his,yours});if(his.sum!==yours.sum)return s.duel={turns,win:yours.sum>his.sum}}}
// the daily run: the same seed and the same god for everybody, every relic open
function daily(day){const o=sow('Elysium or Bust '+day);return{seed:STREAMS.slice(0,8).map(k=>LETTERS[(o[k]>>>9)%32]).join(''),god:(o.deal>>>7)%8,key:true,locked:[],daily:day}}

function teethFor(s){const end=s.round>=rounds(s),early=!(end&&s.spins===0),untouched=s.round===1&&s.spins>=perRound(s)&&s.roundWin===0;
 const mult=!early?1:untouched?4:end?1:s.round===1?3:2;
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
function mend(s){const n=newState(),old={...s};for(const k in n.rng)if(s.rng&&s.rng[k]===undefined)s.rng[k]=n.rng[k];for(const k in n)if(s[k]===undefined)s[k]=n[k];if(old.brew===undefined&&holds(s,'krater'))s.brew=PUDDLE*(s.puddle||0)+(s.vased?VINTAGE:0);if(!old.foe){s.calm=s.debt;s.foe=null;send(s)}if(old.v>=2)return s;s.v=2;s.typed=false;s.open=false;
 s.edge=.3*(old.notch||0);s.coins+=(old.rings||[]).reduce((a,q)=>a+q.v,0);s.keep=s.offer?1:0;s.queue=[];const wait=old.shards?Math.max(0,(old.owed||0)-(s.offer?1:0)):s.debt;for(let j=0;j<wait;j++)owe(s);
 s.grid.forEach(c=>c.s={echo:'repeat',gold:'golden'}[c.s]||c.s);['rings','owed','refreshed','notch'].forEach(k=>delete s[k]);return s}
// Tantalus' Branch: not before your last spin is gone
const canPay=s=>!s.dead&&s.coins>=debtOf(s)&&!(has(s,'branch')&&teethFor(s).early);
function pay(s){const d=debtOf(s);if(!canPay(s))return null;const t=teethFor(s);
 const left=Math.max(0,rounds(s)-s.round),beat=foe(s),unused=s.spins+left*perRound(s),carry=t.early?Math.min(unused,2+2*has(s,'lantern')):0;
 const back=(s.chest||0)*(1+has(s,'chest')),two=has(s,'scroll'),sea=has(s,'bottle'),early=[.2,.3,.4][left]; // Notched Sword: more for every refill you did not need
 const spoils=beat?lootOf(s):0;s.coins+=back-d;s.chest=0;s.teeth+=t.teeth+spoils;s.debt++;if(beat)send(s);s.charm=foe(s)==='sirens'?star(s):-1;s.haggled=false;s.grapes=0;s.round=1;s.due=s.next||0;s.next=s.swell=s.pushes=s.best=s.lastWin=0;s.pact=null;if(owns(s,'notch'))s.edge+=early;newRound(s);kennel(s);stock(s);s.spins=perRound(s)+carry;const blind=s.blind>0;if(blind)s.blind--;else owe(s,3+two,1+two);post(s);
 // Dionysus: on the machine, or in the jar if that is full, or teeth if that is full too
 let gift=null;if(s.god===1&&s.debt%3===0){const id=oneOf(s,'fate',R.filter(a=>a[2]!==8&&!INSTANT.has(a[0])&&!holds(s,a[0])&&!s.shop.some(q=>q.id===a[0])));if(id&&s.relics.length<s.slots){s.relics.push(id);gain(s,RELICS[id]);gift={id,to:'rack'}}else if(id&&canStow(s,id)){s.spare.push(id);gift={id,to:'jar'}}else{s.teeth+=2;gift={id:null,to:'teeth'}}}
 // Message in a Bottle: 2 teeth, 3 spins, or a fifth of the next debt
 let washed=null;if(sea){const k=['teeth','spins','coins'][rnd(s,'fate',3)],n=k==='teeth'?2*sea:k==='spins'?3*sea:Math.round(debtOf(s)*.2)*sea;s[k]+=n;washed={k,n}}
 if(dealOn(s.debt)&&(s.debt!==DEBTS.length||s.endless))tempt(s);
 return {paid:d,blind,teeth:t.teeth,spoils,beat,left,gift,carry,back,washed,escaped:s.debt===DEBTS.length&&!s.endless}}
function miss(s){const k=s.relics.indexOf('phoenix');if(k>=0){s.relics.splice(k,1);crumble(s);s.round=1;newRound(s);kennel(s);stock(s);s.spins=perRound(s);return 'phoenix'}s.dead=true;return 'dead'}

// What there is to unlock. The book is kept between runs: n is how far you are with each goal, wins how often every symbol won in all your runs together.
// Wins and not coins: coins grow so fast that one good run would open everything
// [id, how much it takes, what to do, the relics it opens, does it add up over your runs]
const GOALS=[['debts3',5,'Pay 5 debts in one run',['dice','find','cadmus']],
 ['debts5',7,'Pay 7 debts in one run',['spill','vase','necklace']],
 ['debts7',9,'Pay 9 debts in one run',['hammer','cloud','antik']],
 ['debts8',11,'Pay 11 debts in one run',['star','chisel']],
 ['won',1,'Reach Elysium',['key']],
 ['swift',15,'Pay 15 debts with 2 refills left',['notch','wreath'],1],
 ['close',1,'Miss a debt by less than a tenth',['pome','ledger','bottle','chest']],
 ['dry',5,'5 dead spins in a row',['steam','ixion']],
 ['five',20,'20 wins in one spin',['thyrsus','hind','web']],
 ['three',5,'Own 5 relics from one god',['mask','ostrakon']],
 ['full',12,'Own 12 relics at once',['mirror','hydra']],
 ['fed',20,'Feed Hades 20 relics',['beetle'],1],
 ['shards',60,'Take 60 shards from the Oracle',['scroll','nepenthe'],1],
 ['marks',500,'Win with 500 special tiles',['siren','fleece','pliers','forge'],1],
 ['doubled',8,'Win 8 doubles or nothing',['necro'],1],
 ['nothing',4,'Lose 4 doubles or nothing',['medusa'],1],
 ['curse',20,'Pay 20 debts with a cursed relic on the machine',['midas','torch','branch'],1],
 ['curses',3,'Own 3 cursed relics at once',['pandora','horn']],
 ['forks',40,'Win with forks 40 times',['shackles','whip'],1],
 ['forks2',120,'Win with forks 120 times',['asphodel','miasma'],1]];
// wins it takes, symbol by symbol: its Tribute relic, its Repeat relic, its Golden relic. Rare symbols win less often, so they need fewer
const EARN=[[400,1000,2000],[400,1000,2000],[150,400,800],[150,400,800],[60,180,400],[60,180,400],[60,180,400],[20,80,250]];
const newBook=()=>({v:2,n:{},wins:Array(8).fill(0)}),
 // a book from before the goals got harder keeps what still means the same
 openBook=b=>{const o=newBook();if(!b)return o;const n={...b.n};if(b.v!==2)['full','swift','doubled','nothing','curse','close'].forEach(k=>delete n[k]);return{...o,n,wins:o.wins.map((_,i)=>+(b.wins||[])[i]||0)}};
// how to get a relic: {text, have, need}, null for the ones everybody starts with
const PATH={};GOALS.forEach(g=>g[3].forEach(id=>PATH[id]={need:g[1],text:g[2],of:b=>b.n[g[0]]||0}));
EARN.forEach((l,i)=>[TITHE,REPEAT,GOLDEN].forEach((q,j)=>PATH[q[i]]={need:l[j],text:`Win with ${MANY[i]} ${num(l[j])} times`,of:b=>b.wins[i]}));
const path=(b,id)=>PATH[id]?{text:PATH[id].text,need:PATH[id].need,have:Math.min(PATH[id].need,Math.floor(PATH[id].of(b)))}:null,isOpen=(b,id)=>!PATH[id]||PATH[id].of(b)>=PATH[id].need,lockedIn=b=>R.map(a=>a[0]).filter(id=>!isOpen(b,id));
// the gods you can start with: three from the beginning, four once you have owned 3 of their relics at the same time, Hades once you have beaten him
const godOpen=(b,g)=>g<3||(g===7?(b.n.won||0)>0:(b.n['god'+g]||0)>2),godPath=g=>g<3?'':g===7?'Reach Elysium':`Own 3 relics from ${GODS[g].n} at once`;
// something happened: write it down. Gives back what that unlocked. A typed code teaches nothing
function learn(b,s,what,x){const was={r:lockedIn(b),g:[3,4,5,6,7].filter(g=>!godOpen(b,g))},top=(k,v)=>{if(v>(b.n[k]||0))b.n[k]=v},add=(k,v)=>{if(v)b.n[k]=(b.n[k]||0)+v};if(s.typed)return{relics:[],gods:[]};
 const c=Array(11).fill(0);s.relics.forEach(id=>c[RELICS[id].g]++);top('three',Math.max(...c.slice(0,8)));top('curses',c[8]);[3,4,5,6].forEach(g=>top('god'+g,c[g]));top('full',s.relics.length);
 ['debts3','debts5','debts7','debts8'].forEach(k=>top(k,s.debt));
 if(what==='spin'&&x){if(x.doom)add(x.doom.win?'doubled':'nothing',1);else{let n=0,f=0,m=0;x.steps.forEach(t=>t.wins.forEach(w=>{n++;if(w.icon===7)f++;if(!w.go)b.wins[w.icon]++;if(!w.go)m+=w.c.filter(k=>t.grid[k].s).length}));top('five',n);top('dry',s.cold||0);add('forks',f);add('forks2',f);add('marks',m)}}
 if(what==='pay'&&x){if(x.left>1)add('swift',1);if(c[8])add('curse',1);if(x.escaped){top('won',1);top('river',(s.river||0)+1);if(s.god>=0)top('win'+s.god,(s.river||0)+1)}}
 if(what==='miss'&&s.coins>=debtOf(s)*.9)top('close',1);if(what==='feed')add('fed',1);if(what==='shard')add('shards',1);
 return{relics:was.r.filter(id=>isOpen(b,id)),gods:was.g.filter(g=>godOpen(b,g))}}

// the symbol that made you the most coins this run
const star=s=>{let b=-1;(s.made||[]).forEach((v,i)=>{if(v>0&&(b<0||v>s.made[b]))b=i});return b};
const api={HARD,LURE,lured,lureText,lootOf,FUSE,FUSED,RIVERS,PACTS,BLESS,forgeable,canFuse,fuse,dealOn,fits,tempt,bidText,shake,refuse,defied,duel,daily,FOES,PATRON,BOUNTY,DOOM,SAFE,GOALS,EARN,NAPS,foe,foeName,foeText,foeOn,whenFoe,awayPrice,canAway,sendAway,rounds,muted,lull,dogAt,shutShop,canHold,hold,canFeed,newBook,openBook,path,isOpen,lockedIn,godOpen,godPath,learn,BASKET,REPEAT,GOLDEN,TITHE,GROW,SHARE,LASTS,HELPS,INSTANT,SPARES,CARVE,WHEEL,ENGINE,CRUMB,PUDDLE,BREW,VINTAGE,STARRY,OFTEN,GILD,PAID,newSeed,cleanSeed,odds,filler,common,richest,goesOff,lineBoost,teethUp,canStow,stow,bring,swap,holds,tossPrice,canToss,toss,starSymbol:star,WEIGHT,BOOST,R,MINO,CHARGE,SEEDS,LUCKY,CUFFS,BLOOM,cuffs,price,restock,canBet,bet,seeds,canEat,eat,canPush,pushOn,openChest,canPay,owns,most,SHARDS,shardText,shardName,shardGain,shardNews,mend,luckOf,payOf,shapeOf,deal,take,lines,shape,shapeBoost,iconBoost,SIGILS,EMBER,cursed,reflected,evil,evilText,barren,rockPay,canFreeze,freeze,canCut,cuttable,cut,PEARL,HEADS,drumBeat,canHunt,hunt,moonLit,canLook,secondLook,ICONS,PAY,DEBTS,GODS,RELICS,newState,stock,spin,buy,feed,refresh,buySlot,slotPrice,endRound,doubleOrNothing,donChance,teethFor,pay,miss,debtOf,perRound,find,has};
if(typeof module!=='undefined')module.exports=api;else root.L=api;
})(this);
