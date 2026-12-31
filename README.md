# Last Whistle

A First World War trench game with three modes: hold the line for 12 waves, go over the top and take five enemy trenches, or fight for the whole front in a tug of war. Both sides have tanks, and you can drive yours. Day turns to night, and gunfire and explosions light the field. Runs in a phone browser and plays offline once it is on the home screen.

## Install

1. Open the game's web address while online and wait for the green "Saved" line on the title screen.
2. iPhone: in Safari, tap Share, then Add to Home Screen. Android: in Chrome, open the menu, then Add to Home screen or Install.
3. Open it once from the new icon while still online. When it says "Ready to play offline", it is.

## Changing the game

Plain HTML and JavaScript, no build step. After editing any file, run `python3 tools/build-sw.py` so phones pick up the new version. They download it the next time the game is opened online and switch to it the time after that.

## Credits

Sounds are CC0 recordings, listed in `sound-source/CREDITS.md`. Fonts are Barlow Condensed and Stardos Stencil (SIL Open Font License), with licences in `fonts`.
