# Cherrier Vivace Rally2

A factory-style Rally2 car for BeamNG.drive, built on the Cherrier Vivace.

**Work in progress.** This is an early version: it passes our checks outside the game, but this exact build has not been driven in the game yet.

![Driver side](images/driver_side.jpg)
![Co-driver side](images/codriver_side.jpg)

*Studio renders made outside the game.*

## Install

You need Windows and your own copy of BeamNG.drive. This version is made for **game version 0.41**.

1. Click **[Download ZIP](https://github.com/xapraillet-pixel/cherrier-vivace-rally2/archive/refs/heads/main.zip)**.
2. Right-click the ZIP, choose **Extract All**. Do not run the installer from inside the ZIP.
3. Close BeamNG.drive.
4. In the extracted folder, double-click **`install.bat`**. If Windows shows a blue warning, it is because the file is not signed: click *More info*, then *Run anyway*. You can open `installer/install.ps1` in Notepad to read what it does.
5. Wait for the green **Done** line, about a minute.
6. Start the game: **Vehicles > Cherrier Vivace**, then pick a **Rally2** configuration (asphalt, gravel or snow).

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

- 1.6 turbo engine with a 32 mm restrictor, anti-lag and launch control
- 5-speed sequential gearbox
- Working dashboard and steering wheel buttons, with road, warm-up and stage modes
- Gravel, tarmac and studded snow set-ups
- Roll cage, bucket seats, spare wheels, tools and a night-stage light pod
- Colourable works livery

## What is in this repository

| Folder | Content |
|---|---|
| `install.bat`, `installer/` | The installer, and the recipe it follows: references to positions in the game's files, plus our own values |
| `mod/` | Our 3D models, textures, sounds, Lua controllers and configurations |
| `tools/` | The Python and Blender scripts that build, check and simulate the car (comments in French) |
| `images/` | Preview renders |

## Rights

Our own work: all rights reserved for now. No licence has been chosen yet.

BeamNG.drive, the Cherrier Vivace and all original game content belong to BeamNG GmbH. The Cherrier emblem and the
fictional sponsor logos on the livery are redrawn from the game's artwork and also belong to BeamNG GmbH. This project
is unofficial and not affiliated with or endorsed by BeamNG.
