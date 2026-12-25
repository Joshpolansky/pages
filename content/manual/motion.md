---
title: "Motion"
description: "A program, a client or an AI agent moves the robot with the same two kinds of move: joint moves and linear moves. This chapter describes them, how several..."
chapter: "12"
weight: 12
---

A program, a client or an AI agent moves the robot with the same two kinds of move: joint moves
and linear moves. This chapter describes them, how several moves are joined into one path, how far
a program runs ahead of the robot, and the settings that decide speed and corner rounding.

The Python examples run on the simulated `rodot` cell of [chapter 2](../installation/). Each is a
whole program.

## Joint and linear moves

| | Joint move | Linear move |
|---|---|---|
| Path | Every joint turns from start to end together; the tool follows a curve | The TCP follows a straight line, and the orientation turns evenly along it |
| Goal | Joint values, or a pose | A pose |
| Arm configuration | May change | Stays the one the arm is in |
| Speed limits | The joints' | The tool's and the joints' |

```python
import robot

robot.move_to_joints([-38.66, -31.32, 83.49, -45.37, -61.38, 25.88])   # degrees
robot.move_to_tcp([230, -40, 120, 0, 0, 0])                            # mm and degrees
print(robot.get_tcp())
```

`move_to_joints` takes one value per joint. `move_to_tcp` moves the active tool's TCP
([chapter 7](../tools-and-payload/)) in a line to `[x, y, z, rx, ry, rz]` in the robot's base.
`frame=` gives the pose in another frame ([chapter 6](../frames/)):

```python
import robot

robot.move_to_joints([-38.66, -31.32, 83.49, -45.37, -61.38, 25.88])
robot.move_to_tcp([230, 40, 120, 0, 0, 0], frame="cell")
```

Both calls wait until the robot is at rest at the goal. `move_to_joints_async` and
`move_to_tcp_async` return at once; `robot.wait_for_motion_finished()` waits later, and
`robot.is_motion_running()` asks.

**A linear move can be impossible although both ends can be reached.** The arm may meet a joint
limit, a singular configuration or the end of its reach on the way. The move is then refused before
anything moves:

```
MoveError: a waypoint (line 28) cannot be reached: no IK solution 24% of the way along the move
```

The usual remedy is a joint move to a suitable configuration first. A program should start with a
joint move for the same reason: a line that works from one configuration may fail from another that
has the same tool pose. The all-zeros position of the `rodot` is singular, and linear moves that
start there fail.

