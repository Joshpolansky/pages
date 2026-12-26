---
title: "Stops"
description: "There are several ways to stop the robot. They differ in how the arm comes to rest, whether the program ends, and what is needed before the robot can move..."
chapter: "15"
weight: 15
---

There are several ways to stop the robot. They differ in how the arm comes to rest, whether the
program ends, and what is needed before the robot can move again. This chapter compares them and
describes what an error does.

> **None of these is a safety function.** They are functions of the controller's software and depend
> on it, the network and the client. A robot needs an emergency stop that acts on the robot's own
> safety circuit ([chapter 10](../hardware/)).

## The stops

| Stop | The arm | The program | Afterwards |
|---|---|---|---|
| Stop motion | Brakes along the path | Goes on | Ready |
| Kill motion | Stands still at once, without braking | Goes on | Ready |
| Stop program | Brakes along the path | Ends | Ready |
| Force stop program | Stands still at once, without braking | Is ended | Ready |
| Emergency stop | Brakes along the path | Ends | Refuses motion until it is reset |

Every stop drops the motion that was queued and the triggers that have not fired
([chapter 14](../triggers/)), and sets outputs that have an `on_stop` value to it.

On a simulated `rodot` in the middle of a line, the arm was at rest 0.5 s after each of the braking
stops and within 0.03 s after the others.

### Braking

A braking stop keeps the arm **on its planned path**: a line stays a line and a rounded corner stays
rounded. It brakes as hard as the acceleration and jerk limits of the moves it crosses allow
([chapter 9](../limits/)). If the path comes to rest anyway before that, the arm stops there.

The speed in force when the stop begins is kept until the arm is at rest. A stop at a low speed
override therefore takes **longer**: the braking distance along the path is the same, and it is
covered more slowly. At an override of 25 % the stop above took 0.8 s. Raising the override during a
stop has no effect on it. At an override of 0 the motion ends where it stands.

### Kill and force stop

A kill freezes the commanded position in one step. Nothing is decelerated by the controller, so on
real hardware the drives take the whole change of speed. It is meant for a program or a motion that does
not end otherwise. Use a braking stop where possible.

### Stopping motion does not stop the program

Stop motion and kill motion end the current motion only. A program that waits in a move **continues as
if the move had finished**: `move_to_tcp` returns without an error, with the robot short of its goal,
and the program goes on to its next move, which starts from there. To end everything, stop the program
or use the emergency stop.

A program that must know where it is can compare `robot.get_tcp()` with the goal.

### Emergency stop

The emergency stop covers **every robot of the cell**, whichever robot it is sent to. It brakes each
arm, ends each robot's program and **latches**: the controller refuses to plan or start any motion,
including jogs, saved paths and rides, until it is reset. A robot at rest is latched too. A move over
HTTP is answered with status 409:

```
Emergency stop latched: reset it before moving
```

It also sets the outputs of **every** robot in the cell to their `on_stop` values
([chapter 14](../triggers/)).

> **It stops the robots' motion and programs, and nothing else.** While it is latched:
>
> - **The gripper still opens and closes** on a command over HTTP or MCP. A gripper movement under way is
>   not stopped. A held part can be dropped, and a hand can be caught.
> - **The motors keep their state.** They are not switched off, and Motors On and Off are still
>   accepted ([chapter 10](../hardware/)). An arm on its own servos goes limp when they are switched off.
> - **Outputs can still be set** over HTTP and MCP. An output without `on_stop` keeps its value.
> - **A program can still be started.** It runs until its first move, which raises `robot.MoveError`.
>   Gripper and output calls before that move take effect.
> - **Other machines go on**: belts, and robots of other cells.
> - **An ABB robot's RAPID program keeps running.** The arm stops because the controller stops moving
>   the position it sends. What the RAPID program does by itself is not stopped, and RAPID can still be
>   started over HTTP or from a program.
>
> Do not reach into the cell on the strength of this stop. Use the robot's own emergency stop, which
> acts on its safety circuit.

