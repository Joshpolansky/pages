---
title: "Keeping Robots Apart"
description: "In a cell with two or more robots, the controller keeps them from coming too close to each other. This chapter describes the two ways it does so: the..."
chapter: "19"
weight: 19
---

In a cell with two or more robots, the controller keeps them from coming too close to each other.
This chapter describes the two ways it does so: the shared-space monitor, which refuses or stops
motion that would bring two robots together, and reservations, which make a robot wait until the
space it needs is free. How programs work together is [chapter 20](../robot-coordination/).
Collisions of one robot with the scene and with itself are
[chapter 8](../scene-and-collision/).

**This is not a safety function.** It works on the commanded motion and on the collision
shapes in the configuration, in ordinary software. It does not protect people.

## The shared-space monitor

The monitor runs in every cell with several robots, without any configuration. It knows each
robot's collision shapes and plan, and places them in the cell with the robot's `base`. It compares
robots with each other only.

It looks at the two motions over time: not whether two paths cross, but whether the robots would
be close at the same moment.

- **Before a move starts**, it is checked against what every other robot is doing. A move that
  would come within the margin is refused, and its robot does not move.
- **While robots move**, every pair is checked again and again, often when two robots are close and
  seldom when they are far apart. Each check makes sure that both robots can still stop in time.
  When a check fails, both robots of the pair are stopped along their paths. The other robots of the
  cell go on.
- **Waypoints added to a running motion** are checked before they are taken over. If they are not
  clear they are dropped, and their robot stops.
- **A jog** is not refused beforehand. It runs until the monitor stops it, short of the margin.
- **A robot guided by hand** cannot be predicted. The space around it is kept clear by a larger
  distance (`guided_reach`), and only the other robots are stopped for it.

### In a program

A refused or stopped move raises `robot.MoveError`, as a collision with the scene does. The message
names the bodies and the other robot:

```
collision: left/fr3_link7 would come within 20.0 mm of right/fr3_link7 of robot right as it stands (margin 20 mm), 100% of the way along the move to a waypoint (line 8)
```

The program can catch the error and go on, for example once the other robot has left. Waiting is
better left to a zone or a rendezvous ([chapter 20](../robot-coordination/)), or to reservations.

When a running pair is stopped, both motions end with the same error:

```
collision: left/link_6 and right/link_4 would come within 20.0 mm (margin 20 mm) if both went on: robots left and right are stopped
```

`robot.set_collision(False)` turns off the checks of a robot against the scene and itself. It does
not turn off the monitor.

### Configuration

`monitor` at the top of `cell.json`, with every key optional:

```json
"monitor": { "margin": 20, "max_interval": 0.1, "guided_reach": 300, "budget": 0.25 }
```

