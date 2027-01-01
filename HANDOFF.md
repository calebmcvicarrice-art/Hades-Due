# Elysium or Bust: handoff

Called Hades' Due until 1 January 2027. The user picked the new name; the folder and the GitHub repo still have the old one.

Phone game, played sideways. Roguelike slot machine in the style of CloverPit (original art and names, not a copy). Goal: an Android APK. Fake in-game currency only. The new look lives on branch `claude/retro-look`; `main` has the original.

## How the user likes to work
- Short, casual, phone-friendly replies; swearing is welcome. Check in about every 2 minutes during long builds, with pictures.
- Refine ideas before building big changes. Relics are reviewed god by god: a short table of what each does and what object it is, your recommendations, then build once they agree.
- Ask before deleting anything. They have free rein on for the look (Blender or whatever is needed).
- Picky about models, and right to be: smooth not blocky, realistic shapes, nothing floating, no fused fingers or webbing (fingers have joints, thumbs are normal sized and properly attached), footwear that looks like footwear, and nothing that looks like clay.
- Total game size must stay at 750 MB or below (raised from 730 on 1 January 2027), and it has to run on their phone. That is the full PC version. What goes on the phone is the phone copy: 122 MB, 94 MB as an APK.

## Setting and look
- First person in a grimy underworld cell, 3D. Greek black-and-orange pottery style for painted things. Dark stone and dirt floor, Greek torches, no hanging lamp.
- Hades sits at an open stone window you walk up to, one arm resting on the ledge. (It had rusty bars until 2026-12-30: the user had them taken out so his arm can move properly. `bars.js` is still in `models`, unused.) Behind him there is no wall, only darkness with low green flames and Cerberus: three snarling heads that blink and shift. Menacing (the user picked these from a list on 2026-12-30): dead grey skin split by glowing green cracks, eyes that are nothing but fire, his face mostly in shadow, his head turning to follow you, and leaning further over the ledge the more debts you have paid.
- To pay, he lifts the hand that rests on the ledge, turns it palm up and you drop the cash in. It is his right arm, on the player's left, and it must always be joined to his shoulder: the user hated the old one, which slid out from behind his back. (He used to slam that fist when double or nothing was forced. Since 2027-01-01 the reels show that themselves.)
- Missed final deadline: he grabs your throat and chokes you, the screen goes black, "Welcome to Tartarus".
- Fingers tap when you are about to fail, faster the further short you are.
- Each reel symbol is coloured for its god. The machine has curved drums and a thick bronze casing (the first, flat one "looked like a bad Unity asset").
- 720 lines, chosen by the user. Real materials with reflections and shadows, plus a little grain and dithering.

