# Hades' Due: handoff

Phone game, played horizontally. Roguelike slot machine in the style of CloverPit (original art and names, not a copy). Goal: an Android APK. Fake in-game currency only. Phones are powerful but keep performance in mind.

## Setting and look
- First person in a grimy underworld cell. Greek black-and-orange pottery art style, in 3D, not a flat 2D screen.
- Floor: dark stone bricks and dirt.
- Hades sits behind a rusty barred window you walk up to. Only part of his head and face shows.
- To pay, he reaches through the bars and the player drops cash into his hand.
- Missed final deadline: he grabs your throat and chokes you, screen goes black, "Welcome to Tartarus".
- Fingers tap when you are about to fail, faster the further short you are.

## Rules
- 5 wide x 4 tall reels, CloverPit-like patterns. 8 icons, common to rare: Hermes boots, grapes, owl, bow, helmet, trident, lightning, Hades fork (jackpot).
- 3 in a row pays 50/50/75/75/100/100/150/250. 4 pays 3x, 5 pays 10x.
- Each debt: 3 rounds of 8 spins. Must pay before the last deadline. At most 2 unused spins carry over.
- Debts: 500, 1200, 2500, 5000, 10000, then roughly doubling. Big numbers early for dopamine.
- Clear debt 15: released to Elysium, then endless mode.
- Teeth buy relics. Base 2 per payment; 4x if paid before the first spin, then 3x, 2x.
- Double or nothing: forced by Hades, 1.5% after a round, +0.5% per debt. Relics and sigils off. Only that round's winnings at stake.
- Sigils (universal, on any icon): Echo pays again, Gold doubles, Tooth drops a tooth, Ember +1x for the round.
- Relics last the whole run and sit physically on the machine. 8 slots, up to 12. Unwanted ones can be fed to Hades for teeth.
- Shop: 8 god pillars, 5 show at a time, restocked each round. Tip jar refreshes once per round for 2 teeth.
- Pillar glow/decor: Hermes golden yellow (wings, snake staff), Dionysus purple (vines, cup), Athena white (owl, olive), Artemis pale green (antlers, moon), Ares blood red (shield, spears), Poseidon deep blue (barnacles, water), Zeus electric yellow (sparks, eagle), Hades ghostly teal (chains, black candles). Cursed relics: black-green with cracks.
- All 58 relics are defined in logic.js.

## Current build
index.html, logic.js (rules, runs in Node), game.js (Three.js r128 from cdnjs, UI, sound). The new look is on branch `claude/retro-look`; `main` has the original.

## Look decisions from the user
- Should look like a real game, similar in style to CloverPit (original art): low-res PS1-style render with dithering, dark grimy cell.
- Greek torches, no hanging lamp.
- Each reel symbol is coloured for its god (Hermes boots yellow, etc.).
- The first machine (flat box with a tile grid) "looked like a bad Unity asset". The rebuild with curved drums and a thick bronze casing was well received.
- Hades pays and chokes with his right arm, which comes out from the player's left.
- Hades: menacing and scary, green flames behind him, deep breathing and fire crackle when the player is near him.

Done: retro render, cell, machine, symbols, Hades and clawed hand, breathing and crackle (all synthesised).

Choices made by Claude, not yet confirmed: start with 4 teeth, relic prices 2 to 4, slot prices rising, any one pattern wins double or nothing.

Known gaps:
- Pillars, tip jar and UI buttons still have the old simple look.
- Late game balance untested; debt 1 is easy.
- Relics not individually tested. Pillar decorations are simpler than described above.
- Not tested on a real phone (screenshots are from headless Chromium).

# Hades' Due: handoff

Phone game, played horizontally. Roguelike slot machine in the style of CloverPit (original art and names, not a copy). Goal: an Android APK. Fake in-game currency only. Phones are powerful but keep performance in mind.

