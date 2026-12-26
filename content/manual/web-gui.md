---
title: "The Web GUI"
description: "The web GUI is a page that the controller serves itself. It shows the robot in 3D, jogs it, saves targets and paths, edits and runs programs, arranges the..."
chapter: "22"
weight: 22
---

The web GUI is a page that the controller serves itself. It shows the robot in 3D, jogs it, saves
targets and paths, edits and runs programs, arranges the cell and changes the controller's
settings. This chapter describes the page and where each function is. What the functions do is
described in the chapters named along the way.

Open it at the controller's address, `http://localhost:8080/` on the same computer or
`http://<address of the PC>:8080/` from another one (the port is the one the controller was
started on, chapter [2](../installation/)). Nothing has to be installed. There is no login: see
[Access](../http-api/#access) in chapter 26.

![The Program workspace: the editor on the left with the running line marked, the 3D view with the
tool's trace above the program output in the middle, and the saved targets on the
right](../images/web-gui-program.png)

## How it works

The page is a client of the controller. It reads the robot's state from the controller's WebSocket
and sends requests over HTTP (chapter [26](../http-api/)). Several pages may be open at once,
with the VS Code extension, the phone page and other clients beside them. Each one sees what the
others do, and none takes exclusive control.

- Motion is planned and run by the controller. Closing the page does not stop a running program or
  a move that has started. It stops a jog.
- Programs, targets, paths, variables and settings are files of the cell (chapter
  [4](../projects-and-cells/)), not of the browser. A change made in one client, or in the
  files, appears in the others.
- The browser keeps only the arrangement of the panels and the workspace last shown.

### Several robots

Each robot of a cell has a page of its own, on its own port. The name at the left of the top bar
is the robot the page belongs to. In a cell of several robots it is a list, and choosing another
robot opens that robot's page. Jogging, targets, paths and **Run** act on the page's robot. The
**Cell** workspace shows all of them.

## The top bar

| Item | |
|---|---|
| Robot and cell name | The page's robot. A list in a cell of several robots. While the robot waits for another one, the wait is shown beside it, with the time in seconds |
| **Program**, **Robot**, **Cell**, **Analyze** | The workspaces, described below |
| *Program runs at ...%* | Shown while a program has set its own speed factor (`robot.set_speed`) |
| **Jog** | Opens the jog controls at the right of any workspace that does not have them |
| **Examples** | The example programs of the robot's package, if it has any |
| Program list, **+** | Opens a program, or starts a new one. Programs of the project's shared folder are listed apart |
| **Run** / **Stop** | Runs the open program, or stops the running one |
| **Run together** / **Stop all** | In a cell of several robots: runs the open program's file name on every robot of the cell at once, or stops them all |
| **Speed** | The speed override: 10, 25, 50, 75 or 100 %. It scales every move, also a running one |
| **...** | *Force stop the program*, *Refresh the program list*, *Use JavaScript* / *Use Python*, *Restart the cell* where the controller can do it, *Reset this layout* |
| Gear | Settings |

**Stop** interrupts the program and brakes its motion along the path. *Force stop the program* is
for a program that does not answer **Stop**. Chapter [15](../stops/) describes what each stop
does to the motion.

> **There is no emergency stop in the web GUI.** The page has no button to latch the controller's
> emergency stop or to reset it. When another client latches it, the page shows the message
> *Emergency stop latched*, and every move and jog is refused until it is reset from the VS Code
> extension, a Stream Deck, HTTP or MCP. That latch is a software stop in any case, and does not
> replace the robot's emergency stop circuit.

## Workspaces

A workspace is an arrangement of panels. Drag a panel's tab to move it beside, above or under
another one, drag the borders to resize, and click the square at a panel's corner to enlarge it.
*Reset this layout* under **...** restores the current workspace.

### Program

| Panel | |
|---|---|
| **Editor** | The open program. `Ctrl+S` saves. The line being executed is marked while the program runs. Commands of the `robot` module, target names and user variables are completed as you type |
| **Preview** | What each move line of the program goes to, without running it, and what the last run did there |
| **3D view** | See [The 3D view](#the-3d-view) |
| **Output** | What the program prints and logs, and the error it ended with |
| **Console** | Runs single Python statements in the controller's interpreter. Enter runs, the arrow keys recall, `Ctrl+Enter` is for several lines. A statement such as `robot.move_to_joints(...)` moves the robot |
| **Targets** | The saved targets. **Insert** puts one into the program at the cursor. **Move** goes to it. Its row opens to edit it, also by dragging it in the 3D view ([below](#robot)) |
| **Variables** | The user variables, to read, change, add and remove (chapter [18](../user-data/)) |
| **Commands** | The commands of the `robot` module with their arguments, by category |

**Run** runs what is in the editor. A saved Python program without unsaved edits runs as its file,
and the controller records the run for the Preview panel. Edits that are not saved run too, but
such a run is not recorded. The page asks before it leaves a program with unsaved changes.

**Run together** uses the saved files: each robot runs its own file of that name. It is disabled,
with the reason as its tooltip, while the open program has unsaved changes or a robot has no such
program. Coordinating the programs is described in chapter [20](../robot-coordination/).

The page can also run JavaScript programs (`.js`). They run in the browser page, not in the
controller: they end when the page is closed, and the controller does not list them as running
programs. Use Python for anything that is to run without the page (chapter [17](../programs/)).

### Robot

![The Robot workspace: the jog controls on the left, the 3D view with the collision shapes shown in
the middle, and the Teach panel with the saved targets on the right](../images/web-gui-robot.png)

The jog controls are on the left. The robot moves only while a button is held, and stops when it
is released.

| Control | |
|---|---|
| **Joint** / **Cartesian** | One joint at a time, or the tool along and about the axes of a frame |
| **Continuous** | Moves while the button is held |
| **Step** | Moves at most one step while the button is held: 0.1, 1 or 10, or a typed value, in mm or degrees |
| **To value** | Moves one axis to a typed value, or to the value it has at a saved target, while **Go** is held. With a target chosen, *Hold to go to ...* moves all axes there |
| **Frame** | For Cartesian jogs: Base, Tool, Cell, or a named frame of the cell |
| **Speed** | The jog speed, 1 to 100 % |

Joints are in degrees (mm for a prismatic joint), positions in mm, orientations in degrees.
Jogging is described in chapter [11](../jogging/).

On the right, **Teach** saves the present position, or typed values, as a joint or Cartesian
target. A Cartesian target is saved in the frame chosen above it. *Share with every cell of the
project* writes it to the project's shared targets instead of the cell's own. With *Edit values*
and *Cartesian*, the tool can also be dragged in the 3D view, and **Hold to move** moves the robot
to the values. A saved target's row opens to edit it, to move to it with a joint or a linear move,
to choose the arm pose, or to delete it.

To change a saved target, by its numbers or in the 3D view:

1. Open its row in **Teach**, or in **Targets** of the Program workspace, and press **Edit**. The 3D
   view shows a handle on the target, also when *Targets* is off there. The robot does not move.
2. Drag an arrow to move the target along an axis, or a square between two arrows to move it in a
   plane. Press **Turn** for rings that turn it. *Own axes* uses the target's axes instead of the
   cell's, and *Snap* drags in steps of 10 mm and 15 degrees. The fields follow the handle, and the
   handle follows the fields.
3. Press **Save**, in the row or in the 3D view. **Cancel** leaves the target as it was.

![The target Pick being edited: its handle in the 3D view, dragged up, and its new Z in the
Targets list](../images/web-gui-drag-target.png)

- One target is edited at a time.
- A target saved in a frame keeps it: the numbers are in that frame.
- Dragging a joint target changes its joints. They are solved from the last ones, so the arm stays
  in the same configuration.
- A Cartesian target that stores an arm pose gets the joints for its new place.
- Where the arm does not reach, or a joint would pass its limit, a message says so. On release the
  target goes back to the last pose the arm reached. A typed Cartesian pose is kept with the
  message, because another robot may reach it, and is saved without an arm pose.
- An arm with five joints cannot hold every orientation. A joint target then turns only as far as
  the arm can, and a Cartesian one keeps the orientation asked for (chapter
  [5](../robot-packages/)).

#### Planning a way to a target

**Move** goes straight to a target and is refused when something is in the way. **Plan**, beside it in
**Teach**, looks for a way round what the cell's scene holds and round the cell's other robots. The
button is there for robots with six joints or more.

1. Press **Plan** in the target's row. When a **Move** was refused for a collision, the card under the
   row says what was in the way, and **Find a way** does the same.
2. The controller searches, usually for less than a second, at most for about ten. The arm stays where
   it is. **Cancel** ends the search.
3. The card gives the time and the number of moves. The 3D view draws the line with numbered points,
   and a green arm plays the movement. **Pause** holds the green arm.
4. **Run** moves the robot. **Discard** drops the plan. **Save as path** keeps it as a saved path (chapter
   [13](../paths/)) and leaves the card open.

![A planned way over a wall: the line with its numbered points, the green arm on it, and the card under
the target with Run, Pause, Save as path and Discard](../images/web-gui-plan-target.png)

- The plan starts where the arm stood. When the arm, the target or the active tool has changed since,
  or the way is no longer clear, the card says so and has **Plan again** in place of **Run**.
- **Run** is off while the robot moves, or for another reason the card gives, such as motors that are off.
- When there is no way, the card names the part of the arm, what it is too close to, the distance and
  the margin. That object is red in the 3D view.
- One plan is shown at a time. Planning to another target drops it.

> **Only the scene and the cell's other robots are avoided.** With no floor in the scene, the way may go
> below the robot. Another robot is avoided where it stands: while one moves, nothing is planned, and when
> it has moved into the way since, the card has **Plan again**. The way may pass as near to things as the
> collision margin (chapter [8](../scene-and-collision/)). Look at the green arm before **Run**, above
> all on a real robot. The speed limits, the collision checks and the stops apply as to any other move.

**Paths** puts saved targets in order and runs them without a program: the move to each point, its
speed and rounding, and the arm pose at the start. An open point is dragged in the 3D view as a target
is, and the drawn path follows (chapter [13](../paths/#in-the-web-gui)).

### Cell

![The Cell workspace of a cell with two arms over a table. The side panel shows that the right robot
waits for the zone "station", which the left robot is in, and a clearance of 85
mm](../images/web-gui-cell.png)

This workspace shows every robot of the cell in one scene. The buttons over the view show or hide
the tools' **Traces**, the planned **Paths**, the **Frames**, the **Collision** shapes and the
points of the open **Program**. The side panel lists:

- the robots, and whether each is moving, at rest, waiting, stopped or offline. A waiting robot
  shows what it waits for and which robot has it;
- the **Clearance** between the arms, in mm, in a cell with a shared-space monitor (chapter
  [19](../robot-separation/));
- under **Shared**, the zones, signals and meeting points the programs use (chapter
  [20](../robot-coordination/)).

**Setup** arranges the cell: boxes and models of the scene, robot bases, and frames. Items are
dragged in the view or placed by numbers, in mm and degrees. Nothing changes until **Save**, which
writes `cell.json` and `frames.json`. **Undo**, **Redo** and **Discard** act on the unsaved
changes. Changes to boxes and frames are used at once. Changes to robots take effect when the cell
restarts. Scenes are described in chapter [8](../scene-and-collision/), frames in chapter
[6](../frames/).

### Analyze

![The Analyze workspace: the speed of each joint over an 18.5 s program run, with the peak and its
share of the joint's limit at the right, and the 3D view](../images/web-gui-analyze.png)

The charts show the last five motions, a program run being one: position, speed, acceleration or
jerk of the joints or of the tool, as curves or as a table. The number at the right of a curve is
its peak, in the unit on the left; for a joint, the percentage is its share of the joint's limit.
Pointing at a time shows the arm there in the 3D view, and a click holds that time. The values
come from the stream the page receives. Whether a motion exceeded a limit is for the controller's
limit monitor to say (chapter [9](../limits/)).

**Now** shows the motion that is running, with the program line it comes from. **Pause** holds the
motion so that it can be stepped through with the slider.



## The 3D view

Drag to turn the view, scroll to zoom. The box at the lower left shows the joints in degrees and
the active TCP in mm.

| Button | |
|---|---|
| **Trace**, **Clear trace** | The path the tool has taken |
| **Frames** | The named frames of the cell |
| **Targets** | The saved targets as small axes: a Cartesian target in its frame, a joint target where the active tool is at its joints. Click one for its name; opening a target in **Teach** or **Targets** marks it here. On at first, except on a phone; the browser keeps the choice |
| **Collision shapes** | The spheres and boxes the collision check compares, and the margin in mm (chapter [8](../scene-and-collision/)) |
| **Preview** | The points of the open program, and its last run |
| **Other robots** | The cell's other robots, see-through |
| **Physics** | A simulated table with loose boxes, for the packages that have one. It exists in the page only: the controller does not know the boxes |
| **Tool camera** | A simulated camera on the tool, for the packages that have one |

## Settings

The gear opens the settings. A dot marks a page with unsaved changes.

| Page | |
|---|---|
| **Robot** | The robot package in use and the packages found. **Use** changes the cell's robot and rewrites `cell.json`. In a cell that lists several robots, robots are changed in *Cell > Setup* instead |
| **Motion limits** | `dynamics.json`: speed, acceleration, jerk, longest step and torque per axis, and the corner rounding in mm (chapter [9](../limits/)). For joints the units are deg/s, deg/s², deg/s³, degrees and N·m; for the tool mm/s, mm/s², mm/s³ and mm |
| **Planner** | Planning by keypoints on or off (chapter [12](../motion/)) |
| **Waypoints** | Named positions the controller keeps, of an older kind. Targets are the usual way |
| **Data logging** | Motion data written to an InfluxDB database |
| **Server** | Address, port, allowed host names and sites (chapter [26](../http-api/#access)) |
| **Backup** | Exports settings, waypoints, targets, paths, programs and variables to one file, and imports one |

*Motion limits*, *Planner* and *Waypoints* can be used without saving them (**Try without
saving**); such values last until the controller restarts. *Data logging* and *Server* are used
from the controller's next start.

The access token and the switches of the MCP server are not on these pages. They are set in
`server_config.json` (chapter [27](../mcp-server/)).

**Import** replaces the settings, and programs, targets and paths of the same name. The export file
contains programs and variables as plain text.




## On a small screen

On a page at most 760 px wide, or on a phone held sideways, a workspace shows one panel at a time,
with the panel names at the bottom. The **Robot** workspace keeps the 3D view above the jog
controls. For operating the robot from a phone there is a separate page, chapter
[24](../phone-page/).

## Limits

- **No emergency stop button**, and no reset of a latched one (above).
- **The page follows, it does not guard.** A jog ends when the button is released, when the page
  loses the focus, and when the connection drops. A move started with **Move** or **Run** goes on
  without the page.
- **Anyone who can open the page can use it.** There are no users or roles.
- **Changing the cell from the page** (*Restart the cell* and the list of the project's cells) is
  not available when the controller runs on Windows, or when the cell has a real robot or real
  I/O.
- **Manual reduced mode** is not shown or switched on this page (chapter
  [26](../http-api/#emergency-stop-and-operating-mode)).
- **Physics writes variables.** While **Physics** is on, the page adds the user variables
  `gripper_command` and `gripper_state` for its own simulated gripper.
