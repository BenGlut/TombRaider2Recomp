# Tomb Raider II Recompiled 0.2.0

New: **HD textures**, made on your computer from your own disc. In the launcher's Mods page, turn on **HD Textures (from your disc)** and press
Play: the pack is made once (about 3 minutes on a Mac mini M4, 1.5 GB), with a progress bar.

- Levels, screens and menus, four times larger, in two passes: a clean-up that rounds the outlines, then an AI that smooths them (graphics card
  with Vulkan or Metal; Real-ESRGAN is downloaded once, about 50 MB).
- Films, the backdrops of the start menu and the anti-piracy screen keep their original pictures. Not every draw is replaced: in Lara's house a
  third of the textured draws stay as they were.
- With HD textures the game takes up to 1.3 GB of memory.
- The console's dithering pattern is now off (its dots covered the textures); Display > Dithering in the game's menu brings it back.
- To update from 0.1.0: unzip the new kit over the same folder, open the game and click **Generate & rebuild** again. Your saves stay.

Early version, played by a script on macOS: the end of the first level was tested by moving Lara to the exit with a memory write (statistics, save
screen and Venice follow); the other levels are not tested. The French disc is not supported yet.

You need your own disc image (`.cue` with its 61 `.bin` files). No game data is included.
