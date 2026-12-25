---
title: "Hardware"
description: "A cell in real mode (chapter 3) drives hardware: a robot through a hardware driver, and the cell's other devices through io entries, the gripper block and..."
chapter: "10"
weight: 10
---

A cell in real mode (chapter 3) drives hardware: a robot through a **hardware driver**, and the
cell's other devices through `io` entries, the gripper block and cameras. This chapter
describes the supported hardware and its configuration.

| Hardware | How it is configured | Section |
|---|---|---|
| An ABB robot over Externally Guided Motion | The `irb1200` package's `egm` profile | ABB over EGM |
| An ABB robot controller's services, IO and RAPID | An `io` entry of type `rws` | ABB Robot Web Services |
| An arm on Feetech STS serial servos (Rodot, SO-101) | The package's `sts` profile | STS serial servos |
| Motor power | Nothing: it follows the hardware | Motor power |
| A gripper | `gripper` in `cell.json`, or the package's equipment | Grippers |
| A camera | An `io` entry of type `camera` | Cameras |
| Digital and analog points: a PLC over EtherNet/IP, an EtherCAT bus, an ABB controller's signals | `io`, `inputs` and `outputs` | Inputs and outputs |

> **Safety.** Actuate's emergency stop is a software stop, not a safety function. The robot's
> own safety chain, limits and supervision are the protection. Bring up new hardware in manual
> reduced speed, with the enabling device held and nobody in the cell.

## Selecting the driver

The `hardware` block of `cell.json` names a hardware profile of the robot package and adds this
site's settings over it (chapter 5):

```json
"robot": { "package": "so101", "mode": "real" },
"hardware": { "device": "COM3" }
```

The block is read in real mode only.

| What is wrong | A cell with `"robot"` | A cell with `"robots"` |
|---|---|---|
| The hardware cannot be resolved: no such profile, no driver named, a driver this controller does not have | The controller does not start | That robot does not start |
| The driver is known, but its settings are wrong or its device does not open (no such port, a servo that does not answer) | **The controller starts without hardware.** The log has an error, `... unavailable; running without hardware` | That robot does not start, and with it the cell, unless the robot is `"optional"` (chapter 4) |

A controller running without hardware takes moves and shows them in the views, but the arm does not
move. Check the log or `GET /api/project` after starting a real cell: `hardwareDriver` is the
driver's name when it is open, and `none` when it is not.




`GET /api/project` reports the hardware's state under `hardware`: `state`, `detail` (why it is
not following), the measured joints and the driver's own counters.

A real cell starts in manual reduced mode, which holds the tool to 250 mm/s (chapter 9).

### Following the hardware

The controller accepts motion only while the hardware follows it. While it does not (at start,
after a fault, with the motors off), a move or a jog is refused at once with the reason, and
HTTP answers 409:

```
Motion refused: the hardware is not following (the robot's RAPID program is stopped)
```

A refused move is not run later. A program that retries a refused move in a loop starts moving
by itself when the hardware follows again.

## ABB over EGM

The `egm` driver drives an ABB robot controller over Externally Guided Motion (EGM), in joint
mode: the robot sends its measured joints every 4 ms over UDP, and the controller answers each
message with the joints to follow.

**It has run on one robot**: an IRB 1200 on an IRC5, in manual reduced speed. It has not been
run in RobotStudio. Follow the bring-up checklist below before relying on it.

### Configuration

The `irb1200` package has an `egm` profile, so a cell needs only:

```json
{ "version": 1, "robot": { "package": "irb1200", "mode": "real" } }
```

Keys in `hardware` override the profile:

| Key | Default | |
|---|---|---|
| `port` | 6510 | The UDP port the robot sends to: its UDPUC device's Remote Port Number. |
| `bind` | `0.0.0.0` | The local address to listen on. |
| `robot_ip` | the first sender | The robot controller's address. Datagrams from any other address are dropped. Set it on a shared network. |
| `timeout_ms` | 500 | No message for this long means the robot is gone. Longer than the robot's `\CommTimeout` (0.2 s), so the robot gives up first. |
| `speed_feed_forward` | true | Send each joint's velocity as EGM's speed reference. |
| `speed_lead_ms` | 0 | Send the speed reference this many ms early. Too little overshoots a stop; too much stops short. Tune on the arm. |
| `clock` | `arrival` | The cycle time from the PC's clock (`arrival`) or the message's time stamp (`robot`). |
| `sample_ms` | 4 | The nominal sample time; a fallback only, since the cycle is measured. |
| `max_following_error_deg` | 2 | How far, in degrees, a measured joint may be from the commands of the last `max_lag_ms` before the driver stops. 0 turns the check off. |
| `max_lag_ms` | 200 | How far behind in time the arm may be. 0: compare with the current command only. |
| `max_tracking_error_mm` | 0 (off) | How far, in mm, the arm may be off the path that was checked for collisions (chapter 8). |
| `step_margin` | 1.5 | A command may move a joint this many times its speed limit times the cycle, plus `step_slack_ms`. |
| `step_slack_ms` | 8 | The timing slack of that check, ms. |

