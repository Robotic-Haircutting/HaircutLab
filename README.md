# HaircutLab

An interactive, browser-based walkthrough of two robotic haircutting systems: **TeleHairing**, a phone-based teleoperation system, and **RoboHairSim**, a haircutting simulator. It shows how each system is put together and what every part does.

**Open it:** <https://robotic-haircutting.github.io/HaircutLab/>

![HaircutLab overview](docs/screenshot.jpg)

## What's inside

**[TeleHairing teleoperation](https://github.com/Robotic-Haircutting/TeleHairing_client)**
A barber moves a hand-held phone in front of a fixed AprilTag at a remote site. The pose is relayed through the cloud to the robot side, where a UR10e arm with a clipper reproduces the motion next to a mannequin head. A safety boundary around the head keeps the clipper outside.

**[RoboHairSim simulator](https://github.com/Robotic-Haircutting/RoboHairSim)**
A scanned mannequin head with simulated hair. Toolpaths are planned per scalp region, executed by a simulated robot arm in three mounting options, and evaluated layer by layer.

## How to use it

- Switch between the two systems at the top.
- Pick a part on the left. The 3D scene on the right moves to that part and highlights it.
- Several parts have small interactive demos: teleoperate the robot by dragging a pad, adjust motion smoothing, see how the clipper decides which hairs it cuts, plan toolpaths, slide the robot along a circular rail, or replay a planned haircut.

The page is fully static and runs in any modern desktop browser. It needs an internet connection to load Three.js from a CDN.

## Run locally

```bash
git clone https://github.com/Robotic-Haircutting/HaircutLab.git
cd HaircutLab
python3 -m http.server 8000
```

Then open <http://localhost:8000/>.

## Related repositories

- [RoboHairSim](https://github.com/Robotic-Haircutting/RoboHairSim): the simulator and benchmark dataset
- [TeleHairing_client](https://github.com/Robotic-Haircutting/TeleHairing_client): client code of TeleHairing
- [Robotic-Haircutting-Overview](https://github.com/Robotic-Haircutting/Robotic-Haircutting-Overview): publications and research materials

## Data and licence

The head scan, hair and toolpath data in `assets/` come from [RoboHairSim](https://github.com/Robotic-Haircutting/RoboHairSim) and are licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) (non-commercial use only). The seated person in the TeleHairing scene is an illustration only; the body is based on [Universal Base Characters](https://quaternius.com/packs/universalbasecharacters.html) by Quaternius (CC0). The 3D scene is built with [Three.js](https://threejs.org/).
