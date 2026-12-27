---
title: "Robot Packages"
description: "A robot package describes one robot model: its kinematics, its default limits, its 3D model, its starter targets and the hardware it can be driven by. A..."
chapter: "5"
weight: 5
---

A **robot package** describes one robot model: its kinematics, its default limits, its 3D
model, its starter targets and the hardware it can be driven by. A cell names a package by
its id:

```json
"robot": { "package": "irb1200", "mode": "sim" }
```

## Where packages are found

A package is a folder named by its id. The controller looks for it in this order, and the
first package of an id wins:

1. `robots/` in the cell folder;
2. `robots/` in the project folder;
3. the user's library: the folder named by the environment variable `ACTUATE_USER_ROBOTS`,
   else `~/.actuate/robots` (`%USERPROFILE%\.actuate\robots` on Windows);
4. the packages bundled with the controller (`data/robots` beside its `bin` folder).

The log names the folders it searched and where it found the robot at start, for example
`Robot: rodot (package, bundled)`.

When the package a cell names cannot be read, the cell does not start, and the error lists everything
that is wrong with the package:

```
cell.json: robot.package: "mybot" cannot be used: .../robots/mybot/robot.json: visual is required
(a .glb, or a procedural .json); home is required (one value per axis)
```

For an id that is in none of the folders, the error lists the ids that were found.

A package found only in the user's library is found only by a controller on the same machine.
To take a project to another machine, copy the package into the project's `robots/`.

### Bundled packages

Among others:

| Id | Robot | Joints | Notes |
|---|---|---|---|
| `rodot` | Rodot, a small desktop arm on STS serial servos | 6 | `sts` hardware profile. The URDF's masses are placeholders. |
| `so101` | LeRobot SO-101 | 5 (and a locked gripper joint) | `sts` hardware profile. Gives up the tool's heading; gripper built in. URDF with masses. |
| `irb1200` | ABB IRB 1200-7/0.7 | 6 | `egm` hardware profile. URDF without masses. |
| `fr3` | Franka FR3 | 7 | Simulation only: no hardware profile. Default speed 0.5. |
| `irb2400` | ABB IRB 2400-12/1.55 | 6 | Simulation only. A parallelogram drives the elbow. URDF without masses. |
| `m900ib700` | Fanuc M-900iB/700 | 6 | Simulation only. A parallelogram drives the elbow. URDF without masses. |
| `iiwa14` | KUKA LBR iiwa 14 R820 | 7 | Simulation only. Default speed 0.5. URDF without masses. |
| `piper` | AgileX PiPER, without its gripper | 6 | Simulation only. Default speed 0.5. |
| `scara` | A SCARA of our own design | 4 (one slides) | Simulation only. Default speed 0.5. The tool stays vertical. URDF without masses. |
| `delta` | A delta of our own design | 4 (three arms and a turn) | Simulation only, **without collision checks** and without a 3D model. Default speed 0.5. The tool stays vertical. |

[Appendix C](../robots-and-drivers/) says more about each robot and what drives it.

## The package folder

```
robots/irb1200/
  robot.json         the manifest
  irb1200.urdf       kinematics, joint limits, collision shapes, masses where given
  dynamics.json      default motion limits
  limits.json        optional: default software position limits
  targets.json       starter targets (read-only)
  IRB1200.glb        the 3D model the views load
  programs/          demo programs
```

### robot.json

```json
{
  "version": 1,
  "id": "rodot",
  "name": "Rodot",
  "vendor": "Actuate",
  "package_version": "1.0.0",
  "axes": {
    "count": 6,
    "names": ["joint_1", "joint_2", "joint_3", "joint_4", "joint_5", "joint_6"],
    "units": ["deg", "deg", "deg", "deg", "deg", "deg"]
  },
  "urdf": "rodot.urdf",
  "tool_link": "tool0",
  "visual": { "file": "rodot-z.glb", "kind": "glb" },
  "home": [0, -38.6, 69.8, 0, -63.1, 0],
  "default_speed": 1.0,
  "dynamics": "dynamics.json",
  "targets": "targets.json",
  "programs": "programs"
}
```