The following-error, lag and step defaults are placeholders, measured against a simulated robot
only. A controller built without the driver refuses a cell that names it:
`cell.json: hardware.driver: unknown driver "egm"`.

### The robot side

Required: the RobotWare option **689-1 Externally Guided Motion**.

- **Controller configuration** (RobotStudio, Controller tab, Configuration):
  - *Communication > Transmission Protocol*: add a device. Name `ACTUATE`, Type `UDPUC`, Serial
    Port `N/A`, Remote Address the Actuate PC's address, Remote Port Number `6510`.
  - *Motion > External Motion Interface Data*: the `default` entry is used (level 1, position
    gain 5, low-pass 20 Hz, ramp time 0.5 s).
  - Restart the controller.
- **The PC**: a fixed address on the robot's network, and inbound UDP 6510 allowed through the
  firewall. The robot is the UDP client and starts the exchange.
- **RAPID**: the module `ActuateEgm.mod` in the `irb1200` package's `abb` folder. It moves to the
  current joints as a fine point, then runs `EGMSetupUC ... \Joint`, `EGMActJoint` and
  `EGMRunJoint` in a loop, restarting after a communication error. It has not yet been run on a
  controller as written. Check when loading it:
  - the device name: ABB's examples pass it with a trailing colon (`"ACTUATE:"`);
  - `\MaxSpeedDeviation` is 50 deg/s in the module (ABB's default, 1, barely moves). Run the
    controller at low speed until it has been raised deliberately: set the speed override in a
    client to 10 %, which stays, rather than `robot.set_speed(0.1)`, which ends with the program;
  - `\CondTime` is one hour: `EGMRunJoint` ends after the arm has stood at its target that long,
    and the module starts it again.

### States

| State | What happens |
|---|---|
| **Waiting** | At start and after any fault. Motion is refused with the reason. Every message of the robot is answered with a reference that does not move it. The controller shows the measured joints. |
| **Sync** | When the robot reports motors on, RAPID running and EGM running, the controller takes the measured joints as its own position and accepts motion, with no acknowledgement. Starting the program on the robot is the go-ahead. |
| **Following** | Each message is answered with the controller's joints and their velocity. |
| **Fault** | No message for `timeout_ms`; motors off; RAPID stopped; EGM not running; a command that stepped further than a joint's speed limit allows; a following error over the limit. The motion decelerates along its path, a running program ends with the error, and the state goes back to waiting. No fault latches the emergency stop: when the robot follows again and the controller is at rest, it syncs again, with nothing to reset. |
| **Disabled** | Following switched off (below). The robot is held where it is while EGM stays up. |

If the PC fails during a move, nothing more is sent: the arm keeps its last reference until the
robot's `\CommTimeout` (0.2 s in the module) ends EGM.

`GET /api/project` reports, under `hardware`: `state`, `detail`, `measured`, `followingError`,
`lagMs`, `trackingError` and their peaks, and the driver's message counts. The position the
controller reports everywhere else (the views, `get_joints`) is the commanded one.

### Switching following off

`POST /api/hardware/following {"enabled": false}` stops following without a fault: the running
program and motion stop, motion is refused, and the robot is held while EGM stays up.
`{"enabled": true}` syncs again. Following is always on at start.

| Client | |
|---|---|
| VS Code | The status bar item next to the E-stop; **Enable / Disable Hardware Following**. |
| MCP | `set_hardware_following`; `get_robot_state` has the state under `hardware`. |
| Web GUI | No control yet. |

### Bring-up checklist

In manual reduced speed, with the enabling device held and nobody in the cell, until every step
passes:

1. Confirm option 689-1 and the RobotWare version (FlexPendant, System Info).
2. Configure the UDPUC device, restart the controller, load `ActuateEgm.mod`.
3. Start the Actuate controller on the cell. It logs `EGM: listening on UDP 0.0.0.0:6510`.
4. Start the RAPID program. Expect `Hardware synced: the controller adopted the device's joints`
   in the log. If it does not come, `hardware.detail` in `GET /api/project` says why.
5. **Before any motion**, compare `hardware.measured` with the pendant's joints, all six, sign and
   magnitude. Motion is accepted from the sync on: nothing waits for this check.
6. Watch the arm for a minute. It must not move or creep.
7. Jog each joint a few degrees at low speed. Compare direction and distance with the pendant.
8. Run a slow program. Note `peakLagMs`, `peakFollowingError` and the driver's `utilization`. Set
   `max_lag_ms` to a few times the lag.
9. Disconnect the network while idle: the controller must go to waiting within `timeout_ms`, and
   the pendant must show the communication error. Reconnect: EGM restarts and the controller
   syncs.
10. Disconnect the network during a slow move: the arm must stop.
11. Stop the RAPID program during a slow move, then switch the motors off during one: the
    controller must stop its motion each time, say why, and sync again from where the arm stopped.
12. Start the program ten times in a row. Each start must sync. If one does not, the log holds a
    trace of that start (`EGM trace:` lines).
13. Only then raise speeds, checking the following error at each step.

### Limits

- Joint mode, six axes. No additional axes, no pose mode. EGM takes tool and payload data from
  RAPID; the controller's tools (chapter 7) are not sent.
- A first start of the RAPID program sometimes failed on the IRB 1200. The cause is not known.
- Stopping on a fault, recovering without a reset and answering every message are tested against
  a simulated robot, not yet on the arm.

## ABB Robot Web Services

Robot Web Services (RWS) is an ABB robot controller's HTTP interface. Actuate uses it for the
robot controller's state, its motors, RAPID execution, RAPID variables and IO signals. It does
not move the arm; EGM does that.

### Configuration

The robot controller is an entry of `cell.json` `io`, under a name of your choosing:

```json
"io": {
  "irc5": {
    "type": "rws",
    "host": "192.168.125.1",
    "port": 80,
    "user": "Default User",
    "password": "robotics",
    "timeout_ms": 2000,
    "keep_alive_s": 30,
    "poll_ms": 100
  }
}
```

- Only `host` is required. `user` and `password` default to the ones an IRC5 ships with.
- The password is plain text in the file. It is never logged or shown in an error.
- `keep_alive_s` is 1 to 240 seconds, or 0 for none.
- `poll_ms` is how often signals used as `inputs` are read (10 to 60000, default 100; see Inputs and
  outputs).
- An unknown key is an error.
- With several `rws` entries, `"abb": { "controller": "<name>" }` says which one the module and
  routes use. With one, it may be left out.

### In programs: the module `abb`

```python
import abb

abb.motors_on()
abb.reset_rapid()                              # program pointer to main
abb.start_rapid()
count = abb.read("T_ROB1/user/reg1")           # a num is a number, a bool True/False, a string its text
abb.write("T_ROB1/user/reg1", count + 1)
abb.set_signal("Local/DRV_1/DRV1K1", 1)
```

A request the robot controller refuses or does not answer raises `abb.RwsError`, with the HTTP
`status` and the robot controller's `code`. [Chapter 21](../python-api/) lists every call.

### Over HTTP

| Request | |
|---|---|
| `GET /api/rws/status` | `{ connected, host, controller_state, operation_mode, rapid: { running, cycle } }` |
| `POST /api/rws/motors` `{"on": true}` | Motors on or off. |
| `POST /api/rws/rapid/start`, `/stop`, `/reset` | Start from the program pointer; stop; program pointer to main. |
| `GET`, `PUT /api/rws/variables/<task>/<module>/<name>` | Read or write a RAPID variable. `PUT` takes `{"value": ...}`: RAPID text, a number or a boolean. |
| `GET`, `PUT /api/rws/signals/<network>/<device>/<name>` | Read or write an IO signal. |

The server connects on the first request and again after a lost connection, at most once every
5 seconds. A refusal by the robot controller is `409` with its `controller_code` and `error`;
`502` is no answer, `503` no session to spare. Without an `rws` entry every route answers `409`.

**These routes start and stop a real robot.** They are not authenticated beyond what the server
itself is.

### Signal access level

On an IRC5 (RobotWare 6.11), writing an IO signal over RWS is refused unless the signal's Access
Level allows remote clients: the usual `Default` level cannot be written in any mode, and `All`
can. The controller answers 403 with code -1073445881. Set the access level of every output the
cell writes, a gripper's included, to `All`.

### Limits

- Seen working on an IRC5 with RobotWare 6.11 in automatic mode: log in, states, motors on,
  program pointer to main, RAPID start, signal reads and permitted signal writes. Not tried: RAPID
  stop, variable reads and writes, mastership.
- In manual mode the motors are switched on with the enabling device, not over RWS.
- A request that times out may still have been carried out. Read the state back before repeating
  a write.
- Not built: event subscriptions, the speed ratio, a robot controller panel in the extension.

## STS serial servos

The `sts_serial` driver drives an arm built on Feetech STS serial-bus servos: the Rodot and the
SO-101. Every 1 ms the servos are sent the controller's joints, all in one frame. They are read
when the port opens, so the controller starts where the arm stands. After that the arm is open
loop: nothing is measured while it moves, except while it is guided by hand and, for the record
only, with `read_ms`.

The driver's behaviour on a real bus is checked by hand; the test suite covers its settings and
mapping against scripted servos.

### Configuration

The package's `sts` profile gives the servo ids and the bus settings; the cell gives the port and
each servo's zero:

```json
"robot": { "package": "so101", "mode": "real" },
"hardware": {
  "device": "COM5",
  "axes": [
    { "zero": 2051 }, { "zero": 2040, "flip": true }, { "zero": 2063 }, { "zero": 2048 }, { "zero": 2044 },
    { "zero": 2030 }
  ]
}
```

| Key | |
|---|---|
| `device` | The serial port: `COM5`, `/dev/ttyUSB0`. |
| `baud` | The servos' rate. Default 115200; the SO-101's are at 1000000. |
| `axes` | One entry per servo: the robot's joints first, in joint order, then any extra axes. |
| `axes[].id` | The servo's bus id. |
| `axes[].zero` | The servo's count at the axis's 0°. Default 2048. |
| `axes[].flip` | The count falls as the angle rises. Default false. |
| `axes[].name` | An extra axis's name, such as `jaw`. Required on an entry after the joints. |
| `axes[].torque` | The servo's torque limit in percent, set when the port opens. |
| `position_gain`, `integral_gain` | The joints' position P (1 to 254) and I (0 to 254) gains, written when the port opens and not saved. The SO-101's profile: P 32, I 2. |
| `read_ms` | Read every joint's position, load and current this often (5 to 1000 ms) while the motors are on, for `GET /api/hardware/trace`. Nothing is corrected by it. Default 0: only while guided. |

A servo turns once in 4096 counts, so an axis's count is `zero + degrees × 4096 / 360` (minus,
with `flip`). A count is kept within 0 to 4095, and nothing checks that the joint's whole range
fits in it: a `zero` near either end leaves the servo standing at the end of its turn while the
controller moves on. Every move is sent at 2048 counts/s (180 deg/s): joint speeds above that in
`dynamics.json` are not followed.

