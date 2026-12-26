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

| | Rodot | SO-101 | Franka Research 3 | ABB IRB 1200-7/0.7 |
|---|---|---|---|---|
| Package id | `rodot` | `so101` | `fr3` | `irb1200` |
| Joints | 6 | 5, and a jaw | 7 | 6 |
| Payload, reach (the maker's) | — | — | 3 kg, 855 mm | 7 kg, 700 mm |
| Tool link | `tool0` | `gripper_frame_link` | `fr3_hand_tcp` | `tool0` |
| Home, degrees | 0, −38.6, 69.8, 0, −63.1, 0 | 0, −60, 45, 60, 0, jaw 0 | 0, −45, 0, −135, 0, 90, 45 | 0, 0, 0, 0, 30, 0 |
| Speed override at the start | 1.0 | 1.0 | 0.5 | 1.0 |
| Collision margin | 3 mm | 3 mm | 10 mm | 10 mm |
| Masses in the URDF | Placeholders | Yes | Yes | None |
| Hardware profile | `sts` | `sts` | None: simulation only | `egm` |

Joint ranges, in degrees, from each package's URDF:

| Joint | Rodot | SO-101 | FR3 | IRB 1200 |
|---|---|---|---|---|
| J1 | −180 to 180 | −110 to 110 | −157.2 to 157.2 | −170 to 170 |
| J2 | −90 to 90 | −100 to 100 | −102.2 to 102.2 | −100 to 130 |
| J3 | −150 to 150 | −96.8 to 96.8 | −166.2 to 166.2 | −200 to 70 |
| J4 | −180 to 180 | −95 to 95 | −174.3 to −8.7 | −270 to 270 |
| J5 | −90 to 90 | −157.2 to 162.8 | −160.8 to 160.8 | −130 to 130 |
| J6 | −180 to 180 | — | 31.2 to 258.8 | −360 to 360 |
| J7 | — | — | −172.8 to 172.8 | — |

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
