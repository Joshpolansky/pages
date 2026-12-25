---
title: "Limits"
description: "The controller holds every motion to the robot's limits. There are three kinds:"
chapter: "9"
weight: 9
---

The controller holds every motion to the robot's limits. There are three kinds:

- **position limits**: how far each joint may turn;
- **dynamic limits**: velocity, acceleration and jerk of each joint and of the tool;
- **torque limits**: the torque each joint may need.

Position and dynamic limits shape and refuse motions. Torque limits are only reported. The
**limit monitor** watches every motion as it runs and reports what exceeds a limit. The cell's
**operating mode**, manual reduced or automatic, adds a limit on the tool's speed.

## Position limits

Each joint has two limits on each side:

- its **mechanical** limit, from the robot's URDF;
- an optional **software** limit, from `limits.json`.

The narrower one applies. A software limit can only narrow the range: one outside the mechanical
limit is ignored on that side, with a warning.

### limits.json

In the cell folder, next to `dynamics.json`. Without one, the robot package's `limits.json` is
used; with neither, only the URDF's limits apply.

```json
{
  "version": 1,
  "joints": {
    "J1": { "min": -120, "max": 120 },
    "J3": { "max": 60 }
  }
}
```

- Keys are `J1`, `J2`, ... in joint order. Values are degrees (mm for a prismatic joint).
- A side left out keeps the robot's own limit.
- `min` above `max`, or an unknown key, is an error: the file is not applied and the limits in
  effect stay as they were.
- The cell's file is watched: an edit applies to the next waypoint and the next plan. A package's
  file is read at start, on a robot switch, and on `POST /api/limits/reload`.


### What is checked

| When | What happens |
|---|---|
| A joint target is added | A target past a limit is an error at once. The batch it belongs to is refused whole when it is run. |
| A path is planned | Every move of the path (joint, linear, blend, spline) is checked before anything moves. A path that crosses a limit is refused. |
| A move is added while the robot moves | The extended path is checked before it replaces the running one. A move that crosses a limit is refused and dropped; the running motion carries on to its own end. |
| A jog | A continuous jog toward a limit comes to rest at it, without an error. |
| A dry run (MCP `check_path`) | The same check. |

The error names the joint, the value, the limit and where:

```
J1 would reach 27.50, past its software limit of 27.26, 37% of the way along the move to waypoint 1
waypoint 2 is refused: J5 would reach 100.00, past its mechanical limit of 89.95
```

It reaches clients like any motion error: a toast in the web GUI, `last_error` in MCP, and in a
program a `robot.MoveError` from the move, which the program can catch and carry on after; uncaught,
it ends the program (chapter 8, Refusals, lists the three exceptions a move raises).

**An arm outside a limit** (the limit was tightened, or the hardware started there) is not
trapped. A joint outside may move toward the inside, and only that way. Once inside, it cannot
leave again.

### HTTP

| Route | |
|---|---|
| `GET /api/limits` | `joints`: the software limits as written. `ranges`: each joint's range in effect, with `lowerIsSoftware` and `upperIsSoftware`. |
| `POST /api/limits` | Body: a `limits.json`. Applies it without saving. Answers as `GET`, with `warnings` for what was ignored; 400 when it cannot apply. |
| `POST /api/limits/save` | Writes the limits in effect to the cell's `limits.json`. |
| `POST /api/limits/reload` | Reads `limits.json` again. |

### Limits

- A running motion is never stopped for a position limit. A limit changed during a motion applies
  to the next move.
- A linear move that would need a joint past its **mechanical** limit is refused by inverse
  kinematics first, with "no IK solution N % of the way along the move", which does not name the
  joint. A software limit on the same path is named.
- A jog keeps the tool above the base plane (TCP z above 0). This floor is fixed.
- A jog on a side of a joint that has no limit at all is bounded at 180°.
- The browser demo checks limits but has no `/api/limits` routes and reads no `limits.json`.

### Stopping a running motion

> **In development.** Only the checks above exist today.

Planned: a motion that is about to break a position limit while it runs, for example because the
limit was changed, stops along its path; a move added over a limit stops the running motion
instead of being dropped; and the joints sent to a hardware driver, and those it measures, are
checked too. Not settled: how far past a limit a measured joint may be before the motion stops,
since a measured joint never agrees exactly with the commanded one.

## Dynamic limits: dynamics.json

`dynamics.json` sets how fast each axis may move. The cell's file is used when it exists (the
`dynamics` key of `cell.json` names it, `dynamics.json` by default); otherwise the robot
package's.

```json
{
  "version": 1,
  "roundRadius": 10,
  "minRoundSegments": 5,
  "axes": {
    "CART": { "maxVelocity": 250, "maxAcceleration": 1000, "maxJerk": 5000, "maxSegmentDistance": 0 },
    "J1":   { "maxVelocity": 140, "maxAcceleration": 560,  "maxJerk": 4200, "maxSegmentDistance": 5 },
    "J2":   { "maxVelocity": 100, "maxAcceleration": 560,  "maxJerk": 4200, "maxSegmentDistance": 5, "maxTorque": 1.0 }
  }
}
```

