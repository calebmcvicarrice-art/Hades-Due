# Elysium or Bust: handoff

Called Hades' Due until 1 January 2027. The user picked the new name; the folder and the GitHub repo still have the old one.

Phone game, played sideways. Roguelike slot machine in the style of CloverPit (original art and names, not a copy). Goal: an Android APK. Fake in-game currency only. The new look lives on branch `claude/retro-look`; `main` has the original.

## How the user likes to work
- Short, casual, phone-friendly replies; swearing is welcome. Check in about every 2 minutes during long builds, with pictures.
- Refine ideas before building big changes. Relics are reviewed god by god: a short table of what each does and what object it is, your recommendations, then build once they agree.
- Ask before deleting anything. They have free rein on for the look (Blender or whatever is needed).
- Picky about models, and right to be: smooth not blocky, realistic shapes, nothing floating, no fused fingers or webbing (fingers have joints, thumbs are normal sized and properly attached), footwear that looks like footwear, and nothing that looks like clay.
- Total game size must stay at 700 MB or below (raised from 600 on 31 December 2026), and it has to run on their phone. They want to work out how to slim it down once everything is done.

## Setting and look
- First person in a grimy underworld cell, 3D. Greek black-and-orange pottery style for painted things. Dark stone and dirt floor, Greek torches, no hanging lamp.
- Hades sits at an open stone window you walk up to, one arm resting on the ledge. (It had rusty bars until 2026-12-30: the user had them taken out so his arm can move properly. `bars.js` is still in `models`, unused.) Behind him there is no wall, only darkness with low green flames and Cerberus: three snarling heads that blink and shift. Menacing (the user picked these from a list on 2026-12-30): dead grey skin split by glowing green cracks, eyes that are nothing but fire, his face mostly in shadow, his head turning to follow you, and leaning further over the ledge the more debts you have paid.
- To pay, he lifts the hand that rests on the ledge, turns it palm up and you drop the cash in. It is his right arm, on the player's left, and it must always be joined to his shoulder: the user hated the old one, which slid out from behind his back. When double or nothing is forced he slams that fist on the ledge.
- Missed final deadline: he grabs your throat and chokes you, the screen goes black, "Welcome to Tartarus".
- Fingers tap when you are about to fail, faster the further short you are.
- Each reel symbol is coloured for its god. The machine has curved drums and a thick bronze casing (the first, flat one "looked like a bad Unity asset").
- 720 lines, chosen by the user. Real materials with reflections and shadows, plus a little grain and dithering.