| Key | |
|---|---|
| `id` | The package id; must be the folder's name. |
| `name`, `vendor`, `package_version`, `description` | Shown in the clients. |
| `axes` | The URDF's moving joints, base to tool: `count`, `names` (URDF joint names) and `units` (`deg` for revolute, `mm` for prismatic; default `deg`). |
| `locked_joints` | Joints held at their `home` value. The controller plans without them, and targets carry the other joints only. |
| `urdf` | The URDF file. |
| `kinematics` | In place of `urdf`, for a robot that a URDF cannot hold (below). |
| `tool_link` | The URDF link that is the flange, the frame tools are mounted on. Default `tool0`. When the URDF has no such link the cell does not start, and the error names the links at the end of a chain. |
| `visual`, `visual_alternates` | The 3D model the views load, and other models to choose from. May be left out beside `kinematics`: the views then draw no robot. |
| `home` | The home position, one value per axis, locked joints included. |
| `default_speed` | The speed override set when the robot is loaded (1.0 is full speed). |
| `dynamics` | Motion limits used when the cell has no `dynamics.json` (chapter 9). Default `dynamics.json`. Without either file, see below. |
| `targets` | Starter targets, read-only, in the targets format (chapter 4). Default `targets.json`. |
| `programs` | Demo programs: `.py` for the controller, `.js` for the browser demo. |
| `orientation` | For a robot with fewer than six joints: the rotation it gives up, or the only one it has (below). |
| `coupling` | For a robot whose motors do not each turn one joint: how they turn (below). |
| `collision` | Collision spheres, allowed link pairs and the default margin (chapter 8). |
| `scene` | Boxes drawn and checked in a cell that has no `scene` of its own (chapter 8). |
| `equipment` | What is built into the robot, as `cell.json` keys: the SO-101's `gripper` (chapter 10). |
| `playground` | The gripper, boxes and tool camera of the web client's **Physics** view (below). |
| `hardware_profiles` | Named hardware blocks a cell can drive in real mode (below). |

Readers accept keys they do not know. [Appendix A](../configuration-reference/) lists every key.

A cell can override `home` and `tool_link` in its `robot` block. The package's `base_pose`
is no longer read: where a robot stands is its `base` in `cell.json` (chapter 4). A package
that still has `base_pose` loads, with a warning in the log.

### The URDF

The URDF gives the kinematics (joint axes and origins), the mechanical joint limits, and
optionally collision shapes and link masses. Its limits are in radians and metres, as the
URDF format requires; the controller converts them, and everything above the URDF is in
degrees and mm (chapter 3).

- **Masses** are needed for joint torques (chapter 9). The `so101` and `fr3` URDFs have
  them; `irb1200` does not. Those of the `rodot` are placeholders, so torques computed for it mean
  nothing.
- A joint's `effort` in the URDF is not used as a torque limit.
- Box, cylinder and sphere collision shapes become collision spheres. A link whose shape is
  a mesh, or that is drawn as a mesh and has none, needs spheres in `robot.json` (chapter 8). Until it has them the robot moves, but
  collision checking does not cover that link. The 3D view and the extension's *Collision
  Checking* row name such links.

### A robot without a URDF

A URDF is a chain of links, so it cannot hold a delta, whose three arms carry one platform. The
package of such a robot has `kinematics` in place of `urdf` (mm and degrees):

```json
"kinematics": {
  "type": "delta",
  "base_radius": 200, "arm": 350, "platform_radius": 50, "rod": 800,
  "arm_limits": [-45, 90], "max_ball_angle": 60,
  "turn_axis": true, "turn_limits": [-360, 360]
}
```

| Key | |
|---|---|
| `type` | `delta` is the only one. |
| `base_radius` | From the middle of the base to each motor's axis. |
| `arm`, `rod` | Lengths of the arms and of the rods. |
| `platform_radius` | From the middle of the platform to where the rods hold it. |
| `arm_limits` | Optional: the arms' range. 0 is level, positive is down. |
| `max_ball_angle` | Optional: how far the rods may swing sideways in their ball joints. |
| `turn_axis`, `turn_limits` | Optional: `true` adds a fourth joint that turns the tool, and its range. |

The other four keys are required; a key that is not known is refused. `tool_link`, `locked_joints`,
`orientation` and `coupling` do not go with `kinematics`, and the cell's `robot.tool_link` is refused.

