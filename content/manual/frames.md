---
title: "Frames"
description: "A cell has one tree of coordinate frames. Every pose is stated in one of them. This chapter describes the tree, user frames in frames.json, robot bases, and..."
chapter: "6"
weight: 6
---

A cell has one tree of coordinate frames. Every pose is stated in one of them. This chapter
describes the tree, user frames in `frames.json`, robot bases, and how poses, targets and
moves are given in a frame.

## The frame tree

| Frame | Parent | Pose |
|---|---|---|
| `cell` | (the root) | |
| `<robot>/base` | `cell` | The robot's `base` in `cell.json` (chapter 4) |
| `<robot>/flange` | `<robot>/base` | The arm's flange, where it is now |
| `<robot>/tool` | `<robot>/flange` | The active tool on the flange (chapter 7) |
| user frames | any frame | `frames.json` |

`<robot>` is the robot's name in the cell: its package id in a cell with `"robot"`. In a cell
of one robot at the origin, its base is the cell frame, so a pose in `<robot>/base` and in
`cell` are the same numbers.

`base` alone always means the calling robot's own base. A pose given without a frame is in
`base`, so programs written before frames existed move as they did.

A frame's pose is the transform from the frame to its parent: a point `p` in `fixture_a` on
`table1` is `T(table1) · T(fixture_a) · p` in `cell`. Poses are composed as rigid transforms,
never by adding Euler angles. A rotation can come back with other angles than it was given
(`rz = 180` as `-180`): compare rotations, not angles.

## frames.json

User frames are defined in the cell folder's `frames.json`, and in the project's
`shared/frames.json` for frames every cell uses. Neither file need exist.

```json
{
  "version": 1,
  "frames": {
    "table1":    { "parent": "cell",   "pose": [800, -300, 0, 0, 0, 90] },
    "fixture_a": { "parent": "table1", "pose": [120, 40, 25, 0, 0, 0] }
  }
}
```

- `parent`: in the cell's file, `cell`, a robot's frame (`left/base`, `left/tool`) or any user
  frame of either file. In the shared file, only `cell` or another shared frame, because every
  cell of the project reads it.
- `pose`: the frame in its parent, `[x, y, z, rx, ry, rz]` in mm and XYZ Euler degrees.
- Both keys are required. Any other key is an error.
- A user frame may not be called `cell` (in any letter case) and may not contain `/`. Names
  are otherwise case-sensitive.
- A frame whose parent is a robot's tool moves with the tool: a part the robot holds.

**A name in both files** is the cell's: the cell's frame overrides the shared one for this
cell, which is how one cell moves a shared fixture for itself. Shared frames hanging on an
overridden frame follow the cell's version.

**Errors** stop the load and name the file and the frame: an unknown parent, a cycle, a
reserved name, a pose that is not six finite numbers, a missing or unknown key, bad JSON.

The controller reads both files at start and again when either changes on disk. A move
already sent keeps the pose it was given: a waypoint added before `table1` moved keeps its old
place.

## Robot bases

Where a robot stands in the cell is its `base` in `cell.json` (chapter 4):

```json
"robots": [
  { "name": "left",  "package": "irb1200", "base": [0, 0, 0, 0, 0, 0] },
  { "name": "right", "package": "irb1200", "base": [1400, 0, 0, 0, 0, 180] }
]
```

Simulated robots can also be placed in *Cell > Setup* (chapter 8).

The controller plans in its robot's base frame. A pose in any other frame is converted into
the base when it enters the controller: when a move is sent, a waypoint added or a target
moved to. Scene boxes (chapter 8) are converted the same way when the scene is read.

## Poses in a frame

### Reading the TCP

```python
robot.get_tcp()                    # the program's active frame (the base unless set)
robot.get_tcp(frame="base")        # the robot's base
robot.get_tcp(frame="cell")        # the cell frame
robot.get_tcp(frame="table1")      # a user frame
robot.get_tcp(frame="right/base")  # another robot's base
```

Over HTTP, `GET /api/tcp?frame=cell` answers `{"tcp": [...], "frame": "cell"}`; plain
`GET /api/tcp` answers in the base. A frame the cell does not have is a `ValueError` in Python
and a 400 over HTTP.

### Moves

`move_to_tcp`, `move_to_tcp_async`, `add_linear_waypoint`, `run_waypoints`,
`run_waypoints_async` and `solve_ik` take `frame=`:

```python
robot.move_to_tcp([0, 0, 50, 180, 0, 0], frame="fixture_a")
```

### The active frame

A program can make a frame its active frame. Poses given without a frame are then in it:

```python
robot.set_frame("fixture_a")
robot.add_linear_waypoint([0, 0, 50, 180, 0, 0])   # in fixture_a
robot.get_tcp()                                     # in fixture_a
robot.get_frame()                                   # "fixture_a"
robot.set_frame("base")                             # back to the base
```

The active frame belongs to the program run. The next program starts in `base`, however this
one ended. HTTP has no active frame: a pose without `frame` is in the base.

### Targets in a frame

A Cartesian target may carry a `frame` (chapter 4):

```json
"pick_a": { "datatype": "RobotPosition", "name": "pick_a", "type": "cartesian", "frame": "fixture_a",
            "tcp": { "position": {"x": 0, "y": 0, "z": 50}, "rotation": {"rx": 180, "ry": 0, "rz": 0} } }
```

- A move to the target goes to where the frame is now.
- A target in a user frame works for every robot that reaches it: a global target in `table1`
  brings two robots at different bases to the same point of the cell.
- A joint target has no frame. Saving one with a frame is refused.
- A Cartesian target saved from a program without a `frame` key is stored in the program's
  active frame; `"frame": None` stores it in the base.
