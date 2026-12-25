---
title: "Conventions"
description: "The units and formats below hold everywhere in Actuate: in programs, in the HTTP and WebSocket API, in MCP, in the clients and in the configuration files...."
chapter: "3"
weight: 3
---

The units and formats below hold everywhere in Actuate: in programs, in the HTTP and
WebSocket API, in MCP, in the clients and in the configuration files. Where a chapter uses
something else, it says so.

## Units

| Quantity | Unit |
|---|---|
| Rotary joint position | degrees |
| Prismatic joint position | mm |
| Cartesian position (x, y, z) | mm |
| Orientation (rx, ry, rz) | degrees, XYZ Euler angles (below) |
| Joint velocity, acceleration, jerk | deg/s, deg/s², deg/s³ (mm/s, mm/s², mm/s³ for a prismatic joint) |
| Tool (Cartesian) velocity, acceleration, jerk | mm/s, mm/s², mm/s³ |
| Time | seconds, except where a field or chapter states milliseconds |
| Mass | kg |
| Joint torque | N·m (N for a prismatic joint) |
| Gripper position | percent: 0 open, 100 closed |

**Joints are in degrees** at every interface, although the URDF in a robot package states
joint limits in radians, as the URDF format requires. A joint value of 90 is a quarter turn.

**A joint vector has one entry per moving joint of the robot**, in the order of the robot
package. A six-joint arm takes `[j1, j2, j3, j4, j5, j6]`; a five-joint arm such as the
SO-101 takes five values; a seven-joint arm such as the FR3 takes seven.

## Poses

A pose is a list of six numbers:

```
[x, y, z, rx, ry, rz]
```

`x`, `y` and `z` are the position in mm. `rx`, `ry` and `rz` are the orientation as XYZ Euler
angles in degrees. Every pose has the same six numbers, also on a robot with fewer than six
joints.

A pose is stated in a frame. Without one it is in the robot's base frame, or in the frame a
program has made active with `robot.set_frame` (chapter 6). The pose is that of the active
tool's TCP (chapter 7).

```python
tcp = robot.get_tcp()              # the TCP in the robot's base frame
robot.move_to_tcp([300, 0, 200, 180, 0, 0])
robot.get_tcp(frame="cell")        # the TCP in the cell frame
```

### Orientation: XYZ Euler angles

The rotation of a pose `[x, y, z, rx, ry, rz]` is

```
R = Rx(rx) · Ry(ry) · Rz(rz)
```

where `Rx(a)` is a rotation by `a` degrees about the X axis, and so on. Read from left to
right, the frame turns about its own axes as they move:

1. first by `rx` about X;
2. then by `ry` about the new Y;
3. then by `rz` about the newest Z.

The same rotation, read from right to left, turns by `rz` about the fixed Z axis of the
reference frame, then by `ry` about the fixed Y, then by `rx` about the fixed X.

**Example.** The pose `[300, 0, 200, 0, 90, 0]` puts the TCP at x = 300 mm, y = 0, z = 200 mm,
turned 90° about Y. The tool's Z axis, which points along the base's Z axis at
`[300, 0, 200, 0, 0, 0]`, then points along the base's +X axis: the tool points away from the
robot, horizontally. The pose `[300, 0, 200, 180, 0, 0]` turns the tool 180° about X instead,
so its Z axis points down, along the base's −Z.

A pose the controller reports may give the same orientation with other angles than the
ones you sent. The angles are a description of the rotation, not a path to it.

At `ry` = ±90° the X and Z rotations turn about the same axis, so `rx` and `rz` are not
independent there: `[0, 0, 0, 30, 90, 0]` and `[0, 0, 0, 0, 90, 30]` are the same
orientation. For this reason Cartesian rotation jogs ([chapter 11](../jogging/)) turn the tool
about its own X, Y or Z axis through the TCP instead of stepping one Euler angle.

### Where else poses appear

The same format and convention are used for:

- Cartesian targets (chapter 4);
- a robot's `base` in `cell.json` (chapter 4) and frames in `frames.json` (chapter 6);
- a tool's `pose` on the flange in `cell.json` (chapter 7).

## Speeds and limits

Each joint and the tool's Cartesian motion have a maximum velocity, acceleration and jerk.
The robot package supplies defaults; a cell's `dynamics.json` sets its own. In
`dynamics.json`, `J1` to `J6` are the joints, in degrees, and `CART` is the tool's point, in
mm:

```json
"CART": { "maxVelocity": 250, "maxAcceleration": 1000, "maxJerk": 5000 },
"J1":   { "maxVelocity": 140, "maxAcceleration": 560,  "maxJerk": 4200 }
```

That is 250 mm/s, 1000 mm/s² and 5000 mm/s³ for the tool, and 140 deg/s, 560 deg/s² and
4200 deg/s³ for joint 1. Chapter 9 lists every field.

**Speed factors** scale the time of a motion: at 0.5 it takes the same path in twice the time.
Two are multiplied:

| Factor | Set by | Lasts |
|---|---|---|
| The operator's **speed override** | The speed slider in the clients, `POST /api/speed {"speed": 0.5}`, MCP's `set_speed_override` | Until it is changed or the controller restarts |
| The program's factor | `robot.set_speed(0.5)` | Until the program ends; the next program starts at 1.0 |

With the override at 0.5 and `robot.set_speed(0.5)`, motion runs at a quarter of its planned
speed. Both are 1.0 by default, except that a robot package can set the override at start
(`default_speed`, chapter 5). Jogging has its own speed, a percentage in the clients
([chapter 11](../jogging/)).

A factor is a fraction, not a percentage: `set_speed(50)` runs at 50 times full speed. Values
above 1 are accepted, to run faster in simulation; motion then exceeds its limits in wall time.
The limit monitor measures in the plan's own time, so it does not report that (chapter 9). In
manual reduced mode (chapter 9) the product is at most 1.

## Sim mode and real mode

A cell runs in one of two modes, set by `mode` in the `robot` entry of `cell.json`:

```json
"robot": { "package": "irb1200", "mode": "real" }
```

| Mode | What it drives |
|---|---|
| `"sim"` | No hardware. The controller's own simulation follows the commanded motion. |
| `"real"` | The robot package's hardware profile, with the cell's `hardware` block over it. The controller opens the driver and the physical robot moves. |

In both modes the controller plans and checks motion the same way, and every client and
program works the same way. What moves the simulated robot moves the real one.

- A cell in real mode whose hardware cannot be resolved, for example a hardware profile the
  package does not have, does not start. What happens when the driver is known but its device
  does not open is in chapter 10, "Selecting the driver".
- A cell without `mode`, as older files are written, is read from its `hardware` block: a
  driver of `none`, or neither a profile nor a driver, is simulation; a profile or a driver
  is real.
- A cell in real mode starts in the operating mode *manual reduced*, which holds the tool to
  250 mm/s (chapter 9, "Operating modes").
- The controller logs its mode at start, for example `Cell 'line-1': irb1200, real`, and the
  driver it opened. The VS Code extension shows the mode in its *Cells* view.

To run a program on a real robot's cell in simulation first, copy the cell and set
`"mode": "sim"` in the copy. Chapter 10 covers hardware, drivers and motor power.
