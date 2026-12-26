---
title: "Python API Reference"
description: "This chapter lists every call a program can make, grouped by task. How programs are run, and which errors they can catch, is chapter 17."
chapter: "21"
weight: 21
---

This chapter lists every call a program can make, grouped by task. How programs are run, and which
errors they can catch, is [chapter 17](../programs/).

## Modules

| Module | | Available |
|---|---|---|
| `robot` | The robot the program runs on: moves, settings, targets, gripper, inputs and outputs. | Always |
| `cell` | What the programs of a cell share, carriers, belts and objects. | Always |
| `frames` | The cell's coordinate frames. | Always |
| `camera` | The cell's cameras. | When `cell.json` has an `io` entry of type `camera` |
| `abb` | The services of an ABB robot controller. | When `cell.json` has a connection to one |

`UserData` needs no import. Importing `camera` or `abb` in a cell without them raises
`ModuleNotFoundError`.

### Conventions

- Joints are a list with one value per joint, in degrees.
- A pose is `[x, y, z, rx, ry, rz]`: mm, and XYZ Euler angles in degrees
  ([chapter 3](../conventions/)).
- Times are in seconds, except where the name ends in `_ms`.
- Parameters after `*` are given by name: `robot.move_to_tcp(pose, tcp_speed=50)`.
- A pose without a frame is in the program's active frame, the robot's base unless
  `robot.set_frame` was called ([chapter 6](../frames/)).

**At rest only.** Calls marked *at rest* are accepted only while the robot stands still with nothing
queued. Otherwise they raise `ValueError` and change nothing.

## Position and kinematics

| Call | |
|---|---|
| `robot.get_joints()` | The current joints. |
| `robot.get_tcp(frame=None)` | The active tool's current pose, in the active frame or in `frame`. |
| `robot.solve_ik(tcp, seed=[], frame=None)` | The joints that reach a pose, without moving: a dict of `success`, `joints`, `status`, `positionError` (mm) and `orientationError` (degrees). `seed` is the joints to start the search from, the current ones when empty. Check `success`: a pose out of reach raises nothing. |

```python
import robot

pose = robot.get_tcp()
answer = robot.solve_ik(pose)
if answer["success"]:
    print(answer["joints"])
```

## Moves

