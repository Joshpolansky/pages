---
title: "Saved Paths"
description: "A saved path is an ordered list of waypoints that is kept in the cell and run without a program: from the web GUI, the VS Code extension or over HTTP. A..."
chapter: "13"
weight: 13
---

A saved path is an ordered list of waypoints that is kept in the cell and run without a program:
from the web GUI, the VS Code extension or over HTTP. A program can run one too. This chapter
describes the file, how the arm starts a path, and each way to edit and run one.

## The file

Each path is one file, `paths/<name>.json` in the cell folder. The key `paths` of `cell.json` names
another folder ([chapter 4](../projects-and-cells/)).

```json
{
  "version": 1,
  "speed": 50,
  "path_mode": "linear",
  "waypoints": [
    { "name": "start", "joints": [-38.66, -31.32, 83.49, -45.37, -61.38, 25.88] },
    { "pose": [230, -40, 120, 0, 0, 0], "blend": 10 },
    { "pose": [230, 40, 120, 0, 0, 0], "move": "linear" },
    { "pose": [170, -40, 120, 0, 0, 0] }
  ]
}
```

| Key | |
|---|---|
| `speed` | Percent of each move's velocity limits, more than 0 to 100. The speed override applies on top |
| `path_mode` | `linear` (default) or `smooth` ([chapter 12](../motion/)). `spline` is refused |
| `configuration` | The arm's joints at the start of the path (below) |
| `waypoints` | The waypoints, in order |

Each waypoint has exactly one of these:

- `target`: the name of a saved target. It is looked up when the path runs, so an edited target
  changes every path that uses it.
- `pose`: `[x, y, z, rx, ry, rz]` of the active tool in the robot's base, in mm and degrees.
- `joints`: one value per joint, in degrees.

And these, all optional:

- `move`: `joint` or `linear`. Without it, joints and joint targets are reached by a joint move, and
  poses and Cartesian targets by a linear move.
- `blend`: the corner rounding at this waypoint in mm. At 0 the arm stops there. Without it, the
  cell's default applies.
- `name`: a label for a pose or joints.

A path's name has letters, digits, `_`, `-`, `.` and spaces. Two names that differ only in upper and
lower case are one name on Windows, and the second is refused.

## How a path starts

A tool pose can usually be reached in several arm configurations. Without `configuration`, the arm
takes the solution of the first waypoint nearest to where it stands, so the same path can run
differently from different places. A path that starts with a `joints` waypoint does not depend on it.

`"configuration": { "joints": [...] }` fixes the start. The run then begins with a joint move to
those joints. They must put the tool on the first waypoint, within 1 mm and 1 degree; otherwise the
run is refused and the configuration must be chosen again. On a robot with a spare joint,
`{ "swivel": 60 }` names the elbow's angle in degrees instead, and the joints are found at run time.



## Running

A path runs as one motion. All its waypoints are resolved before anything moves: when a target does
not exist, or a move is impossible, the whole run is refused and the message names the waypoint:

```
waypoint 1 (nope): Target not found for robot 'rodot': nope
```

A path does not start while the arm moves or has motion queued, during a jog, under an emergency stop,
or while a program has added waypoints that it has not run. A run uses its own speed and path mode,
and leaves the program's settings as they are.

## In the web GUI

The **Paths** tab is beside **Teach** in the **Robot** workspace.

- The list at the top chooses the path. The buttons beside it rename and delete it, and **+** makes a
  new one.
- **Run** runs the path, and becomes **Stop** while the robot moves.
- **Add target…** adds a saved target to the end. **Add current** adds where the arm is now.
- Drag a waypoint to reorder. Its **Joint** or **Linear** button changes the kind of move. Click its
  name to open it: **Rounding** sets the blend, **Go to** moves the arm to this waypoint alone, and
  **Run from here** runs the rest of the path.
- **Speed** is in percent. **Corners** chooses **Blended** (`linear`) or **Smooth**.
- **Start arm pose** is **Nearest** without a configuration and **Chosen** with one.

The 3D view draws the line the tool will follow, with its rounded corners and numbered waypoints. The
small axes at a waypoint show how the tool stands there: X red, Y green, Z blue. A
path that cannot be planned is drawn dashed, with the waypoint it fails at in red and the reason in
the panel.

To change where a waypoint is:

1. Click its name in the list, or its number in the 3D view. Its values open in the list, and a handle
   is on it in the 3D view. The robot does not move.