## Rules
- 5 wide x 4 tall reels, CloverPit-like patterns. 8 symbols, common to rare: Hermes boots, grapes, owl, bow, helmet, trident, lightning, Hades fork. **The fork must always stay the rarest symbol.**
- 3 in a row pays 50/50/75/75/100/100/150/250. 4 pays 3x, 5 pays 10x. 2x2 block 2x, V 7x, full board 100x. Diagonals count in both directions and the V counts both ways up.
- The LINES page (`openLines()` in `game.js`) shows every shape, where it can sit and what it pays with the player's relics. It reads `lines`, `shape`, `shapeBoost` and `iconBoost` from `logic.js`, the same ones the payouts use, so a new shape only needs `patterns()`, `shape()` and a name in `SHAPES`.
- **How a win is shown (the user asked for this on 2026-12-31):** every winning line first adds its plain amount, symbol times shape with the player's shards (`base` on each win in `score()`). When all lines of the spin have been shown, everything that multiplies lands at once as one number: total paid divided by the plain sum. Tribute coins come after it, they are never multiplied.
  - `slam()` in `game.js` does the finish. Seven levels start at x1, 2, 4, 8, 20, 60 and 200 (`HOT`), each with its own colour (`BLAZE`), a longer climb, more shake, beams, sparks, coins and noise. No multiplier, no finish. Below x1 (Sisyphus' Rock) it is a dull grey number without a party.
  - Bots saw a middle multiplier of about 1 in debts 1 to 3, 3 in debts 4 to 6, 9 in 7 to 9 and 36 or more after that, so the top levels are common late in a run. At the slowest speed the biggest one takes about 3 seconds.
- **Shards**: every paid debt, the Oracle in the corner lays out three painted pot shards and you keep one for the whole run. They add up. A symbol shard adds coins to what that symbol is worth (25/25/75/75/200/200/450/2000, common to rare). A line shard adds to what that line pays: sideways, up and down and diagonals +1x, 2x2 blocks +3x, V shapes +21x. All in `SHARDS` in `logic.js`.
  - `deal()` picks three different ones: 47% symbols, 40% lines, 13% luck, never a symbol that is cut or cursed. Shards you have not picked yet wait for you (`owe()`), and runs saved before she existed get theirs from `mend()`.
- **Luck** (shown under the spins): each point turns one tile per spin into a copy of the tile next to it, never one that is already part of a win. The only source is a luck shard. The player sees the tiles flip (`luckTurn()`), nothing is hidden.
- Each debt: 3 sets of 8 spins. Between you and the user a set is a "round" and a debt is a "match". Those two words are internal only: do not put them in player-facing text.
- Must pay before the last deadline. At most 2 unused spins carry over.
- Debts: 1000, 2000, 4500, 11000, 35000, 110000, 360000, then 1.2, 4, 13, 40, 120, 330 and 800 million and 2 billion (`DEBTS` in `logic.js`). Rebalanced on 2027-01-01 for the 47 new relics.
- The aim is that someone playing well reaches Elysium about once in 20 runs. Simulated on the real rules with all 125 relics: picking well 5.0% over 3,072 runs, with the middle run paying 7 debts. Picking sensibly without ever swapping a relic 3.8% over 1,890 runs, buying and picking at random 0 out of 2,324. On the old debts the new relics had pushed picking well to about 30%.
- Clear debt 15: released to Elysium, then endless mode.
- Teeth buy relics. Base 2 per payment; 4x if paid before the first spin, then 3x, 2x.
- Double or nothing: forced by Hades, 1.5% after a set, +0.5% per debt. Relics and sigils off. Only that set's winnings at stake.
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
- All 125 relics are defined in `logic.js`. The texts of the 31 that belong to one symbol are written by code from `ONE`, `MANY` and the numbers, so text and rule can't drift apart.

Choices made by Claude, not yet confirmed: start with 4 teeth, relic prices 2 to 5, slot prices rising, any one pattern wins double or nothing.

## Relics agreed with the user
All 125 are reviewed, built and in the game: the first 58 below, then the 20 from 2026-12-31, then the 47 from 2027-01-01.
- **Boosters** ("shows up more") are tuned so each is worth about 2 to 3 extra paid debts when you start with it (`BOOST` in logic.js). Evened out on 2027-01-01: boots and grapes were far ahead of bows, tridents and helmets.
- **Hermes**: Caduceus has a 75% chance to block a forced double or nothing, and is destroyed when it does.
- **Dionysus**: Wine Cup's growth resets when a debt is paid.
- **Athena**: Owl Eyes respins a column you pick. Aegis makes one dead spin free. Both recharge when the spins refill.
- **Artemis**: Stag Antlers doubles straight lines of 4 or 5. Hunter's Mark lets you pick a symbol that pays 2x until the spins refill. Full Moon fills a quarter per spin and glows before its 3x spin.
- **Ares**: War Drum shows its next multiplier and beats faster with the streak.
- **Poseidon**: the Pearl grows on dead spins and drops a tooth every 6th. Kraken Arm costs 5 and slaps a copy of one column over its neighbour.
- **Zeus**: Eagle allows one stand-in bolt per pattern, King's Wrath needs 2 bolts, Chain Lightning adds 50% per extra pattern, Thunderclap costs 2 and shows the strike.
- **Hades**: Black Candle burns one whole column into forks on 4% of spins. Cerberus Collar gives +1 spin for each of the first 3 forks per refill of the spins, one collar lights per head. Stolen Crown adds 50% per fork on the board and takes the crown off Hades' head. Charon's Coin costs 4.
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
- **Web with Hammer**: the web takes its 2 tiles from the best win first, the hammer smashes the rest, and webbed tiles hold still through the falls and the next spin.
- What changes tiles before anything is counted is in `pre` on the result of `spin()`, in the order you see it: storm, mask, luck, vines. `PRE` in `game.js` plays each kind. `L.price()`, `L.restock()` and `L.canPay()` are the only right way to ask what something costs or whether paying is allowed.
- Out of spins and short, but a seed, the ledger or the dice could still save you: `stuck()` holds the deadline until the player uses one or taps DONE. Their buttons are `push`, `seed` and `dice` in `index.html`.

### The 47 from 2027-01-01
The user wanted relics like CloverPit's charms, and more that raise what winning lines are worth.
- **One per symbol, four kinds** (`BASKET`, `REPEAT`, `GOLDEN`, `TITHE`, in symbol order): baskets make that symbol's lines go off twice and wear out after 9 refills of the spins (Messenger's Bag is the boots one and goes off 3 times), the other three bring that symbol's Repeat, Golden or Tribute tiles.
- **For lines**: Mason's Chisel (Carved tiles). Spilled Wine (4 or more in a row makes every line pay +20% until the spins refill). Painted Vase (5 in a row doubles every line until the spins refill). Tooth Necklace (more for the teeth you hold). First Blood (every line goes off twice on the first spin after a refill). Scroll of the Dead (cursed: lines pay 3x, Hades forces double or nothing twice as often). Ixion's Wheel (2 dead spins in a row make every line pay more for good).
- **For everything or for symbols**: Pythagoras' Star (+1x, and +0.25x for good after any spin with 5 or more wins; the user agreed to +1x of growth, which won 7 runs in 10). Hero's Steam Engine (2 dead spins in a row make every symbol worth more for good). Dung Beetle (feed Hades a relic, or let one break, and every symbol is worth 25% more for good). Ostrakon (your most common symbol shows up even more). Antikythera Machine (35% of spins, every line goes off twice). Nepenthe (a spin with just one win turns it into your best-paying symbol, never forks).
- **Used up at once, no slot**: Lucky Find (30% of the debt in coins) and Cadmus' Teeth. They are in `INSTANT`.
- **Key to the Underworld** makes forks as common as owls. The only exception to forks being the rarest. It is rare in the shop and only turns up once the player has reached Elysium (`hades-won`).
- `find()` returns lines, `score()` works out what they pay: `base`, `go` (how often a line goes off), `goes` (what each go paid, because Golden tiles raise the next one) and `trib`.