- The base frame lies in the plane of the motors, so the tool's `z` is negative. The TCP is the
  middle of the platform, pointing straight down (`rx` = 180). For a tilted pose the TCP goes to
  the position and the tool stays upright; the program's output says so ("A robot that turns its tool
  one way only", below).
- Such a robot cannot stand at every combination of joints within its limits. Joints it cannot
  stand at are refused with the reason, when they are set, added as a waypoint, or on the way of
  a joint move: `waypoint 3 is refused: the rods of arm 1 would swing 40.4 deg sideways, past their
  ball joints' 30`.
- **It has no collision checks:** not against itself, its tool, the scene or other robots. The 3D
  view, the extension's *Collision Checking* row, `GET /api/collision` (`robot_checked`) and the MCP
  tool `get_robot_info` (`collision_checks`) say so, as do the *Cell* view and the phone page, and
  `robot.collision_enabled()` is False. The other robots of its cell are not checked against it either.
- It cannot ride with a moving frame, use `plan_to`, or be loaded into Isaac Sim.

### Without dynamics.json

In simulation, a robot without a `dynamics.json` gets motion limits made from its URDF:

| Limit | Value |
|---|---|
| Joint velocity | The joint's `velocity` in the URDF; 60 deg/s (100 mm/s for a linear joint) when it has none, or one above 1000 deg/s (10 m/s), which is a placeholder |
| Joint acceleration | 4 times the velocity, per second. A URDF does not give one |
| Joint jerk | 7.5 times the acceleration, per second |
| Tool | 1000 mm/s and 360 deg/s |

They are not the maker's limits. The log says at start that they were derived and from what, and
`GET /api/project/robot` lists them under `derivedDynamics`. A real robot does not get them: without a
`dynamics.json` it keeps the controller's built-in limits, which are very low (5 deg/s).

### Motors that turn with several joints

On an arm with a parallelogram, the third motor turns the forearm against the base, not against the upper arm: it moves
with joint 2 as well as with joint 3. `coupling` says how the motors turn with the joints: `motors = matrix * joints + offset`,
with a row per motor and a column per moving joint. This is the ABB IRB 2400's, whose motor 3 is J2 + J3:

```json
"coupling": {
  "matrix": [
    [1, 0, 0, 0, 0, 0],
    [0, 1, 0, 0, 0, 0],
    [0, 1, 1, 0, 0, 0],
    [0, 0, 0, 1, 0, 0],
    [0, 0, 0, 0, 1, 0],
    [0, 0, 0, 0, 0, 1]
  ]
}
```

- The signs follow the URDF's axes: on the Fanuc M-900iB/700 joint 3 turns the other way, and its row is
  `[0, -1, 1, 0, 0, 0]`.
- `offset` (optional) is the motors' values when every joint is 0.
- A matrix that is not square or cannot be inverted is refused, and the package does not load.
- Programs, targets and the views keep joint values. What the coupling adds is limits of the motors
  ([chapter 9](../limits/) "Motor limits").

### Parts that follow a joint

Some arms have parts beside the chain from base to tool that move with a joint: the back link of a
parallelogram, for example. The 3D model says so itself, so nothing about it is in `robot.json`: a node of the
`.glb` with these `extras` turns about its own Z to `multiplier` times the joint's angle plus `offset`
(degrees). `joint` is the place of the joint among those the controller moves, 1 for the first.

```json
{ "name": "follow_34", "extras": { "follow": { "joint": 3, "multiplier": -1, "offset": 0 } } }
```

`scripts/urdf_to_glb.py` writes it for the URDF's `<mimic>` joints. The controller does not move or check such parts: they have no
collision shapes.

### Equipment

`equipment` holds `cell.json` keys that describe what is built into the robot. The SO-101's
package has its `gripper`. A cell on such a robot has these keys without writing them. A key
the cell does write goes over the package's, key by key, and `null` removes it:

```json
"gripper": { "closed": -10 }
```

```json
"gripper": null
```

### Playground

`playground` describes the toy physics of the web client's 3D view: a gripper on the robot,
boxes to pick up and a tool camera. JavaScript programs use them with `robot.gripper_open()`,
`robot.gripper_close()` and the `robot.camera_...` calls. They exist only in that view: the
controller does not read `playground`, plans nothing around the boxes, and drives no gripper
with it. Without the key, the view has no **Physics** button; without `camera`, no **Tool
camera** button.

