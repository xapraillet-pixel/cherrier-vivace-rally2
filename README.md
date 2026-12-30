# Cherrier FCV Vivace Rally2 "RWr2"

A factory-style Rally2 car for BeamNG.drive, built on the Cherrier Vivace.

**Experimental: first trial version.** The car is a prototype. It has been checked by calculation and crash simulation outside the game, and earlier builds have been driven in the game. This exact build has not been driven in the game yet. Expect bugs.

Full documentation with pictures and working displays: https://www.raceware.dev/vivace-rwr2

![Gravel and asphalt versions](images/gravel_and_asphalt.jpg)
![Asphalt version, side](images/asphalt_side.jpg)

*Studio renders of the models in the mod, made outside the game, before the tow rings were added.*

## Install

You need Windows and your own copy of BeamNG.drive. This version is made for **game version 0.41**.

1. Click **[Download ZIP](https://github.com/xapraillet-pixel/cherrier-vivace-rally2/archive/refs/heads/main.zip)**.
2. Right-click the ZIP, choose **Extract All**. Do not run the installer from inside the ZIP.
3. Close BeamNG.drive.
4. In the extracted folder, double-click **`install.bat`**. If Windows shows a blue warning, it is because the file is not signed: click *More info*, then *Run anyway*. You can open `installer/install.ps1` in Notepad to read what it does.
5. Wait for the green **Done** line, about a minute.
6. Start the game: **Vehicles > Cherrier Vivace**, then pick a **Rally2** configuration (gravel, asphalt, snow, or service on its stands).

Copying the `mod` folder by hand does not work: the body panels and the physics files are missing until the installer has built them.

**What the installer does.** Some parts of the car are adapted from the game's own Vivace, so they are not in this
repository. The installer reads them from your copy of the game, applies our changes, and puts the finished car in your mods folder
(`mods/unpacked/cherrier_rally2`). It never changes the game's own files and needs no administrator rights.

**Update:** download the ZIP again and run `install.bat`. Your previous version is kept in a `cherrier_rally2_old_...` folder, next to the `mods` folder.

**Uninstall:** delete the folder `%LOCALAPPDATA%\BeamNG\BeamNG.drive\current\mods\unpacked\cherrier_rally2`.

### If it does not work

| Message | What to do |
|---|---|
| Game not found | Paste the path of the folder that contains `BeamNG.drive.exe` |
| BeamNG user folder not found | Start the game once, close it, then run the installer again |
| Your version of BeamNG.drive does not match | The game was updated or modified. Update it or verify its files, or wait for a new release here |

## What it is

- 1.6 turbo engine with a 32 mm restrictor: 295 hp and 432 Nm (calculated), anti-lag and launch control
- 5-speed sequential gearbox, four-wheel drive, 1,283 kg dry on gravel with a spare wheel on board
- Two working displays and a button box, with road, warm-up and stage modes
- Gravel, asphalt and studded snow set-ups, and a service version on stands
- Roll cage, bucket seats, fire system, battery cut-off, fuel cell inside the cabin, one or two spare wheels, tools
- Tow rings front and rear, fixed to the body behind a hole in each bumper
- Night-stage light pod, to add in the parts menu
- Five liveries with their numbers and crews: Raceware 99, Works 9 (colourable), Oilex 34, Blastr 77 and Unlimited 7

## Keys

| Key | What it does |
|---|---|
| Alt + G | Next mode: road, warm-up, stage |
| Alt + K | Launch control: then full throttle, and tap the handbrake to go |
| Alt + J | Anti-lag: high, low, off |
| Alt + R | Wet map |
| Alt + B, Alt + Y | Brake bias to the front, to the rear |
| Alt + C | Co-driver map light |
| Alt + X | Service stands: take away or put back |

## Known issues

- An "Instability detected" message appeared during a test. The probable cause is corrected in this version, but not confirmed in the game.
- The gravel mudflaps used to flutter at speed. They were stiffened and have not been driven since.
- The crash damage of the front grille can look odd.
- The tow rings are new: hooking a strap to them has not been tried in the game yet.
- The handling has had little testing on full stages, and the grip of the studded tyres is an estimate.

Found something else? Open an issue: say what you were doing, and add a screenshot and your `beamng.log` file.

## What is in this repository

| Folder | Content |
|---|---|
| `install.bat`, `installer/` | The installer, and the recipe it follows: references to positions in the game's files, plus our own values |
| `mod/` | Our 3D models, textures, sounds, Lua controllers and configurations |
| `tools/` | The Python and Blender scripts that build, check and simulate the car (comments in French), and `make_zip.bat`, which packs the finished car into one ZIP |
| `images/` | Preview renders |

## Rights

Our own work: all rights reserved for now. No licence has been chosen yet.

BeamNG.drive, the Cherrier Vivace and all original game content belong to BeamNG GmbH. The Cherrier emblem and the
fictional sponsor logos on the liveries (Oilex, Blastr, Dreid, Selecta and others) are redrawn from the game's artwork and also belong to BeamNG GmbH. This project
is unofficial and not affiliated with or endorsed by BeamNG.