### Storage, seeds and the shop
- The clay jar beside the machine holds 3 spare relics that do nothing until you swap them in. Never cursed ones. `stow` rules are in `logic.js`, `showStore()` and `pickSwap()` in `game.js`.
- Every run has a seed, shown in the settings and at the end. Reels, shop, shards and the rest each draw from their own stream (`draw(s,'reel')`), and where each one is up to is saved with the run, as soon as a spin starts, so closing the game can't change a result. A typed seed does not count for the best run and unlocks nothing. **Never use `Math.random()` for a rule**, only for looks.
- The pillars lean towards gods you already have relics from. Restocks can be bought again, for more teeth each time. The Oracle swaps her shards for 5 teeth.

## Getting around
There are no menu buttons for places. You drag to look and tap a thing to walk to it; BACK or tapping away returns you to the machine.
- The user asked on 2026-12-31 to stand closer to the slot, but not so close that it fills the screen. At `VIEWS.machine` the YOU OWE sign, the mouth, both relic racks and some of the room must stay in view on a phone.
- In `game.js`: `VIEWS` is where you stand at each place, `HOME` where you look from, `PLACES` the invisible boxes you tap, `TAGS` the names that float over them, `visit()` walks there.
- Tapping a relic beside the machine leans in and opens its card (`lean`). There is no relics page any more.
- The marble slab on the floor opens the LINES page. The padlock on the rack (`bolt`) sells the next relic slot.
- The Oracle: `ORA` is her spot, `layOut()` puts the shards down, `choose()` lifts one, `takeShard()` keeps it.
- The Great Scroll: a marble stand by the door (`DESK`), `openScroll()`. It lists every relic with a picture, by god, with a filter for what you own and for each symbol (`HELPS` in `logic.js`). The Key stays hidden until Elysium has been reached.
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
| `sprites.js` | reel symbols and wall paintings (made by `tools/sprites.py`) |
| `render.js` | renderer: light, reflections, shadows, glow, grain, speed tricks |
| `phone.js` | how phones draw (does nothing on a PC), see Phone copy |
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
- The 47 newest relics are in `relics_symbols`, `relics_more3` and their neighbours, baked with `--small` to stay under the size limit. `places.py` has the storage jar and the scroll stand.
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

## Speed
- Solid shapes are drawn once without light first, so hidden surfaces are never lit. Lamps that cannot reach a surface are skipped. One shadow is refreshed per frame.
- On the user's PC (GTX 1070, 720 lines) a frame takes about 11 ms at the machine and 9 ms at the window and shop.
- Never add or remove a light, or switch a shadow on, mid-game: every material rebuilds and the game freezes for a moment. Dim it to 0 instead.
- A relic's textures only go to the graphics card while it is in the shop or on the machine.