```json
"playground": {
  "gripper": { "type": "fingers", "at": [0, 0, 82, 0, 0, 90], "opening": 100, "palm": [130, 50, 50], "finger": [12, 30, 70] },
  "boxes": [
    { "box": [1000, 1200, 150], "at": [1700, 700, 75, 0, 0, 0], "color": "#a07850", "fixed": true },
    { "box": [50, 100, 40], "at": [320, -300, 20, 0, 0, 0], "color": "#b5523b" }
  ],
  "camera": { "at": [0, 16, 10, 0, 0, 0], "fov": 60 }
}
```

Lengths are in mm. A size is along x, y and z, and a pose is `[x, y, z, rx, ry, rz]`.

`gripper` and `camera` sit on an object of the 3D model: the last joint's, or the one named
in `on`. `at` is their pose on it, with z pointing out to the work. `gripper.type` is one of:

| `type` | Holds a box | Keys |
|---|---|---|
| `fingers` | between two fingers that close along x | `opening`, `finger` (size of one), `palm` (size of the body, when the model has none). `model` moves the model's own two fingers instead of drawing any: `fingers` (their names, +x first) and `opening` (the opening the model shows them at). |
| `jaw` | between a joint of the model and a finger that stands still | `jaw`: `joint` (its name), `open` and `closed` (degrees), `box` and `at` (the jaw's gripping part, on that joint). `finger`: `box` and `at`, in the gripper's frame. |
| `suction` | under a plate | `plate` (its size), `reach` (how far under it a box may be) |

`model_parts` names the objects of the model that the gripper's own shapes replace in the
physics, such as fingers that move.

A box's `at` is the pose of its centre in the robot's base frame. One with `"fixed": true`
does not move (a pallet); one with `"loose": true` is nudged and turned by **Shuffle boxes**.

### Hardware profiles

A hardware profile is a named `hardware` block for a driver:

```json
"hardware_profiles": {
  "egm": { "driver": "egm", "port": 6510, "timeout_ms": 500, "max_following_error_deg": 2, "max_lag_ms": 200 }
}
```

In real mode the controller drives the profile named by the cell's `hardware.profile`, or
the package's only profile when it has one. The cell's `hardware` block is merged over it:
objects key by key, lists of objects entry by entry. Anything else in the cell's block
(a number, a string, a list of numbers) replaces the profile's value. So the package gives
what every installation shares, and the cell gives what belongs to the site:

```json
"robot": { "package": "so101", "mode": "real" },
"hardware": { "device": "COM3" }
```

A real-mode cell does not start when its profile cannot be resolved: a profile the package
does not have, several profiles and none named, or a block with no driver. Chapter 10 lists each
driver's keys.

## Switching robots

The extension's *Cells* view (the Robot row, or **Actuate: Switch Robot**) lists the packages
the controller finds and changes the cell's robot. The switch rewrites the `robot` block of
`cell.json`. It is refused while a program runs or the robot moves, and in a cell with
`"robots"` (edit `cell.json` instead).

## Robots with fewer than six joints

A pose has six numbers (chapter 3), and a robot with fewer than six moving joints cannot reach
every orientation. The SO-101 has five, with its gripper joint locked. For such a robot a
Cartesian move puts the TCP exactly at the asked position and reports success. What happens
to the orientation depends on the package.

### A rotation the arm gives up

```json
"orientation": { "free": "heading" }
```

The asked orientation is reached turned about that axis, by whatever angle the TCP's position
leaves the arm. The rest of the orientation is kept exactly.

| `free` | Axis | For |
|---|---|---|
| `"heading"` | The base's Z | An arm whose first joint is a vertical pan, such as the SO-101. The tool keeps its pitch and roll and is carried round the base. |
| `"roll"` | The tool's own Z | An arm with no wrist roll. |
| `{ "axis": [0, 0, 1], "frame": "base" }` | Any axis, in `base` or `tool` | Other arms. |

A tool 45° down while reaching along X stays 45° down when the same orientation is asked for
along Y:

```python
robot.move_to_tcp([0, 221.7, 118.9, 180, 45, 0])   # tilted along X, reached along Y
robot.get_tcp()                                  # exact position, 45 degrees down along Y
```

**Near the axis.** With the tool pointing along the free axis (straight down, for the heading)
it has no heading. Within `near_axis` degrees of the axis (default 10) the nearest orientation
is taken instead; from `tilted` degrees (default 30) the rotation is free; in between, one
gives way to the other:

```json
"orientation": { "free": "heading", "near_axis": 10, "tilted": 30 }
```

### A robot that turns its tool one way only

```json
"orientation": { "only": "heading" }
```

A SCARA turns its tool about the vertical and cannot tilt it. Its package says so with `only`,
which stands alone: it cannot be combined with `free`. `"heading"`, the base's Z, is the only
value. The robot must have four or five moving joints, and each must slide or turn about that axis.

An orientation such a robot cannot have is not an error. For every kind of Cartesian move, target
and path the TCP goes exactly to the position, and the tool turns as near to the asked orientation
as it can. A program's output says so once, at its end, with the largest angle left out:

```
Note: the tool stays vertical on this robot: up to 30 deg of tilt left out
```

Angles below 0.1° are not mentioned, and programs in the browser do not print the note. A position
out of reach is still an error.

A tool asked to point nearly the opposite way, more than 150° off, has no clear nearest turn. It
then keeps the turn it had at the waypoint before.

"Vertical" is the way the tool points on the robot, usually straight down (`rx` = 180).
A tool frame that is itself tilted (chapter 6) is accounted for.

Of the rotation jogs only the one about the vertical works: RZ, unless the jog frame is itself
tilted. The others are refused, and the clients do not show them.

### A package that says nothing

The tool is turned as near the asked orientation as the arm can reach with the TCP at the
position: the smallest single rotation between the two.

### In every case

- Joint moves, joint jogs and joint targets work as on any robot.
- `solve_ik` succeeds with `positionError` about zero and reports the rotation given up as
  `orientationError`. Compare positions only when checking a solved pose on such a robot.
- A Cartesian jog in x, y or z moves the TCP and keeps pitch and roll.
- A line passing close to the base axis turns the base quickly, as a wrist singularity does
  on a six-joint arm. Keep Cartesian moves off the base axis.

## Robots with seven joints

A robot with seven moving joints, such as the Franka FR3, reaches most poses with a family of
joint sets: the elbow can swing about the line from shoulder to wrist with the tool held still.
Something chooses one.

- **Default.** The joints closest to the planned ones. A closed Cartesian loop can come back
  with the elbow turned a little: about 3° a lap on the FR3 in the test suite.
- **A redundancy rule.** The elbow goes where the rule prefers. A rule that depends on the
  pose alone makes the joints repeat on a loop.
- **Planning.** Where either of these would bring a joint near its limit or the arm near the
  scene, the planner looks along the whole path for an elbow that keeps clear (below).

### Rules

In `cell.json`, applied at start:

```json
"robot": {
  "package": "fr3", "mode": "sim",
  "redundancy": { "posture": [0, -45, 0, -135, 0, 90, 45], "avoid_limits": true,
                  "weights": { "posture": 1, "avoid_limits": 3 } }
}
```

or from a program:

```python
robot.set_redundancy(posture=[0, -45, 0, -135, 0, 90, 45])
robot.set_redundancy(posture=[0, -45, 0, -135, 0, 90, 45], avoid_limits=True,
                     weights={"avoid_limits": 3})
robot.set_redundancy(swivel=30)
robot.set_redundancy()        # back to the default
robot.redundancy()            # the rule in force
```

| Key | |
|---|---|
| `posture` | Joints to stay near, along the self-motion (degrees, one per joint). |
| `avoid_limits` | Keep each joint out of the 20 % of its range next to either limit, as far as the self-motion allows. Not every joint can be helped: on the FR3, J4 is fixed by the pose. |
| `swivel` | The elbow angle, in degrees: the angle of the plane through shoulder, elbow and wrist about the shoulder-to-wrist line, measured from the plane through that line and the base's Z axis. |
| `weights` | Weights between the rules set; a missing one is 1. |
| `planning` | How the planner uses the spare joint, or `false` for off (below). |

A rule is set only while the arm is at rest with nothing queued, as a tool is. One set by a
program lasts until the program ends; the rule from before it is then put back. A robot switch
drops it. On a robot with six or fewer joints a rule is kept and does nothing, with one note
in the log.

### Planning with the spare joint

A rule chooses the joints one pose at a time. Along a path that can run a joint onto its limit, or
the elbow into a shelf, where another elbow angle along the same path would have kept clear. On a
seven-joint robot the planner therefore looks along the path, by default:

1. It plans the path by the rule. Where every joint the elbow's swing can move stays at least
   `margin` off its limits, and the arm keeps the collision margin (chapter 8), that is the plan.
2. Otherwise it searches the Cartesian moves there for elbow angles that keep every joint `margin`
   off its limits and the arm clear, with the least joint travel.
3. If it finds none, the path runs as planned in 1, unless that plan runs a joint onto its limit
   or into the scene: then the move is refused before it starts.

Only the elbow moves; the tool's path is unchanged. Where the tool or the wrist itself would hit
something, the move is refused. Joint moves are never searched.

```python
robot.set_redundancy(swivel=30, planning={"margin": 15})   # keep 15 degrees clear
robot.set_redundancy(planning=False)                        # off
```

| Key of `planning` | Default | |
|---|---|---|
| `enabled` | true | `"planning": false` is short for `{"enabled": false}`. |
| `margin` | 10 | Degrees to keep off a joint limit. |
| `step` | 10 | Degrees between the elbow angles tried. |
| `join` | 25 | The most any joint may move between neighbouring points, degrees. |
| `step_mm` | 20 | The distance between points searched along the path, mm. |
| `rule_weight` | 0.01 | How much the rule counts against joint travel. |
| `budget_solves` | 3000 | The most inverse-kinematics solves a search may take. Over it, the path runs as planned in 1. |
| `retry_budget_solves` | 6000 | The same, for the second search of a route that did not hold. |
| `always` | false | Search every path, not only one near a limit or the scene. |
| `jog` | true | Steer Cartesian jogs the same way. |

A call that sets a rule without `planning` leaves these as they are; `robot.set_redundancy()` puts
everything back to the defaults.

### Reaching the rule without moving the tool

A rule set while the arm is off it is reached over the next move. To reach it with the tool
held where it is:

```python
robot.set_redundancy(swivel=-30)
robot.apply_redundancy()      # a waypoint: the elbow swings, the tool stays
robot.run_waypoints()
```

On the FR3, a swivel from +30° to −30° takes 0.9 s.

The jog panel can also swing the elbow by hand with the tool held still
([chapter 11](../jogging/)).

### Over HTTP

```
GET  /api/redundancy          the rule in force, with "planning", "spare_joints" (1), "spare" (what a
                              jog can swing) and "current_swivel" (degrees)
POST /api/redundancy          {"swivel": 90}       (the cell.json form; {} is the default)
POST /api/redundancy/apply                         (apply_redundancy() and run it)
```

Setting a rule answers 409 while the arm moves.

### Configurations of a pose

`POST /api/kinematics/configurations` lists, without moving, the joint sets that reach a pose
of a seven-joint arm, one per swivel angle:

```
POST /api/kinematics/configurations
{ "pose": [380, 0, 200, 180, 0, 0], "swivel": {"from": -180, "to": 180, "step": 5} }
```

Each angle that is reached has `joints` and `margin`, the degrees to the nearest joint limit.
Scene boxes are not checked. `POST /api/kinematics/solutions` lists the other, separate
solutions of a pose (the shoulder or the wrist the other way round), on any robot.

## Calibration with cameras

> **In development.** Nothing in this section can be used yet: the controller has no such
> feature. What exists is a plan, tried in an offline simulation. No measurement on a real arm
> has been made.

The URDF describes a robot model, and each arm differs from it a little: a link's length, a
joint's zero, how a servo is mounted. The planned calibration finds one arm's own geometry. A
camera on the wrist takes pictures of a printed board from many poses; from them the difference
between the model and the arm is solved, and the controller then uses the corrected geometry
for that arm, so that the TCP is nearer to where the controller says it is.

Not settled:

- the name and format of the file that holds one arm's corrections, and the settings that go
  with it;
- whether bending under gravity, gear play and sag of the joints are corrected too;
- how Cartesian targets taught before a calibration are treated;
- the accuracy it reaches on a real arm.