- Targets moved to by name use their own frame, not the program's active one.
- A Cartesian target without a frame may also store the joints it was taught at. They are used
  while they still give its pose; otherwise the pose is solved again.

### The `frames` module

```python
import frames

frames.names()                                  # every frame, sorted
frames.get("table1")                            # {"parent": "cell", "pose": [...], "source": "cell"}
frames.pose("fixture_a", relative_to="cell")    # [x, y, z, rx, ry, rz]
frames.set("table1", [810, -300, 0, 0, 0, 90])  # the parent is kept ("cell" for a new frame)
frames.set("jig", [0, 0, 25, 0, 0, 0], parent="table1")
```

`source` is `root`, `robot`, `cell` or `shared`. `frames.set` saves to the `frames.json` the
frame came from (a new frame goes to the cell's). The calling robot uses it at once; other
robots of the cell read the file within about a second. Scene boxes on the frame move with
it. Robot frames and `cell` cannot be set.

These calls and `frames.teach` (below) are the whole module.

### Over HTTP

```
GET  /api/frames                   -> {"frames": [{"name", "parent", "pose", "source"}, ...]}
GET  /api/frames/table1            -> {"name": "table1", "parent": "cell", "pose": [...], "source": "cell"}
GET  /api/frames/table1?in=cell    -> {"name": "table1", "in": "cell", "pose": [...]}
PUT  /api/frames                   {"name": "table1", "pose": [...], "parent": "cell"}
POST /api/tcp/move                 {"tcp": [...], "frame": "fixture_a"}
POST /api/waypoints/tcp            {"tcp": [...], "frame": "fixture_a"}
POST /api/targets                  {"name", "type": "cartesian", "tcp": {...}, "frame": "fixture_a"}
PUT  /api/targets/<name>           {..., "frame": "fixture_a" | null}
GET  /api/motion/plan?frame=cell   the running plan's path, with its poses in the frame
```

In `PUT /api/targets/<name>`, a `frame` left out keeps the target's frame; `null` puts the
target in the base.

### MCP

`move_to_tcp` and `run_path` take `frame`. `move_to_target` uses the target's own frame, and
`list_targets` shows each target's frame.

## Jogging and teaching in a frame

- **Jogging in a frame.** The Cartesian jog takes a frame: `base`, `tool`, `cell`, a user frame
  or another robot's frame. X, Y and Z move along that frame's axes; Rx, Ry and Rz turn about
  its axes through the TCP. `tool` uses the tool's axes as they were when the jog started. The
  web GUI's **Jog** and **Teach** panels and the phone page have a frame picker, and their
  readouts show the TCP in the picked frame.
- **Teaching a frame from three points.** The origin is the first point, the X axis points at
  the second, and the third picks the XY plane and its +Y side:

  ```python
  frames.teach("table1", origin, x_point, xy_point, parent=None, frame=None)
  ```

  Over HTTP: `POST /api/frames/teach` with `name`, `origin`, `x_point`, `xy_point` and optionally
  `parent`, `frame` (the frame the points are given in, default `base`) and `save` (`false`
  previews the result without saving).
  In the web GUI: *Teach a frame from three points* in the **Teach** panel, see
  [the example](#example-teaching-a-table).
- **Setup.** *Cell > Setup* (chapter 8) adds, places, renames and removes the cell's own frames
  and saves them to its `frames.json`. The project's shared frames are listed there but not
  edited, because other cells use them.
- **The 3D views** draw the robot at its base in the cell, each user frame as labelled axes,
  and scene boxes and targets in their own frames.

### Example: teaching a table

A table stands turned in the cell, and its frame is to have its origin in one corner and its X axis
along the front edge. In the web GUI, on a simulated `rodot`:

1. Click **Robot** in the top bar. In the **Jog** panel choose **Cartesian**.
2. In the **Teach** panel at the right choose **Cartesian** too, and open *Teach a frame from three
   points*. Type the name `table1`. The list beside it is the parent; leave it at `cell`.
3. Jog the tool's tip to the corner and click **Record origin**. To go to a known coordinate, choose
   **To value** in the Jog panel, type the value and hold **Go** beside the axis. Here the corner is at
   X 170, Y -60, Z 100.
4. Jog to a second point on the front edge (220, -30, 100) and click **Record +X**. The farther it is
   from the corner, the less an error in touching it turns the frame.
5. Jog to any point of the table on the side where Y is to be positive (150, -20, 100) and click
   **Record XY**. The panel now gives the frame's pose, before anything is saved: origin at the corner,
   turned 31 degrees about Z.

   ![The Teach panel with the frame name table1, the three recorded points, the resulting pose and the Save Frame button; the green trace in the 3D view shows the tool's way between the points](../images/frames-teach.png)

6. Click **Save Frame**. The frame is written to the cell's `frames.json` and can be used at once.
7. Click **Cell** and switch **Frames** on. The axes of `table1` stand at the corner. Check that X, in
   orange, runs along the edge and that Z points up.

   ![The frame table1 in the Cell workspace: its label at the corner that was touched, X in orange along the table's edge, Y and Z beside it](../images/frames-cell.png)

If Z points down, the third point was on the wrong side of the edge: record the three points again.
**Save Frame** is then **Overwrite Frame**. With `table1` chosen as the frame in the **Jog** panel, X, Y
and Z move along the table's own axes. Teaching a frame in VS Code is in
[chapter 23](../vscode-extension/).

A robot opened by itself in the browser demo has no cell: a target or pose in any frame other than
`base` is refused there. The demo's two cells have their frames.