## Setting and look
- First person in a grimy underworld cell. Greek black-and-orange pottery art style, in 3D, not a flat 2D screen.
- Floor: dark stone bricks and dirt.
- Hades sits behind a rusty barred window you walk up to. Only part of his head and face shows.
- To pay, he reaches through the bars and the player drops cash into his hand.
- Missed final deadline: he grabs your throat and chokes you, screen goes black, "Welcome to Tartarus".
- Fingers tap when you are about to fail, faster the further short you are.

## Rules
- 5 wide x 4 tall reels, CloverPit-like patterns. 8 icons, common to rare: Hermes boots, grapes, owl, bow, helmet, trident, lightning, Hades fork (jackpot).
- 3 in a row pays 50/50/75/75/100/100/150/250. 4 pays 3x, 5 pays 10x.
- Each debt: 3 rounds of 8 spins. Must pay before the last deadline. At most 2 unused spins carry over.
- Debts: 500, 1200, 2500, 5000, 10000, then roughly doubling. Big numbers early for dopamine.
- Clear debt 15: released to Elysium, then endless mode.
- Teeth buy relics. Base 2 per payment; 4x if paid before the first spin, then 3x, 2x.
- Double or nothing: forced by Hades, 1.5% after a round, +0.5% per debt. Relics and sigils off. Only that round's winnings at stake.
- Sigils (universal, on any icon): Echo pays again, Gold doubles, Tooth drops a tooth, Ember +1x for the round.
- Relics last the whole run and sit physically on the machine. 8 slots, up to 12. Unwanted ones can be fed to Hades for teeth.
- Shop: 8 god pillars, 5 show at a time, restocked each round. Tip jar refreshes once per round for 2 teeth.
- Pillar glow/decor: Hermes golden yellow (wings, snake staff), Dionysus purple (vines, cup), Athena white (owl, olive), Artemis pale green (antlers, moon), Ares blood red (shield, spears), Poseidon deep blue (barnacles, water), Zeus electric yellow (sparks, eagle), Hades ghostly teal (chains, black candles). Cursed relics: black-green with cracks.
- All 58 relics are defined in logic.js.

## Current build
index.html, logic.js (rules, runs in Node), game.js (Three.js r128 from cdnjs, UI, sound). The new look is on branch `claude/retro-look`; `main` has the original.

## Look decisions from the user
- Should look like a real game, similar in style to CloverPit (original art): low-res PS1-style render with dithering, dark grimy cell.
- Greek torches, no hanging lamp.
- Each reel symbol is coloured for its god (Hermes boots yellow, etc.).
- The first machine (flat box with a tile grid) "looked like a bad Unity asset". The rebuild with curved drums and a thick bronze casing was well received.
- Hades pays and chokes with his right arm, which comes out from the player's left.
- Hades: menacing and scary, green flames behind him, deep breathing and fire crackle when the player is near him.

Done: retro render, cell, machine, symbols, Hades and clawed hand, breathing and crackle (all synthesised).

Choices made by Claude, not yet confirmed: start with 4 teeth, relic prices 2 to 4, slot prices rising, any one pattern wins double or nothing.

Known gaps:
- Pillars, tip jar and UI buttons still have the old simple look.
- Late game balance untested; debt 1 is easy.
- Relics not individually tested. Pillar decorations are simpler than described above.
- Not tested on a real phone (screenshots are from headless Chromium).

## Next step
- The user thinks primitive-built objects look bad and wants Blender (or Godot) used for objects. Proposed: keep the Three.js game, model in Blender and export glTF, testing on Hades' hand first, then his head, the machine and pillars.
- The user is now on their PC and gave free rein to do what's needed. Start by checking their PC specs.
- Pillars and UI buttons are still to be redone.

## How the user likes to work
Short, casual, phone-friendly replies; swearing is welcome. Refine ideas before building big changes. Check in about every 2 minutes during long builds.

Short, casual, phone-friendly replies; swearing is welcome. Refine ideas before building big changes. Check in about every 2 minutes during long builds.
