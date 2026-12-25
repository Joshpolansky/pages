---
title: "Tools and Payload"
description: "A robot can carry several tools on its flange, and one of them is active. Every pose the controller takes or reports is the pose of the active tool's point..."
chapter: "7"
weight: 7
---

A robot can carry several tools on its flange, and one of them is active. Every pose the
controller takes or reports is the pose of the active tool's point, the TCP. This chapter
describes defining tools, switching between them, and telling the controller what the arm
carries.

## Defining tools

Tools are defined in `cell.json` (in a robot's entry, in a cell with `"robots"`):

```json
"tools": {
  "gripper": { "pose": [0, 0, 120, 0, 0, 0], "mass": 0.8, "center": [0, 0, 60] },
  "camera":  { "pose": [115.1, -1.3, 78.0, 0.01, -29.71, 89.78] }
},
"tool": "gripper"
```

| Key | |
|---|---|
| `tools.<name>.pose` | The tool's frame on the flange, `[x, y, z, rx, ry, rz]` in mm and XYZ Euler degrees, in the frame of the robot's tool link. Required. |
| `tools.<name>.mass` | The tool's mass, kg. Optional, with `center`. |
| `tools.<name>.center` | The tool's centre of gravity, `[x, y, z]` in mm, in the **flange's** frame. Optional, with `mass`. |
| `tools.<name>.spheres` | The tool's shape for collision checking, `[[x, y, z, radius], ...]` in mm, in the flange's frame (chapter 8). |
| `tool` | The tool active when the controller starts. Default `flange`. |

- `flange` always exists, at zero: the robot's tool link itself. It cannot be defined.
- Without any tools, the active tool is `flange`.
- A tool entry that is not a pose, or a `tool` that names no tool, stops the controller at
  start with an error that names the tool:

  ```
  cell.json: tool: no tool named "welder" in tools
  ```

- The controller does not remember the active tool. Every start is as `cell.json` says.
- `cell.json` is read at start. After editing `tools`, restart the controller.

### The flange's axes

A tool's pose is given in the frame of the robot's tool link. Which axis points out of the
flange depends on the robot package:

| Package | Tool link | Out of the flange |
|---|---|---|
| `irb1200` | `tool0` | Z, as ABB's `tool0` |
| `fr3` | `fr3_hand_tcp` | Z, as Franka's, at the fingers |
| `rodot` | `tool0` | X |
| `so101` | `gripper_frame_link` | the package's own frame at the jaw; check it in the 3D view |

A tool along the flange's axis, 120 mm long, is `[0, 0, 120, 0, 0, 0]` where Z is out of the
flange and `[120, 0, 0, 0, 90, 0]` where X is. A tool written for the wrong convention points
sideways, and poses with the tool pointing down turn the wrist half a turn.

If the active tool's body already overlaps a link of the robot where the robot stands, the
controller logs a warning when the tools or the collision settings are applied:

```
Collision: Tool "gripper" starts 14 mm inside irb1200/link_5: a move may leave it but not go deeper. Its spheres or the link's are too big, or allow the pair in cell.json
```

## The active tool

```python
import robot

robot.set_tool("gripper")
robot.get_tool()                                # "gripper"
robot.move_to_tcp([300, 0, 200, 180, 0, 0])     # the gripper's point goes to this pose

robot.set_tool("camera")
robot.move_to_tcp([300, 0, 400, 180, 0, 0])     # now the camera's
```

Changing the tool does not move the arm. The joints stay where they are, and the reported
pose becomes the new tool's.

With a tool active, all of these are the tool's:

- `get_tcp`, and the `tcp` in the status the controller broadcasts;
- `move_to_tcp`, linear and TCP waypoints, and joint waypoints given as a pose;
- `solve_ik`;
- Cartesian jogs: x, y and z move the tool's point, and rx, ry and rz turn the tool about its
  own axes through its point;
- the `tcp` of a trigger event and of a camera capture;
- the Cartesian speed limit (`CART`, chapter 9): it holds the speed of the tool's point. A long
  tool turned about the wrist moves its point much further than the flange, and it is the
  point that is held to the limit.

### Only at rest

`set_tool` works only while the arm stands still with nothing queued: no motion running,
settling or queued, no jog, and no waypoints waiting for `run_waypoints`. Otherwise it raises
`ValueError` and nothing changes:

```
Tool not changed: the robot is moving or has motion queued. A tool can only change while the arm stands still: wait for the motion to finish, or stop it
Unknown tool "welder" (defined: camera, flange, gripper)
```

In a program, wait first:

```python
robot.add_linear_waypoint(p1)
robot.add_linear_waypoint(p2)
robot.run_waypoints_async()
robot.wait_for_motion_finished()
robot.set_tool("camera")
```

A tool cannot change in the middle of a path. A change of tool drops the path triggers that
have not fired ([chapter 14](../triggers/)): add triggers after `set_tool`.

### Tools and targets

A target carries no tool. A Cartesian target is a pose, and a move to it puts the **active**
tool at that pose: the same target reached with two tools ends at two arm positions. A joint
target does not depend on the tool. Make the tool active that a target was taught with before
moving to it.

### From outside a program

| | |
|---|---|
| `GET /api/tool` | `{ "tool": "gripper", "pose": [...], "payload": { "mass": 1.2, "center": [0, 0, 30] }, "tools": { "flange": { "pose": [...] }, ... } }` |
| `POST /api/tool` `{"name": "camera"}` | Sets the active tool. 404 for an unknown tool; 409 while the arm is not at rest or a program runs. |
| `GET /api/status` and the status broadcast | `"tool"` next to `tcp`. |
| MCP | `get_robot_state` has `tool`; `get_robot_info` has `tool` and `tools`; `set_tool {"name": ...}` sets it. |

The browser demo has the same routes, but no `cell.json`: only `flange` exists there.

## Mass and payload

The controller can be told what the arm carries: the tool's own mass, and the part it holds.

```python
robot.set_tool("gripper")            # brings the gripper's own mass with it

robot.move_to_tcp(pick)
robot.gripper.close()
robot.set_payload(1.2, [0, 0, 30])   # the part: kg, and its centre in the active tool's frame, mm
robot.move_to_tcp(place)
robot.gripper.open()
robot.clear_payload()                # nothing held
```

**No motion is limited by it yet.** Moves are the same with and without a payload. The limit
monitor counts it in when it computes joint torques (chapter 9).

- A tool's `center` is in the **flange's** frame. `set_payload`'s centre is in the **active
  tool's** frame: `[0, 0, 0]` is a part centred on the tool's point.
- Two tools mounted at once are both on the arm, whichever is active. Give each of them the
  mass and centre of everything mounted.
- A tool that is part of the robot's URDF, such as the SO-101's gripper, has its mass counted
  there. Give it no `mass`.
- A part is a point mass at its centre. Moments of inertia are not modelled.
- A payload changes only at rest, as a tool does (`ValueError` otherwise). `set_payload`
  replaces the payload; it does not add to it.
- A payload stays until `clear_payload` or the end of the program, however it ends, and through a
  change of tool. The next program starts with none: a program that begins with a part in the
  gripper calls `set_payload` itself. The same holds for `robot.hold` (chapter 8).
- A payload is set from programs only; there is no HTTP or MCP call for it.

## Limits

- A tool selector in the jog panel and in the VS Code extension is not built. `POST /api/tool`
  is there for one.
- The active tool is not remembered across a restart, and `tools` is not reloaded without one.
- The ABB EGM driver sends joints; the robot controller's own tool data is not used.
