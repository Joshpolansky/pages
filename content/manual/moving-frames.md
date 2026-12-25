---
title: "Moving Frames"
description: "A moving frame is a frame of the cell that something other than a robot moves, such as a conveyor belt. The controller follows how far the belt has moved..."
chapter: "33"
weight: 33
---

A moving frame is a frame of the cell that something other than a robot moves, such as a conveyor
belt. The controller follows how far the belt has moved and keeps the parts that lie on it. A robot can
ride along with a part and pick it up while the belt runs. This chapter describes defining a belt,
picking from it, and what happens when it stops or a part leaves the robot's reach.

> **In development.** Moving frames work in simulation only: the belt is simulated and so is the robot.
> There is no encoder input, and a robot with a hardware driver cannot follow one.

## Defining a belt

Belts are defined in `cell.json` ([chapter 4](../projects-and-cells/)) and read when the controller
starts. This one runs along the cell's Y axis, 450 mm in front of the robot:

```json
"moving_frames": {
  "belt": {
    "pose": [450, -800, 200, 0, 0, 90],
    "path": { "type": "line", "window": [400, 1200] },
    "source": { "type": "sim", "speed": 300, "max_speed": 330, "max_deceleration": 5000 },
    "sensors": { "part_seen": { "at": -200, "every": 300 } },
    "surface": { "from": -500, "to": 1500, "width": 200 },
    "part": { "box": [80, 60, 40], "at": [-40, 0, 20, 0, 0, 0], "color": "#d9822b" }
  }
}
```

| Key | |
|---|---|
| `pose` | The belt's fixed frame in the cell, mm and degrees. Its X points along the travel, and its Z = 0 is the belt's surface. All lengths below are in mm along that X |
| `path.window` | `[from, to]`: where a robot may follow a part. A part past `to` is forgotten |
| `source` | How the belt moves (below) |
| `sensors` | Each sees the leading edge of a part at `at`. With `every`, a simulated part arrives each that many mm |
| `surface` | How the 3D views draw the belt. It has no other effect |
| `part` | The box of a part, and where its middle lies in the part's frame. Without it no part can be held |
| `tracking` | How a robot follows (below). Optional |