### Axes

`axes` holds limits by axis name. `J1` to `J8` are the joints in order; `CART` is the tool's
point.

| Field | Joint (`J1` ...) | Tool (`CART`) |
|---|---|---|
| `maxVelocity` | deg/s (mm/s for a prismatic joint) | mm/s |
| `maxAcceleration` | deg/s² | mm/s² |
| `maxJerk` | deg/s³ | mm/s³ |
| `maxSegmentDistance` | The longest interpolated segment of a path on this axis, degrees. 0: no limit. | mm. 0: no limit. |
| `maxTorque` | N·m (N for a prismatic joint). 0 or absent: no limit. Reported only (below). | not used |
| `shaping` | Input shaping of this joint's output (below). | not used |

A value of 0 for velocity, acceleration or jerk means no limit on that axis.

The planner times every motion so that each joint and the tool's point stay within their limits
at the same time. A linear move is held to `CART` and to each joint's limits along the line. The
tool's point is the active tool's (chapter 7).

`axes` also accepts the names `INTERP`, `Rad`, `X`, `Y`, `Z`, `R1`, `R2` and `R3`, which the
bundled packages carry. Their use is not described in this manual; keep the package's values.

### Path settings

| Key | Unit | Default | |
|---|---|---|---|
| `roundRadius` | mm | 0 | Corner rounding between path segments. 0: no rounding. |
| `minRoundSegments` | | 5 | The fewest segments a rounded corner is made of. |
| `linearSegmentation` | mm | 0 | The longest segment of a linear path. 0: no segmentation. |
| `maxJointBlendTurn` | degrees | 90 | A joint-space corner sharper than this stops instead of blending. |
| `shaping` | | off | Input shaping of every joint without its own (below). |

[Chapter 12](../motion/) describes how rounding and blending shape a path.

### Input shaping

An input shaper filters the commanded motion to cancel one vibration mode of the arm:

```json
"shaping": { "type": "zvd", "hz": 2.5, "zeta": 0.05, "space": "hybrid" }
```

| Key | |
|---|---|
| `type` | `none` (off) or `zvd`, a zero-vibration-derivative shaper. |
| `hz` | The natural frequency of the mode to cancel, Hz. |
| `zeta` | That mode's damping ratio, from 0 to below 1. |
| `space` | Top level only. `joint`: shape each joint. `hybrid`: also shape the tool's pose on linear moves, so straight lines stay straight. |

A joint's own `shaping` in `axes` overrides the top level. The shaper delays the end of a
motion: the controller logs how long at start (`Input shaping on (hybrid space): output settles
up to 0.401 s after the plan`). It cuts corners off the plan, which the collision margin has to
cover (chapter 8).

### Where the limits come from

The planner and the limit monitor use the dynamics in effect. A hardware driver may follow
less: STS servos are sent at most 180 deg/s whatever `dynamics.json` allows (chapter 10).

The speed override and the program's own factor (chapter 3) scale the time of a planned motion.
Below 1 they slow every axis together. Above 1 the motion exceeds the limits in wall time.

The web GUI's *Settings > Motion limits* edits the same values.

## Torque limits

Torque limits are reported, not enforced: no motion is slowed or refused for torque.

`maxTorque` per joint in `dynamics.json` (above) is the torque the joint may need, in N·m. The
controller computes the torque of every motion by inverse dynamics and reports a joint that
exceeds its limit.

- It needs a robot whose URDF has masses (`rodot`, `so101`; not `irb1200`). Without them the log
  says once that torques are not checked. The `rodot`'s masses are placeholders.
- A URDF's `effort` is not used.
- What the arm carries counts: the active tool's `mass` and the payload set with
  `robot.set_payload` (chapter 7).
- The torque is that of rigid links. Friction and motor rotor inertia are not in it, so it reads
  low, most of all in fast moves.
- It is computed at full speed. A speed override above 1 needs more.
- No bundled package sets a `maxTorque`: the number has to come from the arm.

After every motion of a robot with masses, the log gives each joint's peak torque.

### Planning within torque limits

> **In development.** Not started.

Planned: a path is slowed until every joint's torque stays within its `maxTorque`, and a pose the
arm cannot hold is refused. Not settled: the `maxTorque` of any bundled robot, how closely the
computed torque agrees with a real arm (that comparison has not been made), and the margin to keep.

## The limit monitor

The limit monitor checks every motion as it runs against the dynamic limits in effect. It is on
by default. Per sample it checks:

| Check | Tolerance |
|---|---|
| Each joint's velocity | 1 % over the limit |
| Each joint's acceleration, over a 10 ms window | 5 % over the limit |
| Steps in a joint's velocity that the acceleration limit does not allow | 1 deg/s noise floor |
| The tool's speed against `CART` | 1 % over the limit |
| Each joint's torque, where `maxTorque` is set | 5 % over the limit |