A move returns when the robot has arrived. The `_async` form returns at once
([chapter 17](../programs/#moves-that-wait-and-moves-that-do-not)).

| Call | |
|---|---|
| `robot.move_to_joints(joints)`, `robot.move_to_joints_async(joints)` | A joint move. |
| `robot.move_to_tcp(tcp, frame=None)`, `robot.move_to_tcp_async(tcp, frame=None)` | A straight line of the tool. |
| `robot.move_to_target(name)`, `robot.move_to_target_async(name)` | To a saved target: a joint move to a joint target, a straight line to a Cartesian one. |
| `robot.move_to_target_linear(name)` | To a saved target in a straight line. |
| `robot.move_to_target_joint(name)` | To a saved target with a joint move. |
| `robot.plan_to(goal)` | Finds a way round what is in the scene, and returns a plan. What is not in the scene is not avoided: with no floor in it, the way may go under the robot. The way may pass as near to things as the collision margin. `goal` is a target's name, `robot.joints(...)` or `robot.tcp(...)`. Nothing moves until `plan.run()` or `plan.run_async()`. Waypoints that wait for `robot.run_waypoints()` are not run by any of these: a `MoveError` says so. `plan.save(name)` keeps the plan as a saved path. [Chapter 12](../motion/#moves-round-obstacles) has the details. |

All but `robot.plan_to` take these options:

| Option | |
|---|---|
| `speed` | This move's velocity limits times `speed`, above 0 and at most 1. Acceleration stays, so a short move hardly slows. |
| `tcp_speed` | The tool's highest speed in this move, mm/s. Straight lines only: a joint move raises `ValueError`. |
| `sync` | A tag: the move starts together with the other robots' moves of that tag ([chapter 20](../robot-coordination/#moves-that-start-together)). |
| `if_free` | Run only if no other robot holds the space ([chapter 20](../robot-coordination/#other-work-instead-of-waiting)). The call then returns `True` or `False`. |

`robot.move_to_target_joint` has no `tcp_speed`. Without `if_free` the joint and TCP moves return `None`, and the target moves `True`.

### Waiting and stopping

| Call | |
|---|---|
| `robot.wait_for_motion_finished()` | Waits until nothing runs or is queued. It does not raise a refused move's error; the next call does. |
| `robot.wait_for_motion_start()` | Waits until the robot moves. |
| `robot.is_motion_running()` | Whether the robot moves now. |
| `robot.stop_motion()` | Brakes along the path and drops what is queued. The program goes on. |
| `robot.kill_motion()` | Stops the motion at once, without following the path to rest. The program goes on. |

[Chapter 15](../stops/) describes the two stops.

## Waypoints and paths

Several waypoints make one motion that does not stop at each point.
[Chapter 12](../motion/) explains the modes, and [chapter 13](../paths/) saved paths.

| Call | |
|---|---|
| `robot.add_linear_waypoint(tcp, frame=None)`, `robot.add_linear_waypoint(name)` | A straight line to a pose or a saved target. |
| `robot.add_joint_waypoint(joints)`, `robot.add_joint_waypoint(name)` | A joint move to joints or a saved target. |
| `robot.add_waypoint(name)` | To a saved target, the way the target says. |
| `robot.run_waypoints()`, `robot.run_waypoints_async()` | Sends the waypoints collected so far as one motion. `run_waypoints()` waits for its end, and with nothing collected for the end of what was sent before. |
| `robot.run_waypoints(waypoints, frame=None)`, `robot.run_waypoints_async(waypoints, frame=None)` | One motion of straight lines through a list of poses. |
| `robot.run_path(name, start=0)`, `robot.run_path_async(name, start=0)` | Runs a saved path from waypoint `start`, counted from 0. |

- Waypoints take `speed`, `tcp_speed` (straight lines) and `blend`: the size of the corner at this
  waypoint in mm, 0 to stop exactly there. `run_waypoints` with a list takes them for all its points.
- `run_waypoints` and `run_path` take `sync` and `if_free`, as moves do.

| Call | |
|---|---|
| `robot.set_waypoint_mode(mode)`, `robot.waypoint_mode()` | `"stream"` (the default): a waypoint is sent as it is added. `"batch"`: collected until `run_waypoints()`. |
| `robot.streaming()`, `robot.batch()` | The same for a `with` block. |
| `robot.set_lookahead(seconds, waypoints=6)` | How far the program may run ahead in stream mode: at most this much motion and this many waypoints. 1 s and 6 at the start; 0 switches a limit off. |
| `robot.set_path_mode(mode)`, `robot.path_mode()` | How waypoints are joined: `"linear"` (the default), `"smooth"` or `"spline"`. |
| `robot.smooth()`, `robot.spline()` | The same for a `with` block. |

```python
import robot

robot.move_to_joints([0, -30, 60, 0, 45, 0])
x, y, z, *turn = robot.get_tcp()
square = [[x, y + 20, z, *turn], [x, y + 20, z - 20, *turn], [x, y, z - 20, *turn], [x, y, z, *turn]]

with robot.batch():
    for corner in square:
        robot.add_linear_waypoint(corner, tcp_speed=100, blend=2)
    robot.run_waypoints()

with robot.spline():
    for corner in square:
        robot.add_linear_waypoint(corner)
robot.run_waypoints()
```

### Choosing a free move

| Call | |
|---|---|
| `robot.run_first_free(moves, timeout=None)`, `robot.run_first_free_async(moves, timeout=None)` | Runs the first of up to 32 moves whose space is free, and returns its index. |
| `robot.joints(joints)`, `robot.tcp(tcp, frame=None)`, `robot.target(name)`, `robot.target_linear(name)`, `robot.waypoints(waypoints)`, `robot.path(name, start=0)` | Describe a move for that list, as a `robot.Move`. Its `kind` is the name of the call that made it. Nothing runs. |

See [chapter 20](../robot-coordination/#other-work-instead-of-waiting).

### Further moves

> **In development.** Not available. The names below are agreed in a plan and are not in the module.

- **Circular moves** (`move_circular`): an arc through one pose to another. Full circles are not
  included at first.
- **Relative moves** (`move_relative`, `move_relative_joints`, `retract`): by an offset from where the
  previous move ends, along the axes of the tool or of a frame.
- **Contact** (`contact`, for a `with` block): a smaller collision margin between the robot's tool or
  part and one named body, for the moves in the block.

Not settled: when they are built, and how the smaller margin is applied when two robots meet for a
hand-over. Today, a relative move is made by reading `robot.get_tcp()` and changing the pose, as the
example in [chapter 17](../programs/#how-a-program-runs) does.

## Speed and motion settings

These apply to later moves, and end with the program. [Chapter 12](../motion/) describes their
effect.

| Call | | Unit |
|---|---|---|
| `robot.set_speed(speed)` | The program's speed factor on the time of every motion: 0.5 takes twice as long. It is multiplied with the speed slider. Values above 1 are accepted and exceed the limits: for simulation only. | fraction |
| `robot.set_velocity_scale(scale)` | Later moves run at `scale` times their velocity limits, above 0 and at most 1. A move's own `speed` replaces it. | fraction |
| `robot.set_linear_velocity(velocity)` | The tool's velocity. `robot.set_linear_vel` is the same call. | mm/s |
| `robot.set_linear_acc(acceleration)` | The tool's acceleration. | mm/s² |
| `robot.set_linear_jerk(jerk)` | The tool's jerk. | mm/s³ |
| `robot.set_radial_velocity(velocity)` | The tool's turning velocity. | degrees/s |
| `robot.set_joint_velocity(velocity)` | Every joint's velocity. | degrees/s |
| `robot.set_axis_parameters(axis, velocity, acceleration, jerk)` | One joint's limits, counted from 0. | degrees/s, /s², /s³ |
| `robot.set_blend(mm)` | The size of rounded corners; 0 stops at every waypoint. `robot.set_max_error` is the same call. | mm |
| `robot.set_joint_segmentation(length)` | The length of the pieces a joint path is computed in. | degrees |
| `robot.set_linear_segmentation(length)` | The same for a straight line. | mm |
| `robot.set_radial_segmentation(length)` | The same for a turn. | degrees |
| `robot.set_use_keypoint_segmentation(use)`, `robot.get_use_keypoint_segmentation()` | Which of two ways divides a path into pieces: `True`, by key points, or `False`, into equal segments. | |

| Call | |
|---|---|
| `robot.get_settings()` | The settings in force, as a dict: `speed`, `velocity_scale`, `linear_velocity`, `linear_acceleration`, `linear_jerk`, `radial_velocity`, `joint_velocity`, `max_error`, `joint_segmentation`, `linear_segmentation`, `radial_segmentation`, `keypoint_segmentation`. |
| `robot.settings(...)` | The settings given, by those names, for a `with` block. Another name raises `TypeError`. |

```python
import robot

with robot.settings(speed=0.5, linear_velocity=150, max_error=2):
    robot.move_to_joints([0, -30, 60, 0, 45, 0])
print(robot.get_settings()["linear_velocity"])
```

`robot.limit_warnings()` returns the motions of this run that exceeded a dynamic limit
([chapter 9](../limits/)): a list of dicts with `what`, `peak`, `limit`, `percent` over the limit,
`time` (s into the motion), `line`, `file` and `call`.

## Targets

A target is a named position ([chapter 11](../jogging/)).

| Call | |
|---|---|
| `robot.get_target_names()` | The names this robot can use. |
| `robot.get_target(name)` | The target as a dict: `name`, `type` (`"joint"` or `"cartesian"`), `joints`, `tcp`, `frame`, `scope`, `timestamp`. An empty dict when there is none. |
| `robot.save_target(name, data)` | Saves one. `data` has `type`, `joints` or `tcp`, and optionally `frame` and `"global": True` for every cell of the project. |
| `robot.delete_target(name)` | Deletes it; `False` when there was none. |

```python
import robot

robot.save_target("here", {"type": "joint", "joints": robot.get_joints()})
if "here" in robot.get_target_names():
    robot.move_to_target("here")
print(robot.get_target("here")["type"])
robot.delete_target("here")
```

A Cartesian target saved without `frame` is stored in the program's active frame. A move to an unknown
target raises `KeyError`.

## Frames

[Chapter 6](../frames/) describes the cell's frames.

| Call | |
|---|---|
| `robot.set_frame(name)`, `robot.get_frame()` | The program's active frame. `"base"` is the robot's base. |
| `frames.names()` | Every frame of the cell. |
| `frames.get(name)` | A frame as defined: `parent`, `pose` in the parent, and `source`. |
| `frames.pose(name, relative_to="cell")` | Its pose in another frame. |
| `frames.set(name, pose, parent=None)` | Adds or changes a user frame, and saves it. |
| `frames.from_points(origin, x_point, xy_point)` | The pose of the frame through three points: its origin, a point on its +X axis, and one in its XY plane on the +Y side. Saves nothing. |
| `frames.teach(name, origin, x_point, xy_point, parent=None, frame=None)` | The same, saved as `name`. `frame` is the one the points are in. |

```python
import frames
import robot

corner = robot.get_tcp()
along_x = [corner[0] + 50, *corner[1:]]
on_plane = [corner[0], corner[1] + 30, *corner[2:]]
print(frames.teach("bench", corner, along_x, on_plane))
print(frames.pose("bench", relative_to="base"))
```

## Tool, payload and held part

[Chapter 7](../tools-and-payload/) describes tools, and [chapter 8](../scene-and-collision/) the
collision checks.

| Call | |
|---|---|
| `robot.set_tool(name)`, `robot.get_tool()` | The active tool; `"flange"` is none. *At rest.* It stays after the program. |
| `robot.set_payload(mass, center)` | What the tool holds: kg, and its centre of gravity `[x, y, z]` in mm in the tool's frame. *At rest.* |
| `robot.clear_payload()` | Nothing is held. *At rest.* |
| `robot.hold(box, at=None)` | A held part for the collision checks: a box of `[x, y, z]` mm, its middle at `at` in the tool's frame. *At rest.* |
| `robot.hold(part)` | Inside a ride: takes the part off the belt ([Belts](#belts)). |
| `robot.release(leave=False)` | The part is no longer held. `leave=True` leaves it in the cell as an object and returns its id. `ValueError` when nothing is held. *At rest.* |
| `robot.set_collision(enabled)`, `robot.collision_enabled()` | Collision checking of this program's later moves. |

The held part and the payload are cleared when the program ends.

## Robots with a spare joint

[Chapter 5](../robot-packages/) describes how a robot with seven joints uses the spare one.

| Call | |
|---|---|
| `robot.set_redundancy(posture=None, avoid_limits=False, swivel=None, weights={}, planning=None)` | The rule for the spare joint. No arguments: the default. *At rest.* |
| `robot.apply_redundancy()` | A waypoint that brings the arm onto the rule with the tool held in place. Run it with `robot.run_waypoints()`. |
| `robot.redundancy()` | The rule in force. |

On a robot with six joints or fewer they are accepted and do nothing.

## Triggers

A trigger does something when the tool reaches a point on the path ([chapter 14](../triggers/)).

| Call | |
|---|---|
| `robot.define_trigger(name, lead_ms=0.0)` | Defines one, with the time its device takes to act, ms. |
| `robot.set_trigger_reference(next=False)` | Later distances count from the last waypoint added, or with `next=True` from the next one. |
| `robot.add_trigger(name, distance)` | Fires it `distance` mm after the reference, negative for before. Returns its id. Straight lines only; add it before the waypoints it falls on. |
| `robot.on_trigger(name, function)` | Calls `function(event)` when it fires; `None` removes it. The event's attributes are `name`, `distance`, `tcp`, `lead_ms`, `due_in_ms` and `waypoint`. |
| `robot.clear_triggers()` | Forgets those that have not fired. |

```python
import robot

robot.move_to_joints([0, -30, 60, 0, 45, 0])
x, y, z, *turn = robot.get_tcp()

robot.define_trigger("mark")
robot.on_trigger("mark", lambda event: print("at", event.distance, "mm"))
robot.set_trigger_reference()
robot.add_trigger("mark", 10)
robot.add_linear_waypoint([x, y, z - 20, *turn], tcp_speed=50)
robot.run_waypoints()
robot.move_to_joints([0, -30, 60, 0, 45, 0])
```

## Gripper

`robot.gripper` is the robot's gripper, whatever moves it ([chapter 10](../hardware/)). Position,
speed and force are percent; position 0 is open and 100 closed.

| Member | |
|---|---|
| `gripper.open(...)`, `gripper.close(...)` | Opens or closes fully. Options as `move`. |
| `gripper.move(position=None, *, mm=None, speed=None, force=None, wait=True, timeout=5.0)` | Moves to a position in percent, or to an opening in mm. Returns `True` when it holds an object, and `None` with `wait=False`. `speed` and `force` stay for later moves. |
| `gripper.wait(timeout=5.0)` | Waits until it has stopped. `True` when it holds an object. |
| `gripper.activate(timeout=10.0)` | Makes it ready, where it needs that after power-up. It may open and close. |
| `gripper.position`, `gripper.opening_mm` | Where it is: percent, and mm (needs `stroke_mm` in the configuration). |
| `gripper.holding`, `gripper.moving`, `gripper.active` | Whether it holds an object, moves, and is ready. |
| `gripper.speed`, `gripper.force` | What the next move uses, percent. |
| `gripper.fault` | 0, or the gripper's fault code. |

```python
import robot

robot.gripper.open()
if robot.gripper.close(force=40):
    print("holding at", robot.gripper.position, "%")
robot.gripper.open(wait=False)
robot.gripper.wait()
```

## Inputs and outputs

`robot.io` has the cell's named inputs and outputs, the same for every robot of the cell
([chapter 4](../projects-and-cells/), [chapter 10](../hardware/)). A digital one is `True` or
`False`, an analog one a number.

| Call | |
|---|---|
| `io.get(name)` | Its value. |
| `io.set(name, value)` | Sets an output. |
| `io.pulse(name, seconds)` | An output on, and off again after `seconds`. Returns at once. |
| `io.wait(name, value=True, timeout=None, *, above=None, below=None, raise_on_timeout=True)` | Waits for a digital value, or for an analog one above or below a number. |
| `io.wait_edge(name, edge="rising", timeout=None, *, raise_on_timeout=True)` | Waits for a change after the call: `"rising"`, `"falling"` or `"any"`. |
| `io.wait_any(conditions, timeout=None, *, raise_on_timeout=True)` | Waits for the first of several, `{"start": True, "abort": True}`, and returns its name. |
| `io.read_all()`, `io.names()` | Every value by name, and the names. |

- A timeout raises `TimeoutError`. With `raise_on_timeout=False` the call returns `False`, and
  `wait_any` returns `None`.
- `robot.IoError` is raised when the device behind a point is down, and `ValueError` for an unknown
  name or a wrong value.
- A fieldbus connection has an input `<entry>.connected`.

```python
import robot

io = robot.io
io.set("clamp", True)
io.wait("clamp_closed", True, timeout=2)
if not io.wait("part_present", True, timeout=0.5, raise_on_timeout=False):
    print("no part")
io.pulse("cycle_done", 0.2)
io.set("clamp", False)
```

The names are those of the cell's own `inputs` and `outputs`.

## Motors, guiding and mode

| Call | |
|---|---|
| `robot.power_on()`, `robot.power_off()` | Switches the motors. **An arm on its own servos goes limp when they are off: support it.** `RuntimeError` when the robot has no such switch, as in simulation. |
| `robot.powered()` | Whether they are on. `True` in simulation. |
| `robot.guide(axis=None, plane=None, direction=None, frame="world", torque=35.0)` | Lets a person push the arm by hand, freely or along an axis, a plane or a direction ([chapter 16](../hand-guiding/)). `torque` is percent. Returns at once. |
| `robot.guide_stop()`, `robot.guiding()` | Ends guiding, and whether it is on. |
| `robot.guarding()` | The cell's operating mode: a dict of `mode` (`"auto"` or `"manual_reduced"`), `configured`, and `reduced_speed` in mm/s. A program cannot change it. |




## Program and messages

| Call | |
|---|---|
| `robot.log(message)` | Writes a string to the output and the controller's log. |
| `robot.toast(message, type="info", duration=4000)` | Shows a message in the clients for `duration` ms. `type` is `info`, `success`, `warning` or `error`. |
| `robot.sleep(seconds)` | Pauses the program. The robot goes on. |
| `robot.get_time()` | Seconds on a clock that only runs forward, for measuring durations. It is not the time of day. |
| `robot.check_interrupt()` | Raises `ProgramStopped` if the program was stopped, or the error of a refused move. For long computations without other `robot` calls. |
| `robot.get_current_line_info()` | A dict with the line that runs: `filename`, `line_number`, `function_name`, and the same of its caller with `caller_`. |
| `robot.get_call_stack()` | The calls that led here, as a list of such dicts. |

| Exception | |
|---|---|
| `robot.MoveError` | A move was refused, or the controller itself stopped it. A `RuntimeError`. **Not raised when a client stops or kills the motion**: the call returns as if the robot had arrived. [Chapter 17](../programs/#a-motion-that-a-client-stops) shows how a program notices it. |
| `robot.MoveTimeout` | A move waited too long to start. A `MoveError` and a `TimeoutError`. |
| `robot.GripperError`, `robot.IoError` | The gripper, or a device of an input or output, failed. `RuntimeError`s. |
| `robot.ProgramStopped` | The program was stopped. Not caught by `except Exception`. |

## User variables

[Chapter 18](../user-data/) describes them.

| Call | |
|---|---|
| `UserData.name`, `UserData.name = value` | Reads and writes a variable. |
| `UserData.list_variables()` | Every variable, with `type` and `value` as text. |
| `UserData.delete_variable(name)` | Deletes one; `False` when there was none. |

## The cell and its programs

[Chapter 20](../robot-coordination/) describes these.

| Call | |
|---|---|
| `cell.name()`, `cell.robots()`, `cell.me()` | The cell's name, its robots, and this program's robot. |
| `cell.shared` | A dictionary all programs share: `cell.shared[key]`, `get`, `update`, `pop`, `setdefault`, `keys`, `values`, `items`, `clear`, `copy`. |
| `cell.shared.lock(timeout=None)` | For a `with` block: the other robots' calls wait. |
| `cell.signal(name)`, `cell.clear(name)`, `cell.is_set(name)` | Sets, clears and reads a signal. |
| `cell.wait(name, timeout=None, clear=False, from_robot=None)` | Waits for a signal. |
| `cell.zone(name, timeout=None)` | For a `with` block: one program inside at a time. |
| `cell.rendezvous(name, timeout=None, robots=None)` | Waits until every robot has arrived. |

## Carriers

[Chapter 34](../carriers/) describes them.

| Call | |
|---|---|
| `cell.carrier(name)` | A `cell.Carrier`. `KeyError` when the cell has none of that name. |
| `robot.attach(carrier)`, `robot.detach()`, `robot.attached()` | Attaches and releases this robot, and gives its carrier or `None`. |
| `carrier.attach(robot)`, `carrier.detach(robot)`, `carrier.attached_robots()` | The same for any robot of the cell, by name. |
| `carrier.name`, `carrier.get_tcp()` | Its name and its pose in the cell frame. |
| `carrier.move_to_tcp(tcp, *, tcp_speed=None)` | Moves it, with the attached robots, to a pose in the cell frame. |
| `carrier.move_by(x=0, y=0, z=0, rx=0, ry=0, rz=0, *, tcp_speed=None)` | Moves it from where it is, along and about the cell's axes. |

## Belts

[Chapter 33](../moving-frames/) describes belts and how a robot rides with a part. Simulation only.

| Call | |
|---|---|
| `cell.moving_frame(name)` | A belt, a `cell.MovingFrame`. `KeyError` when the cell has none of that name. |
| `belt.name` | Its name. |
| `belt.next_part(timeout=None, *, source=None, until=None)` | Waits for a part the robot can still reach and takes it: no other program gets it. `source`: only this sensor's. `until`: only parts not yet past this place, mm along the belt. `TimeoutError` when none comes. |
| `belt.put_back(part)` | Gives a part back. `False` when it is no longer on the belt. |
| `belt.parts()` | What lies on the belt, the furthest first: `id`, `source`, `pose` now, in the belt's frame, and `taken`, by which robot. |
| `belt.remove(part)` | The part, or the one with this id, is gone. |
| `belt.clear_parts()` | Forgets the parts nobody took. Returns how many. |
| `part.id`, `part.frame`, `part.source`, `part.seen_pose` | A `cell.Part`: its number, its belt, its sensor, and where the sensor saw it, in the belt's frame. It has moved since. |
| `robot.track(part, timeout=None)` | For a `with` block: the robot rides with the part. `MoveTimeout` when it is not on it in time. |

`with robot.track(part) as ride:` gives a `cell.Ride`. Its poses are in the part's frame:

| Member | |
|---|---|
| `ride.move_to(pose, *, speed=None, tcp_speed=None)` | A straight move relative to the part. It is the only move allowed in the block. |
| `ride.wait_on_part(timeout=None)` | Waits until the tool follows the part exactly. |
| `ride.get_tcp()` | The tool's pose relative to the part. |
| `ride.part` | The part. |

```python
import cell
import robot

belt = cell.moving_frame("belt")
robot.gripper.open()
robot.move_to_target("Above Belt")
part = belt.next_part(timeout=10)

with robot.track(part, timeout=10) as ride:
    ride.move_to([-40, 0, 40, 180, 0, 0], tcp_speed=100)
    ride.wait_on_part(timeout=2)
    robot.gripper.close()
    robot.hold(part)
    ride.move_to([-40, 0, 120, 180, 0, 0])

robot.move_to_target("Above Tray")
robot.move_to_tcp([0, -400, 40, 180, 0, 0], tcp_speed=100)
robot.gripper.open()
robot.release()
```

## Objects in the cell

An object is a box that the 3D views draw and that stays after the program ends, until it is removed or the
controller restarts. Motions are not checked against it.

| Call | |
|---|---|
| `cell.add_object(box, pose, name=None)` | Puts a box of `[x, y, z]` mm in the cell, its middle at `pose` in the cell frame. Returns its id. At most 1000. |
| `cell.objects()` | All of them, the oldest first: `id`, `name`, `box`, `pose`, and `source`, the robot. |
| `cell.remove_object(id)` | Removes one; `False` when there is none. |
| `cell.clear_objects()` | Removes all. Returns how many. |

`robot.release(leave=True)` makes an object of the part the robot held.

### Objects in collision checking

> **In development.** Not available: objects are drawn only, and no move is refused or stopped because
> of one. What must not be hit belongs in the scene ([chapter 8](../scene-and-collision/)).

It is planned that an object can be checked like a box of the scene, switched on for each object and
off by default. Not settled:

- how a tool and a part may touch the object just put down, and parts may lie close together in a
  tray, without every such move being refused;
- what happens to the other robots' motions when an object appears in their way. The proposal is to
  check the rest of each motion again, and to stop one that would hit;
- how long the check takes with many objects.

## Cameras

[Chapter 10](../hardware/) describes a camera's configuration. With one camera, `name` can be left
out.

| Call | |
|---|---|
| `camera.names()` | The cell's cameras. |
| `camera.grab(name=None)` | Takes one picture, a `camera.Image`. `RuntimeError` when none comes within the camera's `timeout_ms`. |
| `camera.set(name=None, *, exposure_us=None, gain_db=None)` | Exposure time in µs and gain in dB, until the controller restarts. |
| `camera.captures(name=None)` | The pictures triggers took since the last call, oldest first. A camera keeps 32. |
| `camera.wait_capture(name=None, timeout=1.0)` | The oldest of them, waiting for one. `TimeoutError` when none comes. |

| Class | Members |
|---|---|
| `camera.Image` | `width`, `height` (pixels), `format` (`"mono8"` or `"rgb8"`), `shape`, `number` (the camera's frame count), `timestamp` (as `time.time()`), `exposure_us`, `data` (the pixels, by row from the top), `save(path)` |
| `camera.Capture` | `image` (or `None`), `error` (why there is none), `trigger`, `id`, `distance` (mm), `waypoint` (from 0), `tcp` (the planned pose at the point) |

`image.save` writes a `.png` or `.jpg` under the cell's folder and returns the full path.
`numpy.asarray(image)` gives the pixels as an array.

```python
import camera

image = camera.grab()
print(image.width, image.height, image.format)
print(image.save("shots/part.png"))
```

### Finding parts

> **In development.** Not available: the `camera` module takes pictures and does not look for parts. A
> trial has been made; nothing of it is in the product. The names and keys below are proposals and are
> not accepted by the controller.

It is planned that the controller finds parts in a camera's pictures, and that a program picks them up,
also from a moving belt:

- **Position of the camera.** A camera gets a pose in the cell and the data of its lens, so that a
  place in the picture can be turned into a place in the cell. The height of the seen outline has to be
  given, since one camera cannot measure it.
- **Part finders.** A finder is configured in `cell.json` (proposed: `part_finders`) and runs beside the
  programs. The first kind finds flat parts of one size and one colour by their outline.
- **Parts on a belt.** What a finder sees joins the belt's parts and is taken with the existing
  `belt.next_part` ([chapter 33](../moving-frames/)). The belt's position is recorded with each
  picture, so the time the search takes does not matter.
- **Parts on a table or in a tray.** A program asks for one search and gets the poses found (proposed:
  `camera.find`).
- **Simulated camera.** A camera driver that draws the cell, so that the same program and finder can be
  tried without hardware.
- **Other detectors.** A separate process, such as one with a neural network, can report parts over HTTP.

Not settled:

- the names;
- whether parts found in a tray are only returned to the program that asks, as proposed, or also become
  objects of the cell;
- the accuracy. The goal is 1 mm and 1 degree; it has not been shown with a real camera;
- the calibration of a real camera, which comes last. A camera on the robot's flange and depth cameras
  are not part of the plan.

Until then a program can search a picture itself with a Python package
([chapter 17](../programs/#python-packages)), and has to turn the result into a pose itself.

## ABB robot controller

The `abb` module works with the services of an ABB robot controller over its network interface
([chapter 10](../hardware/)).

| Call | |
|---|---|
| `abb.status()` | A dict of `connected`, `controller_state`, `operation_mode` and `rapid`. |
| `abb.motors_on()`, `abb.motors_off()` | The motors. In manual mode the robot controller refuses: use the enabling device. |
| `abb.start_rapid()`, `abb.stop_rapid()`, `abb.reset_rapid()` | Continues RAPID from the program pointer, stops it, and moves the pointer to `main`. |
| `abb.read(path)` | A RAPID variable by `"task/module/name"`: a number, a bool, or text. An array or record comes as RAPID text. |
| `abb.write(path, value)` | Writes one. A string is sent as RAPID text, so a RAPID string needs its own quotes: `'"box"'`. |
| `abb.get_signal(name)`, `abb.set_signal(name, value)` | An IO signal by `"network/device/name"`. |
| `abb.gripper` | The same object as `robot.gripper`. |
| `abb.RwsError` | A request that failed, a `RuntimeError`. `status` is 409 when the robot controller refused, 502 when it did not answer, and 503 when it had no session free; `code` is its own error code, or 0. |

```python
import abb

count = abb.read("T_ROB1/user/reg1")
abb.write("T_ROB1/user/reg1", count + 1)
try:
    abb.motors_on()
except abb.RwsError as error:
    print(error.status, error.code)
```




## Limits

- Names that begin with `_` in these modules are internal and may change.
- `robot` moves the program's own robot only. Another robot is reached through `cell`, or by its own
  program.
- `robot` calls from a thread end with the program ([chapter 17](../programs/)).