## Phone copy
`tools/phone.py` makes a light copy in another folder (the user's is `Documents\Hades-Due phone`): 127 MB, about a quarter of the triangles. A relic only loads its pictures while it is on a pillar or on the machine. It only reads the full models. Add model names after the part to make only those.

```
blender --background --factory-startup --python tools/phone.py -- 0/4 --out <folder>     (also 1/4, 2/4, 3/4 side by side, about 3 minutes)
blender --background --factory-startup --python tools/phone.py -- code --out <folder>    (code and sounds only, seconds)
```

- Never copy `index.html` over by hand: the copy's own version sets `window.PHONE`, and without it a phone gets the heavy PC drawing. Use the `code` line above.
- Picture sizes are in `BIG` and `sizes()`, triangle limits in `budget()`.
- The copy sets `window.PHONE`. Then `phone.js` takes over drawing, with 540 lines to start, moving between 360 and 720 by itself (`pace()`), smaller shadows, and a small speed readout at the bottom.
- The first version ran at 13 to 15 fps on the user's phone: 3 million triangles, 420 draw calls and 10 lamps every frame. `phone.js` lights the still room once, keeps that picture with its depth, and each frame only draws what moves on top: 20 thousand triangles and 72 calls at the machine. A turning camera still redraws everything, at lower sharpness if the phone is slow (`rough`).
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
- The 47 newest relics, the special tiles, storage, the Great Scroll, the new sounds and songs were tested on the PC in phone sizes with robot players, not yet on the user's phone.
- On the user's phone the copy runs at 27 to 33 fps (30 December 2026), and they are happy with that. The APK still needs Three.js bundled instead of loaded from a CDN.

## Next
1. Fix whatever the user finds playing the phone copy, then the APK.

Size: about 685 MB of the 700 allowed. Every relic has its own model.

### Sound

- Everything is made from maths in `tools/sounds.py`, nothing is sampled or downloaded. Run it in Blender: `-- fx` and `-- music` (about 45 s each, they can run side by side). `-- fx coin drop1` only makes and measures those and writes nothing. `-- add name name` puts only those into `fx.js` and leaves the rest exactly as they are. Every sound has a loudness and an amount of room echo next to its name.
- In the game: `sfx('name',{v,rate,pan,when})`. Names with a number on the end are different takes and one is picked at random. `SOUND.count` lists what has been played, handy for testing.
- Music: four songs, all in the notes D Eb F# G A Bb C so the win notes fit: Down in the Pit (the first one, a slow 7/8), The Ferryman (rowing, slow 6), Feast of Dionysus and Gates of Tartarus. A new one starts when a debt is paid, never the same twice in a row, and Gates always plays on the last 3 debts. Only the one that plays is in memory. `cue()` and `change()` in `sound.js`. **The user never wants it to sound happy**: "being in the pit with hades isnt supposed to be happy".
- In each song `base` always loops, `tense` fades in as the spins run out before a debt is due, and a random tune comes in every four bars with rests in between. `mood()` in `game.js` sets the mix for each spot. It is muffled at Hades' window and drops out during double or nothing and death.
- Coins: the user found the first ones thin and tinny. They are heavier now and clatter like a real recording: about 15 tiny hits in 40 ms, two coins ringing at different pitches. The jackpot is 11 seconds of explosions and raining coins, and coins fall on screen as long as it sounds (`JACKPOT`).
- Win notes climb D F# G A C, so they always fit the music.
- **Several wins in one spin** build up: next note, more coins, harder drums, shorter waits, a bigger and hotter number. `sizeOf()` picks the ending: a line, a few, big, or jackpot (7+ wins, or a total close to the debt). Checked over 36,000 spins with the current debts: about 29 to 35% end as a line, 21 to 31% a few, 6 to 15% big, 1 to 5% jackpot.
- The coins that fly out of the mouth are one instanced mesh (`loot`, up to 170), so they cost almost nothing.
- Sounds were judged by measurements (loudness, what a phone speaker can play, spectrum), not by ear. Nobody has checked them on a real phone.
- The APK needs the VIBRATE permission for the vibration setting to do anything.

To stay under the old 400 MB limit, the pictures of eight heavy models (`arch`, `machine_trim`, `machine_body`, `jar_stand`, `relic_phoenix`, `relic_icarus`, `relic_thread`, `relic_eagle`) were saved again at a lower JPEG quality (86/82/85 instead of 92/90/91). Baking one of them again brings the bigger pictures back, about 1 to 2 MB each, unless `OPT['jpg']` in `tools/kit.py` is lowered first. The sigil relics already do that in `relics_sigil.py`.

Left over and no longer used, waiting for the user's OK to delete: `tools/build_models.py`, `tools/build_sprites.py`.