It measures in the plan's own time, so its result does not depend on the speed factors or on
timing jitter. A motion run at a speed above 1 is not reported.

A motion that exceeds a limit is logged as `Limit exceeded: ...`, with the joint, the peak, the
time and the waypoint, and written as a repro file ([chapter 30](../logs-and-repros/)).

The monitor reports. It does not stop or change a motion.

A program's run counts its warnings: `limit_warnings` in `/api/python/status`, and
`limit_warning_count` with the first 100 warnings, each with its program line, in the run's
last-run record. `robot.limit_warnings()` returns them in the program. With
`"limit_monitor": "error"` in `cell.json`, the run's first warning is raised in the program as
a `RuntimeError`; the motion is not stopped. The default, `"warn"`, only counts and records
them.

## Operating modes

The cell is in one of two modes: **manual reduced**, for working at the robot, or **automatic**. The
mode is one for all robots of the cell.

> **This is not a safety function.** The controller runs on a general-purpose operating system,
> with one channel and no rated performance level. The modes keep programs, jogs and remote clients
> within a speed; they do not protect anyone. Reduced speed for people near the robot is the
> function of the robot's own controller and its enabling device, and the emergency stop,
> protective stop and door interlocks belong to the cell's safety controller.

| | Manual reduced | Automatic |
|---|---|---|
| Speed of the TCP and the flange | At most `reduced_speed`, 250 mm/s by default | The plan's own limits |
| Speed factors (chapter 3) | At most 1 | As set |
| Jogging | Allowed | Refused in a cell with guarding (below) |
| Programs, and motion over HTTP and WebSocket | Allowed, at the reduced speed | Allowed |
| Moves and programs over MCP (`move_to_joints`, `move_to_tcp`, `move_to_target`, `run_path`, `run_program`) | Refused | Allowed, if `mcpAllowMotion` is on |
| Other MCP tools that act on the cell (below) | Not refused | Not refused |
| Stopping | Always | Always |

> **Manual reduced does not keep an AI assistant from acting on the cell.** Over MCP it refuses only the
> moves and programs in the table. With `mcpAllowMotion` on, an assistant can still open or close the
> gripper, switch the motors' power, set outputs and the cell's signals, switch the hardware's following
> and reset a latched emergency stop. `mcpAllowMotion` off removes these tools except the one for signals:
> a waiting program goes on when its signal is set. While someone works at the robot, turn the MCP server
> off with `mcpEnabled` ([chapter 27](../mcp-server/)).

| Cell | Starts in |
|---|---|
| Simulated, without `guarding` in `cell.json` | Automatic. Jogging is allowed and nothing is capped. |
| Simulated, with `guarding` | Manual reduced, or automatic with `"mode": {"default": "auto"}` |
| With a real robot, with or without `guarding` | Manual reduced, always |

### Configuration

```json
"guarding": {
  "mode": { "default": "auto" },
  "reduced_speed": 250
}
```

| Key | Default | |
|---|---|---|
| `mode.default` | `"manual_reduced"` | The mode at start. `"auto"` in a simulated cell only. |
| `reduced_speed` | 250 | mm/s, above 0 and at most 250. |

The block is read at start. An unknown key or a wrong value stops the cell from starting, with an
error that names it.

### Changing the mode

```
GET  /api/guarding                          -> {"mode": "auto", "reduced_speed": 250, "configured": false, "success": true}
POST /api/guarding/mode {"mode": "auto"}    or "manual_reduced"
```

The mode changes only at rest with no program running (409 otherwise). `configured` is false for a
simulated cell without guarding. A program can read the mode but not change it:

```python
if robot.guarding()["mode"] != "auto":
    raise RuntimeError("this program runs in automatic only")
```

The clients have no control for the mode yet: use the HTTP request.

### Speed in manual reduced

Two points are held to the speed: the active tool's TCP and the flange. The elbow and the tool's
other parts can move faster.

- Every motion is planned so that both points stay under the speed: moves, jogs, saved paths and
  streamed waypoints. A move that cannot be brought under it is refused.
- While the robot moves, each tick measures the speed. More than 2 % over it, the motion stops along
  its path and ends with an error:

  ```
  Error: manual reduced: irb1200/tool reached 262 mm/s, over 250 mm/s. The motion is stopped.
  ```

### Operator presence, guards and zones

> **In development.** Nothing below exists yet. The keys planned for it are refused in
> `cell.json`.

Planned:

- **Access**: who may do what, by a role and a token.
- **Operator presence and the guard door**: motion in manual only while an enabling device is held;
  an input that says the guard is closed, with a reset after it was opened; the mode taken from an
  input or from the robot's own controller. In manual, motion over plain HTTP requests would then
  be refused.
- **Zones**: boxes of the cell that a robot must not enter, must stay inside, or slows down for. A
  slow zone is to slow a whole move at first, not only the part of it that lies in the zone.

Not settled: whether the browser demo shows modes and zones, and how the VS Code extension keeps a
token. Like the modes, none of this will be a safety function.
