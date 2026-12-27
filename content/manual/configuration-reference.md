---
title: "Configuration Reference"
description: "Every key of the configuration files. The chapters explain what the keys are for; this appendix is for looking one up."
chapter: "A"
weight: 1065
---

Every key of the configuration files. The chapters explain what the keys are for; this appendix is for
looking one up.

| File | Folder | Describes |
|---|---|---|
| [`cell.json`](#celljson) | The cell | Robots, tools, devices, scene |
| [`frames.json`](#framesjson) | The cell, `shared` | User frames |
| [`dynamics.json`](#dynamicsjson) | The robot's folder, the robot package | Speed, acceleration and path settings |
| [`limits.json`](#limitsjson) | The robot's folder, the robot package | Position limits |
| [`controller_settings.json`](#controller_settingsjson) | The robot's folder | The motion thread |
| [`telemetry_config.json`](#telemetry_configjson) | The robot's folder | Telemetry |
| [`server_config.json`](#server_configjson) | The cell | Port, access, folders |
| [`robot.json`](#robotjson) | The robot package | The robot model |

*The robot's folder* is the cell folder for a cell with one robot, and the robot's own folder in a cell with
several ([chapter 4](../projects-and-cells/)). Targets, user variables and saved paths are data rather
than configuration: chapters [4](../projects-and-cells/), [18](../user-data/) and
[13](../paths/) give their formats.

**How to read the tables.** *Type* is a JSON type; `pose` is `[x, y, z, rx, ry, rz]` in mm and XYZ Euler
degrees. *Default* is what applies when the key is left out: a dash means that nothing is set, *required*
that the block needs the key. A dotted name is a key inside a block, `<name>` a name you choose, and `[]` an
entry of a list.

Every file may have `version` (integer, `1`) and `$schema` (string, for editors; the controller ignores it).
A file with a higher `version` than the controller knows is refused.

**Unknown keys** are ignored in some places, without a message; at the top level of `cell.json` for
example. Others do not accept them, among them `collision`, `monitor`, `guarding`, `tools`, `triggers`,
`carriers`, `moving_frames`, the entries of `scene`, the camera entries of `io`, the settings of the `egm`
driver and `frames.json`: the message names the key, or shows the form that is expected.

## cell.json

### Top level

| Key | Type | Default | Meaning |
|---|---|---|---|
| `name` | string | the folder's name | The cell's name |
| `description` | string | — | A note for the reader. The controller does not use it |
| `robot` | object | — | The cell's only robot. Either this or `robots` |
| `robots` | list | — | [One or several robots](#a-robot) |
| `shared` | string or `false` | the project's `shared` | The shared folder, relative to the cell. `false`: none |
| `limit_monitor` | `"warn"`, `"error"` | `"warn"` | Whether a limit warning also ends the program with an error ([chapter 9](../limits/)) |
| `sync` | object | — | `{ "<tag>": ["<robot>", …] }`: the robots whose moves with that tag start together. A tag not listed waits for all ([chapter 20](../robot-coordination/)) |
| `sync_timeout` | number, s | 30 | How long a synchronised move waits for the others. 0: no limit |
| `scene` | list | the package's | [Scene](#scene) |
| `collision`, `monitor`, `guarding` | object | — | [Collision checking, shared-space monitor, operating mode](#collision-monitor-guarding) |
| `carriers`, `moving_frames` | object | — | [Carriers and moving frames](#carriers-and-moving_frames) |
| `io`, `inputs`, `outputs` | object | — | [Devices, inputs and outputs](#io-inputs-outputs) |
| `devices`, `sim` | list, object | — | For other programs that read the cell. The controller ignores them |
| `demo` | object | — | For the browser demo. The controller ignores it. Keys: `seedVersion` (integer, at least 1), `startJoints` (list of numbers, degrees), `startProgram` (string), `skipPrograms` (list of strings) |

### A robot

In a cell with `robot`, the keys of the first table are inside `robot` and those of the second at the top level
of the file. In a cell with `robots`, all are inside the robot's entry.

| Key | Type | Default | Meaning |
|---|---|---|---|
| `package` | string | required | The robot package's id ([chapter 5](../robot-packages/)) |
| `mode` | `"sim"`, `"real"` | `"sim"`; in an older file with a `hardware` driver or profile, `"real"` | Simulation, or the hardware |
| `home` | list, degrees (mm) | the package's | Home position, one value per axis |
| `tool_link` | string | the package's | The URDF link that is the flange |
| `redundancy` | object | — | [The spare joint](#redundancy) of a seven-joint arm |
| `urdf`, `visual` | string | — | Older files without a package: the URDF and the 3D model |

| Key | Type | Default | Meaning |
|---|---|---|---|
| `tools` | object | — | [Tools](#tools) by name |
| `tool` | string | `"flange"` | The tool that is active at the start |
| `gripper` | object or `null` | the package's | [Gripper](#gripper). `null`: none, although the package has one |
| `hardware` | object | — | [Hardware](#hardware), over the package's profile. Read in real mode only |
| `abb` | object | — | [The `abb` module](#abb). First robot only |
| `triggers` | object | — | [Triggers](#triggers) by name. First robot only |
| `programs` | string or list | `"programs"` | Program folders, the cell's own first |
| `targets` | string | `"targets"` | The targets folder |
| `paths` | string | `"paths"` | The saved paths folder |
| `variables` | string | `"UserVariables.json"` | The user variables file |
| `dynamics` | string | `"dynamics.json"` | The dynamics file. When it does not exist, the package's is used |

These are for entries of `robots` only:

| Key | Type | Default | Meaning |
|---|---|---|---|
| `name` | string | the package's id | Letters, digits, `-` and `_`. Unique in the cell without regard to case, and not a folder the cell uses |
| `base` | pose | the cell's origin | The robot's base in the cell frame |
| `folder` | string | the robot's name | Its folder inside the cell. `"."` is the cell's own |
| `port` | integer, 1–65535 | the cell's port plus the robot's index | Its server's port. Not on the first robot |
| `optional` | boolean | `false` | The cell also starts when this real robot does not |

### redundancy

For arms with seven joints ([chapter 5](../robot-packages/)).

| Key | Type | Default | Meaning |
|---|---|---|---|
| `posture` | list, degrees | — | Stay near these joints |
| `avoid_limits` | boolean | `false` | Keep out of the outer 20 % of each joint's range |
| `swivel` | number, degrees, or `null` | — | Hold the arm angle |
| `weights` | object | 1 each | The weight of each rule, 0 or more, by the rule's name |
| `planning` | object or boolean | on | `false` turns the search along a path off. Keys below |
| `planning.enabled` | boolean | `true` | |
| `planning.margin` | number, degrees | 10 | Distance to keep from a joint limit |
| `planning.step` | number, degrees | 10 | Between the elbow angles tried |
| `planning.join` | number, degrees | 25 | The most a joint may move between two points |
| `planning.step_mm` | number, mm | 20 | Between the points searched |
| `planning.rule_weight` | number | 0.01 | The rule's weight against joint travel |
| `planning.budget_solves` | integer | 3000 | The most solutions a search may compute |
| `planning.retry_budget_solves` | integer | 6000 | The same for the second search |
| `planning.always` | boolean | `false` | Search every path |
| `planning.jog` | boolean | `true` | Steer Cartesian jogs too |

### tools

`"tools": { "<name>": { … } }`, [chapter 7](../tools-and-payload/). `flange` cannot be defined.

| Key | Type | Default | Meaning |
|---|---|---|---|
| `pose` | pose | required | The tool on the flange |
| `mass` | number, kg | — | With `center` |
| `center` | `[x, y, z]`, mm | — | The centre of gravity in the flange's frame. With `mass` |
| `spheres` | list of `[x, y, z, radius]`, mm | 25 mm spheres from the flange to the tool's point | The tool's shape for collision checking, on the flange |

### gripper

[Chapter 10](../hardware/).

| Key | Type | Default | For | Meaning |
|---|---|---|---|---|
| `type` | `"axis"`, `"robotiq_rws"`, `"sim"` | required | | What moves it |
| `stroke_mm` | number, mm, above 0 | — | all | The opening at position 0 |
| `close_time` | number, s | 0.5 | `sim` | From open to closed at speed 100 |
| `holds_at` | number, %, above 0 to 100, or `null` | 100 | `sim` | Where a close stops on a part |
| `axis` | string | required | `axis` | The extra axis's name |
| `open`, `closed` | number, degrees | required | `axis` | The axis's angles |
| `tolerance` | number, degrees, above 0 | 4 | `axis` | At rest farther from its goal than this, it holds a part |
| `controller` | string | the only `rws` entry | `robotiq_rws` | The entry of `io` |
| `signals` | string | required | `robotiq_rws` | `network/device` of its signals |
| `names` | object | the standard names | `robotiq_rws` | Signal names by role: `activate` (`doACT`), `go` (`doGTO`), `position` (`goPR`), `speed` (`goSP`), `force` (`goFR`), `is_active` (`diACT`), `status` (`giSTA`), `object` (`giOBJ`), `fault` (`giFLT`), `echo` (`giPR`), `actual` (`giPO`) |

### hardware

Read in real mode. The keys go over the package's hardware profile, key by key
([chapter 10](../hardware/)).

| Key | Type | Default | Meaning |
|---|---|---|---|
| `profile` | string | the package's only one | The profile's name |
| `driver` | `"egm"`, `"sts_serial"`, `"none"` | the profile's | The driver. `servo_proxy` is reserved |

**`egm`**

| Key | Type | Default | Meaning |
|---|---|---|---|
| `port` | integer, 1–65535 | 6510 | The UDP port the robot controller sends to |
| `bind` | string | `"0.0.0.0"` | The local address to listen on |
| `robot_ip` | string | the first sender | The robot controller's address. Others are dropped |
| `timeout_ms` | integer, 8–5000 | 500 | Silence of this length is a fault |
| `speed_feed_forward` | boolean | `true` | Send the joint speed as well |
| `speed_lead_ms` | number, 0–200 | 0 | Send the speed this much early |
| `clock` | `"arrival"`, `"robot"` | `"arrival"` | Measure a cycle by the PC's clock or by the message's time |
| `sample_ms` | integer, a multiple of 4 | 4 | The robot's EGM sample time |
| `max_following_error_deg` | number, 0 or more | 2 | The largest distance from the recent commands |
| `max_tracking_error_mm` | number, 0 or more | 0 (off) | The largest distance of the tool from the checked path |
| `max_lag_ms` | number, 0–2000 | 200 | How far the arm may be behind in time |
| `step_slack_ms` | number, 0–100 | 8 | Timing slack of the jump check |
| `step_margin` | number, 1 or more | 1.5 | How many times its speed limit a joint may step in a cycle |

**`sts_serial`**

| Key | Type | Default | Meaning |
|---|---|---|---|
| `device` | string | required | The serial port, such as `"COM5"` or `"/dev/ttyUSB0"` |
| `baud` | integer | 115200 | A standard rate. The servos must be set to the same |
| `flip` | list of booleans | all `false` | Without `axes`: reverse a servo's direction |
| `axes` | list | ids 1 to N | One entry per servo, joints first, then named extra axes |
| `axes[].id` | integer, 1–253 | required | The servo's id |
| `axes[].zero` | integer, 0–4095 | 2048 | Its count at 0 degrees |
| `axes[].flip` | boolean | `false` | Its count falls as the angle rises |
| `axes[].name` | string | — | An extra axis's name. Joints have none |
| `axes[].torque` | integer, 1–100 % | the servo's | Torque limit, set when the port opens |
| `position_gain` | integer, 1–254 | the servo's | P gain, set when the port opens |
| `integral_gain` | integer, 0–254 | the servo's | I gain, set when the port opens |
| `read_ms` | integer, 0 or 5–1000 | 0 (never) | How often position, load and current are read |

**Hand guiding** ([chapter 16](../hand-guiding/)), normally set by the package's profile. The lists have one
value per joint.

| Key | Type | Default | Meaning |
|---|---|---|---|
| `guide_servo_delay_ms` | list, ms | 55 each | A servo's dead time |
| `guide_servo_lag_ms` | list, ms | 60 each | Its time constant after that |
| `guide_servo_play_deg` | list, degrees | none | Its play |
| `guide_joint_weights` | list | all alike | A joint's share of a guided motion |
| `guide_gain` | number, 1/s | 65 | The gain from push to speed |
| `guide_max_speed` | number, mm/s | 150 | The largest guided speed |
| `guide_reverse_smoothing_ms` | number, ms | 200 | Smoothing when the direction reverses |
| `guide_runaway_ms` | number, ms | 750 | Guiding ends after this time at the largest speed. 0: no check |
| `guide_runaway_deg` | number, degrees | 10 | Guiding ends when a joint is this far from its setpoint. 0: no check |

### abb

| Key | Type | Default | Meaning |
|---|---|---|---|
| `controller` | string | the only `rws` entry | The entry of `io` that the module `abb` uses |
| `gripper` | object | — | The older place of a `robotiq_rws` gripper: `signals`, `stroke_mm`, `names` as above |

### triggers

`"triggers": { "<name>": { … } }`, [chapter 14](../triggers/).

| Key | Type | Default | Meaning |
|---|---|---|---|
| `action` | `"on"`, `"off"`, `"pulse"`, `"capture"` | required | Switch outputs, or take a picture |
| `targets` | list of strings | required | Outputs, or for `capture` cameras of `io` |
| `pulse_ms` | number, ms, above 0 to 60000 | required for `pulse` | Length of the pulse |
| `capture` | list of strings | — | With `on` and `pulse`: the cameras that these outputs fire |
| `lead_ms` | number, ms, 0–1000 | 0 | Start this long before the point |

### scene

A list. Each entry is a box or a 3D model ([chapter 8](../scene-and-collision/)).

| Key | Type | Default | Meaning |
|---|---|---|---|
| `box` | `[x, y, z]`, mm, above 0 | required for a box | Its size |
| `model` | string | required for a model | A `.glb` or `.stl` file in `models/` or `shared/models/` |
| `units` | `"m"`, `"mm"` | `"m"` for GLB, `"mm"` for STL | The unit of the model's file |
| `collision` | list of `{ "box", "at" }` | — | For a model: boxes that are checked, in the model's frame, mm |
| `at` | pose | the frame's origin | The centre of the box, or the origin of the model |
| `frame` | string | `"cell"` | The frame of `at` |
| `name` | string | its number | The name in messages, as `scene/<name>` |
| `color` | string | grey | A CSS colour |
| `opacity` | number, 0–1 | 1 | |
| `collide` | boolean | `true` | `false`: drawn, not checked |

### collision, monitor, guarding

| Key | Type | Default | Meaning |
|---|---|---|---|
| `collision.enabled` | boolean | `true` | Check motions for collisions ([chapter 8](../scene-and-collision/)) |
| `collision.margin` | number, mm | the package's, else 10 | The distance to keep |
| `collision.allow` | list of pairs of names | — | Bodies that are not compared |
| `monitor.enabled` | boolean | `true` | Keep the robots of a cell apart ([chapter 19](../robot-separation/)) |
| `monitor.margin` | number, mm | 20, or the largest package margin if that is more | The distance between robots |
| `monitor.max_interval` | number, s, 0.001–1 | 0.1 | The longest time between two checks |
| `monitor.guided_reach` | number, mm | 300 | The space kept around a robot guided by hand |
| `monitor.budget` | number, 0–1 | 0.25 | The share of a tick the checks may take. 0: every check at once |
| `monitor.admission` | `"timed"`, `"reserve"` | `"timed"` | Refuse a move into another robot's path, or wait until the space is free |
| `monitor.reserve_timeout` | number, s | 30 | The longest wait for space. 0: no limit |
| `guarding.mode.default` | `"manual_reduced"`, `"auto"` | `"manual_reduced"` | The mode at the start ([chapter 9](../limits/)). `"auto"` is refused for a real cell. A simulated cell without `guarding` starts in automatic |
| `guarding.reduced_speed` | number, mm/s, above 0 to 250 | 250 | The largest speed in manual reduced |

### carriers and moving_frames

Both are objects by name. [Chapter 34](../carriers/) describes carriers, [chapter 33](../moving-frames/)
moving frames. Both work in simulation only.

| Key of `carriers.<name>` | Type | Default | Meaning |
|---|---|---|---|
| `pose` | pose | required | Where the carrier is at the start, in the cell frame |
| `box` | `[x, y, z]`, mm | — | What it carries, for collision checking |
| `at` | pose | its origin | The centre of that box in the carrier's frame |

| Key of `moving_frames.<name>` | Type | Default | Meaning |
|---|---|---|---|
| `pose` | pose | required | The fixed frame the belt runs through. It runs along x |
| `path.type` | `"line"` | required | |
| `path.window` | `[from, to]`, mm | required | Where a robot may follow a part |
| `source.type` | `"sim"` | required | A simulated belt |
| `source.speed` | number, mm/s | 0 | The speed at the start |
| `source.max_speed` | number, mm/s, above 0 to 5000 | required | The largest speed |
| `source.max_deceleration` | number, mm/s², 10–1000000 | required | The hardest stop, and the hardest start |
| `source.signal_timeout` | number, s, above 0 to 10 | 0.02 | Without a sample for this long the position is lost |
| `source.max_delay` | number, s, 0.0005–1 | 0.004 | From the belt's motion to its sample |
| `source.bandwidth_hz` | number, above 0 to 1000 | 20 | Of the filter over the samples |
| `sensors.<name>.at` | number, mm | required | The sensor's place along the belt |
| `sensors.<name>.every` | number, mm, at least 1 | — | Simulated: a part comes by each this many mm |
| `surface.from`, `surface.to` | number, mm | — | The belt as it is drawn, along x |
| `surface.width` | number, mm | — | Its width as it is drawn |
| `part.box` | `[x, y, z]`, mm | — | A part's size |
| `part.at` | pose | its origin | The centre of the box in the part's frame |
| `part.color` | string, `"#rrggbb"` | — | |
| `tracking.acceleration` | number, mm/s², 100–50000 | 3000 | How the arm follows, along the belt |
| `tracking.jerk` | number, mm/s³, 1000–5000000 | 50000 | |
| `tracking.settle_error` | number, mm, 0.01–100 | 0.5 | Nearer than this the arm is on the part |
| `tracking.max_error` | number, mm | what a stop of the belt takes | Farther than this the arm lets go |
| `tracking.lock_timeout` | number, s, 0.1–600 | 5 | The time to get on the part |
| `tracking.robots.<robot>` | object | — | The same five keys, for one robot |

### io, inputs, outputs

[Chapter 10](../hardware/). `"io": { "<name>": { … } }` holds the devices.

| Key | Type | Default | For `type` | Meaning |
|---|---|---|---|---|
| `type` | `"sim"`, `"ethernet_ip"`, `"ethercat"`, `"rws"`, `"camera"` | required | | The kind of device |
| `simulate` | boolean | `false` | all but `sim` | Do not open the device; behave as `sim` |
| `loopback` | object | — | `sim` | `{ "<output>": { "input", "delay_ms" } }` |
| `loopback.<output>.input` | string | required | `sim` | The input that the output drives |
| `loopback.<output>.delay_ms` | number, ms, 0–60000 | 0 | `sim` | After this time |
| `bind` | string | required | `ethernet_ip` | This PC's address on the PLC's network |
| `allow` | list of strings | any | `ethernet_ip` | Addresses of the PLCs that may connect |
| `input_bytes` | integer, 1–496 | required | `ethernet_ip` | The size of what the PLC writes |
| `output_bytes` | integer, 1–500 | required | `ethernet_ip` | The size of what the PLC reads |
| `adapter` | string | required | `ethercat` | The network adapter: its name or a part of its description |
| `host` | string | required | `rws` | The robot controller's address |
| `port` | integer | 80 | `rws` | |
| `user`, `password` | string | the ABB defaults | `rws` | Stored as plain text |
| `timeout_ms` | integer, ms | 2000 for `rws`, 1000 for `camera` (at most 60000) | `rws`, `camera` | The longest a request, or a picture, may take |
| `keep_alive_s` | number, s, 0 or 1–240 | 30 | `rws` | How often an idle connection is used. 0: never |
| `poll_ms` | integer, ms, 10–60000 | 100 | `rws` | How often inputs are read |
| `driver` | `"basler"`, `"pattern"` | required | `camera` | `pattern` is a test picture |
| `ip`, `serial` | string | the first camera found | `camera` | Which camera. One of the two |
| `trigger` | `"software"`, `"freerun"`, `"hardware"` | `"software"` | `camera` | What takes a picture |
| `line` | string | `"Line1"` | `camera` | The input of a hardware trigger |
| `exposure_us` | number, µs | the camera's | `camera` | |
| `gain_db` | number, dB | the camera's | `camera` | |
| `pixel_format` | `"mono8"`, `"rgb8"` | `"mono8"` | `camera` | |
| `width`, `height` | integer, 1–16384 | 640, 480 | `camera`, `pattern` | |

`"inputs": { "<name>": { … } }` and `"outputs": { "<name>": { … } }` hold the points.

| Key | Type | Default | For | Meaning |
|---|---|---|---|---|
| `io` | string | required | all | The device |
| `type` | `"digital"`, `"analog"` | `"digital"` | all | |
| `invert` | boolean | `false` | digital | The device's value is the opposite |
| `debounce_ms` | number, ms, 0–60000 | 0 | digital input | A change must last this long |
| `scale`, `bias` | number | 1, 0 | analog | value = raw × `scale` + `bias` |
| `unit` | string | — | analog | Shown with the value |
| `fail_to` | `"on"`, `"off"` or number | off, 0 | input | The value while the device is down |
| `on_stop` | `"on"`, `"off"` or number | unchanged | output | The value when its robot is stopped |
| `on_start` | `"on"`, `"off"` or number | unchanged | output | The value at the start |
| `robot` | string | the first | output | The robot whose stop counts |

A point's address depends on its device. A point on a `sim` device has none.

| Key | Type | For | Meaning |
|---|---|---|---|
| `byte`, `bit` | integer, from 0; `bit` 0–7 | `ethernet_ip`, digital | |
| `offset` | integer, from 0 | `ethernet_ip` and `ethercat`, analog | The first byte |
| `format` | `"int16"`, `"int32"`, `"real"` | `ethernet_ip`, analog | |
| `device` | integer, from 1 | `ethercat` | The device's position on the bus |
| `bit` | integer, from 0 | `ethercat`, digital | Within the device's data |
| `width` | 8, 16, 32 | `ethercat`, analog | Bits |
| `signed` | boolean, default `false` | `ethercat`, analog | |
| `signal` | string | `rws` | `network/device/name` |

## frames.json

User frames, [chapter 6](../frames/).

| Key | Type | Default | Meaning |
|---|---|---|---|
| `frames` | object | — | Frames by name. A name is not `cell` and has no `/` |
| `frames.<name>.parent` | string | required | `cell`, a robot's frame such as `left/base`, or a user frame. In the shared file only `cell` or another shared frame |
| `frames.<name>.pose` | pose | required | The frame in its parent |

## dynamics.json

[Chapter 9](../limits/).

| Key | Type | Default | Meaning |
|---|---|---|---|
| `roundRadius` | number, mm | 0 | Corner rounding. 0: none |
| `minRoundSegments` | integer, at least 1 | 5 | The fewest segments of a rounded corner |
| `linearSegmentation` | number, mm | 0 | The longest segment of a linear path. 0: not divided |
| `maxJointBlendTurn` | number, degrees | 90 | A sharper corner of joint moves stops instead of blending |
| `shaping` | object | off | Input shaping for every joint |
| `axes` | object | required | Limits by axis: `J1` to `J8`, `CART` for the tool's point, and `INTERP`, `Rad`, `X`, `Y`, `Z`, `R1`, `R2`, `R3` as the package has them |
| `axes.<axis>.maxVelocity` | number, deg/s or mm/s | 0 (no limit) | |
| `axes.<axis>.maxAcceleration` | number, deg/s² or mm/s² | 0 (no limit) | |
| `axes.<axis>.maxJerk` | number, deg/s³ or mm/s³ | 0 (no limit) | |
| `axes.<axis>.maxSegmentDistance` | number, degrees or mm | 0 (no limit) | The longest segment of a path on this axis |
| `axes.<axis>.maxTorque` | number, N·m or N | 0 (no limit) | Joints only. Reported, not planned with |
| `axes.M1` … `axes.M8` | object | — | A motor, on a robot with a `coupling` only: `maxVelocity`, `maxAcceleration`, `maxJerk`. 0 or absent: no limit (chapter 9) |
| `axes.<axis>.shaping` | object | the top level's | Joints only |
| `shaping.type` | `"none"`, `"zvd"` | `"none"` | |
| `shaping.hz` | number, Hz | 0 | The mode's natural frequency |
| `shaping.zeta` | number, 0 to below 1 | 0 | Its damping ratio |
| `shaping.space` | `"joint"`, `"hybrid"` | `"joint"` | Top level only |

## limits.json

| Key | Type | Default | Meaning |
|---|---|---|---|
| `joints` | object | — | By axis: `J1` for the first joint, and so on |
| `joints.<axis>.min`, `joints.<axis>.max` | number, degrees or mm, or `null` | the robot's own limit | Only a value inside the robot's own range has an effect |

## controller_settings.json

[Chapter 31](../tick-timing/).

| Key | Type | Default | Meaning |
|---|---|---|---|
| `motionThreadPriority` | `"high"`, `"normal"` | `"high"` | The motion thread's priority |
| `useKeypointSegmentation` | boolean | `false` | Divide a trajectory at its keypoints |

## telemetry_config.json

[Chapter 29](../data-and-traces/). The keys are inside `telemetry`.

| Key | Type | Default | Meaning |
|---|---|---|---|
| `enabled` | boolean | `false` | |
| `influxUrl` | string | `"http://localhost:8086"` | |
| `org`, `bucket` | string | `"pathplanner"`, `"robot_telemetry"` | |
| `token` | string | a placeholder | Empty: taken from the environment |
| `robotId` | string | `"robot_1"` | |
| `batchSize` | integer, at least 1 | 1000 | Points per request |
| `flushIntervalMs` | integer, ms | 100 | |
| `maxBufferSize` | integer | 100000 | Points |
| `dropOnFull` | boolean | `true` | Drop the oldest point rather than the new one |
| `relativeTimestamps` | boolean | `false` | |
| `metrics` | object | — | Booleans. On by default: `jointPositions`, `jointVelocities`, `tcpPosition`, `tcpVelocity`, `pathVelocity`, `pathAcceleration`, `trajectoryState`, `trajectoryKeypoints`. Off: `jointAccelerations`, `jointJerk`, `tcpAcceleration`, `tcpJerk`, `pathJerk`, `rotationalVelocity`, `rotationalAcceleration`, `rotationalJerk` |

## server_config.json

[Chapter 4](../projects-and-cells/). The keys are inside `server`.

| Key | Type | Default | Meaning |
|---|---|---|---|
| `host` | string | `"0.0.0.0"` | The address to listen on |
| `port` | integer, 1–65535 | 8080 | The first robot's port |
| `corsAllowedOrigins` | list of strings | `[]` | Pages of other sites that may use the controller |
| `allowedHosts` | list of strings | `[]` | Further names the controller may be reached by |
| `allowCredentials` | boolean | `false` | |
| `mcpEnabled` | boolean | `true` | Serve `/mcp` |
| `mcpAllowMotion` | boolean | `true` | Offer the tools that move the robot |
| `mcpToken` | string | `""` | Empty: clients on this computer only |
| `staticRoot` | string | `"../data/web/"` | The web GUI's files, relative to the folder the controller is started in |

The remaining keys apply to a controller started **without** `--project`. A cell's `cell.json` replaces them.

| Key | Type | Default | Meaning |
|---|---|---|---|
| `dataRoot` | string | `"../data/cells/rodot/"` | The cell folder |
| `programsDir` | string | `""` | The program folder. Empty: `programs` in the cell folder |
| `sharedProgramsDirs` | list of strings | `[]` | Further program folders |
| `robotDataDir` | string | `""` | The folder of the robot models |
| `urdfPath` | string | `""` | The robot to start with |
| `toolLink` | string | `"tool0"` | Its flange |

## robot.json

[Chapter 5](../robot-packages/).

| Key | Type | Default | Meaning |
|---|---|---|---|
| `id` | string | required | The package's id: the name of its folder |
| `name`, `vendor`, `package_version`, `description` | string | — | Shown in the clients |
| `axes.count` | integer, at least 1 | required | The robot's moving joints |
| `axes.names` | list of strings | required | Their names, base to tool |
| `axes.units` | list of `"deg"`, `"mm"` | `"deg"` | |
| `locked_joints` | list of strings | — | Joints that stay at `home` |
| `home` | list, degrees or mm | required | One value per axis |
| `urdf` | string | required, or `kinematics` | |
| `kinematics` | object | — | The robot's model in place of `urdf`: `type` (`"delta"`), `base_radius`, `arm`, `platform_radius`, `rod` (mm, required), `arm_limits`, `max_ball_angle`, `turn_axis`, `turn_limits` (degrees, optional). See chapter 5 |
| `tool_link` | string | `"tool0"` | The link that is the flange |
| `default_speed` | number, above 0 to 1 | — | The speed override when the robot is loaded |
| `dynamics`, `targets`, `programs` | string | `"dynamics.json"`, `"targets.json"`, `"programs"` | Files and folder in the package |
| `visual` | string or object | required with `urdf` | The 3D model: a file name, or `file`, `kind` (`"glb"`, `"procedural"`) and `label` |
| `visual_alternates` | list | — | Other models, as `visual` |
| `coupling.matrix` | list of lists of numbers | — | A row per motor, a column per moving joint: how the motors turn with the joints (chapter 5) |
| `coupling.offset` | list of numbers | zeros | The motors' values when every joint is 0 |
| `orientation.free` | `"heading"`, `"roll"` or object | — | For fewer than six joints: the rotation the arm gives up. As an object: `axis` (`[x, y, z]`) and `frame` (`"base"` or `"tool"`, default `"base"`) |
| `orientation.only` | `"heading"` | — | For four or five joints: the one rotation the robot can give its tool. Of others it does the nearest. Not together with the other keys |
| `orientation.near_axis` | number, degrees, 0–90 | 10 | Nearer to the axis than this, the nearest orientation is taken |
| `orientation.tilted` | number, degrees, 0–90 | 30 | From this angle on the rotation is free |
| `collision.margin` | number, mm | 10 | The margin when the cell sets none |
| `collision.spheres` | object | — | `{ "<link>": [[x, y, z, radius], …] }` in mm, beside the URDF's shapes |
| `collision.allow` | list of pairs | — | Links that may touch |
| `scene` | list | — | Boxes as in [`cell.json`](#scene), in the robot's base frame. No models and no `frame` |
| `equipment` | object | — | Keys of a robot in `cell.json` that the robot brings along, such as `gripper` |
| `hardware_profiles` | object | — | By name: a block as [`hardware`](#hardware) in `cell.json`, with its `driver` |
| `playground` | object | — | For the web GUI's simulated physics, below |

`playground` is read by the web GUI, not by the controller.

| Key | Type | Meaning |
|---|---|---|
| `gripper.type` | `"fingers"`, `"jaw"`, `"suction"` | |
| `gripper.on`, `gripper.at` | string, pose | The object of the 3D model it is mounted on, and where |
| `gripper.model_parts` | list of strings | Objects of the model it replaces |
| `gripper.opening` | number, mm | `fingers`: when open |
| `gripper.palm` | `[x, y, z]`, mm | `fingers`: the body behind them |
| `gripper.finger` | size, or `box` and `at` | A finger; for `jaw` the one that stands still |
| `gripper.model.fingers`, `gripper.model.opening` | list of two strings, number (mm) | `fingers`: those of the 3D model, and the opening it shows |
| `gripper.jaw.joint` | string | `jaw`: the joint in the model |
| `gripper.jaw.open`, `gripper.jaw.closed` | number, degrees | |
| `gripper.jaw.box`, `gripper.jaw.at` | size, pose | The part that grips |
| `gripper.plate`, `gripper.reach` | size, number (mm) | `suction`: the plate, and how far below it a box is held |
| `boxes[].box`, `boxes[].at` | size, pose | A loose box, in the robot's base frame |
| `boxes[].color`, `boxes[].fixed`, `boxes[].loose` | string, boolean, boolean | Its colour; it stands still; *Shuffle boxes* moves it |
| `camera.on`, `camera.at`, `camera.fov` | string, pose, number (degrees, 60) | A camera on the tool |