![The belt beside an IRB 1200 with numbered marks: 1 the origin and X of the belt's frame, 2 the sensor, 3 the green window, 4 a part, 5 the start of the belt](../images/moving-frames-belt.png)

The same belt in the 3D view, with the keys of the example:

1. `pose`: the origin of the belt's frame. X points along the travel. The other marks are measured from
   here.
2. `sensors`, `at: -200`: the sensor sees a part 200 mm before the origin. With `every: 300`, the parts
   are 300 mm apart.
3. `path.window`, `[400, 1200]`: the green area, in which a robot may follow a part.
4. `part`: an orange box, 80 mm long along the travel.
5. `surface`, `from: -500`: the belt is drawn from 500 mm before the origin to 1500 mm after it.

A **part's frame** is at its leading edge, in the middle of the belt, on its surface. In the example
the middle of the box is therefore 40 mm behind the frame and 20 mm above it.

**`source`** has `type` `sim` and these values:

| Key | Unit | Default | |
|---|---|---|---|
| `speed` | mm/s | 0 | The speed at the start |
| `max_speed` | mm/s, up to 5000 | | The fastest the belt can run |
| `max_deceleration` | mm/s², 10 to 1000000 | | The hardest it can stop |
| `signal_timeout` | s | 0.02 | Without a good sample for this long, the belt's position is lost |
| `max_delay` | s | 0.004 | From a movement of the belt to a sample of it |
| `bandwidth_hz` | Hz | 20 | Of the filter over the samples |

The controller plans for a belt that runs at `max_speed` and stops with `max_deceleration` at any
moment. Values larger than needed make it refuse rides that would work.

**`tracking`** has these values, and `robots` with different ones for a robot by its name:

| Key | Unit | Default | |
|---|---|---|---|
| `acceleration` | mm/s² | 3000 | Along the belt, to catch up and to let go |
| `jerk` | mm/s³ | 50000 | Along the belt |
| `settle_error` | mm | 0.5 | Nearer than this, the tool is on the part |
| `lock_timeout` | s | 5 | The time the tool has to get there |
| `max_error` | mm | from the belt's values | Further off than this, the robot lets go |

A mistake in any of these stops the controller's start with an error that names the belt and the key.

The robots do not check for collisions with the belt or with the parts on it. Put what the robot must
not hit in the cell's scene ([chapter 8](../scene-and-collision/)).

## Picking a part

A cell with this belt, a gripper, and the targets `Above Belt` and `Above Tray` can run this program:

```python
import cell
import robot

belt = cell.moving_frame("belt")
robot.gripper.open()
robot.move_to_target("Above Belt")                      # wait above the window
part = belt.next_part(timeout=30)                       # a part that can still be reached

with robot.track(part, timeout=10) as ride:             # get on the part
    ride.move_to([-40, 0, 60, 180, 0, 0])               # above its middle
    ride.move_to([-40, 0, 40, 180, 0, 0], tcp_speed=100)
    ride.wait_on_part(timeout=2)
    robot.gripper.close()
    robot.hold(part)                                    # it goes with the tool from here on
    ride.move_to([-40, 0, 120, 180, 0, 0])
                                                        # the robot has let go and is at rest
robot.move_to_target("Above Tray")
robot.move_to_tcp([0, -400, 40, 180, 0, 0], tcp_speed=100)
robot.gripper.open()
robot.release(leave=True)                               # the part stays here
robot.move_to_target("Above Tray")
```

1. **Wait for a part.** `next_part` waits for a part the robot can still reach, and takes it: no other
   program gets the same one.
2. **Ride.** `robot.track(part)` waits until the part arrives, catches up with it, and keeps the tool
   beside it. Until the first move, the tool keeps the height at which it waited, over the part's
   middle.
3. **Move on the part.** `ride.move_to` moves in a line to a pose **in the part's frame**. It returns
   when the tool is there, while the robot rides on.
4. **Take it.** `robot.hold(part)` takes the part off the belt and attaches it to the tool. From then on
   it counts as part of the robot in collision checks. It does not ask the gripper whether it has
   the part.
5. **Let go.** At the end of the `with` block the robot brakes to rest along the belt. Ordinary moves
   follow.

A held part begins in contact with the belt, and ends in contact with what it is placed on. With
collision checking on, the cell must allow both:

```json
"collision": { "allow": [["irb1200/part", "scene/belt"], ["irb1200/part", "scene/tray"]] }
```

### Walkthrough: the example cell

The repository's simulation cell `data\cells\belt` has this belt, an IRB 1200, a simulated gripper and a
tray. Its program `pick_and_place.py` repeats the steps above and fills the six places of the tray.

1. Start a controller on a copy of the cell ([chapter 2](../installation/)) and open the web GUI. The
   **Cell** workspace shows the parts on the belt, and under **Belt** its speed and their number.
2. Choose `pick_and_place.py` in the top bar and press **Run**. The arm moves above the belt and waits
   for a part to reach the green window.
3. Watch the arm take a part. It moves along the belt with it, and lifts it while the belt runs on.

   ![The arm above the green window, moving with the belt, with one part in the tray already](../images/moving-frames-ride.png)

   The gripper of this cell is a tool frame 150 mm from the flange without a drawn shape, so there is a gap
   between the arm and the part it holds.
4. The arm places the part in the tray. **Objects** in the panel counts the parts put down.

   ![The arm above the tray, putting the second part beside the first](../images/moving-frames-place.png)

5. Press **Stop** in the **Belt** section. The belt stands and shows 0 mm/s; the arm finishes with the
   part it has and waits for the next. Press **Run** there, and it goes on.
6. Press **Stop** in the top bar to end the program. The parts in the tray stay until **Clear** is
   pressed, or the program starts again.

The robot takes about one part in four: the others pass while it places one.

### The calls

| Call | |
|---|---|
| `cell.moving_frame(name)` | The belt. `KeyError` when the cell has none of that name |
| `belt.next_part(timeout=None, source=None, until=None)` | Takes the next part. `source`: from this sensor only. `until`: only parts not yet past this place, mm. `TimeoutError` when none comes in time |
| `belt.put_back(part)` | Gives a part back. `False` when it is no longer on the belt |
| `belt.parts()` | The parts on the belt, each a dictionary with `id`, `source`, `pose` (now) and `taken` (by which robot) |
| `belt.remove(part)`, `belt.clear_parts()` | Forgets one part; forgets all that nobody took |
| `robot.track(part, timeout=None)` | A ride with the part, for a `with` block. `timeout` in s |
| `ride.move_to(pose, speed=None, tcp_speed=None)` | A linear move in the part's frame. `tcp_speed` in mm/s |
| `ride.wait_on_part(timeout=None)` | Waits until the tool is within `settle_error` |
| `ride.get_tcp()` | The tool's pose in the part's frame |
| `robot.hold(part)` | Attaches the part to the tool. Only inside its ride, with the tool at most 50 mm from its box |
| `robot.release(leave=False)` | Detaches it. With `leave=True` it stays where it is as an object of the cell |
| `cell.objects()`, `cell.clear_objects()` | The objects programs have put down; removes them |

`part.seen_pose` is where the sensor saw the part, not where it is now.

Inside the block, `ride.move_to` is the only move. Every other motion call raises `ValueError`.
`robot.get_tcp()` still returns the pose in the robot's base.

## When the belt stops

A belt that stops while the robot rides is not an error. The arm cannot stop as quickly as the belt: it
runs past the part by some millimetres, comes back and stays on it. In the example, a belt stopped from
200 mm/s left the tool up to 9 mm off for a moment. Moves on the part continue to work while the belt
stands, and after it runs again.

`ride.wait_on_part()` before closing a gripper makes sure that the tool is on the part. The belt can
still stop between the two.

A belt that stands before the part has arrived keeps the robot waiting. With a `timeout`, `track` raises
`robot.MoveTimeout`: `part 605 of "belt" did not come within 2 s`.

## When a part leaves the reach

A robot can follow a part to the end of the window, or to the end of the arm's reach if that is nearer.

- **A move that does not fit** in the rest of the way is refused with `robot.MoveError`, for example
  `ride.move_to: the end of the window comes before its moves on the part are done`. The robot still
  rides, and the program may make a shorter move.
- **At the end of the way** the robot lets go by itself and brakes to rest before the end. The next
  robot, gripper or `cell` call in the block raises `robot.MoveError`:
  `let go of "belt": the end of the window`. A pose meant for the part never runs as an ordinary move.

The part is then lost to this program. A loop that picks one part after another can catch the error and
take the next:

```python
import cell
import robot

belt = cell.moving_frame("belt")
robot.move_to_target("Above Belt")
for _ in range(2):
    part = belt.next_part(timeout=30)
    try:
        with robot.track(part, timeout=10) as ride:
            ride.move_to([-40, 0, 60, 180, 0, 0])
            ride.wait_on_part(timeout=2)
            print("on part", part.id)
    except robot.MoveError as error:
        print("missed part", part.id, error)
    robot.move_to_target("Above Belt")
```

The robot also lets go, with an error, when:

- the belt's position is lost. The controller then forgets the parts, because it no longer knows where
  they are;
- the tool was on the part and is further from it than `max_error`;
- it is not on the part within `lock_timeout`;
- the scene changes, or collision checking is switched on, during the ride.

A stop of the program and the emergency stop end a ride as well ([chapter 15](../stops/)). A stopped
program can still send its gripper open in a `finally` block; the call then raises
`robot.ProgramStopped` instead of waiting. A part that is held when the program ends is gone.

## Checks before a ride

The controller runs through every ride before it starts and through every move on the part: at the
belt's full speed, at its present speed, and with the belt stopping at several moments. With collision
checking on, the whole way to the end of the ride must be free, wherever the belt may stop. A move past
an obstacle further along the belt is therefore refused even if it would be over in time. A shorter
window helps in that case.

The check takes some tens of milliseconds, in which the robot rides on. On a computer that is slow or
busy it takes longer, less of the window is left, and moves can be refused that otherwise fit.

## In the web GUI

The 3D view and the **Cell** workspace draw the belt, the window in green, the sensors in red and the
parts. The **Belt** section of the Cell workspace shows the speed and the number of parts. **Stop** and
**Run** stop and start a simulated belt. **Objects** counts the parts that programs have put down, and
**Clear** removes them.

## Over HTTP

| Route | |
|---|---|
| `GET /api/cell/moving_frames` | Every belt: its `speed` (mm/s), `travel` (mm), whether its position is `valid`, its `parts`, and the state of each robot on it |
| `POST /api/cell/moving_frames/<name>/speed` | `{"speed": 200}`: the simulated belt's speed, mm/s, up to its `max_speed` |

```powershell
$base = "http://127.0.0.1:8080"
Invoke-RestMethod "$base/api/cell/moving_frames/belt/speed" -Method Post -ContentType "application/json" -Body '{"speed": 0}'
```

> **Do not send other moves during a ride.** A move sent over HTTP while a robot rides is answered with
> status 200 although it is refused. The refusal is then raised in the riding program, as
> `Motion refused: following "belt"`, and ends its ride.

There are no MCP tools for moving frames.

## Planned extensions

> **In development.** Nothing in this section is built. The names and settings are not decided, so none
> are given.

- **Real belts.** The belt's position would come from an encoder with a time for each sample, and a robot
  with a hardware driver could follow it. Not settled: which hardware reads the encoder, how the belt's
  direction and scale are taught, and how far off a real arm may be before it lets go.
- **Parts from a camera or another system.** A program or an outside system would add a part where it was
  seen, together with the belt's position at the moment of the picture. Now only the simulated sensors
  add parts. Not settled: the calls, and who may add parts over the network.
- **Several robots on one belt.** Following is refused while the shared-space monitor or reservations are
  on, because both need to know where the arm will be. This has no design yet.
- **Other motion of the frame.** Rotary tables, curved belts and frames followed by a camera are
  intended for later, as are rounded corners between moves on a part.

## Limits

- Simulation only, for belts that run in a straight line.
- Six-axis arms only. The wrist can pass its straight position (joint 5 at 0) only with the tool pointing
  straight down.
- The speed override does not slow a ride, and the limit monitor does not watch it
  ([chapter 9](../limits/)). Joint position, velocity and acceleration limits are kept; the joints'
  jerk limits are not.
- Not available with input shaping, in automatic mode of a guarded cell, or with several robots while
  the shared-space monitor or reservations are on ([chapter 19](../robot-separation/)). In manual
  reduced mode, the belt's `max_speed` must be below the reduced speed.
- A belt keeps at most 1000 parts.
- The simulated sensors add every part straight and in the middle of the belt.
