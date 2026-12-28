# Last Whistle: where the sounds come from

Every recording used is CC0 (public domain dedication), so no credit is required. Listed here out of courtesy.
Rebuild with `python3 build_sounds.py <folder of source recordings>`; it writes `../sounds.mp3` and the cue table in `../index.html`.

| Used for | Source |
| --- | --- |
| All rifles, machine guns, trench gun | The Free Firearm Sound Library: https://opengameart.org/content/the-free-firearm-sound-library (your rifle: Tikka T3 .30-06 layered with a Marlin 336; the others: Arisaka, Mosin-Nagant, Winchester Model 12; the machine guns are single AK-47 shots, pitched down) |
| Explosions, field gun, mortar, distant guns, wreckage, bolt, voices, coughs, cheers, mud, engines, fire, heartbeat | OpenGameArt CC0 packs, fetched from the mirrors at https://github.com/zuujis-cc0 (opengameart-sound-effect-8 to -12) |
| Punches, metal, wood, boards, latches, cloth | Kenney (https://kenney.nl) through the npm package `game-sound-effects` 0.2.6 |
| Dog, hammer, hiss, rain, wind, gong strike | OpenGameArt and FSD50K CC0 clips through the same npm package |
| Officer's whistle, falling shell, passing bullets, echoes | Made for this game in `build_sounds.py` |