## Rules
- 5 wide x 4 tall reels, CloverPit-like patterns. 8 symbols, common to rare: Hermes boots, grapes, owl, bow, helmet, trident, lightning, Hades fork. **The fork must always stay the rarest symbol.**
- 3 in a row pays 50/50/75/75/100/100/150/500. 4 pays 3x, 5 pays 10x. **Two forks in a row also win**, for half (since 2027-01-01, `len:2` in `patterns()`; `find()` skips those for every other symbol). Three forks came once in about 1,400 spins and a run is about 127 spins, so most fork relics never did anything. Now two or more line up about once in 23 spins, without making forks any more common. 2x2 block 2x, V 7x, full board 100x. Diagonals count in both directions and the V counts both ways up.
- The LINES page (`openLines()` in `game.js`) shows every shape, where it can sit and what it pays with the player's relics. It reads `lines`, `shape`, `shapeBoost` and `iconBoost` from `logic.js`, the same ones the payouts use, so a new shape only needs `patterns()`, `shape()` and a name in `SHAPES`.
- **How a win is shown (the user asked for this on 2026-12-31):** every winning line first adds its plain amount, symbol times shape with the player's shards (`base` on each win in `score()`). When all lines of the spin have been shown, everything that multiplies lands at once as one number: total paid divided by the plain sum. Tribute coins come after it, they are never multiplied.
  - `slam()` in `game.js` does the finish. Seven levels start at x1, 2, 4, 8, 20, 60 and 200 (`HOT`), each with its own colour (`BLAZE`), a longer climb, more shake, beams, sparks, coins and noise. No multiplier, no finish. Below x1 (Sisyphus' Rock) it is a dull grey number without a party.
  - Bots saw a middle multiplier of about 1 in debts 1 to 3, 3 in debts 4 to 6, 9 in 7 to 9 and 36 or more after that, so the top levels are common late in a run. At the slowest speed the biggest one takes about 3 seconds.
- **Shards**: every paid debt, the Oracle in the corner lays out three painted pot shards and you keep one for the whole run. They add up. A symbol shard adds coins to what that symbol is worth (25/25/75/75/200/200/450/3000, common to rare). A line shard adds to what that line pays: sideways, up and down and diagonals +1x, 2x2 blocks +3x, V shapes +21x. All in `SHARDS` in `logic.js`.
  - `deal()` picks three different ones: 47% symbols, 40% lines, 13% luck, never a symbol that is cut or cursed. Shards you have not picked yet wait for you (`owe()`), and runs saved before she existed get theirs from `mend()`.
- **Luck** (shown under the spins): each point turns one tile per spin into a copy of the tile next to it, never one that is already part of a win. The only source is a luck shard. The player sees the tiles flip (`luckTurn()`), nothing is hidden.
- Each debt: 3 sets of 8 spins. Between you and the user a set is a "round" and a debt is a "match". Those two words are internal only: do not put them in player-facing text.
- Must pay before the last deadline. At most 2 unused spins carry over.
- Debts: 1000, 2000, 4500, 11000, 35000, 110000, 400000, then 1.5, 6, 22, 76, 250 and 800 million, 2.2 billion and 6 billion (`DEBTS` in `logic.js`). Raised from debt 7 on, on 2027-01-01, because starting with a god made good play about twice as likely to reach Elysium.
- The aim is that someone playing well reaches Elysium about once in 20 runs. Simulated on the real rules with twists, gods and unlocks, 2,000 runs each (give or take 1%): nobody 3.4%, Hermes 5.8, Dionysus 9.3, Athena 4.8, Artemis 6.3, Ares 6.7, Poseidon 5.9, Zeus 4.2, Hades 7.4, about 6% on average. A new player with only the first 60 relics and no god: 4.7%. The middle run pays 8 or 9 debts, and 0.4 to 6% of runs end in the first three. Dionysus is the strongest start.
- Clear debt 15: released to Elysium, then endless mode.
- Teeth buy relics. Base 2 per payment; 4x if paid before the first spin, then 3x, 2x.
- **Double or nothing** (redone on 2027-01-01, the user wanted it to feel like CloverPit's 666): from debt 3 on, every spin has a 1.5% chance (`DOOM`) while you hold coins. Twice that with the Scroll of the Dead, three times on debt 15. It takes that spin, and everything you hold is at stake. One spin without relics: any line doubles it, no line loses all. About 63% win. Coins already paid and coins in the Sunken Chest are safe. Caduceus blocks it 75% of the time, breaks, and the spin goes on as normal. It comes up about twice a run.
  - `L.spin()` gives back `{doom:{grid,wins,win,stake,lost}}` instead of a normal result. `skulls()`, `doom()` and `saved()` in `game.js` show it: three burning skulls land in a row, the torches die, the coins fly into the mouth, one slow spin. Now and then a skull rolls past for nothing (`pass` in `roll()`), that is only for looks.
  - The skull is `s9` in `sprites.js`, made by `tools/skull.py` from the measurements in Gray's Anatomy (plates 188 and 190). The user hated the first one, which had horns and peg teeth: **copy the real thing first, then dress it up**.
- **Twists**: debts 3, 6, 9 and 12 each send somebody (`FOES`), debt 15 is Hades. The first is always Charon, the Furies or Thanatos, the gentle ones. You see who comes next, 5 teeth swaps an upcoming one, and beating one gives 3 extra teeth. `foe(s)` is who is on you right now, or ''.
  - Charon: 2 sets of 12 spins. Furies: a dead spin makes the debt 2% bigger. Thanatos: shop shut. Sphinx: one kind of line pays nothing. Cerberus: lies on the first or last column and changes sides when the spins refill. Sirens: the best symbol pays half. Hypnos: relics sleep for the first 3 spins after every refill.
  - Sets per debt are `L.rounds(s)`, never a plain 3.
  - The pictures are black-figure vase paintings drawn in code by `tools/vase.js` (`foe_*` in `sprites.js`). Cerberus on the reels is `dog`, from `tools/beasts.py`.
- **Starting gods** (`PATRON`): a relic from that god, a perk, and 2 teeth instead of 4. The user's rule: a perk must never do what a relic already does.
  - Hermes: the first restock of each debt costs 1 tooth. Dionysus: a free relic every 3rd debt. Athena: save one pillar from restocking. Artemis: 5 wins with a named symbol give 2 teeth. Ares: twists every 2nd debt, for 4 teeth. Poseidon: coins you hold grow 10% at every refill. Zeus: a lost double or nothing takes only half. Hades: starts with a cursed relic and takes cursed ones back.
  - Hermes, Dionysus and Athena are open. Artemis, Ares, Poseidon and Zeus open once you own 3 of their relics at the same time, Hades once you reach Elysium.
- **Deals** (`PACTS`, all five features below were built on 2027-01-01): after debts 4, 7, 10 and 13 Hades holds out his hand. One thing for one price, shake or say no. No timer, the exact cost is shown, and he never takes a relic (user's rules). Coins doubled for all teeth. 10 teeth for this debt 30% bigger (that debt only, the user changed it). One more slot for good, with a random cursed relic in it. Everything pays double until you pay, for one refill less. Half this debt in coins, for three times the skulls until you pay. Every symbol +50% for good, for no Oracle on the next 2 debts. Teeth doubled for all coins (the user's idea).
  - **Eight symbol deals** (`more0` to `more7`, asked for on 2027-01-01): one symbol lands exactly 15% more often for the rest of the run (`LURE`, worked out in `odds()` after everything else, the other symbols make room, double or nothing stays plain). Each has its own price (`TOLL`): Boots 1 less spin per refill until you pay, Grapes 5 teeth, Owls no Oracle for the next debt, Bows the shop shut until you pay, Helmets this debt 20% bigger, Tridents half your coins, Bolts skulls twice as often until you pay, Forks half your teeth. About 4 offers in 10 are one of these, and he leans towards the symbol you have relics and shards for (`lean()`). `s.lure` counts them. Tap a symbol on the reels to be reminded.
  - Simulated, 2,000 to 5,000 runs each: good play wins 7.6% with them and 7.6% without. Taking only the one for the symbol you build: 10.5%, against 6.6% for saying no to everything. Taking one for a symbol you do not build is slightly bad, which is the choice.
  - `tempt()` lays one out as `s.bid`, `bidText()` says it, `shake()` and `refuse()`. In `game.js`: `bargain()`, then `onward()` goes on to the Oracle. An open deal is saved with the run.
- **The secret ending**: say no to every deal and pay debt 15, and he offers one spin each (`defied()`, `duel()`, a fair coin flip, draws go again). Win and you take his chair: `throne()` puts the camera on his side of the window, and a soul (`tools/forge.py`, `soul` and `soul_hood`) comes in by the door, walks to the machine and turns to look at you. Lose and it is the normal Elysium. Nothing in the game explains it, the help only hints.
- **Five rivers** (`RIVERS`, `HARD`): each time you reach Elysium the next one opens, and you get the rules of the ones before it too. Styx: debts 25% bigger. Acheron: somebody every second debt, anybody from the start, 2 fewer teeth for beating them. Cocytus: no teeth at the start, tip jar 1 dearer. Phlegethon: skulls half again as often, from debt 1. Lethe: you can't see who is coming, and on every second debt one relic forgets what it does until the refill (`s.faded`).
  - The user wants each one harder than the last and the fifth won about once in 50 runs. Simulated on 2027-01-01 with the final fused relics, 3,000 to 5,000 runs each: no river 6.8%, then 4.6, 3.5, 2.9, 2.3 and 1.8% (give or take .4 to .9).
- **Daily run** (`daily(day)`): everybody gets the same seed and god, every relic unlocked, one try a day, a streak, and a result you can copy. It has its own place to save (`hades-day`), so it never wipes a normal run. Like a typed seed it unlocks nothing and does not count for the best. No endless after it. No online list: that needs a server.
- **The anvil** (`FUSED`, `fuse()`): two exact relics, from two gods, and 10 teeth make one new relic. The user wants exactly these pairs, no other relic will do. Stormwalkers (Winged Sandal and Storm Jar): boots and bolts are the same symbol, mixed lines pay 70% of bolts (`MIXED`). Bottomless Krater (Spilled Wine and Painted Vase): 4 in a row adds 3% to every line and 5 in a row 10%, for the rest of the run (`brew`, `BREW`, `VINTAGE`). The user turned down two earlier versions: "whatever lasts until a refill" made no sense, and one that emptied when you pay was not worth two relics. Drowned King (Sunken Chest and Stolen Crown): +1.75x per fork on the board (`KING`) and a won double or nothing triples. Hippolyta's Belt (Silver Quiver and War Helm): more bows and helmets (`BELT`), and lines of 4 and 5 also pay the shorter lines in them. Eye of the Storm (Thunderclap and Whirlpool): sideways, up and down and diagonal in one spin pays 3x (`EYE`). A relic's card says what it fuses with when you own the other half, the Great Scroll always does. They are not in `R`, so they never turn up in the shop.
  - **How strong they may be (the user's rule, 2027-01-01):** a fused relic should win 2 to 3 points more runs than keeping its two relics, not much more, because fusing also frees a slot. Measured with a robot that starts with the two relics and fuses after 4 debts for the full 10 teeth, 6,000 runs each side: Krater +2.5, Stormwalkers +3.0, Drowned King +2.9, Belt +2.4, Eye of the Storm +2.2 (give or take 0.5 to 1). Make sure the robot never feeds a fused relic to Hades: an earlier one did, and its numbers were worthless.
- **Unlocks**: 60 relics are open at first. `GOALS` and `EARN` in `logic.js` say how the rest open. Most goals add up over all runs. `learn()` is called after everything that can count. What you have is kept as `hades-book`, and somebody who played before starts with what their best run had reached. Runs with a typed seed unlock nothing. There is no switch that opens everything, the user had it taken out on 2027-01-01. That day they also found unlocking far too easy (all the grape relics inside three debts), it should feel earned. It used to count coins, and coins grow so fast that one good run opened everything. Now a symbol's three relics count wins with that symbol (`EARN`, `wins` in the book), over all runs, and lines that go off again do not count. They never want lucky combinations for golden ones. Simulated careers: a strong player still has 32 of 66 locked after 5 runs and 16 after 10, golden ones come around run 20 to 35; a player who buys anything has 46, 34 and 21 locked after 5, 10 and 20. `openBook()` drops what the old goals counted differently.
- Symbols carry no modifiers until the matching power-up is bought.
- **Special tiles** are marks on a symbol that count when you win with it. They only show up once a relic that brings them is bought. A tile in two winning lines counts for both. How often, and which relic, is in `SIGILS`; one symbol's own relic adds `OFTEN`, `GILD` or `PAID` for that symbol.
  - Repeat (Nymph's Whisper, Siren's Voice, one relic per symbol): the line plays and pays again on the spot, once for each Repeat tile in it. The user found the old Echo (paid on the next spin) unrewarding.
  - Golden (Gold Dust, Golden Fleece, Midas' Finger, one relic per symbol): that symbol pays more for the rest of the run, `GROW` per tile. The line pays first, then the symbol goes up, so a Repeat pays more than the first go.
  - Carved (Mason's Chisel): every line pays 10% more for the rest of the run, per tile. The user wants it to cover all lines, not one kind.
  - Tribute (one relic per symbol): a share of the current debt in coins, `SHARE` per tile, never multiplied.
  - Tooth (Rotten Jaw, Iron Pliers): teeth.
  - Burning (Tinder Box, Hephaestus' Forge): +0.5x or +1x on everything until your spins refill.
  - The stronger four each bring half as many marks of their own, so none is a dud: Siren's Voice (echoes ring for 3 spins), Golden Fleece (gold pays 3x), Iron Pliers (2 teeth), Hephaestus' Forge (embers give +1x). All numbers are in `SIGILS` and `EMBER` in `logic.js`; waiting echoes are in `rings` on the run.
- Relics last the whole run and sit on the machine. 8 slots, up to 12. Unwanted ones can be fed to Hades for teeth.
- Shop: 5 of 8 god pillars at a time. **They restock only when a debt is paid** (or a Phoenix saves you), or for 2 teeth in the tip jar, once per set. The user asked for this on 2026-12-30. `stock()` does it, `newRound()` does not touch the pillars.
- Relics that recharge do so when the spins refill, three times per debt, not when the pillars restock. Player texts say "until your spins refill".
- God colours: Hermes golden yellow, Dionysus purple, Athena white, Artemis pale green, Ares blood red, Poseidon deep blue, Zeus electric yellow, Hades ghostly teal, cursed black-green with cracks.
- All 129 relics are defined in `logic.js`. The texts of the 31 that belong to one symbol are written by code from `ONE`, `MANY` and the numbers, so text and rule can't drift apart.

Choices made by Claude, not yet confirmed: start with 4 teeth, relic prices 2 to 5, slot prices rising, any one pattern wins double or nothing, and the twist and unlock numbers that are not listed above.

## Relics agreed with the user
All 129 are built and in the game: the first 58 below, then the 20 from 2026-12-31, then the 47 from 2027-01-01, then 4 more for forks (Shackles, Whip, Asphodel, Miasma). The user has not judged the look of those last 4 yet.
- **Boosters** ("shows up more") are tuned so each is worth about 2 to 3 extra paid debts when you start with it (`BOOST` in logic.js). Evened out on 2027-01-01: boots and grapes were far ahead of bows, tridents and helmets.
- **Hermes**: Caduceus has a 75% chance to block a forced double or nothing, and is destroyed when it does.
- **Dionysus**: Wine Cup's growth resets when a debt is paid.
- **Athena**: Owl Eyes respins a column you pick. Aegis makes one dead spin free. Both recharge when the spins refill.
- **Artemis**: Stag Antlers doubles straight lines of 4 or 5. Hunter's Mark lets you pick a symbol that pays 2x until the spins refill. Full Moon fills a quarter per spin and glows before its 3x spin.
- **Ares**: War Drum shows its next multiplier and beats faster with the streak.
- **Poseidon**: the Pearl grows on dead spins and drops a tooth every 6th. Kraken Arm costs 5 and slaps a copy of one column over its neighbour.
- **Zeus**: Eagle allows one stand-in bolt per pattern, King's Wrath needs 2 bolts, Chain Lightning adds 50% per extra pattern, Thunderclap costs 2 and shows the strike.
- **Hades**: Black Candle burns one whole column into forks on 8% of spins. Cerberus Collar gives +1 spin for each of the first 3 forks per refill of the spins, one collar lights per head. Stolen Crown adds +1.5x per fork on the board and takes the crown off Hades' head. Charon's Coin costs 4.
- **Cursed** (the first ten): they cannot be fed to Hades, so each one costs a slot for good. The player always sees what a curse is doing (card, greyed or stone symbols, a line on the relic).
  - Midas' Finger: 2 Golden tiles a spin, 1 less tooth per payment. The user agreed to 1 tile; it was too weak in the runs, so it became 2.
  - Medusa's Head: once per refill of the spins, turn a column you pick to stone. It stays until the next refill and nothing can move it.
  - Pandora's Box: a random god relic's power and a random curse (1 less spin, one symbol pays nothing, or dead spins cost 5% of your coins). Rolled once when you buy it and **never changes after that** (the user's rule, 2026-12-30). The gift is never one that would do nothing. `openBox()`.
  - Sisyphus' Rock: spins pay 0.5x, 1x, 1.5x and so on, back to the start at every refill of the spins. The boulder on the model climbs with it.
  - Icarus Wing and Phoenix Ash: rules as before.
  - Narcissus Mirror: a second copy of the relic before it. Works on every god relic, never on a cursed one, and shows the copied relic in its glass.
  - Achilles' Heel: 4x pay, one symbol pays nothing (never one the Scissors cut).
  - Ariadne's Thread: rows and diagonals wrap round the sides.
  - Fates' Scissors: cut one common symbol you pick, for good.

### The 20 from 2026-12-31
The user wanted variety, relics that also suit a build around one symbol, nothing you have to tap in time, no copies of what is there, and curses that are not too harsh.
- **Hermes**: Loaded Dice (bet your last win, 60% to double it, once per refill). Merchant's Scale (relics cost 1 less tooth, never under 1).
- **Dionysus**: Theatre Mask (one tile a spin becomes the symbol you have most of). Thyrsus (every other spin a vine stretches a line of 3 into 4).
- **Athena**: Wisdom Scroll (keep 2 shards per debt). Arachne's Web (after a win 2 of its tiles stay for the next spin, once per spin).
- **Artemis**: Hunting Snare (each dead spin in a row adds +1x to the next win, up to 10). Golden Hind (now and then a spin is free and pays 2x while she runs across, nothing to tap).
- **Ares**: War Hammer (winning tiles are smashed and new ones drop in, 6 drops at most). Notched Sword (+20% for each debt paid while you own it, +30% paid with one refill left, +40% with two left).
- **Poseidon**: Sunken Chest (keeps a quarter of every win and gives it back doubled when the debt is paid; at the deadline it opens undoubled if that saves you). Message in a Bottle (each paid debt washes up 2 teeth, 3 spins or 20% of the next debt).
- **Zeus**: Storm Cloud (every 15 bolts seen, a whole row turns into the symbol you have most of). Laurel Wreath (beat your best win on this debt and it pays 3x).
- **Hades**: Pomegranate (a seed is +3 spins and +10% on this debt, six seeds). Hades' Ledger (once per debt, push half onto the next plus 25%).
- **Cursed**: Minotaur's Horn (he walks one tile a spin, his tile never wins, wins right beside him pay 4x). Tantalus' Branch (3x, but no paying before the last spin). Prometheus' Torch (3x, and at every refill the eagle puts one relic to sleep until the next one, never a cursed one). Hydra's Head (feed a relic and two random ones grow back, once per refill; everything costs 1 more tooth).
- **Titan's Shackles, Furies' Whip, Asphodel, Miasma** (forks, 2027-01-01). Shackles chain the first 2 forks that land. Miasma chains 1, and each chained fork that wins again has a 10% chance (`SPREAD`) to turn the closest tile into a chained fork. **A chained fork is let go if the next spin doesn't win with it, and forks held over never win by themselves: the line needs at least one new fork** (`n:1` on a tile in `find()`). The user asked for both rules, without them chains won until the spins refilled and 9 runs in 10 reached Elysium. A let go fork is not chained again on the same spin, a second look never lets go, and a refill or a paid debt clears them all. The same goes for forks caught in Arachne's Web, which had the same hole once two forks could win. The Whip turns a tile next to a fork into one 25% of the time (`LASH`), Asphodel turns a winning tile into a fork for the next spin on every 2nd winning spin (`BLOOM`). The drawing is all in `game.js` under "forks that stay".
- **Web with Hammer**: the web takes its 2 tiles from the best win first, the hammer smashes the rest, and webbed tiles hold still through the falls and the next spin.
- What changes tiles before anything is counted is in `pre` on the result of `spin()`, in the order you see it: storm, mask, luck, vines. `PRE` in `game.js` plays each kind. `L.price()`, `L.restock()` and `L.canPay()` are the only right way to ask what something costs or whether paying is allowed.
- Out of spins and short, but a seed, the ledger or the dice could still save you: `stuck()` holds the deadline until the player uses one or taps DONE. Their buttons are `push`, `seed` and `dice` in `index.html`.

### The 47 from 2027-01-01
The user wanted relics like CloverPit's charms, and more that raise what winning lines are worth.

**Cards are short, the Great Scroll is deep (the user's rule, 2027-01-01).** `t` is what every card says: one plain idea, about 60 characters at most, never complicated. Say "for this run", never "for good": they find that weird. `d` is what the Great Scroll says, with the exact numbers (`DEEP` in `logic.js`; what comes in families gets its numbers from the rules). A new relic needs both, and `DEEP` has to change with the rule.
- **One per symbol, four kinds** (`BASKET`, `REPEAT`, `GOLDEN`, `TITHE`, in symbol order): baskets make that symbol's lines go off twice and wear out after 9 refills of the spins (Messenger's Bag is the boots one and goes off 3 times), the other three bring that symbol's Repeat, Golden or Tribute tiles.
- **For lines**: Mason's Chisel (Carved tiles). Spilled Wine (4 or more in a row makes every line pay +20% until the spins refill). Painted Vase (5 in a row doubles every line until the spins refill). Tooth Necklace (more for the teeth you hold). First Blood (every line goes off twice on the first spin after a refill). Scroll of the Dead (cursed: lines pay 3x, Hades forces double or nothing twice as often). Ixion's Wheel (2 dead spins in a row make every line pay more for good).
- **For everything or for symbols**: Pythagoras' Star (+1x, and +0.1x for good after any spin with 5 or more wins; the user agreed to +1x of growth, which won 7 runs in 10, and +0.25x was still in nearly every top combo). Hero's Steam Engine (2 dead spins in a row make every symbol worth more for good). Dung Beetle (feed Hades a relic, or let one break, and every symbol is worth 25% more for good). Ostrakon (your most common symbol shows up even more). Antikythera Machine (35% of spins, every line goes off twice). Nepenthe (a spin with just one win turns it into your best-paying symbol, never forks).
- **Used up at once, no slot**: Lucky Find (30% of the debt in coins) and Cadmus' Teeth. They are in `INSTANT`.
- **Key to the Underworld** makes forks as common as owls. The only exception to forks being the rarest. It is rare in the shop and only turns up once the player has reached Elysium (`hades-won`).
- `find()` returns lines, `score()` works out what they pay: `base`, `go` (how often a line goes off), `goes` (what each go paid, because Golden tiles raise the next one) and `trib`.

### Storage, seeds and the shop
- The clay jar beside the machine holds 3 spare relics that do nothing until you swap them in. Never cursed ones. `stow` rules are in `logic.js`, `showStore()` and `pickSwap()` in `game.js`.
- Every run has a seed, shown in the settings and at the end. Reels, shop, shards and the rest each draw from their own stream (`draw(s,'reel')`), and where each one is up to is saved with the run, as soon as a spin starts, so closing the game can't change a result. A typed seed does not count for the best run and unlocks nothing. The same seed only gives the same run with the same god and the same relics unlocked. **Never use `Math.random()` for a rule**, only for looks.
- The pillars lean towards gods you already have relics from. Hades is picked two thirds as often as the other gods (`SHY`, the user asked for it on 2027-01-01): with none of his relics owned he is in 34% of shops, the others in about 45%. Restocks can be bought again, for more teeth each time. The Oracle swaps her shards for 5 teeth.

## Getting around
There are no menu buttons for places. You drag to look and tap a thing to walk to it; BACK or tapping away returns you to the machine.
- The user asked on 2026-12-31 to stand closer to the slot, but not so close that it fills the screen. At `VIEWS.machine` the YOU OWE sign, the mouth, both relic racks and some of the room must stay in view on a phone.
- In `game.js`: `VIEWS` is where you stand at each place, `HOME` where you look from, `PLACES` the invisible boxes you tap, `TAGS` the names that float over them, `visit()` walks there.
- Tapping a relic beside the machine leans in and opens its card (`lean`). There is no relics page any more.
- The marble slab on the floor opens the LINES page. The padlock on the rack (`bolt`) sells the next relic slot.
- The Oracle: `ORA` is her spot, `layOut()` puts the shards down, `choose()` lifts one, `takeShard()` keeps it.
- The Great Scroll: a marble stand by the door (`DESK`), `openScroll()`. It lists every relic with a picture, by god, with a filter for what you own and for each symbol (`HELPS` in `logic.js`). Locked relics are dark shapes with how to open them and how far you are.
- The anvil: `ANV`, behind you by the door. `openForge()` is the list, `smith()` the show: the hammer lifts by itself, hits three times, and the new relic comes up to you the way a shop relic does (`stage` is number 5 in `stands`). Sparks are one instanced mesh (`strike()`, `forging()`).
- Buying: tapping a pillar does not buy. The relic comes off it and turns slowly in front of you with its name, what it does, the price and a Purchase button beside it (`holding()`, `HOLD`, `veil`). The user asked for this.
- `film` puts the camera somewhere else for a scene. Hide his head while it stands on his side (see `throne()`).
- The storage jar: `JAR` is its spot, `stowShow()` puts the spare relics in the straw.
- Tapping the win number opens where it came from (`openWhy()`), tapping a special tile says what it is (`tellTile()`), tapping during a long chain rushes it (`rush`).
- Help, back to the main menu and Give up are in the settings. New run warns when a run is going.

## Files
| File | What it does |
| --- | --- |
| `index.html` | page, styles, buttons |
| `logic.js` | all rules, no graphics, runs in Node |
| `font.js` | the letters: Almendra SC packed as text (SIL Open Font License, see `fonts/OFL.txt`), drawn a little thicker than it comes |
| `ui.js` | frames and icons |
| `relics.js` | one sheet with a small picture of every relic, made by `tools/thumbs.js` |
| `sprites.js` | reel symbols and wall paintings (made by `tools/sprites.py`), and the vase paintings (made by `tools/vase.js`) |
| `render.js` | renderer: light, reflections, shadows, glow, grain, speed tricks |
| `phone.js` | how phones draw (does nothing on a PC), see Phone copy |
| `load.js` | the loading screen: three reels that stop at 98, 99 and 100 percent on the same random god, then the screen splits |
| `boot.js` | unpacks `models/`, then starts `game.js` |
| `game.js` | room, machine, shop, animations, and which sound plays when |
| `sound.js` | plays the sounds and the music, volume and vibration settings |
| `sounds/` | `fx.js` (sounds, made by `tools/sounds.py`), `music.js` (the first song) and three `song_*.js` (made by `tools/songs.py`), MP3s packed as text |
| `models/` | one file per model, listed in `models/index.js` |
| `tools/` | Blender scripts that make every model and texture |

To play: serve the folder (`python -m http.server 8765`) and open `http://127.0.0.1:8765/index.html`. Three.js r128 comes from a CDN.

## Models
Everything is built by script in Blender 5.3 and baked to real textures (colour, shine, bumps). Edit the script, never the file in `models/`.

```
blender --background --factory-startup --python tools/bake.py -- hades:head relics_zeus:eagle
```

- Part names are in the `build(part)` function at the bottom of each script: `king` (all of Hades but his hands), `hades` (his two hands), `cerberus` (one dog's head, used three times), `machine`, `room`, `shop`, `symbols`, `surfaces` (walls, floor) and one `relics_<god>` per god, plus `relics_cursed`, `relics_sigil`, `relics_more` and `relics_more2` (the 20 newest), `props` (LINES slab, padlock) and `oracle` (her robe, gear, mask, table, three shards, a knucklebone). `--draft` is quick and rough, `--out <folder>` writes elsewhere.
- `kit.py` is the toolbox: sculpting (`Clay`), shapes, about 40 materials (`@kind`), unwrapping, baking and packing. `shapes.py`, `bones.py` and `hair.py` hold shared parts.
- **Hands**: `tools/hand.py` builds an open, relaxed hand in centimetres, gives it finger bones, then poses it by joint angles. `tools/hand.blend` is the rigged result, ready to pose again. The Thief's Glove is made from it. The user loved this one after several tries at sculpting a hand straight into its pose, so use it for any new hand.
- **The Oracle's mask** (`oracle:face`, `mask()` in `tools/oracle.py`) is a Greek tragedy mask the user asked for from a photo: ours is our own sculpt. The purple glow behind the eyes belongs to `oracle:gear`. Her neck and shoulders are built in `torso()` from real body measurements and matched to lines the user drew: a bare, straight, slim olive neck, and no lumps. Her hood is a hollow shell with a dark inside, never a filled block.
- `Clay` starts filled with .2, which is far away in game units but not in centimetres: set `c.D[:] = 9.` when working in centimetres, or blobs float beside the model.
- `make()` bakes hard things, `make_clay()` sculpted ones. A colour made with `K('gold', 0x...)` carries its material. Meshes named `relic_<id>_glow` are drawn unlit on top of `relic_<id>`.
- The 47 newest relics are in `relics_symbols`, `relics_more3` and their neighbours, baked with `--small` to stay under the size limit. `relics_forks` has the 4 fork relics. `places.py` has the storage jar and the scroll stand.
- **After baking a relic, run `node tools/thumbs.js`** and open http://localhost:8767/ until it says Done, or the Great Scroll shows the old picture.
- `slim.py` re-saves the pictures in finished models a little lighter without baking. New bakes already use that quality.
- `tools/sprites.py -- --pack` renders the reel symbols again. With `--out <folder>` it packs only the pictures that are in that folder. The Minotaur on the reels (`s8`) is `tools/beasts.py`, the running deer (`deer`) is the Golden Hind model.
- **Snake skin**: the user asked for a real scale texture from the web and loves the orange and red one. It is in `tools/textures/` with its source and licence in `SOURCES.txt` (TextureCan, CC0). The material is `snakeskin` for its own colours (Hydra) and `scales` to dye it in the colour of the part, with darker ringed patches. `scales_leopard` and `scales_olive` have a patch colour of their own; add more in the list under `_snake` in `tools/kit.py`. The user wants the colours to suit the snake: Medusa's are greens, Aegis' emerald against the gold, Caduceus has a cream and red-brown leopard snake (a real Greek species) and an olive one. The snakes on the slot machine (`machine_snakes`) are cast bronze on purpose.
- Bake on CUDA, not OptiX (it hangs on the GTX 1070), and at most two at a time.
- If a model comes out blurry, read the bake log: "X% of the picture used" should be 35 or more. Thin open sheets must face outwards or they vanish; `face_out()` handles that.
- **Hades** is `tools/king.py`, built from real anatomy in centimetres: the head from outlines at 14 heights, then brow, cheekbones, nose, lids and lips; the body from rib cage, neck, trapezius, collarbones, chest and shoulder muscles. He follows paintings the user sent: a stern handsome man, dark wavy hair, full beard, spiked bone crown with a skull, black cloak over one shoulder with a skull brooch, the other shoulder bare, a bident at his side. `HS` and `HY` place the head and are repeated in `game.js`. The Stolen Crown relic uses the same `crown_parts()`: bake `relics_hades:scrown` again if the crown changes. The hands in `hades.py` share his skin colour.
- **His body is one model on one skeleton** (chest, right shoulder, elbow, wrist, fingers). The cloak, shoulder and sleeve are sculpted as one piece in `tools/king.py` (`body()`, `cloak()`, `sleeve()`), the hand comes from `hades:arm`. The user rejected two versions: an arm sliding out from behind him, and a separate sleeve pushed into his shoulder.
- **His arm has real human lengths**: 31 cm from shoulder to elbow, 26 cm of forearm (1 cm is .0334). The user rejected a shorter one straight away. If it does not fit, move him, never shorten the arm.
- `setPose()` in `game.js` works out the elbow from where the wrist is, `POSE` holds the poses, `armTo()` moves between them. The numbers in `ARM` and `CHEST` (`game.js`) and `ARM_S`, `ARM_W`, `ARM_P`, `ARM_1`, `ARM_2`, `OFF` (`tools/king.py`) must match, or the cloak bends wrong.
- Most of `hades.py` is the first Hades and is no longer used. His model files were deleted with the user's OK.
- Hades' skin takes three maps from `face_zones()`: which way it folds, where it is oily or unshaven, and the cracks. `fractures()` in `kit.py` grows the cracks over a surface from a list of starting points (`FACE_CRACKS`, `BODY_CRACKS`, `ARM_CRACKS`, `GRIP_CRACKS`); the material `deadskin` paints them, and `game.js` makes whatever is pure green in the skin glow (`heat`).
- His eyes: `eye_paint()` in `tools/king.py` for the balls, `eyeFire` in `game.js` for the flames over them. `EYES` there must match `EYE_C`.
- **He watches you**: `watching()` in `game.js` aims his head at the camera, `posture()` bends him. `gaze.lean` goes from 0 to 1 at 11 paid debts. Two extra bones (`neck`, `skull`) carry the head; `bend()` works out at load how much each point of his chest, head and hair follows them. His brooch is pinned to the cloth under it (`pin`).
- **Cerberus** is sculpted in centimetres of a big mastiff. `HOUND_EYE` in `game.js` must match `EYE` and `K_` in `tools/cerberus.py`.

- `game.js` moves parts of three cursed models: `ROCK_PATH` and `ROCK_R` (the boulder), `GLASS` (the mirror) and `ashFire` (the flame). They must match `tools/relics_cursed.py`.
- It also adds what moves on five sigil relics (`STIR`): ripples, glints, sparks, heat. Their points (`EAR`, `HEAP`, `STRIKE`, `HEAT`) are printed by `tools/relics_sigil.py` when it bakes, before the "moved" shift it also prints.
- On the new relics the game itself draws the bottle's glass, the torch's fire and the cloud's sparks (`bottleM`, `STIR`).
- The reels fall in `roll()` (`game.js`): each column is a strip of the old symbols, a few at the real odds (`L.cell`), and the four new ones. It goes by the clock, so it takes the same time at any frame rate.
- Animation speed is a player setting (`tempo`: 0.5x, 0.75x or 1x, saved as `hades-speed`). The user picked 0.5x as the normal speed. It covers every reel spin and how long winning lines stay lit. Relic effects (candle, Kraken, lightning) keep their own speed because their sounds are timed to them.
- Volume, vibration, animation speed, skipping the song, less shaking and the fps counter are in `openSettings()`.
- The marks on the reels are drawn by `mark()` in `game.js` from the normal symbol pictures: gold plating, twelve frames of fire that start at the symbol's outline, blue ghosts, and a tooth (`tools/sprites.py -- tooth`). They are prepared in small steps while the title is up.
- Relics beside the machine that have a foot stand on an iron shelf (`machine:shelf`), the rest hang from the rack's hooks. `STANDS` in `game.js` lists which ones stand. In the shop, whatever rests on a pillar has to fit inside about .28 wide and deep.
- Do not use `tube()` with 4 or 5 sides for anything round: those are meant to look angular. Points in a script are x, y up, z towards you; anything that builds its own corners has to pass them through V().

### Loading screen and the drop
- The user asked for this on 2027-01-01: three reels spin until 98 percent, one stops at 98, one at 99, one at 100, always on the same random god. Then the screen splits along the winning line and the camera falls into the room and lands in front of the machine, and the main menu fades in.
- `LOAD` in `load.js`: `say` (percent), `finish` (the three stops), `open` (the split). The reels spin with browser animations, so they stay smooth while models unpack. `ARRIVE` in `game.js` is the fall (`DROP`, `THUD`). With less shaking switched on it only fades.
- The number has to be honest. It used to stop at 89, then the whole room was built in one go (2.7 seconds on a PC, far longer on a phone) and it jumped to 98. Now it counts to 68 for the files, 78 for the light shapes, 82 for pictures and sounds and 97 while the game gets everything ready, and it walks there one by one. When you add loading work, give it a share of the number and cut it into small pieces with `LOAD.rest()` (a short breath if it has been busy for 8 ms) or `LOAD.look()` (lets a picture through). No piece is longer than about 130 ms on the PC now.
- `RENDER.prepare` asks the graphics card for every shader first and waits for them on the side, `reflect` photographs the room one side at a time, and the special tile pictures are drawn after the drop, while nothing moves (`drawAhead`).

### Hades talks
- `TALK` holds his lines, `mutter(key,chance)` picks one: at most once in 24 seconds unless it matters, never the same twice in a row. Words come in one by one over a growl (`speak()`). Short and dry, no voice acting. There is a switch in the settings.

## Speed
- Solid shapes are drawn once without light first, so hidden surfaces are never lit. Lamps that cannot reach a surface are skipped. One shadow is refreshed per frame.
- On the user's PC (GTX 1070, 720 lines) a frame takes about 11 ms at the machine and 9 ms at the window and shop.
- Never add or remove a light, or switch a shadow on, mid-game: every material rebuilds and the game freezes for a moment. Dim it to 0 instead.
- A relic's textures only go to the graphics card while it is in the shop or on the machine.

## Phone copy
`tools/phone.py` makes a light copy in another folder (the user's is `Documents\Hades-Due phone`): 122 MB, about a quarter of the triangles. A relic only loads its pictures while it is on a pillar or on the machine. It only reads the full models. Add model names after the part to make only those.

```
blender --background --factory-startup --python tools/phone.py -- 0/4 --out <folder>     (also 1/4, 2/4, 3/4 side by side, about 3 minutes)
blender --background --factory-startup --python tools/phone.py -- code --out <folder>    (code and sounds only, seconds)
blender --background --factory-startup --python tools/phone.py -- lite 0/4 --out <folder>  (also 1/4, 2/4, 3/4 side by side, under a minute: light versions for turning. Run again whenever the phone's models change)
blender --background --factory-startup --python tools/phone.py -- pics 0/4 --out <folder>  (only the pictures again, the shapes stay)
node tools/squeeze.js <folder> 0/4      (last, after the models or the light versions were made: also 1/4, 2/4, 3/4 side by side, 20 seconds)
```

- **Slimmed on 1 January 2027, 162 to 122 MB, nothing visible lost.** Pictures are WebP now (`fine()` has the quality: coins, symbols and the machine get more, they went blocky at the relics' setting). `squeeze.js` stores places, directions and picture places no finer than a phone can show, and puts triangles in an order the graphics chip likes: about 1.1 corners worked out per triangle instead of 1.9. Checked by reading both copies back (same triangles, nothing moved more than .13 mm) and by drawing all 274 shapes in both, front and back.

- Never copy `index.html` over by hand: the copy's own version sets `window.PHONE`, and without it a phone gets the heavy PC drawing. Use the `code` line above.
- Picture sizes are in `BIG` and `sizes()`, triangle limits in `budget()`.
- The copy sets `window.PHONE`. Then `phone.js` takes over drawing, with **never fewer than 720 lines: the user asked for that on 2027-01-01**, up to 900 when the phone is bored (`pace()`), smaller shadows, and a small speed readout at the bottom.
- The first version ran at 13 to 15 fps on the user's phone: 3 million triangles, 420 draw calls and 10 lamps every frame. `phone.js` lights the still room once, keeps that picture with its depth, and each frame only draws what moves on top: 20 thousand triangles and 72 calls at the machine. A turning camera still redraws everything: it keeps its 720 lines, but a slow phone gets fewer columns for that moment (`rough`, down to half).
- Third round, 2027-01-01, after a video showed about 20 fps with the deals, rivers and anvil in. It was already down at 360 lines, so pixels were not the problem, the many small draws were. Now all flames are one draw and all glows another (`crowd()` in `phone.js`, `userData.crowd` in `game.js`), the 14 bulbs are one instanced mesh, the glow makes its near and far half in turn, the finished picture goes straight to a canvas of 720 lines which the browser stretches, and the picture uses R11F_G11F_B10F where the phone can draw into it (`slim`). At the machine: 80 draws to 24, 688 WebGL calls to 310, and 2.6 times less work for the graphics card at the same 720 lines. Measure the card with a fixed yardstick in the same frame: its clock changes all the time and it counts waiting as work. And look at the picture too, a black one is very fast.
- Fourth round, later on 2027-01-01: standing still was fine but **turning was choppy**. Three causes, all fixed. (1) Shadows: Hades' head follows the player, and each time it settled a lamp drew the whole room six times over, in the middle of a turn. Now a shadow that is out of date waits until the camera stands still, and his own waits until you are near his window (`owed`). (2) Triangles: a turn drew about 800 thousand to 1.2 million of them. Now every shape has a light version with about a fifth (`models/lite_0.js` to `lite_3.js`, 24 MB together), shown only while the camera moves and for shadows: about 200 thousand. Standing still is always the full models. (3) First looks: materials were only built when something came into view, which froze the game for a moment. `TOUR()` in `game.js` now draws every view and every hidden thing once behind the loading screen.
- After a turn the full models are drawn once, for the kept picture. Culling was never the problem: Three.js already skips what is out of view, and only 14 to 22% of what a turn drew was off screen.
- The light versions get their shading from their own surface (`own` in `lighter()`), or flat things catch a shine that is not there. `slid()` checks that the pictures stay where they belong and gives a shape more triangles if not. The scroll's page stays whole, its writing would smear. Budgets are in `few()`.
- Show fps in the settings also shows the speed while turning.
- The user's phone gives the page only about **751x290** (the app's bar eats the rest). Test there. `index.html` has rules for `max-height:340px`.
- On phones the top left corner is one narrow strip (debt box 102 wide, then the gear and who Hades sends under it), because the old one hid the first pillar of the shop. All 129 shop relics were measured on that pillar, turned all the way round: none gets behind it at 751x290 or 915x412. Keep anything new in that corner left of 109 and above 132. Measure only once the camera has stopped (z .5 in the shop): a covered test window draws slowly and is easily caught mid-walk.
- Anything that starts to move leaves the kept picture by itself. Something that changes without moving (a canvas, a glow) needs `userData.live=true`, or it will look frozen on phones.
- Hades has his own kept picture. On phones he breathes by sliding that picture, not by moving the model. While his head turns or he leans, only that picture is drawn again (`RENDER.turning`), and it stops as soon as he is still. The dogs hold still on phones, only their eyes blink.
- Shadows are redrawn only when something near a lamp is added, removed or put elsewhere. Things that keep moving (hands, falling coins, the relics turning in the shop) do not cast or receive fresh ones.
- Each place has its own six lamps (`SETS` in `game.js`): always three with shadows and three without, or every material is rebuilt.
- `grip_gear` stays at full detail: with fewer triangles the lining pokes through the sleeve.
- If the screen stays upright the page turns itself sideways (`turned()`, `at()` in `render.js`). Anything new that reads a touch position must go through `RENDER.at(e)`.
- The user plays it as a private claude.ai page. That page may not fetch `data:` links, so `boot.js` falls back to unpacking by hand. One upload holds 64 MB at most: send the relics separately.
- A file that fails to download is asked for three more times.

## Known gaps
- "Round" still shows to players in older text: the counter, the title page and a few relics.
- Balance was only tested with simulated players, not real ones.
- Deals, rivers, the daily run, the anvil and the last bet were played through by a robot on the real screens in the phone copy (915x412 and 667x375), not yet on the user's phone.
- The new double or nothing, the twists, the starting gods, the unlocks, the newest relics, the special tiles, storage, the Great Scroll, the new sounds and songs were tested on the PC in phone sizes with robot players, not yet on the user's phone.
- On the user's phone the copy ran at 27 to 33 fps on 30 December 2026 and about 20 on 1 January 2027, while it was also casting and recording. After the fourth round the user measured about 25 while turning and said that is fine. Their screen recorder stops at the first touch in the game; the cause is unknown and they said not to worry about it.

## The APK
`android/` is the app: one Java file with a full screen web view that plays the game out of the app's own files, no internet permission. `tools/apk.py` packs it in about 20 seconds without Gradle: it takes the phone copy, puts Three.js in, leaves out `bars.js`, signs it and checks every file inside.

```
python tools/apk.py --game <phone copy> --tools <tools folder> --key <key folder> --work <scratch folder> --out <file.apk> --version 1.1 --code 2
```

- **Raise `--code` by one for every version the user gets**, or the phone refuses the update. 1.0 was code 1.
- **The signing key must stay the same and must never be committed.** Without it nobody can update: they would have to uninstall and lose their saves. On the user's PC: `Documents\Elysium or Bust signing key`. The tools (JDK 17, build tools 35, platform 35, Three.js r128) are in `Documents\Android build tools`.
- Never change the package name `com.elysiumorbust.game` or the made up address in `MainActivity.java`: saves belong to them.
- The icon is the user's idea: gold, the name on three lines, a Greek key border. `android/icon.ps1` draws it. Phones only show the middle two thirds, so the border is a ring.
- Tested by opening the finished APK and playing its files in a desktop browser with everything else blocked. Then the user installed 1.0 on their phone on 1 January 2027: "Perfect fps everything works perfectly".

## Next
1. Fix whatever the user finds playing the phone copy.
2. The APK is made and runs well on the user's phone (above). Later versions: a higher `--code`, the same key.

Size: about 726 MB of the 750 allowed. Every relic has its own model.

### Sound

- Everything is made from maths in `tools/sounds.py`, except Cerberus's howl. The user wanted a real wolf there, slightly pixelated: a public domain recording in `tools/samples/` (see `SOURCES.txt`), cut with `recording()` and crunched with `pixel()`. There are three, one for each head (`HEADS`), and one is picked at random each time: when double or nothing starts, and when Hades sends Cerberus. The user asked for that, and for deeper howls than the recording has. Run it in Blender: `-- fx` and `-- music` (about 45 s each, they can run side by side). `-- fx coin drop1` only makes and measures those and writes nothing. `-- add name name` puts only those into `fx.js` and leaves the rest exactly as they are. Every sound has a loudness and an amount of room echo next to its name.
- In the game: `sfx('name',{v,rate,pan,when})`. Names with a number on the end are different takes and one is picked at random. `SOUND.count` lists what has been played, handy for testing.
- Music: four songs, all in the notes D Eb F# G A Bb C so the win notes fit: Down in the Pit (the first one, a slow 7/8), The Ferryman (rowing, slow 6), Feast of Dionysus and Gates of Tartarus. A new one starts when a debt is paid, never the same twice in a row, and Gates always plays on the last 3 debts. Only the one that plays is in memory. `cue()` and `change()` in `sound.js`. **The user never wants it to sound happy**: "being in the pit with hades isnt supposed to be happy".
- In each song `base` always loops, `tense` fades in as the spins run out before a debt is due, and a random tune comes in every four bars with rests in between. `mood()` in `game.js` sets the mix for each spot. It is muffled at Hades' window and drops out during double or nothing and death.
- Coins: the user found the first ones thin and tinny. They are heavier now and clatter like a real recording: about 15 tiny hits in 40 ms, two coins ringing at different pitches. The jackpot is 11 seconds of explosions and raining coins, and coins fall on screen as long as it sounds (`JACKPOT`).
- Win notes climb D F# G A C, so they always fit the music.
- **Several wins in one spin** build up: next note, more coins, harder drums, shorter waits, a bigger and hotter number. `sizeOf()` picks the ending: a line, a few, big, or jackpot (7+ wins, or a total close to the debt). Checked over 36,000 spins with the current debts: about 29 to 35% end as a line, 21 to 31% a few, 6 to 15% big, 1 to 5% jackpot.
- The coins that fly out of the mouth are one instanced mesh (`loot`, up to 170), so they cost almost nothing.
- Sounds were judged by measurements (loudness, what a phone speaker can play, spectrum), not by ear. Nobody has checked them on a real phone.
- The app asks for VIBRATE only, for the vibration setting.

To stay under the old 400 MB limit, the pictures of eight heavy models (`arch`, `machine_trim`, `machine_body`, `jar_stand`, `relic_phoenix`, `relic_icarus`, `relic_thread`, `relic_eagle`) were saved again at a lower JPEG quality (86/82/85 instead of 92/90/91). Baking one of them again brings the bigger pictures back, about 1 to 2 MB each, unless `OPT['jpg']` in `tools/kit.py` is lowered first. The sigil relics already do that in `relics_sigil.py`.

Left over and no longer used, waiting for the user's OK to delete: `tools/build_models.py`, `tools/build_sprites.py`.
