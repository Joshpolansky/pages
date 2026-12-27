---
title: "Troubleshooting"
description: "This chapter lists the messages you can meet, what each means and what to do. They are grouped by what you were doing. Numbers and names in a message are..."
chapter: "32"
weight: 32
---

This chapter lists the messages you can meet, what each means and what to do. They are grouped by what
you were doing. Numbers and names in a message are examples; `…` stands for a part that differs.

## Where a message appears

- **In the client.** The web GUI and the VS Code extension show a refusal or a fault as a notification.
- **In the program.** A refused call raises an exception ([chapter 17](../programs/)).
- **In the answer to an HTTP request**, as `error` or `message` beside `"success": false`.
- **In the log** ([chapter 30](../logs-and-repros/)), which also has the messages nobody was there
  to see, and everything about the start.

An HTTP request to move answers before the motion is planned. `"success": true` means the request was
accepted; that the move was refused is reported in the log and to the clients.

The controller stays usable after a refusal. A move that is refused has not moved the robot, unless the
message says that a running motion was stopped.

## An example, from message to fix

A program on a simulated `rodot` is to take the tool to a shelf in front of the arm:

```python
import robot

robot.move_to_joints([0, -20, 50, 0, -30, 0])

pose = robot.get_tcp()
pose[0] = 320
robot.move_to_tcp(pose)
robot.log("Reached the shelf")
```

1. **Read the message.** The first move runs, then the program ends. The web GUI's **Output** panel has:

   ```
   MoveError: a waypoint (line 7) cannot be reached: no IK solution 48% of the way along the move
   ```

2. **Find the line.** Click **Preview** beside **Editor**. It lists the program's moves with what the last
   run did: line 3 is done and line 7 is refused, with the reason.

   ![The Preview panel: line 3 done, line 7 refused with no IK solution 48 percent of the way; the arm stands at the end of the first move, and the Output panel shows the same message](../images/troubleshooting-preview.png)