With `axes`, every servo is found and read when the port opens. The driver does not start if one
does not report its position.

The remaining keys are for guide mode ([chapter 16](../hand-guiding/)):

| Key | Default | |
|---|---|---|
| `guide_gain` | 65 | How fast the setpoint follows a push, 1/s. |
| `guide_max_speed` | 150 | The most the arm is moved at, mm/s. |
| `guide_joint_weights` | all 1 | How much of the motion each joint takes, one number per joint. |
| `guide_servo_delay_ms`, `guide_servo_lag_ms` | 55, 60 | The servos' delay and lag, for telling a push from their own trailing. |
| `guide_servo_play_deg` | none | Each joint servo's play, degrees. |
| `guide_runaway_ms`, `guide_runaway_deg` | 750, 10 | Guiding ends when the arm moves at `guide_max_speed` for this long, or a joint is this far off. |
| `guide_reverse_smoothing_ms` | 200 | Smoothing of a push that changes direction. |

They are tuned per arm; the SO-101's profile has its own values. `sts_serial` does not report a key
it does not know: check the spelling.

### Extra axes

A servo listed after the robot's joints is an extra axis, with a name. It is not moved at start.
The SO-101's sixth servo is the axis `jaw`, which the cell's gripper moves (below).

### The USB adapter

