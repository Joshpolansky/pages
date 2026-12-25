---
title: "Logs and Repro Files"
description: "The controller writes a log, and it writes a file of its own for each motion that exceeded a limit and for each time the shared-space monitor refused or..."
chapter: "30"
weight: 30
---

The controller writes a log, and it writes a file of its own for each motion that exceeded a limit
and for each time the shared-space monitor refused or stopped a robot. These files hold what is
needed to explain an event afterwards.

## Where the files are

Everything is in the folder `Logs`, beside the folder the controller is started in. For the
layout of [chapter 2](../installation/), where the controller is started in `bin`, `Logs` is next
to `bin`.

| Path | What it holds | Kept |
|---|---|---|
| `Logs/rok.log` | The log | 5 MB, then a new file is begun; the 3 older ones stay beside it |
| `Logs/limit_violations/` | One file per motion that exceeded a limit | Until you delete them |
| `Logs/collision_monitor/` | One file per refusal, veto or stop by the shared-space monitor | Until you delete them |
| `Logs/program_runs/` | The run records ([chapter 29](../data-and-traces/)) | The newest 5 of each program |

Two controllers started in the same folder write to the same files. Start each in a folder of its
own if their logs must stay apart.

The browser demo writes no files. Its messages are in the browser's console.

## The log

The same lines appear in the terminal the controller runs in. A line holds the date and time, the
level, the message, and the place in the controller that wrote it:

```text
[12-24 17:33:03.217] [error] collision: left/fr3_link7 would come within 20.0 mm of right/fr3_link7 of robot right as it stands (margin 20 mm), 98% of the way along the move to a waypoint [...]
```

| Level | Meaning |
|---|---|
| `error` | Something was refused, stopped or failed. A client normally shows the same message |
| `warning` | Something is not as it should be and the controller goes on, for example an exceeded limit |
| `info` | What the controller did: its start, the files it read, the motions it planned |
| `debug` | Detail for its developers, including every HTTP request |

There is no setting for the level. To see only what matters:

```powershell
Select-String -Path ..\Logs\rok.log -Pattern '\[(error|warning)\]'
```

For example, a program was refused some time ago and its message is gone from the screen:

1. Open a PowerShell window in the controller's `bin` folder and run the line above.
2. Find the time of the run at the start of the lines:

   ```text
   [12-24 18:12:32.617] [error] The path is refused: collision: rodot/link_6 would come within 3 mm of scene/post (margin 3 mm), 34% of the way along the move to a waypoint (line 4) [...]
   [12-24 18:13:23.403] [error] Error generating trajectory: a waypoint (line 7) cannot be reached: no IK solution 48% of the way along the move [...]
   ```

3. Look the message up in [chapter 32](../troubleshooting/). Which program it was is in
   `Logs/program_runs`, by the same time ([chapter 29](../data-and-traces/)).

The first lines after a start say which project was opened, which robots it has, whether each is
simulated or real, which hardware driver it uses, and the addresses the server listens on. Read
them first when a cell does not behave as configured.

What a program prints is shown to the client that ran it, not in the log
([chapter 17](../programs/)).

## Limit files

The limit monitor ([chapter 9](../limits/)) compares every motion with the robot's dynamic limits.
When a motion exceeds one, the log says what, by how much and where:

```text
Limit exceeded: J2 torque peaked at 0.2221 (limit 0.01, +2121.3%) 0.639 s into the motion (from 0.010 s), path position 99.40, at a waypoint (line 6)
Limit repro written to ../Logs/limit_violations/limit_repro_<time>_<n>.json (...)
```

The file holds the whole motion as it was asked for, so that it can be planned again:

| Key | Contents |
|---|---|
| `robot`, `tool`, `payload` | The robot, the tool's pose, and what the arm carried: mass (kg), centre (mm), inertia |
| `planner`, `speed` | The planner that was used, and the speed override |
| `startJoints`, `waypoints` | Where the motion began, and each waypoint: its kind, its target, its corner radius |
| `appends` | Waypoints that were added while it ran, and when |
| `dynamics` | The limits it was planned with |
| `episodes` | Each time a limit was exceeded: `what`, `peak`, `limit`, `start` and `peakTime` (s), `peakPosition`, the `waypoint` |

There is no command to replay such a file. Its use is in a report: it lets the motion be repeated
exactly by someone who has the controller's development tools. To see the motion yourself, run the
program again in simulation. The motions a program made are also in its run record.

A motion that exceeds a limit is not stopped, and the log line is not an error of the program unless
the cell says so (`limit_monitor`, [chapter 9](../limits/)).

## Monitor files

In a cell with several robots, each refusal, veto and stop by the shared-space monitor
([chapter 19](../robot-separation/)) is logged and written to
`collision_monitor/<time>_<robot>_<robot>_<kind>_<n>.json`:

| Key | Contents |
|---|---|
| `kind` | `refusal`: a motion was not started. `veto`: a change to a running motion was not taken. `stop`: a running robot was stopped. `stopping`: robots that were already braking came within the margin |
| `message`, `time` | The message, and when (UTC) |
| `a`, `b` | The two bodies, named by robot |
| `distance`, `margin` | How close they would have come, and the margin that was in force, mm |
| `at` | Seconds from the moment of the check to that point |
| `robots` | Each robot of the pair: `name`, its `base` in the cell frame, its `joints`, `speed`, `state`, and its `motion` if it had one |

`GET /api/cell/monitor` counts them since the start: `refusals`, `vetoes` and `stops`.

## Sending files to someone else

The log and these files contain folder names, program names, positions and, in the log, the text of
programs' errors and the addresses of clients. Read them before you pass them on. The files never
contain the passwords of `cell.json`.

A useful report holds the version (`robot_server --version`), the part of the log from the start of
the controller to the event, the limit or monitor file it names, and the program.