3. **Look the message up** in the tables of this chapter, here under
   [One move is refused](#one-move-is-refused): on the way there the arm runs out of reach, or a joint
   out of range.
4. **Compare with the numbers.** The 3D view gives the tool at X 187.7 when the move is refused. The
   target is X 320, so the straight line is 132 mm long, and 48 % of it is about X 251. The arm does not
   reach farther than that at this height and with the tool in this orientation.
5. **Correct the cause.** With `pose[0] = 240` the program runs to its end and logs *Reached the
   shelf*. If the shelf has to stay at 320 mm, the robot's base or the shelf has to move.

## Starting the controller

When the cell cannot be used, the controller logs one error that names the file and the key, and does not
start. The process ends with exit code 1.

| Message | Meaning | What to do |
|---|---|---|
| `Project folder not found: …` | `--project` names a folder that does not exist | Give the cell's folder, the one that holds `cell.json` |
| `--project requires a folder`, `Invalid --port value: …`, `Unexpected argument: …` | The command line is wrong | See the options in [chapter 2](../installation/) |
| `…/cell.json: invalid JSON` | The file is not JSON. A comma after the last entry or a missing quote is the usual reason | Open the file in an editor that marks JSON errors |
| `…: file version 2 is newer than this controller supports (version 1). Update the controller to open this project.` | The file was written by a newer controller | Use the newer controller |
| `cell.json: robot.package: no robot package "…" (looked in …)` | No package of that name is in the project's `robots` folder, the user's or the bundled ones | Check the spelling, or add the package ([chapter 5](../robot-packages/)) |
| `cell.json: … ` with a key | The value of that key is not allowed. The message says what is | [Appendix A](../configuration-reference/) lists every key |
| `cell.json: has both "robot" and "robots"; use one` | One robot is an entry of `robots`, or the only `robot` | Remove one |
| `… belongs to a robot in a cell with "robots"; move it into one of them` | A robot's key, such as `tools`, is at the top level | Move it into the robot's entry |
| `cell.json: robot.mode is "real" but hardware.driver is "none"…`, `…but the robot "…" has no hardware profile, and hardware names no driver` | A real robot needs a driver | Set `robot.mode` to `"sim"`, or configure the hardware ([chapter 10](../hardware/)) |
| `cell.json: hardware.profile is needed: the robot "…" has several hardware profiles (…)` | The controller does not choose between them | Name one in `hardware.profile` |
| `… comes in a later phase…; it is not read yet` | The key belongs to a function that is not finished | Remove the key |
| `robot "…" (real) did not start, and the other robots would move through its space unchecked…` | In a cell with several robots every real one must start | Bring the robot up, or set `"optional": true` on it and keep its space clear |
| `Robot server could not listen on port 8080` | Another program has the port | Stop it, or start with `--port` |
| `Python runtime not usable: …` (exit code 3) | The Python folder of the controller is missing or incomplete | Unpack the controller again. Do not move `robot_server` out of its folder |

A key that the controller does not know is not reported everywhere. When a setting has no effect, compare
its spelling and its place in the file with [Appendix A](../configuration-reference/).

**Two controllers on one port.** On Windows a second controller can start on a port that is in use,
without a message. Requests then go to one of the two. If the controller seems to ignore a change, check
that only one runs:

```powershell
Get-NetTCPConnection -LocalPort 8080 -State Listen
```

### It starts, but something is missing

These are logged as errors or warnings, and the cell runs without what they name.

| Message | What is missing |
|---|---|
| `Collision checking is off: …` | **No motion is checked for collisions.** Correct the key it names. `GET /api/collision` says whether checking is on |
| `Tools not applied, the flange is the tool: …` | The cell's tools |
| `limits.json was not applied: … Only the robot's own limits are in effect` | The software position limits |
| `hardware.driver "…" unavailable; running without hardware`, `…; running without hardware` | The hardware: moves run in the controller and the arm stands still |
| `Dynamics config load failed: …`, `invalid persisted dynamics file` | The cell's `dynamics.json` |
| `Telemetry config load failed: …` | Telemetry |
| `Programs folder not found, skipped: …` | One of the program folders |
| `cell.json: io.…: this build has no …` | The device. The controller was built without support for it |
| `Robot package skipped: …` | A package that is not valid, in the list of packages |
| `No virtual environment found. Users should create one with: …` | Nothing, unless programs need installed packages ([chapter 17](../programs/)) |

## Connecting to the controller

| Message | Meaning | What to do |
|---|---|---|
| The browser cannot connect | The controller is not running, or it uses another port | Read the addresses it logs at the start. In a cell with several robots each has its own port |
| `Host not allowed: …` | The controller was reached by a name it does not accept | Use its IP address, or list the name in `allowedHosts` ([chapter 4](../projects-and-cells/)) |
| `Origin not allowed: …` | A web page from another address used the API | List the page's address in `corsAllowedOrigins`. `*` is not accepted |
| `Script not found: …`, `Target not found …`, `No path "…"`, 404 | The name does not exist on this robot | Check the name, and that you use the right robot's port |
| `cell.json changed since it was read` (409) | Someone else changed the file while you edited the scene | Load it again and repeat the change |
| `This controller cannot start again by itself: restart it where it was started` | On Windows the controller does not restart itself | Stop it and start it again |

## Every move is refused

| Message | Meaning | What to do |
|---|---|---|
| `Emergency stop latched: motion refused until it is reset` | A client pressed the emergency stop | Find out why. Then reset it in the VS Code extension or on the Stream Deck, or with `POST /api/reset-emergency`. The web GUI has no reset ([chapter 15](../stops/)) |
| `Motion refused: the hardware is not following (…)` | The arm does not follow the controller. The reason is in the brackets | See [below](#the-hardware-does-not-follow) |
| `Motion refused: the robot is …`, `… is moving`, `the robot has motion queued` | Something else moves the robot | Wait, or stop it |
| `Motion refused: attached to carrier "…"` | The robot moves with its carrier | Move the carrier, or detach the robot ([chapter 34](../carriers/)) |
| `Motion refused: following "…"` and similar | The robot rides with a part on a belt | Only the calls of the ride move it ([chapter 33](../moving-frames/)) |
| `A program is running: …` | Tools, robots and some settings belong to the program while it runs | Stop the program |

**A move is accepted and never ends.** Look at the speed override. At 0 the robot stands still in the
middle of its motion. The override can also be set to a value that makes no sense: a negative one is
accepted, and the motion then never finishes. Stop the motion and set the override between 0.01 and 1
(1 = 100 %).

## One move is refused

A program gets these as `robot.MoveError`. The line in brackets is the program's line.

| Message | Meaning | What to do |
|---|---|---|
| `a waypoint (line 9) cannot be reached: no IK solution 4% of the way along the move` | On the way there the arm runs out of reach, or a joint out of range | Go there with a joint move, or by way of another point. Check the frame and the tool: a pose taught with another tool is somewhere else |
| `J4 jumps from -29.2 to -24.2 deg, 100% of the way along the move to a waypoint (line 9) (a joint limit or a singularity)` | On the line the arm passes a pose where a joint has to turn over at once: fully stretched, the tool over the base axis, or two wrist axes in line. A jump of 360 deg: the joint is at the end of its range | End the line a few mm sooner, move the line a little to the side, or go there with a joint move |
| `J1 would reach 400.00, past its mechanical limit of 180.00, 100% of the way along the move to …` | A joint would leave its range. `mechanical` is the robot's own limit, `software` the one in `limits.json` | Choose another pose or configuration ([chapter 9](../limits/)) |
| `collision: … would come within 20.0 mm of …, 98% of the way along the move to …` | The two bodies come closer than the margin | Move around it, or look for a way with **Plan** ([chapter 22](../web-gui/#planning-a-way-to-a-target)) or in the program with `robot.plan_to` ([chapter 12](../motion/#moves-round-obstacles)). If the two may touch, or the model is larger than the real part, see [chapter 8](../scene-and-collision/) |
| `collision: the scene changed under the running motion: …. The motion is stopped.` | An object, a held part or the scene was changed while the arm moved, and is in the way | Change the scene at rest |
| `collision: the path has a point with no joint values, so it cannot be checked` | The path could not be resolved, so it is refused rather than run unchecked | Shorten or split the move |
| `Spline … turns the tool … degrees …` (at most 170) | One segment of a spline turns the tool too far | Add a waypoint in between ([chapter 12](../motion/)) |
| `manual reduced: the move cannot be planned at or under 250 mm/s …` | In manual reduced mode this move cannot be made slow enough | Choose a move farther from a singular pose, or switch the mode ([chapter 9](../limits/)) |
| `Error: manual reduced: … reached …, over …. The motion is stopped.` | The tool moved faster than the reduced speed allows, and was stopped | Report it with the log |
| `The path cannot start: …`, `Path … refused: …` | A saved path does not start from here, or a waypoint has no solution | See [chapter 13](../paths/) |

Moves close to a **singular pose**, where two of the wrist's axes line up or the arm is stretched out, are
the most frequent reason for a linear move without a solution or with very high joint speeds. The
all-zero pose of many arms is one. Start from a bent pose.

### Wrong arguments

These are `ValueError`, `KeyError` or `TypeError` in a program. Nothing has moved.

| Message | What to do |
|---|---|
| `joints needs 6 numbers (one per joint), got 3` | Give one value per joint, in degrees |
| `tcp needs 6 numbers [x, y, z, rx, ry, rz], got 3` | Give position in mm and orientation in degrees |
| `Target not found for robot '…': …` | Targets belong to a robot or to the project ([chapter 4](../projects-and-cells/)). Check the spelling |
| `no frame "…"` | The frame is not in `frames.json` or `cell.json` |
| `Unknown tool "…" (defined: …)` | Use one of the names in the brackets |
| `…: incompatible function arguments. The following argument types are supported: …` | The arguments do not fit the call. The message lists what it takes |
| `save_target('…'): a joint target has no frame` | Leave out `frame`, or save a Cartesian target |

### Changes refused while the robot moves

`Tool not changed: …`, `Payload not changed: …`, `Held part not changed: …`, `Tools not changed: …`,
`Redundancy not changed: …`, `The joints are not set: …` all mean that the value can change only while the
arm stands still with nothing queued. In a program, call `robot.wait_for_motion_finished()` first.

## Jogging

| Message | Meaning | What to do |
|---|---|---|
| `Emergency stop latched: reset it before jogging` | See above | Reset it |
| `Jog refused: the robot is …` | Something else moves the robot | Wait, or stop it |
| `Jog refused: the cell is in automatic mode; switch it to manual reduced to jog` | A person jogs in manual reduced mode only | Switch the mode ([chapter 9](../limits/)) |
| `Failed to calculate valid jogging target` | There is no way to go in that direction: a limit or the end of the reach | Jog the other way, or jog a joint |
| `Jogging stopped: connection timeout`, `No hold for … ms from the client holding a jog; stopping it` | The client's messages stayed away while a button was held, so the jog was stopped | Check the network. Keep the browser tab in front |
| `Jog refused: this robot has no spare motion … with the tool held` | A self-motion jog needs a spare joint, or there is no room left | See [chapter 11](../jogging/) |

## The hardware does not follow

The state `not following` holds the arm where it is and refuses moves. `GET /api/project` gives the
driver's own reason, under `hardware`. These are the reasons, by driver.

| Reason | Meaning | What to do |
|---|---|---|
| `following is switched off` | A client switched it off | Switch it on: **Enable Hardware Following** in the VS Code extension, or `POST /api/hardware/following` with `{"enabled": true}` |
| `the motors are off` | The servos are limp, or the robot controller's motors are off | Support the arm if needed and switch the motors on ([chapter 10](../hardware/)) |

`Motion stopped: the hardware is not following (…)` and
`Hardware fault: …. The motion is stopped; motion is refused until the device follows again` say that this
happened during a motion. The program ends with an error. After the cause is gone, start the program again
from a position you have checked.

### ABB over EGM

| Message | Meaning | What to do |
|---|---|---|
| `cannot listen on UDP …` | The port is used by another program, or `bind` is not an address of this PC | One controller per port. Check `hardware.bind` and `hardware.port` |
| `no EGM message from the robot for 500 ms` | The robot controller sends nothing here | The RAPID program with the EGM task must run. Check the PC's address and port in its UDPUC device, the cable, and the PC's firewall: it must let UDP in |
| `the robot's RAPID program is stopped` | | Start it, in automatic with the motors on |
| `EGM on the robot is … (EGMRunJoint is not executing)` | The RAPID program runs, but not the EGM instruction | See the RAPID example in [chapter 10](../hardware/) |
| `the robot's EGM message has … measured joints (is EGM set up in joint mode?)` | EGM is set up for poses | Use `EGMActJoint` and `EGMRunJoint` |
| `the egm driver drives six robot joints; this robot has …` | The driver is for arms with six joints | Check the robot package |
| A fault for a following or tracking error, or a jump | The arm was farther from its command than `max_following_error_deg` or `max_tracking_error_mm` allow, or a command moved farther than `step_margin` allows | Look for something that held the arm, then for late cycles ([chapter 31](../tick-timing/)), then at the settings ([chapter 10](../hardware/)) |

### STS servos

| Message | Meaning | What to do |
|---|---|---|
| `hardware.driver is "sts_serial" but hardware.device is not set` | The port is not named | Set `hardware.device`, for example `COM5` |
| `Failed to open serial port …`, `Failed to set up the STS servo driver on … at … baud` | The port does not exist or another program has it | Check the port's name in the device manager. Close other programs that use it |
| `Servo 3 (joint 3) did not report its position` | The servo does not answer. The driver does not start, because it does not know where the arm is | Check the servo's supply and cable, its id, and `baud` |
| `The motors were not switched on: …` | The reason follows. The arm stays limp | Correct it and switch on again |
| `The USB adapter on … holds each read about … ms: set its latency timer to 1 ms` | The adapter collects data before it passes it on, which slows every reading | Set the latency timer in the adapter's driver settings |
| `A joint's servo did not answer … reads in a row: the joints are no longer read` | Measured positions stop. The arm goes on moving | Check the cable. Restart the controller to read again |
| `joints is now axes: …`, `gripper is no longer the driver's: …` | The configuration is from an older version | Write it as in [chapter 10](../hardware/) |

### Motor power and following in a cell without them

`This robot has no motor power to switch`, `The controller drives no hardware whose following can be switched`
and `The controller drives no hardware that is traced` are the normal answers of a simulated robot.

## Gripper, inputs, outputs and cameras

| Message | Meaning | What to do |
|---|---|---|
| `No gripper is configured (cell.json: gripper)` | The robot has none | Add a `gripper` block ([chapter 10](../hardware/)) |
| `cell.json: gripper: no hardware is attached, so there is no gripper` | A gripper of type `axis` needs its driver | Use type `sim` in simulation |
| `move takes a position (0 to 100, percent closed) or mm=, one of the two`; `Millimetres need the gripper's stroke` | | Give one of them, and set `stroke_mm` to use mm |
| `The gripper reports fault …`, `The gripper is not activated` | The gripper's own state | See its manual. Activate it |
| `This cell has no inputs or outputs…`; `There is no io point named "…"` | The name is not under `inputs` or `outputs` | Check the names with `GET /api/io` |
| `"…" is an input: it is read, not set`; `… is digital: its value is true or false`; `… is analog: its value is a number` | The point is of another kind | Use the call for its kind |
| `waited 0.2 s for pressure above 4.5` (`TimeoutError`) | The input did not get there in time | Check the signal, or wait longer |
| `robot.IoError` | The device of the point is down | See the next rows. `GET /api/io` gives the state of each device |
| `Npcap is not installed (wpcap.dll not found): EtherCAT needs it on Windows` | | Install Npcap |
| `No network adapter matches "…"…. The adapters are: …` | `adapter` does not name one | Use one of the list |
| `No EtherCAT devices found on …` | Nothing answers on that adapter | Check the cable, the supply, and that it is the right adapter |
| `the bus has no device 4 bit 2. It has: …` | The address is wrong | Use one of the list |
| `"bind": "…" is not an address of this PC` | EtherNet/IP needs this PC's address on the PLC's network | Set it |
| `…: refused a connection from …, which is not in "allow"` | A PLC that is not listed tried to connect | Add its address if it may |
| `a cell has at most one ethernet_ip entry` | | Put all points on one entry |
| `the robot controller refused the user name or password` | RWS login | Correct `user` and `password`. An ABB controller closes the login for a while after several wrong ones |
| `The robot controller's access restriction refused it: an IO signal needs an Access Level that lets remote clients write (All) …` | The signal may not be written over RWS | Set the signal's Access Level to `All` in the robot controller's I/O configuration |
| `no Basler camera found. … A GigE camera must be on the same subnet …` | | Check the cable, the camera's address and the PC's |
| `no frame within … ms`, `no trigger on … within … ms` | The camera took no picture in time | Check the trigger's wiring and mode, and `timeout_ms` |
| `this build has no "…" camera driver`, `this build has no RWS client`, `… no EtherCAT`, `… no EtherNet/IP adapter` | The controller was built without it | Ask for a controller that has it ([chapter 2](../installation/)) |

## Programs

| Message | Meaning | What to do |
|---|---|---|
| `Another script is already running` | One program runs at a time on each robot | Stop it, or wait |
| `ModuleNotFoundError: No module named '…'` | The package is not installed in the project's environment, or a device's module (`camera`, `abb`) is not in this cell because it has no such device | Install the package ([chapter 17](../programs/)), or configure the device |
| `Script execution interrupted by user` | The program was stopped | Nothing: it is the normal end of a stop |
| `… (the program did not stop and was abandoned)`, `A program did not stop within … ms of the …: abandoned. It runs on in the background` | The program was in a long call that does not return, such as a request without a timeout. It can no longer move the robot | Give such calls a timeout. Restart the controller if the program holds a file or a connection |
| `Limit exceeded: …` | A motion ran faster than a limit allows. The motion was not stopped | [Chapter 9](../limits/). The log names the file with the details |
| `maxTorque is set but the robot's URDF has no masses: joint torques are not checked` | | Remove `maxTorque`, or add masses to the package |
| `Trigger '…' at … mm did not fire: …`, `Trigger '…' … fired … ms late: its point came up inside its lead` | The trigger's point was passed or came too soon | Place it later on the path, or shorten `lead_ms` ([chapter 14](../triggers/)) |

A `MoveError` of a move that does not wait appears at a later line of the program. The message names the
line of the move itself.

## Several robots

| Message | Meaning | What to do |
|---|---|---|
| `collision: left's new move would bring … … of …: it is refused` and similar | The move comes too close to another robot, where it is or where it is going | Wait for the other robot, with a zone or a rendezvous ([chapter 20](../robot-coordination/)) |
| `collision: … : robot left is stopped` | The monitor stopped a running robot | Move the robots apart by jogging. Then correct the programs |
| `… could not be checked …: it is refused` | The check did not finish in time, so the answer is no | If it happens often, the PC is too busy or `monitor.budget` too small |
| `waited 30 s for the space robot left holds` (`robot.MoveTimeout`) | With reservations: the other robot did not leave the space | Let it leave its space, or raise `reserve_timeout` ([chapter 19](../robot-separation/)) |
| `… would wait on each other: …` | Each robot waits for the other's space. One move is refused | Change the order, or go to a place between |
| `… (if_free=True) needs a cell with "monitor": {"admission": "reserve"}…` | The call works with reservations only | Switch them on |
| `waited 10 s for signal …`, `… for zone … (left holds it)`, `… at rendezvous … for right` | The other program did not come in time | See which program runs. Check the names on both sides |
| `right was stopped before it reached …`, `right ended with an error before it reached …` | The partner will not come | Look at the partner's error first |
| `sync …: right's move was refused: …` | A move of the group cannot run, so none starts | Correct the move it names |
| `cell.json sync "…": the cell has no robot "…"` | The name in `sync` is wrong | Correct it |
| `Robot "…" stopped: …. The other robots run on; restart the controller to run it again.` | An internal fault of one robot | Keep the log and restart |

## Setup, tools and packages

| Message | Meaning | What to do |
|---|---|---|
| `scene[1] (…): not a box { … } (or a key it does not know)` | The entry of the scene has a mistake. Nothing was saved | Correct it. The number counts from 0 |
| `scene[] (…): no model file "…" in models/ or shared/models/` | The 3D model is not there | Upload it first |
| `models/… exists: send ?replace=1 to replace it` | A model of that name is there | Choose another name, or replace it |
| `cell.json has one "robot": convert the cell to "robots" before adding, taking out or moving robots` | | Convert the cell ([chapter 4](../projects-and-cells/)) |
| `a real robot is placed by hand in cell.json, not in Setup`, `robot … is real: it is taken out of cell.json by hand` | Setup changes simulated robots only | Edit `cell.json` |
| `robot … is taken out, but frame … hangs on …`, `frame … is taken out, but target … is taught in it` | Something else still uses it | Remove or change that first |
| `A program is running: stop it before switching robots`, `The robot did not come to rest: switch again once it has stopped` | | Stop, then switch |
| `the +x point is … from the origin: teach points at least … mm apart`, `the three points are in a line` | The points do not define a frame | Teach them farther apart, the third off the x axis ([chapter 6](../frames/)) |
| `frame "…": its parent "…" is not a frame`, `the frames make a cycle` | The frame tree is broken | Every parent must lead to `cell` |
| `Reload failed, keeping the previous state. …` | A file was edited and the new text is not valid. The controller goes on with the old values | Correct the file. It is read again when it is saved |
| `id "…" must match the folder name "…"`, `home must have … values`, and other lines naming `robot.json` | The robot package has a mistake | [Chapter 5](../robot-packages/) and [Appendix A](../configuration-reference/) |

## Messages about the PC

| Message | Meaning |
|---|---|
| `The motion thread did not tick for … ms during a motion: the motion is that much later` | The PC was too busy ([chapter 31](../tick-timing/)) |
| `The motion thread's priority could not be set to high …` | The controller may not use real-time scheduling ([chapter 31](../tick-timing/#linux)) |
| `InfluxDB client has encountered more than 10 failed writes - stopping telemetry` | The database does not answer ([chapter 29](../data-and-traces/)) |

## When the message is not here

Look up the time of the event in the log. Lines before the message often name the cause. If you report a
problem, add what [chapter 30](../logs-and-repros/#sending-files-to-someone-else) lists.
