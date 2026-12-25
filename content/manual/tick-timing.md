---
title: "Tick Timing"
description: "The controller computes the robot's position in small steps called ticks. This chapter describes what makes a tick late, what that does to the robot, and..."
chapter: "31"
weight: 31
---

The controller computes the robot's position in small steps called **ticks**. This chapter describes
what makes a tick late, what that does to the robot, and the settings that prevent it.

## How it works

One thread, the **motion thread**, ticks every robot of the cell from one clock. While a robot moves it
ticks as fast as the PC allows, typically every few microseconds to a tenth of a millisecond. At
rest it ticks once a millisecond. Each tick places the robot where its plan says it is at that
moment.

When the PC does not run the thread for up to 20 ms, the next tick places the robot where it should
be by then, so the arm receives one larger step. After a longer pause the plan does not jump ahead:
it goes on 20 ms further, and the motion ends that much later. In simulation neither matters much.
A real arm reads its setpoints at its own rate, and a pause reaches it as a command that stands
still and then moves on in a larger step:

- **ABB over EGM** asks for a setpoint every 4 ms. A pause of several cycles makes the arm jerk or
  brings the robot controller to a fault.
- **STS servos** follow a setpoint that arrives in steps, which is heard and seen as roughness.

A pause of more than 20 ms during a motion is logged, at most once a second:

```text
The motion thread did not tick for 48 ms during a motion: the motion is that much later
```

In a cell with several robots a second form, `Robot "left" was not ticked for …`, says that one robot
was skipped while the thread ran, because something held that robot.

## The motion thread's priority

By default the motion thread runs at high priority, so that other programs on the PC do not delay it.
The setting is in `controller_settings.json`, in the robot's folder (for a cell with one robot
normally the cell folder):

```json
{
    "version": 1,
    "motionThreadPriority": "high"
}
```

| Value | Effect |
|---|---|
| `"high"` (default) | Windows: time-critical thread priority. macOS and Linux: real-time scheduling (`SCHED_FIFO`) |
| `"normal"` | The thread competes with every other program |

- The keys are at the top level of the file. A file the controller cannot read is ignored, and the
  defaults apply.
- An edited file is read again without a restart, and the log says so:
  `Reloaded controller_settings.json after an external edit`.
- A value that is neither of the two is logged, and `"high"` is used.
- In a cell with several robots there is one motion thread. It runs at high priority if any
  robot's file asks for that, or says nothing.

The file's other key, `useKeypointSegmentation` (default `false`), makes the planner divide a
trajectory at its keypoints, so that each is passed exactly. Leave it off unless you were asked to
change it.

Over HTTP, `POST /api/settings/controller/apply` changes the setting for this session,
`POST /api/settings/controller/save` also writes the file, and
`GET /api/settings/controller/persisted` returns the file.

### Linux

Linux gives real-time scheduling only to a program that is allowed to use it. Without the right the
log says at the start:

```text
The motion thread's priority could not be set to high (...): it runs at normal priority
```

Grant it either to the program,

```sh
sudo setcap cap_sys_nice+ep bin/robot_server
```

or to the user, with a line `<user> - rtprio 80` in `/etc/security/limits.conf` and a new login.



## What it does in numbers

Longest pause between two ticks during one minute of motion with an IRB 1200 in simulation, on a
desktop PC with 8 performance and 16 efficiency cores under Windows 11:

| Priority | PC busy with other work | All 32 logical processors busy |
|---|---|---|
| `normal` | 5 to 182 ms | 77 to 103 ms |
| `high` | 0.4 to 0.5 ms | 0.4 to 4.6 ms |

At normal priority with the PC fully loaded there were several hundred to over a thousand pauses a
minute longer than one EGM cycle of 4 ms. At high priority there was one. The figures are from one
PC and differ on another.

## Recommendations for a real robot

- Leave `motionThreadPriority` at `"high"`.
- Do not run other heavy work on the PC while the arm moves: compiling, video, simulation, virus
  scans. The priority protects the motion thread only. The thread that exchanges messages with
  the robot runs at normal priority and can still be delayed.
- Turn off sleep and power saving for the PC and for its network adapter or USB ports.
- Connect an EGM robot to a network adapter of its own ([chapter 10](../hardware/)).
- After a fault, look for the warnings above in the log ([chapter 30](../logs-and-repros/)). The
  hardware trace shows the length of each cycle in its column `dt`
  ([chapter 29](../data-and-traces/)).

## Limits

- The controller is a program on a general-purpose operating system. It keeps the pauses short, but
  it does not guarantee a longest one.
- The controller does not publish tick statistics. The log warnings and the trace are what a user can
  see.
- There is no setting to bind the motion thread to one processor. It was tried and made the pauses
  longer.