Many USB serial adapters hold what they receive for a latency timer, 16 ms by default on FTDI
adapters, and every read pays that. When the port opens the driver times a read and warns when the
adapter adds more than 2 ms. On Windows, for an FTDI adapter: Device Manager, the COM port,
Properties, Port Settings, Advanced, Latency Timer 1 ms, then unplug the adapter and plug it in
again. A CH340 adapter has no such setting and needs none.

### Commissioning new servos

New servos all have id 1 and their factory parameters. The `servo_setup` tool gives each its id
and parameters. `servo_setup` and `servo_read_positions` are programs of their own and are not in the
controller's archive: ask for them as [chapter 2](../installation/#getting-the-controller) says.

> **Support the arm first.** `id`, `configure`, `zero … write` and `shift` command no movement, but they
> switch off the torque of each servo they write and leave it off. An arm that was held by its servos can
> drop.

1. **Ids, one servo at a time.** Connect one servo alone and run

   ```
   servo_setup COM5 id 6
   ```

   It finds the servo at whatever id and rate it has and gives it id 6 at 1000000 baud. Label it,
   unplug it, connect the next. On the SO-101: 6 is the gripper, 5 wrist roll, 4 wrist flex, 3
   elbow flex, 2 shoulder lift, 1 shoulder pan. It refuses when more than one servo answers.
2. **Parameters**, with all servos chained and powered:

   ```
   servo_setup COM5 configure
   ```

   writes the parameters below to servos 1 to 6 (6 being the gripper), reads every value back,
   and says if one did not take. `servo_setup COM5 show` reads them and writes nothing.

| Parameter | Value |
|---|---|
| Response delay | 0 |
| Position P, I, D gain | 16, 0, 32 |
| Operating mode | 0 (position) |
| Maximum acceleration | 254 |
| Phase multi-turn bit | cleared |
| Maximum torque, gripper only | 500 (50 %) |
| Protection current, gripper only | 250 (50 %) |
| Overload torque, gripper only | 25 (25 %) |

These are the values LeRobot gives the SO-101 follower arm. The cell's `position_gain` and
`integral_gain` replace the P and I gains at each start.

### Zeroing

A servo's position correction shifts what it reports, so a chosen pose reads 2048, the middle of
its turn, and the joint's travel stays clear of the turn's end.

> **Support the arm before `zero … write`, `shift` and `step`.** The first two switch off the torque of
> each servo they write and leave it off: a powered arm can drop. `step` holds its servo only during the
> movement, and the joint is limp afterwards.

