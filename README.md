# Cherrier Vivace Rally2

A factory-style Rally2 car for BeamNG.drive, built on the Cherrier Vivace. Work in progress.

![Driver side](images/driver_side.jpg)
![Co-driver side](images/codriver_side.jpg)

*Studio renders made outside the game.*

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
| `mod/` | Our own 3D models, textures, sounds, Lua controllers and configurations |
| `tools/` | The Python and Blender scripts that build, check and simulate the car (comments in French) |
| `images/` | Preview renders |

## What is not here, and why

**This is not an installable mod.** Some parts of the car are adapted from the game's own Vivace: the body panels
(bumpers, wings, doors, sills, bonnet) and the JBeam physics files. They contain BeamNG data, so they are not
published here. The scripts in `tools/` generate the JBeam files from your own copy of the game. They expect the
original working folders and need their paths adapted.

## Rights

Our own work: all rights reserved for now. No licence has been chosen yet.
BeamNG.drive, the Cherrier Vivace and all original game content belong to BeamNG GmbH. This project is unofficial
and not affiliated with or endorsed by BeamNG.
