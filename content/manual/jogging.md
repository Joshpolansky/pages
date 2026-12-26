---
title: "Jogging"
description: "Jogging moves the robot by hand from a client: one joint, or one axis of a frame, for as long as a button is held. It is used to bring the arm to a place..."
chapter: "11"
weight: 11
---

Jogging moves the robot by hand from a client: one joint, or one axis of a frame, for as long as
a button is held. It is used to bring the arm to a place, to teach a target and to recover after
an error. This chapter describes the modes, the frames, what ends a jog, and the web GUI's Jog
panel.





## Kinds of jog

A jog is either a **joint** jog, which turns one joint, or a **Cartesian** jog, which moves the
tool along or about one axis of a frame. Each has three modes:

| Mode | Joint jog | Cartesian jog |
|---|---|---|
| Continuous | Turns until the button is released | Moves until the button is released |
| Step | Turns by a step, in degrees (mm for a prismatic joint) | Moves by a step: mm along X, Y, Z; degrees about RX, RY, RZ |
| To value | Turns to a joint value | Moves until one coordinate has a value |

The arm moves only while the button is held, in every mode. Released during a step or a move to a
value, it brakes to rest where it is and does not finish the distance.

The **jog speed** is a fraction of the velocity limits in `dynamics.json`
([chapter 9](../limits/)). Acceleration and jerk stay at their limits. The operator's speed
override ([chapter 12](../motion/)) applies on top: a jog at 50 % with the override at 50 % runs
at 25 % of the limits.

## Frames

A Cartesian jog moves along the axes of the chosen frame. Rotations always turn the tool about
its TCP, so the TCP stays where it is.

| Frame | X, Y, Z | RX, RY, RZ |
|---|---|---|
| Base | The robot base's axes | The robot base's axes |
| Tool | The active tool's axes | The tool's own axes |
| Cell | The cell's axes | The cell's axes |
| A user frame | That frame's axes | That frame's axes |

- The frame's axes are read when the jog starts. A tool jog keeps the direction the tool had then.
- To value sets the coordinate **in the chosen frame**: X = 95 in the cell frame moves the TCP to
  95 mm along the cell's X. It is refused in the tool frame, in which the TCP is always at zero.
- A continuous or step rotation turns the tool about one axis of the frame. It does not add to one of
  the Euler angles shown ([chapter 3](../conventions/)), so more than one of them can change. To
  value sets one Euler angle.

User frames are defined in `frames.json` ([chapter 6](../frames/)).

## What ends a jog

- The button is released, the pointer leaves it, or the window loses focus.
- **A limit.** A continuous jog comes to rest at the joint's position limit
  ([chapter 9](../limits/)), at the edge of the arm's reach, or where the collision margin begins
  ([chapter 8](../scene-and-collision/)). This is not an error. A joint without a limit on one
  side turns at most 180 degrees that way in one jog.
- **A rotation** of the tool turns at most 170 degrees in one jog.
- **The connection.** A client confirms about once a second that it still jogs. When this stops for
  2 to 3 seconds, or the client's connection closes, the controller stops the arm and reports
  `Jogging stopped: connection timeout`.
- Another stop ([chapter 15](../stops/)).

A jog does not start:

- while the emergency stop is latched (`Emergency stop latched: reset it before moving`);
- while motion is held;
- on a robot attached to a carrier ([chapter 34](../carriers/)) or riding with a moving frame
  ([chapter 33](../moving-frames/));
- in a cell with guarding configured, in automatic mode. In manual reduced mode the tool and the
  flange stay below the cell's reduced speed (250 mm/s unless the cell sets another).

### Seven joints

A seven-joint arm can move with its tool standing still. The Jog panel then has a **Tool stays
still** section that swings the elbow, and a Cartesian jog uses the spare joint to pass a joint
limit or an obstacle. [Chapter 5](../robot-packages/) describes the rules for the spare joint.

## In the web GUI

The Jog panel is on the left of the **Robot** workspace. The **Jog** button in the top bar opens it
in the other workspaces.

1. Choose **Joint** or **Cartesian**.
2. Choose **Continuous**, **Step** or **To value**.
3. For a Cartesian jog, choose the **Frame**: Base, Tool, Cell or a user frame. The values shown are
   the TCP in that frame. With Tool chosen they are the TCP in the base, greyed.
4. Set the **Speed**, 1 to 100 %. It is 50 % when the page opens.
5. Hold **−** or **+** beside a joint or an axis.

For **Step**, choose 0.1, 1 or 10, or type a step in mm or degrees. For **To value**, type the value
and hold **Go** beside the axis. **Go to** can also name a saved target: the arm then moves to it
while the button is held.