| Command | |
|---|---|
| `servo_setup COM5 zero` | Says what it would write. |
| `servo_setup COM5 zero 1 6 write` | With the arm held in its zero pose, makes servos 1 to 6 read 2048 there. |
| `servo_setup COM5 shift 3 89` | Moves one servo's zero by 89 counts without posing the arm. |
| `servo_setup COM5 range 1 6 90` | Writes nothing. For 90 s it follows the servos while the joints are moved by hand to their stops, and reports how far each went either side of 2048, in degrees. |
| `servo_setup COM5 step 3 -114` | **Moves** one servo 114 counts and back, with torque on only for that. |

**After `zero` or `shift`, switch the servos' power off and on before anything moves under
power.** A servo counts on from where it stood when its power came on. A joint turned by hand past
the end of the old turn can otherwise take a commanded position for one a whole turn away and
drive into its stop.

The SO-101's zero pose (every URDF joint at 0): the arm straight ahead over the base, the upper
arm upright, the forearm and the gripper level and in line, the jaw's hinge axis level and
sideways. The mechanical stops are not the URDF's limits and are not a datum.

### Setting up an arm

1. `servo_read_positions COM5 1000000` prints each servo's count once a second. It writes nothing,
   so the arm stays limp.
2. Hold the arm in the pose the 3D view shows at all zeros. Put each servo's count in its entry's
   `zero`. Move each joint by hand in its positive direction: if its count falls, set `flip`.
3. Close the jaw by hand and put its servo's count in the sixth entry's `zero`. Open it and read
   the count again: the difference × 360 / 4096 is the gripper's `open` angle, with `closed` 0
   (negative, or `flip` set, when the count falls as it opens).
4. Start the controller with the arm supported. The 3D view should show the pose the arm is in.

### Guide mode

On STS servos a program can put the arm in guide mode, in which a person pushes it by hand along a
line, within a plane or freely in X, Y and Z (`robot.guide`). [Chapter 16](../hand-guiding/)
describes it. An arm behind its own robot controller, such as the ABB over EGM, cannot be guided.

## Motor power

Every robot's motors are switched the same way:

| Client | |
|---|---|
| Web GUI | Not available. |
| VS Code | **Motors On**, **Motors Off**. It asks before Motors On when the controller drives real hardware. |
| Programs | `robot.power_on()`, `robot.power_off()`, `robot.powered()` |
| HTTP | `GET /api/power`; `POST /api/power {"on": true}` |
| MCP | `set_power {"on": true}`; `get_robot_state` has `power`: `on`, `off`, `not_supported` or `unknown`. |

`GET /api/power` answers `{ "success": true, "supported": true, "on": false, "detail": "the motors
are off" }`, or `"supported": false` for a robot with nothing to switch (simulation, a driver
without the switch). `POST` waits until it is done; a refusal is `409` with `error`.

| Robot | What the switch is |
|---|---|
| An arm on its own servos (`sts_serial` with `axes`) | The servos' torque. |
| A robot behind an ABB robot controller (an `rws` entry in `io`) | The robot controller's motors, over RWS. `abb.motors_on()` does the same. |

### An arm on its own servos

- **At start the motors are off** and the arm is limp, unless every joint's servo still has torque, for
  example because the last controller was stopped with the motors on: then they are on from the start,
  and the arm can be moved at once. The log says which.
- **While the motors are off** the controller reads the servos five times a second and the 3D view
  follows an arm moved by hand. A move is refused: "the hardware is not
  following (the motors are off)". A gripper on one of the driver's axes refuses too.
- **Motors On** reads every servo, sends each to where it stands, then gives it torque, so nothing
  moves. If a servo does not report, the motors stay off and the answer says which.
- **Motors Off during a move** stops the motion. The arm goes limp at once: support it first.
- **Stopping the controller leaves the motors as they are.** Powered servos keep holding the
  position they were last sent, with nothing watching them, and the next controller starts with
  the motors on. Do not leave a powered arm unattended after stopping the controller: switch the
  motors off first, with the arm supported. The same holds for a controller that was killed.
- If only some joints' servos have torque when the controller starts, it switches them all off.

The Rodot's older mapping (servo ids 1 to N with a `flip` list, no `axes`) has no switch: its servos
are on from the start.

## Grippers

A cell has one gripper, `robot.gripper`, and programs use it the same way whatever moves it.
Positions, speeds and forces are percent: position 0 is open, 100 closed.

```python
robot.gripper.activate()                     # once after power-up, where the gripper needs it
held = robot.gripper.close()                 # waits until it stops; True when it holds something
robot.gripper.move(60, speed=50, force=40)   # percent closed, percent speed and force
robot.gripper.move(mm=40)                    # an opening, with stroke_mm set
robot.gripper.open(wait=False); robot.gripper.wait()
robot.gripper.position, robot.gripper.holding, robot.gripper.moving, robot.gripper.fault
```

- `speed` and `force` given to a move stay for later moves. They start at 100 and 40.
- A move waits until the gripper stops and returns whether it is holding something. `wait=False`
  returns at once.
