---
title: "Carriers"
description: "A carrier is a frame of the cell that moves, with robots attached to it: for example a box that two arms hold. A move of the carrier moves all attached..."
chapter: "34"
weight: 34
---

A carrier is a frame of the cell that moves, with robots attached to it: for example a box that two
arms hold. A move of the carrier moves all attached robots on one plan, and each keeps the grip
it had. This chapter describes how to configure a carrier, how to move it from a program, and what a
refusal does.

Carriers work in simulation only.

## How it works

A robot is attached where it stands. From then on its tool has a fixed place on the carrier. When
the carrier moves, the controller plans one motion for the carrier and computes every attached
robot's joints from it at each moment. The arms therefore stay together throughout the move, not only
at its start and end.

- The slowest attached robot sets the speed.
- A stop brakes the carrier and all attached robots along the same path.
- An attached robot has no motion of its own until it is detached.

This is different from a synchronised move ([chapter 20](../robot-coordination/)), where the robots
only start together.

## Configuration

`carriers` at the top of `cell.json` lists them by name:

```json
"carriers": {
  "box": { "pose": [470, 0, 930, 0, 0, 0], "box": [160, 160, 240] }
}
```

| Key | |
|---|---|
| `pose` | Where the carrier is when the cell starts: `[x, y, z, rx, ry, rz]` in the cell frame, mm and degrees. |
| `box` | Optional. The size `[x, y, z]` in mm of what it carries, for collision checking. |
| `at` | Optional, with `box`. The middle of the box in the carrier's frame, `[x, y, z, rx, ry, rz]`, mm and degrees. The carrier's origin when not given. |

An error in the block stops the cell from starting. Nothing measures where the real object is: put
the pose where the arms will hold it.

The cell needs `"admission": "timed"`, the default ([chapter 19](../robot-separation/)). With
reservations every move of a carrier is refused.

## In a program

Any program of the cell can move the carrier. Usually one robot's program does, and the others wait.

```python
import cell
import robot

box = cell.carrier("box")

robot.attach(box)                    # this program's robot
box.attach("right")                  # another robot of the cell

box.move_by(z=60, tcp_speed=50)      # both arms lift
box.move_by(rz=10)                   # both turn, about the carrier's origin
box.move_to_tcp([470, 0, 930, 0, 0, 0], tcp_speed=100)

box.detach("right")
robot.detach()
```

Both arms have to be at the object before they attach. The example cell `fr3_carry` has programs that
bring them there.

| Call | |
|---|---|
| `cell.carrier(name)` | The carrier. `KeyError` when the cell has none of that name. |
| `robot.attach(carrier)` | Attaches this program's robot where it stands. |
| `carrier.attach(name)` | Attaches the robot `name`. `ValueError` when the cell has no such robot. |
| `robot.detach()`, `carrier.detach(name)` | Releases the robot where it stands. |
| `robot.attached()` | The carrier this robot is attached to, or `None`. |
| `carrier.attached_robots()` | The names of the attached robots. |
| `carrier.name` | Its name in `cell.json`. |
| `carrier.get_tcp()` | Its pose in the cell frame. |
| `carrier.move_to_tcp(pose, tcp_speed=None)` | A straight move to a pose in the cell frame. |
| `carrier.move_by(x=0, y=0, z=0, rx=0, ry=0, rz=0, tcp_speed=None)` | The same from where it is: mm along the cell's axes, and a turn in degrees about them through the carrier's origin. |

- Moves return when the carrier has arrived. There is no `_async` form.
- `tcp_speed` is the highest speed of the carrier's origin in mm/s. A pure turn does not move the
  origin, so it is not slowed by it. `robot.set_speed` slows every move.
- Attaching does not close a gripper and does not check that the tool touches the object. Work the
  grippers separately.

### Coming together and parting

A usual order: the arms work on their own and meet at the object. One program attaches both, moves,
and lets both go. The other program waits meanwhile.

```python
# the arm that moves the carrier
import cell
import robot

box = cell.carrier("box")
cell.clear("box_down")
cell.rendezvous("at_box", timeout=60)    # both arms are at the box
robot.attach(box)
box.attach("right")
box.move_by(z=60, tcp_speed=100)
box.move_by(z=-60, tcp_speed=100)
box.detach("right")
robot.detach()
cell.signal("box_down")
```

```python
# the other arm
import cell

cell.rendezvous("at_box", timeout=60)
cell.wait("box_down", from_robot="left", timeout=60)
print("free again")
```

### The attachment outlasts the program

A robot stays attached when a program ends or is stopped. A program that may start again after a stop
checks for it:

```python
import cell
import robot

box = cell.carrier("box")
if robot.attached() is None:
    robot.attach(box)
if "right" not in box.attached_robots():
    box.attach("right")
print(box.attached_robots())
```

An attachment is not saved: after a restart of the controller no robot is attached.

## Walkthrough: two arms carry a box

The example cell `fr3_carry` is used, in simulation. Each arm has a program `together.py`: it does some
work of its own, meets the other arm at the box, and works alone again afterwards. The left arm's program moves
the box; the right arm's waits meanwhile.

1. Open the web GUI on either robot and select `together.py` in the **Program** workspace.
2. Click **Run together**, and open the **Cell** workspace. Both arms are *Moving*, and the carrier `box` has
   *no robot attached*.

   ![The Cell workspace: both arms work at their own side of the table, and the carrier has no robot attached](../images/carriers-apart.png)

3. Tick **Collision**. The view does not draw the box itself; with the collision shapes on, it is
   the group of spheres between the hands, from the moment the arms are attached.