2. Drag the handle, or type values ([chapter 22](../web-gui/#robot) describes the handle). The line is
   planned again as you drag, so it shows the path as it will be. **Run** waits until the change is saved
   or cancelled.
3. Press **Save** or **Cancel**. Opening another waypoint asks to save first.

![Waypoint 5 being dragged up: the line follows its new place, and Run is off until the change is saved](../images/paths-drag-point.png)

- A waypoint that names a saved target changes that target. Every waypoint on it moves, and so does
  every other path and program that uses it.
- A waypoint with its own pose or joints changes in this path only.
- When the first waypoint moves, a chosen start arm pose is cleared, because it belonged to the old place.

**Choose…** opens the start configurations of the path in the 3D view as transparent arms. Each has a
card that says whether the whole path runs from it and how long it takes. The arrow keys move between
them, **Use** saves the chosen one, and Esc closes the view. The robot does not move meanwhile.

A way that the controller found round an obstacle can be saved as a path too: **Save as path** on the card
of a planned move ([chapter 22](../web-gui/#planning-a-way-to-a-target)). It begins with a joint move
to where the arm stood when it was planned. That first move is a plain one, which nothing leads round
anything.

The VS Code extension has a Paths view with the same functions
([chapter 23](../vscode-extension/)). The browser demo has this panel too, with a path to run for
each robot ([chapter 28](../browser-demo/)).

### Walkthrough: make and run a path

This continues the walkthrough of [chapter 11](../jogging/), with its targets `Corner 1` to
`Corner 4`. The arm stands at `Corner 1`.

1. In the **Robot** workspace, open the **Paths** tab and press **New path**. Type the name `square` and
   press Enter.
2. Choose `Corner 1` under **Add target…**, then `Corner 2`, `Corner 3`, `Corner 4` and `Corner 1` again.
   The 3D view draws the line as it grows. The targets are Cartesian, so each move is **Linear**.
3. Click the name *Corner 3* to open it, and type `5` in **Rounding**. The arm then rounds this corner,
   beginning 5 mm before it.
4. Type `30` in **Speed**. Each change is saved at once.

   ![The Paths tab with the five waypoints of square, Corner 3 open with a rounding of 5 mm, and the square with numbered corners in the 3D view](../images/paths-edit.png)

5. Press **Choose…** beside **Start arm pose**. Each card is one arm configuration at the first
   waypoint. A green line says that the whole path runs from it, and how long that takes; a red one names
   the waypoint it fails at. Here the first two are the same arm pose, and *Configuration 2* fails.

   ![Cards below the 3D view: As it runs now and Configuration 1 with "whole path OK, 7.8 s", Configuration 2 with "fails: waypoint 2"](../images/paths-start-pose.png)

6. Select *Configuration 1* with the arrow keys and press **Use**. **Start arm pose** now says **Chosen**:
   the path starts in this configuration wherever the arm stands.
7. Press **Run**. The button becomes **Stop** until the arm is at the last waypoint.

   ![The path running: a red Stop button, and the TCP on the line between waypoints 3 and 4](../images/paths-run.png)

To go through part of the path again, open a waypoint and press **Run from here**. In VS Code, the Paths
view does the same ([chapter 23](../vscode-extension/)).

## In Python

```python
import robot

robot.run_path("square")                    # waits for the end
robot.run_path("square", start=2)           # from the third waypoint
robot.run_path_async("square")
robot.wait_for_motion_finished()
```

The program's earlier moves finish first. A path or target that does not exist, or a `start` past the
last waypoint, raises `RuntimeError`:
`run_path("square"): The path has 4 waypoints, no waypoint 10`. A path that cannot start or cannot be
planned raises `robot.MoveError`. A run from a later waypoint ignores the configuration.

## Over HTTP

| Route | |
|---|---|
| `GET /api/paths` | Every path. A file that cannot be read has an `error` |
| `GET`, `PUT`, `DELETE /api/paths/<name>` | One path. The body of `PUT` is the file's content |
| `POST /api/paths/<name>/rename` | `{"to": "new name"}` |
| `POST /api/paths/<name>/run` | `{"start": 0}`: from a waypoint, counted from 0 |
| `POST /api/paths/<name>/move` | `{"index": 2}`: to one waypoint only |
| `POST /api/paths/<name>/configurations` | `{"seeds": 64, "max": 12}`: start configurations, each with whether the path runs from it (`ok`, `error`) and its `duration` in seconds. Nothing moves |
| `POST /api/paths/<name>/preview` | `{"frames": 200}`: the joints along the path, `frame_step` seconds apart. Nothing moves |
| `POST /api/paths/<name>/route` | `{"frames": 300}`: the line the tool follows, in mm in the base. Nothing moves. With `"path": {...}`, that path is planned instead of the saved one, and is not saved |

```powershell
$base = "http://127.0.0.1:8080"
Invoke-RestMethod "$base/api/paths/square/run" -Method Post -ContentType "application/json" -Body '{"start": 0}'
```

A run is answered as it starts, with the number of `moves`. The status is 404 for an unknown path or
target, 400 for a path without waypoints or a wrong `start`, and 409 when the robot is not free.

## Limits

- A path has no logic, outputs or waits. Use a program ([chapter 17](../programs/)) for those.
- Poses in a path are in the robot's base. For a pose in another frame, use a target saved in that
  frame.
- The MCP tool `run_path` runs a list of waypoints that the agent gives, not a saved path.