- `robot.GripperError` is raised when the gripper refuses (not activated, a fault), does not
  answer, or does not stop within `timeout` seconds (default 5). `ValueError` is raised for a value
  out of range. Without a gripper on the robot, every use raises `robot.GripperError`.

### Configuration

Each robot of a cell may have a gripper. A robot with a gripper built in brings it in its
package's `equipment` (the SO-101's jaw): its cell needs no `gripper` block (chapter 5).
Otherwise `cell.json` names what moves the gripper:

```json
"gripper": { "type": "axis", "axis": "jaw", "open": 100, "closed": 0 }
```

```json
"gripper": { "type": "robotiq_rws", "signals": "EtherNetIP/NIC50IO", "stroke_mm": 85 }
```

```json
"gripper": { "type": "sim", "close_time": 0.3 }
```

In sim mode every gripper is simulated, whatever its type, so a program that uses the gripper
runs offline unchanged. `stroke_mm`, for any type, is the opening at position 0 in mm. It is needed only for moves in
millimetres, which are taken as linear in the position and so are approximate.

**`axis`**: an extra axis of the hardware driver, such as the SO-101's sixth servo.

| Key | |
|---|---|
| `axis` | The extra axis's name. |
| `open`, `closed` | The axis's angle with the jaw open and closed, degrees. |
| `tolerance` | At rest further than this from where it was sent, it is holding. Default 4°. |

`force` is the servo's torque limit; `speed` is not used. There is nothing to activate. With no
hardware attached in real mode there is no gripper.

**`robotiq_rws`**: a gripper with Robotiq's signals on an ABB robot controller's IO, over RWS.
Only the cell's first robot can have one: on a later robot in real mode, that robot does not
start.

| Key | |
|---|---|
| `controller` | The `io` entry of type `rws`. May be left out when there is one. |
| `signals` | Where the gripper's signals are: `network/device`. |
| `names` | Signal names that differ from the defaults, by role. |

The gripper's output signals need the access level `All` (see Signal access level). The gripper's
own scale is 0 to 255; the one this was run on goes from 3 (open) to about 230 (closed), so fully
closed reads about 90 %. A move starts 50 to 100 ms after the call: it is not for timing against
the path. The older form `"abb": {"gripper": {...}}` is still read, and `abb.gripper` is
`robot.gripper`.

**`sim`**: a simulated gripper. It is the gripper of every robot in sim mode, in place of the
type `cell.json` or the package gives; there only `stroke_mm` is read from the block.

| Key | |
|---|---|
| `close_time` | Seconds from open to closed at speed 100. A slower speed takes longer. Default 0.5. |
| `holds_at` | Percent closed at which a close stops on a part and holds it. Default 100: every close ends holding a part. `null`: a close goes where it was sent and holds nothing. |

The simulated gripper does not tell collision checking about a part: a program says what it
holds with `robot.hold` (chapter 8), on a real gripper and a simulated one alike.

### From clients

| | |
|---|---|
| VS Code | The Gripper section: state, Open, Close, Activate, Move. |
| HTTP | `GET /api/gripper`; `POST /api/gripper/activate`; `POST /api/gripper/move {"position": 0..100}` or `{"mm": ...}`, with `speed` and `force`. A move does not wait. `409` without a gripper. |
| MCP | `get_gripper`, `move_gripper`, `activate_gripper`; offered only in a cell with a gripper. The last two are refused while a program runs and are not offered when the MCP "allow motion" setting is off. |

### The gripper variables

While the robot has a gripper there are two user variables, the same ones the web GUI's simulated
gripper has, so a program written on them runs on either:

```python
UserData.gripper_command = "close"     # "open" or "close"
UserData.gripper_state                 # "open", "moving", "closed" or "holding"
```

Only a change of `gripper_command` is a command: setting the value it already has moves nothing.
To close again on a part, open first, or use `robot.gripper.close()`.

## Cameras

A camera is an entry of `cell.json` `io` with `"type": "camera"`:

```json
"io": {
  "wrist": {
    "type": "camera", "driver": "basler",
    "ip": "192.0.2.50",
    "trigger": "software",
    "exposure_us": 8000, "pixel_format": "mono8",
    "timeout_ms": 1000
  }
}
```

| Key | Default | |
|---|---|---|
| `driver` | required | `basler`, or `pattern` (a moving test image, no hardware). |
| `ip` | | basler: the camera's IP address (GigE). |
| `serial` | | basler: its serial number, instead of `ip`. With neither, the first camera found. |
| `trigger` | `software` | `software`: a grab fires one exposure. `freerun`: the camera runs on its own and a grab returns its newest frame. `hardware`: an input line fires the exposure. |
| `line` | `Line1` | The input line of a hardware trigger. |
| `exposure_us` | the camera's | Exposure time, µs, clipped to the camera's range. |
| `gain_db` | the camera's | Gain, dB, clipped to the camera's range. |
| `pixel_format` | `mono8` | What a grab returns: `mono8` or `rgb8`. |
| `timeout_ms` | 1000 | How long a grab waits for a frame (1 to 60000). |
| `width`, `height` | 640, 480 | pattern only: the image size. |