4. The arms go to the two sides of the box, and the left program attaches both. Under *Carrier* the box is
   *moving*, with both robots listed. The right arm's program waits at `box released`, while its arm moves
   with the carrier.

   ![The Cell workspace with collision shapes: both arms hold the box, which is listed as moving with left and right attached](../images/carriers-carrying.png)

5. At the end the box is back where it was, both arms are detached, and each goes on with its own work.

To see what a stop does, run it again and click **Stop all** while the box is carried. The arms brake
together and stay attached, and the box is *at rest*:

![The Cell workspace after a stop: both arms at rest at the box, each with a Release button](../images/carriers-stopped.png)

Click **Run together** once more. The program finds the robots attached, and carries on from there to the end.

**Release** lets an arm go instead. The carrier then stays where it was stopped, and not at the pose in
`cell.json`. `together.py` does not expect that: when it was run after both arms had been released halfway, its first move
of the box was refused, since it would have brought an arm into the table. Only a restart of the
controller puts a carrier back to its first pose without moving it.

[Chapter 23](../vscode-extension/) describes the Cell Viewer in VS Code, which shows the same.

## What is refused

A refused call raises `robot.MoveError`, unless the table says otherwise, and nothing moves.

| Refused | Message |
|---|---|
| A move of a carrier without robots | `Carrier "box" does not move: no robot is attached to it` |
| A move one of the robots cannot follow | `Carrier "box": waypoint 1 cannot be reached: no IK solution 18% of the way along the move (arm left: Maximum steps reached)` |
| A move that would collide | The `collision:` message, with both bodies |
| Attaching a robot twice | `Robot left is not attached to carrier "box": the robot is attached to carrier "box"` |
| Detaching a robot that is not attached | `the robot is not attached to a carrier` |
| Attaching or detaching while the carrier or the robot moves | The reason |
| An attached robot's own move | `Motion refused: attached to carrier "box"` |
| Changing an attached robot's tool | `ValueError`: `Tool not changed: the robot is attached to carrier "box"` |
| A pose that is not 6 numbers, or a `tcp_speed` that is not above 0 | `ValueError` |

### What a refusal stops

**With the carrier at rest**, a refused move of an attached robot changes nothing else.

**While the carrier moves, a motion asked of an attached robot stops the carrier**, and every robot on
it. Two sources are then giving motion to one arm, so something in the cell is wrong. It does not
matter who asks: a program, the jog buttons, HTTP or an AI agent. The caller is refused:

```
Motion refused: attached to carrier "box", which was moving and is stopped
```

and the program that moved the carrier gets an error that names the robot:

```
Carrier "box": stopped: right was sent a move of its own while attached
```

The robots brake along the path and stay attached. The carrier can be moved again from where it
stands.

**A stop of any attached robot** also brakes them all, and the program that sent the carrier's move
gets a `MoveError`.

## Collision checking

A move of the carrier is checked before it starts, and is refused as a whole:

- each attached robot against the scene and itself, with its own settings;
- the attached robots against each other and against every other robot of the cell;
- the carried `box` against the scene and the robots. It is not checked against the last link, the
  tool and the held part of the robots that hold it.

The box is checked as a body of the first attached robot, `left/carrier box`, and passes to the next
when that robot is detached. **With no robot attached it is not checked at all**: a robot can then
move through the place where the box is. Attach and detach all arms where they stand, one directly
after the other.

An arm that has let go and still stands at the box is in the way when the others move it. Move that
arm away first.

## In the clients

The Cell panel of the web GUI and the Cell Viewer of the VS Code extension list each carrier with its
state (`moving`, `at rest`, `no robot attached`) and its robots. **Release** detaches a robot, for
example one that a stopped program left attached.

| Route | |
|---|---|
| `GET /api/cell/carriers` | Every carrier: `name`, `pose`, `moving`, `robots`, and `error`, the reason its last move failed. |
| `POST /api/cell/carriers/<name>/detach` | `{"robot": "right"}` releases that robot, `{}` all of them. |

A release over HTTP is refused with 409 while the carrier moves, while any robot of the cell runs a
program, and when the robot is not attached. An unknown carrier is a 404. Attaching and moving are
possible from programs only.




## What is still open

> **In development.** None of the following is available. No date or design is fixed, unless stated.

- **Real robots.** Not scheduled. Two stiff arms that hold one rigid object press against each other
  with every millimetre of calibration or tracking error, so a compliant grip or a soft object and an
  accurate calibration of the two bases are needed. How robots with different drivers keep the same
  time is not settled either.
- **Reservations.** Moves of a carrier in a cell with `"admission": "reserve"` need one admission for
  several robots at once. It was left for later.
- **A box that nobody holds.** The box is not checked with no robot attached, and an arm that comes to a
  box another one holds is refused within the margin, unless `collision.allow` lists the pair. How a
  program should state this is open.
- **More kinds of motion.** Waypoints and blends between carrier moves, jogging a carrier, a rule for
  the spare joint of seven-joint arms, and changing a grip while attached are left out of the present
  design.
- **A carrier that follows a signal**, such as an encoder. A robot can follow a simulated conveyor
  belt in another way ([chapter 33](../moving-frames/)).

## Limits

- Simulated robots only. A robot that drives real hardware cannot be attached.
- Not with `"admission": "reserve"`.
- Straight moves from rest to rest. No waypoints, blends, saved paths or triggers.
- The grips are taken as rigid. No force is measured or shared between the arms.
