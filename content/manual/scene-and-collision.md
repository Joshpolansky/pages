---
title: "Scene and Collision Checking"
description: "The controller refuses a motion whose path would bring the robot within a margin of an obstacle or of another part of itself. Obstacles are boxes in the..."
chapter: "8"
weight: 8
---

The controller refuses a motion whose path would bring the robot within a margin of an
obstacle or of another part of itself. Obstacles are boxes in the cell's **scene**. This
chapter describes the scene, what the checker sees, how to configure it, and what a refusal
looks like.

The check is made before anything moves. A refused move is not led around the obstacle by itself:
it stays refused until the program changes it, or asks for a way round
([chapter 12](../motion/#moves-round-obstacles)). A seven-joint
arm does swing its elbow clear on Cartesian moves, with the tool's path unchanged (chapter 5,
"Planning with the spare joint").

## The scene

The scene is a list of boxes in `cell.json`:

```json
"scene": [
  { "name": "shelf", "box": [400, 800, 25], "at": [680, 0, 532.5, 0, 0, 0], "color": "#a07850" },
  { "name": "part",  "box": [50, 50, 80],   "at": [660, 0, 40, 0, 0, 0],    "color": "#d04030", "opacity": 0.8 },
  { "name": "top",   "frame": "table1", "box": [600, 400, 20], "at": [0, 0, -10, 0, 0, 0] },
  { "name": "logo",  "box": [100, 10, 100], "at": [0, -500, 300, 0, 0, 0], "collide": false }
]
```

| Key | |
|---|---|
| `box` | The size along the box's own x, y and z, mm. Each above 0. Required. |
| `at` | The pose of the box's centre, `[x, y, z, rx, ry, rz]` in mm and XYZ Euler degrees. In the cell frame, or in `frame`. Default: the frame's origin. |
| `frame` | A frame of the cell (chapter 6) the box is placed in, such as a user frame or `left/base`. The box moves with the frame. |
| `collide` | `false` leaves the box out of collision checking; the views still draw it. Default `true`. |
| `color` | Any CSS colour. Default grey. |
| `opacity` | 0 to 1. Default 1. |
| `name` | The box's name in collision messages (`scene/shelf`). An entry without one is numbered. |

- A robot package can carry a scene in `robot.json` (chapter 5), in the robot's base frame. It
  is used in every cell of that robot that has no `scene` of its own. `"scene": []` in
  `cell.json` hides the package's.
- In a cell with several robots, each robot checks every box through its own `base`.
- An entry that is not a valid box, or names a frame the cell does not have, is left out with
  a warning; the others are used.
- The controller reads the scene at start and again when `cell.json` or a `frames.json` is
  edited. The next motion is checked against the new scene, and so is a running one (below).
- The 3D views draw the scene in the cell frame, as the controller checks it: each `cell.json`
  box in the cell frame or its `frame`, a package's boxes in the robot's base.

### 3D models

An entry of `scene` with `model` draws a 3D file. The controller checks only the entry's
`collision` boxes: it never reads the file.

```json
{ "name": "fixture", "model": "fixture.glb", "units": "m", "frame": "table1", "at": [500, 0, 0, 0, 0, 90],
  "color": "#8a9bb0",
  "collision": [ { "box": [200, 100, 50], "at": [0, 0, 25, 0, 0, 0] } ] }
```

| Key | |
|---|---|
| `model` | A `.glb` or `.stl` file name, without folders. It is looked up in the cell's `models/`, then in the project's `shared/models/`. |
| `units` | What one unit of the file is: `"m"` or `"mm"`. Default `"m"` for a GLB, `"mm"` for an STL. A GLB is Y up, an STL Z up. |
| `at`, `frame` | The pose of the model's origin, as for a box. |
| `color`, `opacity` | As for a box. `color` replaces the file's own colours. |
| `collision` | Boxes in the model's own frame, mm, each `{ "box", "at" }`. They are checked like scene boxes and named `scene/fixture/1`, `scene/fixture/2`, and so on. |
| `collide` | `false` leaves the model's boxes out of checking. |

A model without `collision` boxes is only drawn: the robot can move through it. A robot package's
scene has boxes only.

| Route | |
|---|---|
| `GET /api/cell/models` | The files: `{ "models": [ { "file", "where": "cell" or "shared", "size" } ] }` |
| `GET /cell/models/<file>` | One file, the cell's before the shared one. |
| `PUT /cell/models/<file>` | Stores the request's body as the file, at most 64 MB. `?shared=1` puts it in the shared folder; without `?replace=1` an existing file is not replaced (409). |

No route deletes a file.

### Setup: editing the cell in the 3D view

**Setup**, in the web GUI's Cell tab and in the extension's 3D View, edits the cell's scene, its
frames and its simulated robots:

- **Boxes**: add, duplicate, delete, drag, turn, type the numbers, rest one on the floor or on
  another.
- **Models**: **Add model** lists the files the cell has; **Import a file** adds one to the cell or
  to the project. A model's properties set its units and add collision boxes; **Box around the
  model** adds one that fits the whole file.
- **Frames**: the cell's own (chapter 6).
- **Robots**: **Add robot** picks a package. Only simulated robots are added, moved and removed
  here; a real one is written into `cell.json` by hand. The cell needs a `"robots"` list
  (chapter 4, "Converting a cell").

What is edited is a draft: until **Save**, the controller goes on checking the old scene, and red
outlines show where a box that the draft moved or removed still counts. Save writes `cell.json`
and `frames.json`. The scene and frames apply at once; robots when the cell restarts. Save is
refused:

- while a robot of the cell moves or a program runs;
- when `cell.json` or `frames.json` changed since the draft was started;
- when an entry is not valid, or a frame is removed that a box, a frame or a target still uses.

On a cell with a real robot, a save that removes, shrinks or moves a checked box asks first.

`GET /api/cell/scene` answers the scene, frames and robots with a `revision`;
`PUT /api/cell/scene` with that `revision` saves them.

### Example: a post in the way

The steps run on the cell of [chapter 2](../installation/), a simulated `rodot`, in the web GUI.

1. Click **Cell**, then **Setup**, then **Add box**.
2. Set **Name** to `post`, **Size** to 60, 60, 250, and **Centre** X to 130 and Y to 120. Click **On the
   floor**, which sets Z. The arrows on the box move it with the mouse instead, and **Turn** in the view
   changes them to rings.

   ![Setup with a post 60 by 60 by 250 mm beside the arm, its arrows for dragging, and its size, centre and collision setting in the panel at the right](../images/scene-add-box.png)

3. Check that **Checked** is on beside **Collision**, and click **Save**. The panel answers *Saved. The
   controller uses it now.*
4. Click **Leave Setup** and switch **Collision** on, above the view. The shapes that are compared
   appear: the spheres that stand for the arm, and the box. What has no shape is not checked.

   ![The arm covered by its collision spheres, in light blue, beside the post with its outline in the same colour](../images/scene-collision-shapes.png)

5. In the **Program** workspace make a program that swings the arm past the post:

   ```python
   import robot

   robot.move_to_joints([0, -20, 50, 0, -30, 0])
   robot.move_to_joints([90, -20, 50, 0, -30, 0])
   robot.log("The arm has passed the post")
   ```

6. Click **Run**. The first move runs. The second is refused before it starts, and the program ends
   with the reason:

   ![The refused move: the arm at rest in front of the post, and in the Output panel The program stopped, with the collision message for line 4](../images/scene-refused-move.png)

   ```
   MoveError: collision: rodot/link_6 would come within 3 mm of scene/post (margin 3 mm), 34% of the way along the move to a waypoint (line 4)
   ```

   The message names the link, the box, the distance and the margin, how far along the move it is, and
   the program's line. In the **Cell** workspace the robot's ring is red and its status *Refused*.
7. Either the path or the cell has to change. Here the post does: in **Setup**, open `post` and set
   **Centre** to X 220, Y 200. The red outline is where the post still counts until it is saved.

   ![Setup with the post at its new place and a red outline at the old one; the robot's ring is red after the refusal](../images/scene-move-box.png)

8. Click **Save** and run the program again. It ends with *The arm has passed the post*.

If the post cannot move, let the controller look for a way round it
([chapter 12](../motion/#walkthrough-a-way-round-the-post)), or add a pose in between that takes the
arm over or around it. Adding a robot in
the same way is in [chapter 4](../projects-and-cells/#adding-a-robot-in-the-3d-view), and Setup in VS
Code in [chapter 23](../vscode-extension/).

### Objects placed by programs

A program can leave a box in the cell's view: a part a robot set down, or one a camera found.

```python
import robot, cell

put = robot.release(leave=True)        # the held part stays here, as an object of the cell
cell.objects()                         # [{"id": 1, "name": None, "box": [...], "pose": [...], "source": "left"}]
cell.add_object([50, 50, 80], [400, 0, 40, 0, 0, 0], name="part")   # returns its id
cell.remove_object(put)                # False when it is gone already
cell.clear_objects()
```

**Objects are only drawn. No motion is checked against them.** `pose` is the middle of the box in
the cell frame. They stay after the program ends, until a program or **Clear** in the Cell view
removes them or the controller restarts, and are never written to `cell.json`. A cell holds 1000;
the next one is a `ValueError`. `GET /api/cell/objects` lists them, `DELETE /api/cell/objects/<id>`
removes one and `DELETE /api/cell/objects` all.

## What is checked

The checker sees **bodies**:

| Body | Where it comes from |
|---|---|
| `<robot>/<link>` | The robot's links: spheres from the URDF's box, cylinder and sphere collision shapes, plus those listed in `robot.json`. |
| `<robot>/tool` | The active tool: its `spheres` in `cell.json`. Without them, a line of 25 mm spheres from the flange to the tool's point. |
| `<robot>/part` | The part the gripper holds, set with `robot.hold`. |
| `scene/<name>` | The scene's boxes, except those with `"collide": false`. |

`<robot>` is the robot package's id (`rodot`, `irb1200`).

Every pair of bodies is compared except:

- links next to each other in the chain;
- scene boxes against each other;
- the tool and the held part against the last link and against each other;
- the pairs the package or the cell allows (below).

A path is clear when every pair stays at least `margin` apart along all of it, not only at its
waypoints. The check steps along the path by how much room there is, so it cannot step over a
thin plate between two samples.

A pair already closer than the margin where a path starts is not refused for that. The path may
take the pair apart, keep its distance, or bring it at most 1 mm closer, but never into contact.
This lets an arm leave a position it was jogged into with checking off.

## Configuration

### In the cell

```json
"collision": { "enabled": true, "margin": 10, "allow": [["irb1200/base_link", "scene/table"]] }
```

| Key | |
|---|---|
| `enabled` | `false` turns checking off. Default `true`. |
| `margin` | How close bodies may come, mm. Default: the robot package's own margin (`robot.json` `collision.margin`; 3 for the `rodot` and the `so101`), else 10. `GET /api/collision` gives the margin in use and its `margin_source`: `cell`, `package` or `default`. |
| `allow` | Pairs of full body names that are never compared, typically the base and the table or floor it stands on. Without it, a way round obstacles cannot be searched for ([chapter 12](../motion/#moves-round-obstacles)). |

A tool's shape goes with the tool (chapter 7):

```json
"tools": { "gripper": { "pose": [0, 0, 120, 0, 0, 0], "spheres": [[0, 0, 40, 35], [0, 0, 100, 20]] } }
```

Each sphere is `[x, y, z, radius]` in mm in the flange's frame. An empty list means the tool
has no shape.

A tool whose shape already overlaps a link of the robot at start is named in the log
(chapter 7, "The flange's axes"). Make its spheres smaller, or allow the pair.

The scene and the `collision` keys apply as soon as `cell.json` is saved. A change to `tools`
waits for a restart.

If `collision` cannot be used, checking is off and the controller says so in a toast. A key it
does not know (`"marign"`) counts as unusable.

### In the robot package

```json
"collision": {
  "margin": 3,
  "spheres": {
    "link_3": [[0, 0, 120, 60], [0, 0, 260, 55]],
    "link_6": [[0, 0, 10, 40]]
  },
  "allow": [["link_4", "link_6"]]
}
```

- `margin`: the margin of a cell that sets none, mm. Small arms need less than the default 10.
- `spheres`: per URDF link, `[x, y, z, radius]` in mm in the link's own frame, added to what the
  URDF's primitive shapes give the link.
- `allow`: pairs of links that may touch, such as housings that always overlap.
- A link whose URDF collision shape is a mesh, with no `spheres` here, is not checked. The
  controller names it in its log at start.

The bundled `irb1200`, `so101` and `fr3` packages list spheres; the `rodot`'s are in its URDF.

## In a program

```python
robot.gripper.close()
robot.hold(box=[50, 50, 80], at=[0, 0, 40, 0, 0, 0])   # mm, in the active tool's frame
robot.move_to_tcp(place)                                # refused if the part would hit the shelf
robot.gripper.open()
robot.release()
```

`hold` gives the held part its size and pose, and no mass; `set_payload` gives the mass
(chapter 7). `hold` and `release` work only while the arm is at rest. The part stays held
through a change of tool. When the program ends, however it ends, nothing is held any more: a
program that begins with a part in the gripper calls `hold` itself. A part taken from a moving
belt is held with `robot.hold(part)` ([chapter 33](../moving-frames/)).

### Turning checking off

```python
robot.set_collision(False)    # the moves sent from here on are not checked
robot.move_to_joints(out_of_the_fixture)
robot.set_collision(True)
robot.collision_enabled()     # True
```

- Each move keeps the setting it was sent with, even if it is planned later.
- When the program ends, however it ends, checking goes back to what it was before the program
  changed it.
- Each change shows a toast, and turning checking off logs a warning.

## Refusals

A refused motion does not start. The refusal reaches clients like any motion error: a toast in
the web GUI, `last_error` in MCP, and in a program a `robot.MoveError` from the move. The program
can catch it and carry on; the robot is at rest and takes the next move. Uncaught, it ends the
program with that error.

```python
try:
    robot.move_to_tcp(place)
except robot.MoveError as e:
    print("did not run:", e)
    robot.move_to_joints(clear_of_the_shelf)
```

A move that does not run raises one of three exceptions:

| Exception | When | The robot |
|---|---|---|
| `robot.MoveError` | The move was refused (a collision, the space another robot holds, a pose out of reach, a planning failure, a position limit) or stopped while it ran, or a `sync=` partner was stopped. | At rest; it takes the next move. |
| `robot.MoveTimeout` | In a cell with `"admission": "reserve"`, the space the move needs stayed taken past `reserve_timeout`; or a `sync=` partner did not plan its move within `sync_timeout`. | Has not moved. |
| `robot.ProgramStopped` | The program was stopped during the move. | The move is stopped too. |

`MoveTimeout` is a `MoveError`, so `except robot.MoveError` catches both. `MoveError` is a
`RuntimeError` and `MoveTimeout` is also a `TimeoutError`, so `except RuntimeError` and
`except TimeoutError` catch them too. A call given a wrong argument raises an error that is
not a `MoveError`. `ProgramStopped` derives from `BaseException`, so `except Exception` does
not catch it; let it end the program. A move that does not wait (`move_to_joints_async` and
the other `_async` calls) raises a refusal, a stop or a timeout as a `MoveError` in the
program's next wait, sleep or robot call; a timeout raised this way is not a `MoveTimeout`.

```
collision: irb1200/tool would hit scene/shelf (8 mm inside), 42% of the way along the move to waypoint 3
collision: irb1200/link_6 would come within 4 mm of irb1200/base_link (margin 10 mm), 70% of the way along the move to waypoint 1
```

A jog is not refused: it stops short of contact.

### While a motion runs

Every stop brakes along the planned path ([chapter 15](../stops/)), so a path that was clear keeps its stops
clear, and nothing is checked tick by tick. A running path is checked again when the scene
changes. If it is no longer clear, the motion stops at once and ends with an error, raised in a
program as a `robot.MoveError` from the move, like a refusal:

```
collision: the scene changed under the running motion: irb1200/tool would hit scene/shelf (8 mm inside), 42% of the way along the move to waypoint 3. The motion is stopped.
```

A box placed inside the braking distance cannot be avoided: the robot still stops, and the error
says how close the stop itself comes.

### What the margin has to cover

The paths checked are the commanded ones. The margin covers the difference between them and the
real arm:

- the spheres around the links, which read a little large;
- the input shaper, which cuts corners off the plan: on the `rodot`, about 4 mm on a straight
  line shaped in joint space and 0.2 mm in `hybrid` space (chapter 9);
- the real arm's tracking error.

A driver that measures the joints (the ABB over EGM) can stop the arm when it is too far off the
checked path: `max_tracking_error_mm` (chapter 10). It is off by default.

## HTTP and MCP

| | |
|---|---|
| `GET /api/collision` | `enabled`, `margin`, the `bodies` compared, the `held_part`, and the last refusal (`last_refusal`) and stop (`last_stop`) with the pair, the distance and where. |
| `POST /api/collision` `{"enabled": false}` | Turns checking off or on for the moves sent from then on. Not saved: a restart or an edit of `cell.json` restores the cell's value. |
| `POST /api/collision/check` `{"joints": [...]}` | Checks one pose, not a path: `{ "checked", "clear", "closest": { "a", "b", "distance" } }`. |
| `GET /api/collision/geometry` | The shapes compared, for drawing: spheres per link, the scene's boxes, and the chain that places them. |
| MCP `check_path` | A dry run of a path; a collision is reported under `collision`. |

*Show Collision* in the 3D view draws those shapes over the robot, with the pair of the last refusal
in red. Use it to see why a move was refused, or whether a link's spheres are too large.

The VS Code extension has a *Collision Checking* row in its Cell view, with a switch.

## Several robots

Each robot checks its own paths against the scene and itself. Robots in one cell are kept apart
from each other by the shared-space monitor ([chapter 19](../robot-separation/)). Between robots,
a body is named by the robot's name (`left/fr3_link7`), also in `collision.allow`. Robots
attached to a carrier are checked together with the part they hold ([chapter 34](../carriers/)).

## Limits

- **Spheres only.** URDF boxes and cylinders become spheres that contain them, so they read a
  little large. Mesh links need `spheres` in `robot.json`.
- **A move is not routed around by itself.** A blocked move is refused. Only the elbow of a
  seven-joint arm is moved out of the way. For robots with six joints or more a way round can be asked
  for: **Plan** in the web GUI ([chapter 22](../web-gui/#planning-a-way-to-a-target)) or
  `robot.plan_to` in a program ([chapter 12](../motion/#moves-round-obstacles)).
- **Cost.** The check runs before a motion starts, on the planning thread, never in the motion
  tick. It grows with the number of sphere pairs close to each other: a few hundred spheres cost
  milliseconds per move.