### Teaching a target

The **Teach** tab of the Robot workspace saves where the arm is:

1. Choose **Joint** or **Cartesian**: whether the target stores joint values or a tool pose.
2. With **Current position**, jog the arm to the place. With **Edit values**, type the numbers.
3. Type a name and press **Save target**. **Share with every cell of the project** saves it in the
   project's shared folder instead of the cell ([chapter 4](../projects-and-cells/)).

A Cartesian target is saved in the frame chosen in the Jog panel when that is the cell or a user
frame, and in the base otherwise. A target saved in a user frame moves with the frame. A Cartesian
target taught from the current position also stores the joints, which a later joint move to it
prefers ([chapter 12](../motion/)).

### Walkthrough: jog to a place and save it

The pictures show a simulated `rodot`, in the cell that [chapter 2](../installation/) sets up.
[Chapter 23](../vscode-extension/) describes the same task in VS Code.

1. Open the **Robot** workspace: **Jog** on the left, **Teach** on the right.
2. In the **Teach** tab, open **Defaults**, the starter targets of the robot package, and press **Move**
   beside *Reach 4*. The arm moves there by itself, without the button being held. From there it has
   room to jog in every direction.
3. In the Jog panel, choose **Cartesian** and **Continuous**. The frame is **Base**.
4. Hold **+** beside **X**. The arm moves along the base's X for as long as the button is held. The
   value beside **X** counts up, and the green trace shows the way of the TCP.

   ![The Jog panel with + held beside X at 229.54 mm, and the arm in the 3D view with a straight green trace](../images/jogging-hold-button.png)

5. Choose **To value** for an exact place. Type `200` in **Value** and hold **Go** beside **X** until the
   arm rests. Do the same with `-40` for **Y** and `120` for **Z**. The value applies to the axis whose
   **Go** is held.

   ![The Jog panel in To value mode: X 200.00, Y -40.00 and Z 120.00 mm, with a Go button beside each axis](../images/jogging-to-value.png)

6. In the **Teach** tab, choose **Cartesian** and **Current position**. The numbers there are those that
   will be saved.
7. Type the name `Corner 1` and press **Save target**. A message names the file, and the target appears
   under **Saved targets** with its own **Move** button.

   ![The Teach tab after saving: a green message that Corner 1 was saved to targets/rodot.json, and Corner 1 in the list of saved targets](../images/jogging-target-saved.png)

8. Save three more the same way: `Corner 2` at X 240, Y -40; `Corner 3` at X 240, Y 40; `Corner 4` at
   X 200, Y 40, all at Z 120. The walkthrough of [chapter 13](../paths/) uses them.
9. Press **Move** beside *Corner 1* to go back to it.

## Other clients

- The phone page has joint, base, tool and other frames, and opens at 25 % speed
  ([chapter 24](../phone-page/)).
- The VS Code extension has a Jog drawer in its 3D view ([chapter 23](../vscode-extension/)).
- There is no jog call in Python: a program moves with the calls of [chapter 12](../motion/).
- The MCP server has no jog tool ([chapter 27](../mcp-server/)).

### Over the WebSocket

A client of its own jogs over the controller's WebSocket, `/ws`. There is no HTTP route for it.
Each message is one JSON object:

```json
{ "command": "jog_start", "cartesian": true, "axis": 2, "direction": 1, "mode": 1, "value": 10, "speed": 0.5, "frame": "cell" }
```

| Field of `jog_start` | |
|---|---|
| `cartesian` | `true` for a frame's axis, `false` for a joint |
| `axis` | Counted from 0: a joint, or X, Y, Z, RX, RY, RZ |
| `direction` | 1 or -1 |
| `mode` | 0 continuous, 1 step, 2 to value |
| `value` | The step or the value, in mm or degrees |
| `speed` | More than 0, up to 1: a fraction of the velocity limits |
| `frame` | `base`, `tool`, `cell` or a user frame. Left out: X, Y, Z of the base and RX, RY, RZ of the tool |

After `jog_start` the client sends `{"command": "jog_heartbeat"}` once a second for as long as the
button is held, and `{"command": "jog_stop"}` at its release. The controller answers `jog_start`
with a `jog_response`. A jog it cannot start is answered with a `jog_rejected` that has a `status`
and a `message`.

## Limits of jogging

- One axis moves at a time.
- A jog cannot start while a program or another client moves the robot.
- A Cartesian jog keeps the arm's configuration. To change it, use a joint jog or a joint move.
- Near a singular configuration, a small movement of the tool needs a large movement of the
  joints. The jog is slowed by the joints' velocity limits, or stops. Jog a joint to leave it.