An arm with fewer than six joints reaches the position of a pose exactly and the orientation as
nearly as it can ([chapter 5](../robot-packages/)). An arm with seven has a choice of postures along
the way ([below](#planning-the-spare-joint)).

## Targets

A target is a named place, saved by a client or in a targets file
([chapter 4](../projects-and-cells/)). It holds joint values or a pose.

```python
import robot

robot.move_to_target("SmallBot_1")          # by the target's own type
robot.move_to_target_joint("Dance 1")       # a joint move
robot.move_to_target_linear("Dance 2")      # a linear move
```

- `move_to_target` makes a joint move to a joint target and a linear move to a Cartesian one.
- `move_to_target_joint` and `move_to_target_linear` choose the move. A linear move to a joint
  target goes to the tool pose at those joints.
- A Cartesian target can store the joints it prefers. A joint move to it ends in them as long as
  they still give its pose.
- An unknown name raises `KeyError`: `Target not found for robot 'rodot': nope`.

## Waypoints

A sequence of single moves stops at every goal. Waypoints join moves into one path, in which the
robot passes the corners without stopping.

```python
import robot

robot.move_to_joints([-38.66, -31.32, 83.49, -45.37, -61.38, 25.88])
robot.add_linear_waypoint([230, -40, 120, 0, 0, 0])
robot.add_linear_waypoint([230, 40, 120, 0, 0, 0], blend=20)
robot.add_linear_waypoint([170, 40, 120, 0, 0, 0])
robot.add_linear_waypoint([170, -40, 120, 0, 0, 0])
robot.run_waypoints()                       # waits for the end of the path
```

| Call | |
|---|---|
| `add_joint_waypoint(joints or name)` | A joint move |
| `add_linear_waypoint(pose or name, frame=None)` | A linear move |
| `add_waypoint(name)` | A move to a target, by its own type |
| `run_waypoints()` | Runs what was added and waits. `run_waypoints_async()` does not wait |
| `run_waypoints([pose, pose, ...])` | Adds the poses as linear moves and runs them |

Joint and linear waypoints may be mixed in one path.

### Streaming and batch

The **waypoint mode** decides when an added waypoint is sent to the planner.

- **`stream`**, in which every program starts: at once. The first waypoint starts the motion and the
  next ones are added to it while the robot moves. `run_waypoints()` waits for the rest.
- **`batch`**: `run_waypoints()` sends all of them as one motion. Nothing moves before.

```python
import robot

robot.move_to_joints([-38.66, -31.32, 83.49, -45.37, -61.38, 25.88])
with robot.batch():
    robot.add_linear_waypoint([230, -40, 120, 0, 0, 0])
    robot.add_linear_waypoint([230, 40, 120, 0, 0, 0])
    robot.run_waypoints()
```

`with robot.batch():` and `with robot.streaming():` set the mode for a block, and
`robot.set_waypoint_mode("batch")` for the rest of the run. Batch mode refuses the whole path when
one move of it is impossible. In stream mode the robot may already have moved when a later waypoint
is refused.

### Lookahead

A streaming program runs ahead of the robot. The **lookahead** limits how far: an `add_*_waypoint`
call waits while more than 1 s of motion, or more than 6 waypoints, are still to be run.

```python
import robot

robot.set_lookahead(2.0, waypoints=10)      # seconds of motion, number of waypoints
```

A limit of 0 or less is off. A longer lookahead gives the planner more of the path to plan through.
With a shorter one, the program is nearer to what the robot is doing.

- A `print` or an output switched after a waypoint happens when the program reaches that line, which
  is earlier than the robot reaches the waypoint. Use a trigger
  ([chapter 14](../triggers/)) for an action at a place on the path.
- The limits count motion that is already planned. While the first motion of a path is being
  planned, further waypoints are taken without waiting. A short path can therefore be sent whole
  before the robot starts.

## Corners

At a corner between two moves the robot either stops or cuts the corner. The **path mode** decides
how, and the **blend** decides how much.

| Path mode | Corner |
|---|---|
| `linear` (default) | Rounded. The path is straight between the roundings |
| `smooth` | Rounded with a gradual change of curvature |
| `spline` | None: one curve runs through all the waypoints |

```python
import robot

robot.move_to_joints([-38.66, -31.32, 83.49, -45.37, -61.38, 25.88])
with robot.spline():
    robot.add_linear_waypoint([230, -40, 120, 0, 0, 0])
    robot.add_linear_waypoint([230, 40, 120, 0, 0, 0])
    robot.add_linear_waypoint([170, 40, 120, 0, 0, 0])
    robot.run_waypoints()
```

`robot.set_path_mode("smooth")` sets the mode for the rest of the run; `with robot.smooth():` and
`with robot.spline():` for a block.

**The blend** is a distance in mm. It states how far from the corner the rounding begins, not how
far the tool stays from the corner. `robot.set_blend(mm)` sets it for later waypoints, and `blend=`
for one. Without either, it is `roundRadius` of `dynamics.json` ([chapter 9](../limits/)). At a
blend of 0 the robot stops at the waypoint; in spline mode it ends the curve there.

Measured on the simulated `rodot` on a 60 × 80 mm rectangle:

| Mode and blend | Nearest to a 90° corner | Time around |
|---|---|---|
| `linear`, 0 mm | 0 mm | 3.65 s |
| `linear`, 10 mm | 3.5 mm | 3.36 s |
| `linear`, 20 mm | 7.1 mm | 3.00 s |
| `smooth`, 10 mm | 3.5 mm | 3.12 s |
| `spline` | 0 mm | 2.85 s |

A spline passes through the waypoints but leaves the straight lines between them.

## Speed

By default each move runs as fast as the limits in `dynamics.json` allow.

### For one move

- `speed=`: a fraction of the velocity limits, more than 0 and at most 1. Acceleration and jerk
  limits stay as they are.
- `tcp_speed=`: the tool's speed in mm/s, for linear moves. A joint move refuses it with an error.

```python
import robot

robot.move_to_joints([-38.66, -31.32, 83.49, -45.37, -61.38, 25.88], speed=0.5)
robot.move_to_tcp([230, -40, 120, 0, 0, 0], tcp_speed=50)
```

A move can be slower than `tcp_speed`: a short one does not reach the speed, and the joints' limits
apply as well.

### For the program

| Call | Unit | Applies to |
|---|---|---|
| `set_speed(factor)` | 1 is full speed | The time of all motion, also the running one |
| `set_velocity_scale(factor)` | 0 to 1 | The velocity limits of later moves without their own `speed=` |
| `set_linear_velocity(v)`, `set_linear_acceleration(a)`, `set_linear_jerk(j)` | mm/s, mm/s², mm/s³ | Later linear moves |
| `set_radial_velocity(v)` | deg/s | The tool's turning in later linear moves |
| `set_joint_velocity(v)` | deg/s | Every joint, in later moves |
| `set_blend(mm)` | mm | Later waypoints |

`robot.settings(...)` sets several for a block and puts them back after it.
`robot.get_settings()` returns the values in force.

```python
import robot

robot.move_to_joints([-38.66, -31.32, 83.49, -45.37, -61.38, 25.88])
with robot.settings(linear_velocity=100, max_error=5):
    robot.move_to_tcp([230, -40, 120, 0, 0, 0])
robot.move_to_tcp([170, -40, 120, 0, 0, 0])
print(robot.get_settings()["linear_velocity"])
```

These settings last for the run. The next run starts with the cell's values again.

`set_speed` and `speed=` differ. `set_speed(0.5)` plays the same motion at half the pace, so a move
takes twice as long and accelerates a quarter as hard. `speed=0.5` halves only the velocity, so a
short move takes less than twice as long. A 100 mm line of 1.05 s took 2.07 s with the first and
1.49 s with the second.

### The operator's override

The operator has a speed override of their own: **Speed** in the web GUI's top bar, or
`POST /api/speed`. The robot runs at the program's `set_speed` times the override. A program cannot
read past it or change it, and it stays when the program ends. When a program has set its own
speed, the top bar shows `Program runs at 50%`.

Both factors are fractions, not percentages: `set_speed(50)` is 50 times full speed. Values above 1
are accepted and make the robot exceed its velocity and acceleration limits.

> **This applies to a real robot too.** Values above 1 are meant for running a simulation faster, but the
> controller does not check whether the robot is simulated. Only the manual
> reduced mode of a guarded cell ([chapter 11](../jogging/)) limits them: there the override, and its
> product with the program's speed, are at most 1. On a real robot, keep both at 1 or below.

The route does not check the value. At 0 or less the robot does not move on, and a queued
move waits until the value is raised.

## Planning the spare joint

A seven-joint arm can hold a tool pose with its elbow in many places. The rules of
[chapter 5](../robot-packages/) choose one pose at a time, which can carry a joint onto its limit in
the middle of a line although another posture would have kept clear along the whole line. The planner
therefore also looks along the path. This is on by default for robots with more than six joints.

1. The path is planned with the rule in force. When every joint that the elbow's swing can move stays
   10 degrees or more from its limits, that plan is used.
2. Otherwise the planner searches the postures along the linear moves for a route that keeps the
   margin with the least joint travel. With collision checking on, a path that would come too near the
   scene is searched too, so the elbow can swing clear of an obstacle.
3. When there is no such route, the first plan is used, unless it holds a joint on its limit. The move
   is then refused before it starts: `no arm configuration keeps the joints off their limits along
   this move`.

This program runs on a simulated FR3. Without planning, the line carries a joint onto its limit. With
planning, every joint that the elbow can help stays 10 degrees clear.

```python
import robot

robot.move_to_joints([25.9, -38.6, -84.5, -141.1, 76.5, 217.5, 58.1])
robot.set_redundancy(planning={"margin": 10})    # degrees; 10 is the default
robot.move_to_tcp([-75, -273, 417, 140, 12, -178])
```

`robot.set_redundancy(planning=False)` turns the search off. It is set at rest with nothing queued, as
the rules are. In `cell.json` the key is `planning` in the robot's `redundancy`, with `false` or an
object:

```json
"redundancy": { "swivel": 30, "planning": { "margin": 15 } }
```

| Key | Default | |
|---|---|---|
| `enabled` | `true` | Whether to search |
| `margin` | 10 degrees | The distance to keep from the joint limits |
| `always` | `false` | Search every path, not only those that come near a limit |
| `step_mm` | 20 mm | The distance along the path between the points searched |
| `step` | 10 degrees | The distance between the postures tried at a point |
| `join` | 25 degrees | The most a joint may move from one point to the next |
| `rule_weight` | 0.01 | How much the rule of chapter 5 counts against joint travel |
| `budget_solves` | 3000 | The most IK solutions one search may take. Over it, the first plan is used |
| `retry_budget_solves` | 6000 | The same, when a route has to be searched again more finely |
| `jog` | `true` | Use the spare joint in Cartesian jogs as well ([chapter 11](../jogging/)) |

- Joint moves are not searched: they go where they are told.
- A joint that the pose alone decides, such as J4 of the FR3, cannot be helped.
- A search takes time before the motion starts, up to some tenths of a second for 500 mm of path.
- In a streaming program, each added waypoint is planned from where the path so far ends. Batch mode
  shows the planner the whole path at once.

### A free tool axis

> **In development.** This is designed and not built. No setting turns it on.

A tool that is symmetric about an axis, such as a round nozzle, works at any angle about it. That angle
is a freedom like the spare joint, and the same search could use it on a six-joint arm to stay clear of
joint limits. Until then such a tool is moved to the orientation the program gives. Not settled: how a
tool or a single move states its free axis, and what a seven-joint arm does with both freedoms.

## Errors

| Error | Raised when |
|---|---|
| `ValueError` | An argument is wrong: `tcp needs 6 numbers [x, y, z, rx, ry, rz], got 3`. Nothing is sent |
| `KeyError` | No target has the name. Nothing is sent |
| `robot.MoveError` | The controller refuses or ends the move: no IK solution, a limit, a collision |
| `robot.MoveTimeout` | A move waited too long for space another robot holds ([chapter 20](../robot-coordination/)). It is a `MoveError` |
| `robot.ProgramStopped` | The program was stopped ([chapter 15](../stops/)) |

A move that does not wait raises its `MoveError` in the program's next wait, sleep or robot call.
After a `MoveError` the moves still queued are dropped. A program that catches it can go on:

```python
import robot

robot.move_to_joints([-38.66, -31.32, 83.49, -45.37, -61.38, 25.88])
try:
    robot.move_to_tcp([900, 0, 0, 0, 0, 0])
except robot.MoveError as error:
    print("refused:", error)
robot.move_to_tcp([230, -40, 120, 0, 0, 0])
```

### Walkthrough: a refused move

The program `out_of_reach.py` asks for a place the `rodot` cannot reach:

```python
import robot

robot.move_to_joints([-38.66, -31.32, 83.49, -45.37, -61.38, 25.88])
robot.move_to_tcp([230, -40, 120, 0, 0, 0])
robot.move_to_tcp([900, 0, 120, 0, 0, 0])
print("done")
```

1. In the web GUI's **Program** workspace, choose the program and press **Run**. The first two moves run.
   The third is refused before it starts, so the arm rests at X 230, the end of the second. `done` is not
   printed.
2. Read the message under **Output**. It is also shown as a notification.

   ![The program in the editor, the arm at rest at X 230 mm, and below it a red box: The program stopped, MoveError, a waypoint (line 5) cannot be reached](../images/motion-refused.png)

   It has two parts: **where**, the waypoint of line 5, and **why**, `no IK solution 6% of the way along
   the move`. The line leaves the arm's reach after 6 % of its length.
3. Correct line 5, here to `robot.move_to_tcp([230, 40, 120, 0, 0, 0])`, press **Save** and then **Run**.
   Nothing has to be reset. The program starts from its first line, and prints `done`.

[Chapter 23](../vscode-extension/) describes running a program in VS Code.

## Over HTTP and MCP

| Route | Body |
|---|---|
| `POST /api/joints/move` | `{"joints": [...], "speed": 0.5}` |
| `POST /api/tcp/move` | `{"tcp": [...], "frame": "cell", "speed": 0.5}`, or `tcp_speed` in mm/s |
| `POST /api/targets/<name>/move` | By the target's type; `/move/joint` and `/move/linear` choose |
| `POST /api/waypoints/joint`, `/tcp` | One waypoint: `{"joints": [...]}`, `{"tcp": [...]}` |
| `POST /api/waypoints/run`, `/clear` | Runs or forgets the waypoints added |
| `POST /api/waypoints/mode`, `/path_mode` | `{"mode": "batch"}`, `{"mode": "smooth"}` |
| `GET`, `POST /api/motion/lookahead` | `{"seconds": 1, "waypoints": 6}` |
| `POST /api/speed` | `{"speed": 0.5}`: the operator's override |
| `GET /api/run-settings` | The override, the program's factor and the settings in force |

```powershell
$base = "http://127.0.0.1:8080"
Invoke-RestMethod "$base/api/joints/move" -Method Post -ContentType "application/json" `
  -Body '{"joints": [-38.66, -31.32, 83.49, -45.37, -61.38, 25.88], "speed": 0.5}'
```

A move route answers when the move is accepted, not when it ends. Wrong arguments are answered
with status 400, but a move that turns out to be impossible while it is planned has already been
answered with 200. Its error reaches the clients as a message. [Chapter 26](../http-api/)
describes the API.

AI agents have the tools `move_to_joints`, `move_to_tcp`, `move_to_target` and `run_path`, and
`check_path`, which plans a path and reports whether it would run without moving the robot
([chapter 27](../mcp-server/)).