**Each robot is reset on its own.** A reset clears the robot it is sent to; the others stay latched until
they are reset too. A reset moves nothing. The program does not continue, and has to be started again.

## Using them

| | Stop motion | Stop program | Force stop | Emergency stop |
|---|---|---|---|---|
| Web GUI | **Stop** in the Paths tab | **Stop** in the top bar | **⋯ > Force stop the program** | None |
| VS Code | Stop Motion | Stop Program | Kill Program | Emergency Stop, Reset Emergency Stop |
| Python | `robot.stop_motion()` | | | |
| HTTP | `POST /api/motion/stop` | `POST /api/python/stop` | `POST /api/python/kill` | `POST /api/emergency-stop` |
| MCP | `stop_motion` | `stop_program` | | Reset only: `reset_emergency_stop` |

Killing motion alone is `robot.kill_motion()`, `POST /api/motion/kill` or the MCP tool `kill_motion`.
The emergency stop is reset with `POST /api/reset-emergency`. The web GUI has no button for the
emergency stop or its reset; the VS Code extension ([chapter 23](../vscode-extension/)) and the
Stream Deck plugin ([chapter 25](../stream-deck/)) have both.

```powershell
$base = "http://127.0.0.1:8080"
Invoke-RestMethod "$base/api/emergency-stop" -Method Post
Invoke-RestMethod "$base/api/reset-emergency" -Method Post
```

Releasing a jog button is a braking stop too ([chapter 11](../jogging/)).




### Walkthrough: stop a program in the web GUI

```python
import robot

robot.move_to_joints([-38.66, -31.32, 83.49, -45.37, -61.38, 25.88])
while True:
    robot.move_to_tcp([230, -40, 120, 0, 0, 0])
    robot.move_to_tcp([170, -40, 120, 0, 0, 0])
```

1. Run the program in the **Program** workspace. The editor marks the line that runs, and **Run** in the
   top bar becomes **Stop**.

   ![A running program: line 6 marked in the editor with "Running, line 6", and a red Stop button in the top bar](../images/stops-running.png)

2. Press **Stop**. The arm brakes along its line and the program ends. In this run the arm came to rest
   at X 184, between the two ends of the line.
3. Press **Run** to start again. The program begins at its first line, not where it stopped, so its
   first move leads from X 184 to the start. Make sure that this way is free.

[Chapter 23](../vscode-extension/) describes stopping a program in VS Code.

## In a program

### When it is stopped

A stop raises `robot.ProgramStopped` in the program, wherever it is: in a move, in a sleep or in plain
Python code. `except Exception:` does not catch it, so a program that handles its errors still ends.
`finally` blocks run:

```python
import robot

robot.move_to_joints([-38.66, -31.32, 83.49, -45.37, -61.38, 25.88])
try:
    for _ in range(3):
        robot.move_to_tcp([230, -40, 120, 0, 0, 0])
        robot.move_to_tcp([170, -40, 120, 0, 0, 0])
finally:
    print("clean up")                   # runs after a stop as well
```

Every robot, I/O and `cell` call after the stop raises `ProgramStopped` again. A cleanup therefore cannot
move the robot or set an output. Use the output's `on_stop` value for an output that must change on a
stop ([chapter 14](../triggers/)). The gripper is the exception: `robot.gripper.open()` still sends
its command, but raises `ProgramStopped` instead of waiting until the gripper is open.

### When a move is refused

A move that the controller refuses or ends raises `robot.MoveError` with the reason: a limit, a
collision, no IK solution. It is not a stop.

- The robot brakes, or does not start. Moves that were queued are dropped.
- The program may catch the error and continue with its next move
  ([chapter 12](../motion/)).
- Uncaught, it ends the program, and the message is shown as the program's error.

Any other uncaught exception ends the program too.

### When it ends by itself

Motion that the program has started still finishes. The end of the program waits until every move is
planned, so a move that is refused late is still reported as the program's error.

## Several robots

A stop acts on the robot it is sent to. A robot attached to a carrier stops the carrier
([chapter 34](../carriers/)). [Chapter 20](../robot-coordination/) describes what a stop does to
programs that wait for each other.
