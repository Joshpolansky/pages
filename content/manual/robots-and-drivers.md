---
title: "Robots and Drivers"
description: "This appendix describes robot packages, hardware drivers, grippers, devices and cameras that come with the controller. Status says how far each has been..."
chapter: "C"
weight: 1067
---

This appendix describes robot packages, hardware drivers, grippers, devices and cameras that come with the
controller. *Status* says how far each has been used, so that you know what still needs care.

## Robot packages

The controller comes with these, among others:

| | Rodot | SO-101 | Franka Research 3 | ABB IRB 1200-7/0.7 | KUKA LBR iiwa 14 R820 | AgileX PiPER | SCARA | Delta |
|---|---|---|---|---|---|---|---|---|
| Package id | `rodot` | `so101` | `fr3` | `irb1200` | `iiwa14` | `piper` | `scara` | `delta` |
| Joints | 6 | 5, and a jaw | 7 | 6 | 7 | 6 | 4 | 4 |
| Payload, reach (the maker's) | — | — | 3 kg, 855 mm | 7 kg, 700 mm | 14 kg, 820 mm | 1.5 kg, 626 mm | —, 550 mm | — |
| Tool link | `tool0` | `gripper_frame_link` | `fr3_hand_tcp` | `tool0` | `tool0` | `link6` | `tool0` | None: no URDF |
| Home, degrees | 0, −38.6, 69.8, 0, −63.1, 0 | 0, −60, 45, 60, 0, jaw 0 | 0, −45, 0, −135, 0, 90, 45 | 0, 0, 0, 0, 30, 0 | 0, 30, 0, −60, 0, 90, 0 | 0, 100, −60, 0, 55, 0 | −40, 80, −50 mm, −40 | 20, 20, 20, 0 |
| Speed override at the start | 1.0 | 1.0 | 0.5 | 1.0 | 0.5 | 0.5 | 0.5 | 0.5 |
| Collision margin | 3 mm | 3 mm | 10 mm | 10 mm | 10 mm | 10 mm | 5 mm | **No checks** |
| Masses in the URDF | Placeholders | Yes | Yes | None | None | Yes, not checked | None | No URDF |
| Hardware profile | `sts` | `sts` | None: simulation only | `egm` | None: simulation only | None: simulation only | None: simulation only | None: simulation only |

Joint ranges, in degrees, from each package:

| Joint | Rodot | SO-101 | FR3 | IRB 1200 | iiwa 14 | PiPER | SCARA | Delta |
|---|---|---|---|---|---|---|---|---|
| J1 | −180 to 180 | −110 to 110 | −157.2 to 157.2 | −170 to 170 | −170 to 170 | −150 to 124.2 | −150 to 150 | −45 to 90 |
| J2 | −90 to 90 | −100 to 100 | −102.2 to 102.2 | −100 to 130 | −120 to 120 | 0 to 179.9 | −145 to 145 | −45 to 90 |
| J3 | −150 to 150 | −96.8 to 96.8 | −166.2 to 166.2 | −200 to 70 | −170 to 170 | −170 to 0 | −200 to 0 mm | −45 to 90 |
| J4 | −180 to 180 | −95 to 95 | −174.3 to −8.7 | −270 to 270 | −120 to 120 | −100 to 100 | −360 to 360 | −360 to 360 |
| J5 | −90 to 90 | −157.2 to 162.8 | −160.8 to 160.8 | −130 to 130 | −170 to 170 | −69.9 to 69.9 | — | — |
| J6 | −180 to 180 | — | 31.2 to 258.8 | −360 to 360 | −120 to 120 | −120 to 120 | — | — |
| J7 | — | — | −172.8 to 172.8 | — | −175 to 175 | — | — | — |

A package's or a cell's `limits.json` can narrow these ([chapter 9](../limits/)). The SO-101 package has
one.

- **Rodot** is a small desktop arm on serial servos, and the robot of the demonstration cell. Its masses are
  not measured, so torques computed for it mean nothing.
- **SO-101** is the arm of the LeRobot project. With five joints it cannot turn the tool freely: it gives up
  the heading ([chapter 5](../robot-packages/)). Its sixth servo is the jaw, which the package describes as a
  gripper.
- **Franka Research 3** has a spare joint ([chapter 5](../robot-packages/)). Its Franka Hand is a fixed,
  half-open shape. There is no driver for the real arm. The package brings a shelf and a part as its scene.
- **IRB 1200** has no masses, so torque limits and payload have no effect on it.
- **LBR iiwa 14** has a spare joint, like the FR3, and no masses, like the IRB 1200. There is no driver for the real arm.
- **PiPER** comes without its gripper. Some of its joint ranges differ between the maker's files and published lists:
  the package's `README.md` names them. There is no driver for the real arm.
- **SCARA** is our own design, not a maker's robot: two arms of 300 and 250 mm, a 200 mm stroke and a turning tool that
  stays vertical ([chapter 5](../robot-packages/)). Its speeds and accelerations are chosen, typical of the kind.
- **Delta** is our own design too: arms of 350 mm, rods of 800 mm and a turning tool that stays vertical. It has
  `kinematics` in place of a URDF ([chapter 5](../robot-packages/)), **no collision checks**, and no 3D model yet.

Other robots can be added as packages of your own ([chapter 5](../robot-packages/)), with up to 8 moving
joints.

The names of makers and robots belong to their owners. Listing a robot here does not mean that its maker
supports or approves of its use with Actuate.

## Hardware drivers

| Driver | For | Measures | Motor power | Hand guiding | Status |
|---|---|---|---|---|---|
| `egm` | ABB robots with six joints and the EGM option, over the network | Joints, every cycle | The robot controller's motors, through RWS | No | Run on one IRB 1200 with an IRC5, in manual reduced speed |
| `sts_serial` | Arms with one Feetech STS servo per joint, on a serial port | Joints, load and current with `read_ms` | The servos' torque | Yes | Used on an SO-101. The automatic tests use a simulated servo |
| `none` | Simulation | — | — | No | |

[Chapter 10](../hardware/) describes their configuration, and what of it has not been tried on hardware.

## Grippers

| Type | For | Status |
|---|---|---|
| `axis` | A jaw on an extra axis of the robot's driver | Used on the SO-101's jaw |
| `robotiq_rws` | A Robotiq gripper connected to an ABB robot controller, through its signals | Used on one gripper |
| `sim` | Simulation | |

## Devices for inputs and outputs

| `io` type | For | Notes |
|---|---|---|
| `ethernet_ip` | A PLC that scans the controller as an EtherNet/IP adapter | One per cell. Not on macOS. Tested with simulated devices only |
| `ethercat` | EtherCAT devices on a network adapter of their own | Needs Npcap on Windows. Tested with simulated devices only |
| `rws` | Signals of an ABB robot controller with RWS 1.0 (IRC5) | Also provides the `abb` module, which has been used on an IRC5. Input and output points have been tested with simulated devices only |
| `sim` | Simulated points | |

## Cameras

| `driver` | For |
|---|---|
| `basler` | Basler cameras, by IP address or serial number, through the maker's pylon software |
| `pattern` | A generated test picture |

The standard controller has no `basler` driver, and others can be left out too. One that is missing is reported in the log at the
start, as `this build has no …` ([chapter 32](../troubleshooting/)).