| Key | Default | |
|---|---|---|
| `enabled` | `true` | `false` turns the monitor off. |
| `margin` | 20 | The closest two robots may come, mm. If a robot package's own collision margin is larger, that is the default. |
| `max_interval` | 0.1 | The longest time between two checks of a pair, 0.001 to 1 s. |
| `guided_reach` | 300 | The distance kept clear around a robot whose motion cannot be predicted, mm. |
| `budget` | 0.25 | The share of each clock tick, 0 to 1, that checks may take. Once it is used, a check that can wait one tick does so. 0 makes every check at once. |
| `admission` | `"timed"` | `"timed"`: as described here. `"reserve"`: [reservations](#reservations). |
| `reserve_timeout` | 30 | With `"reserve"`: the longest a move waits for its space, s. 0: until it is stopped. |

- For a real robot, the distance it may lag behind its command (`max_tracking_error_mm`,
  [chapter 8](../scene-and-collision/)) is added to the margin.
- An unknown key, a wrong type or a value out of range stops the cell from starting, with an error
  that names it. The block is read at start: restart the controller after an edit.
- Bodies of two robots that are close by design, such as two bases on one mount, are listed under
  `collision.allow`:

```json
"collision": { "allow": [["left/fr3_link0", "right/fr3_link0"]] }
```

### Status

`GET /api/cell/monitor`, on any robot's port:

```json
{
  "enabled": true, "margin": 20, "max_interval": 0.1, "guided_reach": 300, "budget": 0.25,
  "pairs": [ { "robots": ["left", "right"], "checks": 412, "clearance": 143.2,
               "closest": ["left/fr3_link7", "right/fr3_link7"], "next_check_ms": 38 } ],
  "stops": 1, "refusals": 2, "vetoes": 0, "rechecks": 1, "deferred": 0
}
```

| Key | |
|---|---|
| `pairs` | For each two robots: the checks made, the distance at the last one in mm, the closest bodies, and the time to the next in ms. |
| `stops` | Times a pair in motion was stopped. |
| `refusals` | Moves refused before they started. |
| `vetoes` | Times added waypoints were dropped and their robot stopped. |
| `rechecks` | Moves checked again because another robot's plan had changed meanwhile. |
| `deferred` | Checks that waited a tick for the budget. |

`GET /api/collision` gives the last refusal and the last stop of the robot on that port, with the
other robot under `robot`.

Each refusal, veto and stop is also written as a JSON file to the `collision_monitor` folder in the
controller's log folder. It holds the message, the pair, the distance, and each robot's base,
joints, speed and planned motion.

## Reservations

With reservations, a move whose space is taken waits for it instead of being refused. They are
switched on for the whole cell:

```json
"monitor": { "admission": "reserve", "reserve_timeout": 30 }
```

**A robot without collision checks holds no space** (the `delta` package, [chapter 5](../robot-packages/)): the
others do not wait for the space it is in, and it does not wait for theirs. The log warns when the cell starts,
and the *Cell* view says which pairs are not watched.

A program needs no change. `robot.move_to_joints` and the other moves return later when they had
to wait.

### How it works

- **A move reserves the space the robot sweeps along its whole path**, kept apart by the margin.
  It starts once no other robot holds any of that space.
- **The space is given back as the robot passes.** A robot that slows down or stops keeps what lies
  ahead of it.
- **A robot at rest holds the space it stands in.** A robot parked in the middle of the cell
  therefore keeps others out until it moves away.
- **Moves are admitted in the order they were asked for.** A later move does not overtake an earlier
  one that waits, if it needs the same space.
- **Waypoints added to a running motion** reserve their part the same way. If it is taken, the robot
  finishes the motion it has, and the rest waits as the next move.
- **Jogging and hand guiding** reserve no path. The space around such a robot is held with
  `guided_reach`.

The monitor keeps running underneath, and still stops robots that come too close.

With `"timed"`, one robot may pass a place shortly after the other, and a move that would meet
another robot is refused. With `"reserve"`, a robot waits until the other has left the place. The
robots wait more, and the programs need fewer agreements between them.

### When the space does not come free

| | Raised | Text |
|---|---|---|
| After `reserve_timeout` | `robot.MoveTimeout` | `waited 30 s for the space robot right holds` |
| When two robots wait for each other | `robot.MoveError`, at once | `left and right would wait on each other: left waits for the space right holds, right waits for rendezvous meet` |

In both cases the robot has not moved, and the program may catch the error and do something else.
An `_async` move raises either as a `MoveError` in a later call
([chapter 17](../programs/#errors-of-a-move-that-does-not-wait)).

Waiting for each other is found when the robot that holds the space waits for another move's space,
a zone, a rendezvous or a synchronised move. It is not found when that robot waits for a signal or
an input: the move then waits until its timeout.

### Asking for free space

A program can ask whether a move's space is free, and choose other work if it is not. `if_free=True`
and `robot.run_first_free` are described in
[chapter 20](../robot-coordination/#other-work-instead-of-waiting). They need `"reserve"`.

### Seeing who waits

`GET /api/cell/coordination` lists each robot under `reservations`, with its `state` (`rest`,
`waiting` or `moving`), the robots it `waits_for`, how long it has waited (`waited_s`), and the
number of pieces of space it holds (`chunks`). The Cell panel of the web GUI shows the same.

## Walkthrough: refused, or waiting

Two arms are sent to the same place, first with the monitor alone and then with reservations. The example
cell `fr3_duo` is used, in simulation: two FR3 arms over a table with a station in the middle. It is
set to `"reserve"`.

1. Remove the line `"monitor": { ... }` from the `cell.json` of a copy of the cell, so that it uses
   `"timed"`, and start the controller on it.
2. In the web GUI, choose **right** in the list at the top left. The page now shows the right arm: each
   robot has its own programs. Make the program `to_station.py` and click **Run**:

   ```python
   import robot

   robot.move_to_target_joint("ready")
   robot.move_to_target_joint("station_above")
   robot.log("above the station")
   ```

   The right arm stops above the station and stays there.
3. Choose **left**, make the same program there and click **Run**. The left arm goes to `ready`, and its
   next move is refused:

   ```
   MoveError: collision: left/fr3_link7 would come within 20.0 mm of right/fr3_link7 of robot right as it stands (margin 20 mm), 52% of the way along the move to a waypoint (line 4)
   ```

4. Open the **Cell** workspace. The left arm is marked *Refused*, with the robot that was in the way.

   ![The Cell workspace: the right arm above the station, and the left arm marked Refused because of right](../images/robot-separation-refused.png)

5. Choose **right** again. In the **Targets** tab of the **Program** workspace, click **Move** next to `ready`. Then
   run the left arm's program once more: it now arrives, and logs *above the station*.
6. Put the `monitor` line back, restart the controller, and repeat steps 2 and 3 with the same programs.
   The left arm's move is not refused. It waits, and the hourglass shows for which robot and how long.

   ![The Cell workspace: the left arm waits for right, for 6 s so far, and its program is still running](../images/robot-separation-waiting.png)

7. Move the right arm to `ready` as in step 5, within the 30 s of `reserve_timeout`. The left arm starts by itself, and
   its program ends without an error.

*Clearance* is the distance between the closest bodies of the two robots that are compared. In this
cell these are near the shoulders, which is why it stays at 85 mm.
[Chapter 23](../vscode-extension/) describes the 3D View in VS Code, which shows the same.

## Choosing between them

| The cell | Admission |
|---|---|
| Robots rarely meet, and their programs agree on who goes where | `"timed"`, with zones and rendezvous in the programs. A refusal is then a mistake in a program. |
| Robots share space often, in an order that varies | `"reserve"`. The programs need no locks for the space itself. |
| Robots carry something together | `"timed"`. Carriers do not work with `"reserve"` ([chapter 34](../carriers/)). |

## Limits

- The robots are compared by their collision spheres. A part in a gripper is included only while the
  program says it is held (`robot.hold`, [chapter 8](../scene-and-collision/)).
- Only the robots of one cell, run by one controller, are kept apart. Two controllers do not know of
  each other.
- A move that passes the check may still be stopped later: by another robot's next move, a change of
  speed or a stop.
- `"reserve"` holds the space of whole paths. Short moves let robots work closer together than
  one long motion.
- A robot that keeps adding waypoints can keep space that another one waits for, until that one's
  timeout.