- An unknown key, or a wrong setting, stops the controller at start.
- A camera that is not there is logged and the controller runs on. A grab from it fails and tries
  to open it again, at most every 2 s, so a camera that appears later works without a restart.
- In every mode only the newest frame is kept.
- The standard controller does not have the `basler` driver. One that has it needs the runtime of
  Basler's pylon software on `PATH` to start at all. A GigE camera must be on the same subnet as
  one of the PC's adapters, and belongs to one application at a time.

### In a program

```python
import camera

img = camera.grab()                 # the only camera, or camera.grab("wrist")
img.width, img.height, img.format   # 1920, 1200, "mono8"
img.save("shots/part.png")          # .png or .jpg, under the project folder
a = numpy.asarray(img)              # (height, width) or (height, width, 3), uint8, read-only
camera.set("wrist", exposure_us=12000)
```

numpy is not needed by the module; an image supports Python's buffer protocol, which numpy reads.
[Chapter 21](../python-api/) lists every call. Path triggers can take pictures on the fly
([chapter 14](../triggers/)).

### Over the server

| | |
|---|---|
| `GET /api/cameras` | The cell's cameras: name, whether open, how it is fired, frame and capture counts. |
| `GET /api/camera/<name>/snapshot` | One picture. `format=jpeg` (default) or `png`, `max=<pixels>` for the longest side, `quality=1..100`. |
| `WS /ws/camera/<name>` | A live view, one JPEG per binary message. `max` (default 1280), `quality` (75), `fps` (10). |
| MCP `capture_image` | One picture, 1024 pixels on its longest side unless `max_size` says otherwise. Offered only in a cell with a camera. |

The web GUI has no live camera view yet.

## Inputs and outputs

A cell names its digital and analog inputs and outputs in `cell.json`. Programs read and set them
through `robot.io`, clients over HTTP and MCP. Every robot of the cell sees the same points.

> **These are process signals, never safety signals.** A guard door, a light curtain or an
> emergency stop goes through the robot's own safety chain.





### Configuration

```json
"io": {
  "desk": { "type": "sim", "loopback": { "clamp": { "input": "clamp_closed", "delay_ms": 150 } } }
},
"inputs": {
  "part_present": { "io": "desk", "debounce_ms": 10 },
  "start_cycle":  { "io": "desk" },
  "clamp_closed": { "io": "desk" },
  "pressure":     { "io": "desk", "type": "analog", "unit": "bar" }
},
"outputs": {
  "clamp":      { "io": "desk", "on_stop": "off" },
  "cycle_done": { "io": "desk" }
}
```

Every point names its `io` entry. Its other keys:

| Key | For | |
|---|---|---|
| `type` | all | `digital` (default: true or false) or `analog` (a number). |
| `invert` | digital | The device's value is the opposite of the point's. |
| `debounce_ms` | digital input | A change counts once it has held this long (0 to 60000 ms). |
| `scale`, `bias`, `unit` | analog | value = raw × `scale` + `bias`; `unit` is shown. |
| `fail_to` | input | Its value while its device is down. Default off, or 0. |
| `on_stop` | output | Its value when its robot is stopped: `"on"`, `"off"` or, for analog, a number. Default: it keeps its value. |
| `on_start` | output | Its value when the cell starts. |
| `robot` | output | The robot whose stop applies `on_stop`. Default: the cell's first. |

Any other key is the device's address, below. Inputs, outputs and `io` entries share one list of
names: letters, digits, `_`, `-` and `.`, and not `pulse`.

**Simulated points.** An `io` entry of type `sim` has no device: clients set its inputs, and its
outputs are recorded. `loopback` makes an output drive an input after `delay_ms`, so that a
program's handshake runs with nothing attached. `"simulate": true` on an entry of a fieldbus type
does the same to it: its device stays closed. On a simulated entry `invert`, `scale` and `bias`
change nothing.

**The connection.** Each fieldbus entry has a read-only input `<entry>.connected`, true while its
device is up. While it is down, its inputs read `fail_to`, waits on them raise `robot.IoError`, and
its outputs refuse. When it comes up again, the device is given every output's present value.

### In a program

```python
import robot
io = robot.io

io.get("part_present")                             # True or False; a number for an analog point
io.set("clamp", True)                              # outputs only
io.pulse("cycle_done", 0.5)                        # on now, off after 0.5 s; returns at once
io.wait("part_present", True, timeout=10)          # at once if it already is
io.wait("part_present", True, timeout=2, raise_on_timeout=False)   # False at the timeout
io.wait("pressure", above=4.5, timeout=5)          # analog: above= and/or below=
io.wait_edge("start_cycle", "rising", timeout=30)  # "rising", "falling" or "any"
io.wait_any({"start_cycle": True, "abort": True}, timeout=60)      # the name of the first that holds
io.read_all()                                      # {"part_present": True, "pressure": 3.2, ...}
```

`wait_edge` counts edges from the call on. For a handshake, wait on levels, so that a request that
comes during a move is not missed:

```python
while True:
    io.wait("start_cycle", True)
    robot.move_to_target("pick")
    io.set("clamp", True)
    io.wait("clamp_closed", True, timeout=2)
    robot.move_to_target("place")
    io.set("clamp", False)
    io.set("cycle_done", True)
    io.wait("start_cycle", False, timeout=10)
    io.set("cycle_done", False)
```

| Case | Raises |
|---|---|
| An unknown name, `set` on an input, a wrong value | `ValueError` |
| A wait timed out | `TimeoutError`, unless `raise_on_timeout=False` |
| The program was stopped | `robot.ProgramStopped` |
| The point's device is down | `robot.IoError`, a `RuntimeError` |

**On a stop.** A stop, a kill or an emergency stop of a robot ends its pulses off and applies
`on_stop` to its outputs. An emergency stop does so for every robot. A stopped program cannot set
outputs any more: the safe state belongs in `on_stop`. At the normal end of a program every output
keeps its value.

### EtherNet/IP

The controller is an EtherNet/IP adapter that a PLC scans. A cell has at most one such entry.

```json
"io":      { "plc": { "type": "ethernet_ip", "bind": "192.0.2.5", "allow": ["192.0.2.20"],
                      "input_bytes": 32, "output_bytes": 32 } },
"inputs":  { "start_cycle": { "io": "plc", "byte": 0, "bit": 0 },
             "speed":       { "io": "plc", "type": "analog", "offset": 2, "format": "int16", "scale": 0.1 } },
"outputs": { "cycle_done":  { "io": "plc", "byte": 0, "bit": 0 } }
```

| Key | |
|---|---|
| `bind` | Required: this PC's IPv4 address on the PLC's network. The adapter listens there on TCP and UDP 44818 and UDP 2222. |
| `allow` | The scanners that may connect, by IPv4 address. Left out: any. There is no other protection. |
| `input_bytes` | Required, 1 to 496: the size of output assembly 150, which the PLC writes. |
| `output_bytes` | Required, 1 to 500: the size of input assembly 100, which the PLC reads. |

A digital point is at `byte` and `bit` (0 to 7), an analog one at `offset` with `format` `int16`,
`int32` or `real`, little-endian. `plc.connected` is true while an exclusive-owner connection is
open and the PLC is in Run mode.

In Studio 5000, add a *Generic Ethernet Module* with comm format *Data - SINT* and the address in
`bind`; assembly instances input 100 with `output_bytes`, output 150 with `input_bytes`,
configuration 151 with size 0; and an RPI of 10 ms or more. These steps have not been tried on a
real PLC.

### EtherCAT

The controller is the bus's master. On Windows it needs Npcap installed.

```json
"io":      { "bus_a": { "type": "ethercat", "adapter": "Intel I225-V" } },
"inputs":  { "part_present": { "io": "bus_a", "device": 3, "bit": 0, "debounce_ms": 10 },
             "pressure":     { "io": "bus_a", "device": 4, "offset": 2, "width": 16, "signed": true,
                               "type": "analog", "scale": 0.001, "unit": "bar" } },
"outputs": { "clamp":        { "io": "bus_a", "device": 2, "bit": 1, "on_stop": "off" } }
```

`adapter` is the network adapter the bus is on. `device` is the position on the bus, from 1. A
digital point is at `bit` within the device's data; an analog one at the byte `offset`, with
`width` 8, 16 or 32 and `signed` (default false). An address the bus does not have is an error at
start that lists the devices found. A bus that cannot be opened does not stop the cell: the entry
is down, with the reason.

### Signals of an ABB robot controller

The signals of an `rws` entry (above) are points by `signal`:

```json
"io":      { "irc5": { "type": "rws", "host": "192.168.125.1", "poll_ms": 100 } },
"inputs":  { "door_ok": { "io": "irc5", "signal": "Local/DRV_1/DI1" } },
"outputs": { "valve":   { "io": "irc5", "signal": "Local/DRV_1/DO1", "on_stop": "off" } }
```

Inputs are read every `poll_ms`, each at least 55 ms after the last, because the robot controller
takes at most 20 requests a second: a round of N inputs takes at least N × 55 ms, and a shorter
pulse is missed. An output needs the access level `All` (see Signal access level).

### Over the server

| | |
|---|---|
| `GET /api/io`, `GET /api/io/<name>` | Every point, or one: `name`, `direction`, `type`, `value`, `io`, `simulated`, `ok`, and `unit` and `error` where they apply. |
| `POST /api/io` `{"name": "clamp", "value": true}` | Sets an output, or a simulated input. 400 for a wrong name or value, 503 when the device is down. |
| `POST /api/io/pulse` `{"name": "cycle_done", "seconds": 0.5}` | Pulses an output. |
| MCP `get_io`, `set_io`, `wait_io` | Offered in a cell with points. `set_io` is refused while a program runs; `wait_io` waits at most 30 s. |

The HTTP requests are not refused while a program runs. The web GUI and the extension have no view
of the points yet.
