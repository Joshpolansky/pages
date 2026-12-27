---
title: "The VS Code Extension"
description: "The Actuate extension for Visual Studio Code edits, runs and debugs robot programs, and works the robot from the same window: targets, paths, variables..."
chapter: "23"
weight: 23
---

The Actuate extension for Visual Studio Code edits, runs and debugs robot programs, and works the
robot from the same window: targets, paths, variables, jogging, a 3D view and the cell's setup. It
can start a controller of its own for the open cell, or connect to one that is already running.

The first half of this chapter describes the extension. The second half is a set of
[walkthroughs](#walkthroughs) with pictures, from an empty window to a program that has been
debugged and corrected.






## Requirements and installation

- VS Code 1.101 or later. In a browser version of VS Code the extension can connect to a
  controller, but cannot start one.
- The package file for your platform that you were given,
  `actuate-vscode-<version>-<platform>.vsix`. It contains the controller and its Python runtime.
  Chapter [2](../installation/) says how to install it and whom to ask for it. It is not offered
  for public download.
- Optional: the Python extension with Pylance, for completion of the `robot` module.

On a platform without a package, connect to a controller on another computer by its address. A
controller that was given to you separately can be named in `actuate.controllerPath`.

## Starting

1. Open a cell's folder, or a project folder with several cells (chapter
   [4](../projects-and-cells/)). **Actuate: New Project...** makes a new one for a robot
   package, and **Actuate: Open Example Project...** copies an example.
2. Trust the workspace when VS Code asks. The extension then starts its controller, called the
   *virtual controller*, on the cell and connects to it. Its log is in the output *Actuate
   Controller*.
3. Open a program in `programs` and press **Run Program** in the editor's title bar, or F5 to
   debug it.

The virtual controller listens on the cell's port, 8080 unless `server_config.json` says
otherwise. If the port is taken, the extension asks before it uses another one.

In an untrusted workspace the extension starts no controller, and ignores the workspace's values
for its settings. Connecting by address, browsing and editing work.

### Connecting to another controller

**Actuate: Connect to Controller...** asks for an address such as `http://192.0.2.20:8080`.
**Actuate: Add Remote Controller...** saves one under *Setup*, *Remote controllers* in the Cell view. For
the second robot of a cell, use that robot's port. The next time the project is opened, the
extension returns to the last remote controller instead of starting its own.

## The views

The Actuate icon in the activity bar opens these views.

| View | |
|---|---|
| **Cell** | The cell in use; click it to work in another. Below it its robots and what each does: click one to work with it (while the one you work with moves, a click stops it), the speed, and the motors, the gripper, collision checking and an ABB robot controller, each where the cell has it. **Setup** has the robot, the hardware and the controller. **Open Jog** and **Open 3D View** are in its title |
| **Programs** | The cell's programs, the examples first, then the other robots' and the shared ones. Click one to open it; its keys run or debug it. A program in a robot's own folder runs on that robot |
| **Targets** | The saved targets: the robot's own, the project's and the package's read-only defaults. Move to one, or **Plan Move** to it round what is in the way (below), teach it again, rename, copy, delete, insert it into the program, choose the arm pose, or drag it to another place (**Edit in 3D View**; nothing is written until **Save**) |
| **Paths** | The saved paths and their waypoints: run a path, or run it from a waypoint, add the present position, drag a waypoint in the 3D view, set the move and the rounding (chapter [13](../paths/)). The path you click is drawn in the 3D view |
| **Variables** | The user variables (chapter [18](../user-data/)) |

Further panels open from the Command Palette: **Open 3D View** (every robot of the cell, one of them worked with: click another to change; **Show** picks what is drawn), **Open Jog** (the same with its Jog drawer open: the jog
controls, moving to typed values while a button is held (chapter [11](../jogging/)), and on a
seven-joint arm the elbow (chapter [5](../robot-packages/))), **Show Cell in
3D View** (what the robots share, beside the scene), **Set Up Cell**, **Open Motion** (a tab beside Output: charts of the last five
motions, and under **Now** the move being made, which on a simulated robot can be paused and stepped
through), **Open Controller Settings** (motion limits, planner, data logging and server; also the gear
of **Setup**; what is not saved waits for its robot while you work with another) and **Open Python Console**. They show the same things as the web GUI's panels (chapter
[22](../web-gui/)).

### Planning a way to a target

**Move To** goes straight to a target. When something is in the way it is refused: a message names what
blocks and offers **Find a Way**. **Plan Move**, beside it on the target's row, and **Plan** on the chosen
target's box in the 3D view look for a way round without trying the move first.

1. The 3D view shows the search, then the way that was found: a green arm moves along it. Nothing has moved yet.
2. **Run** moves the robot along it. **Save as path** keeps it as a saved path.

![The 3D view with a planned way from a machine over a beam to a rack: numbered points, the green arm above the beam, and the card Found a way with Run, Pause, Save as path and Discard](../images/vscode-plan-target.png)

Chapter [22](../web-gui/#planning-a-way-to-a-target) says what the card can show and what the planner does
not know. A robot with fewer than six joints cannot plan, and has no Plan buttons.

The status bar shows, from the left: the cell and its mode, the controller process while it starts
or has failed, the emergency stop, the hardware and whether it follows, the motion and the running
program, and the speed override.

## Programs

- **Running.** **Run Program**, **Stop Program** and **Kill Program (restart interpreter)** are in
  the editor's title bar. The running line, and the line whose motion is executing, are marked.
  Output goes to *Actuate Program*. Chapter [17](../programs/) describes running and stopping.
- **Help while writing.** The controller writes `robot.pyi`, the description of the `robot`
  module, to the cell's `programs` folder. **Regenerate robot.pyi** writes it again. Target names
  and `UserData` variables are completed, and a name that is no target is marked.
- **Actions on a line.** Above a line that names a target: *Move now*, *Reveal target*, *Show in
  3D*. *Move now* moves the robot.
- **Preview.** At the end of each move line, the extension shows what it moves to, without running
  the program: the target and its frame, the pose in mm, or where a computed point went in the
  last run.
- **Checks on project files.** `cell.json`, targets, limits and settings files are checked while
  they are edited.

### Debugging

F5, or **Debug Program**, runs the program under the debugger: breakpoints, pause, step over, into
and out, the variables, and the debug console. **Attach Debugger to Running Program** debugs one
that is already running. A launch configuration has these settings:

```json
{
  "type": "actuate",
  "request": "launch",
  "name": "Debug Program",
  "program": "${file}",
  "stopOnEntry": false,
  "breakOnException": false
}
```

> **Pausing a program does not stop the robot.** Motion that is already executing continues.
> **Stop Motion** in the debug toolbar stops it. An expression typed in the debug console is
> evaluated in the program, so `robot.move_to_joints(...)` typed there moves the robot.

## Simulation or the real robot

The *Hardware* row of the open cell, or **Actuate: Select Hardware...**, chooses *Simulation* or
*Real*. The choice is written to `cell.json` as the robot's `mode`, and the virtual controller
restarts at once.

> **Choosing Real makes the robot live.** The extension does not ask for confirmation of this
> choice. Check the hardware settings first (chapter [10](../hardware/)).

Changing the cell or the hardware is refused while a program runs or the robot moves.

With real hardware:

- Commands that move the robot ask first. So do **Motors On** and **Start RAPID**. The setting
  `actuate.confirmHardwareMotion` turns the question off. The question is the extension's own: a
  program, or another client, does not ask.
- **Motors Off** never asks, and neither do the gripper commands.
- **Enable Hardware Following** and **Disable Hardware Following** switch whether the robot
  follows the controller, for hardware that has this switch.

## Emergency stop

The status bar's emergency stop item, or `Ctrl+Alt+Space` while connected, latches the
emergency stop of every robot of the cell: the motion stops, queued motion is dropped and the program is
stopped. Every move is refused until **Actuate: Reset Emergency Stop**. The motors stay on, and
other devices still take commands: chapter
[26](../http-api/#emergency-stop-and-operating-mode) lists what the stop does not cover.

> **It is a software stop.** It passes through VS Code, the network and the controller program. It
> is not a safety function and does not replace the robot's emergency stop circuit, which must be
> installed, tested and within reach.

## Settings

| Setting | Default | |
|---|---|---|
| `actuate.controllerPath` | empty | A controller to use instead of the one in the package. Read from the user settings only |
| `actuate.virtualController.autoStart` | `true` | Start the virtual controller when a project opens |
| `actuate.controllers` | `[]` | The saved remote controllers |
| `actuate.confirmHardwareMotion` | `true` | Ask before motion, Motors On and Start RAPID with real hardware |
| `actuate.preview.inlineHints` | `true` | Show what each move line goes to |
| `actuate.updates.enabled` | `true` | Look for a newer release of the extension |
| `actuate.updates.includePrereleases` | `false` | Also offer prereleases and development builds |
| `actuate.updates.checkIntervalHours` | `6` | Hours between two checks |
| `actuate.updates.repo` | the Actuate repository | The GitHub repository whose releases are read |

## Updates

The extension reads the releases of the GitHub repository in `actuate.updates.repo` through VS
Code's own GitHub sign-in, with an account that may read that repository. When there is a newer
release it offers to install it. The repository is not public: without access to it, install the
newer package file you are given, and set `actuate.updates.enabled` to `false`. **Actuate: Check
for Updates** checks at once, and **Actuate: Install Release from GitHub...** installs a chosen
release, also an older one.

## Commands

All commands are in the Command Palette under **Actuate:**.

| Group | Commands |
|---|---|
| Projects and cells | New Project, Open Example Project, Select Cell, New Cell, Set Up Cell, Convert Cell to Several Robots, Switch Robot, Select Hardware, Open Package Folder, Copy Starter Targets to Project |
| Controller | Start, Stop and Restart Virtual Controller, Connect to Controller, Disconnect, Add Remote Controller, Remove Saved Controller, Show Controller Output, Open Web UI |
| Programs | Run, Stop, Kill and Debug Program, Attach Debugger to Running Program, Show Program Output, Open Python Console, Regenerate robot.pyi, Refresh Program Preview |
| Motion | Stop Motion, Set Speed Override, Emergency Stop, Reset Emergency Stop, Collision Checking On and Off |
| Targets and paths | Teach New Target, Teach New Project Target, Move To (Joint), Move To (Linear), Teach Here, Choose Configuration, Convert Target Type, New Path, Run Path, Run from Here, Move to Waypoint |
| Hardware | Motors On and Off, Enable and Disable Hardware Following, Start and Stop RAPID, Program Pointer to Main, Open, Close, Activate and Move Gripper |

## Limits

- **One cell at a time.** The virtual controller of the cell you leave stops, and one for the cell
  you choose starts.
- **Jogging** stops when the 3D view loses the focus. When the connection is lost, the controller
  stops the jog (chapter [26](../http-api/#jogging)).
- **No confirmation in simulation**, and none for programs on real hardware once they run.
- **Python programs only.** JavaScript programs run in the web GUI.
- **Repeated output.** When a program is run or debugged a second time, the lines of the run
  before can appear once more after the new run's heading.

## Walkthroughs

The seven walkthroughs build on each other and use one project. Together they need no robot: the
controller is simulated.

1. [Make a project and start the controller](#1-make-a-project-and-start-the-controller)
2. [Jog, teach a target and insert it](#2-jog-teach-a-target-and-insert-it)
3. [Write and run a program](#3-write-and-run-a-program)
4. [Debug the program](#4-debug-the-program)
5. [Create and run a path](#5-create-and-run-a-path)
6. [Place a table in the cell](#6-place-a-table-in-the-cell)
7. [Correct a refused move](#7-correct-a-refused-move)

The Python extension is not installed in the pictures. With it, the editor's title bar has one more
run key, *Run Python File*. That key runs the file with the PC's Python, not on the controller: use
**Run Program**.

### 1. Make a project and start the controller

1. Open the Command Palette with `Ctrl+Shift+P` (`Cmd+Shift+P` on macOS), type `Actuate: New Project` and press Enter.
2. Choose the robot. These walkthroughs use **ABB IRB 1200-7/0.7**.

   ![A list titled "New Actuate Project: choose the robot" with Franka Research 3, KUKA
   LBR iiwa 14, ABB IRB 1200-7/0.7, ABB IRB 2400, Fanuc M-900iB/700, AgileX PiPER, Rodot and
   SO-101, each with a short description](../images/vscode-new-project.png)

3. Choose the folder in which to create the project, press **Create Project Here**, and enter a
   name: `first-cell`.
4. Press **Open** in the message *Created project first-cell*, and trust the folder if VS Code
   asks. The extension starts the virtual controller on the project. In the status bar,
   *first-cell (sim)* shows that it is connected and that the robot is simulated.
5. Click the Actuate icon in the activity bar. The **Cell** view shows the open cell and its
   robot. Its hardware (*Simulation*) and its controller are under **Setup**.
6. Run **Actuate: Open 3D View** from the Command Palette. The bottom left of the
   view shows the position of the tool in mm; **Jog** opens the joint angles beside it.

   ![The Actuate view with the cell first-cell, its programs and its Targets, beside the 3D View with
   the IRB 1200. The status bar shows first-cell (sim), E-Stop, Idle and
   100%](../images/vscode-open.png)

In the pictures that follow, the views that are not used are folded, and **Program** is off under
**Show** in the 3D view, so that it does not draw the points of the open program.

### 2. Jog, teach a target and insert it

1. In the **Targets** view, open **Defaults**. These are the targets that come with the robot.
   Right-click **Ready** and choose **Move To (Joint)**. The robot moves.
2. Press **Jog** in the 3D view and choose **Cartesian** and **Continuous**. The frame is **Base**.
3. Hold **+** beside **Y** until Y is about 300 mm, then hold **−** beside **Z** until Z is about
   400 mm. The robot moves while the key is held. Look at the blue trace in the viewer, which is
   the way the tool has taken, and at *Moving* in the status bar.

   ![The Jog drawer in Cartesian mode with the minus key of Z pressed, beside the robot with a blue
   trace of the way its flange has taken](../images/vscode-jog.png)

4. Point at the title of the **Targets** view and press **+** (*Teach New Target*). Enter the name
   `Above Part`, then choose **cartesian**, which stores the pose of the tool. **joint** would
   store the joint angles.
5. Jog **Z** down to about 240 mm and teach `Part` in the same way.
6. In the Explorer, right-click the folder `programs`, choose **New File...** and enter
   `visit_part.py`. Type its first lines:

   ```python
   import robot

   robot.set_speed(0.5)
   ```

7. Go back to the Actuate view. With the cursor on an empty line, point at **Ready** and press
   **Insert In Editor** in its row. Add a new line, and do the same for `Above Part`,
   `Part`, `Above Part` and `Ready`. Each key press writes one `robot.move_to_target(...)` line.
   The line above it offers *Move now*, *Reveal target* and *Show in 3D*.

   ![The Targets view with Above Part and Part under the robot's name, beside visit_part.py with
   five inserted move lines](../images/vscode-insert.png)

### 3. Write and run a program

1. Change the program so that it visits the part three times and says so, and save it:

   ```python
   import robot

   robot.set_speed(0.5)
   robot.move_to_target("Ready")

   for visit in range(1, 4):
       robot.move_to_target("Above Part")
       robot.move_to_target("Part")
       print(f"Visit {visit}: at the part")
       robot.move_to_target("Above Part")

   robot.move_to_target("Ready")
   ```

2. To see the program and the robot side by side, click the tab of the 3D View and run
   **View: Move Editor into Next Group** from the Command Palette, or drag the tab to the right
   edge.
3. Press **Run Program** in the editor's title bar. The robot moves, and the
   output *Actuate Program* opens below. Look for the three lines the program printed and the last
   line, *Script execution completed successfully*.

   ![The program on the left, the robot with the trace of the run on the right, and the output
   below with Visit 1 to Visit 3 and the message that the script
   completed](../images/vscode-run.png)

A mistake in the program is shown in the same output, with the number of its line.

### 4. Debug the program

1. Click to the left of the line number 9, the `print` line. A red dot marks the breakpoint.
2. Press **Debug Program**, the key with the bug. The robot moves to the part, and the program
   pauses before line 9.
3. Open **Locals** and **Robot** under *Variables*. *Locals* has `visit = 1`. *Robot* has the
   joints, the TCP, the state of the motion and the user variables, read from the controller.

   ![The debugger paused at line 9, which is highlighted. The Variables view shows visit = 1, and
   under Robot the joints and the tcp](../images/vscode-debug.png)

4. Press **Step Over** (F10) twice. The first step prints the line. The second runs the move of
   line 10, and the robot moves up.
5. Open the **Debug Console** and type an expression at its prompt, for example `visit * 100`, then
   `robot.get_tcp()`. The answer is computed in the paused program.

   ![The debug console with the expressions visit * 100 and robot.get_tcp() and their
   results](../images/vscode-debug-console.png)

6. Press **Continue** (F5). The program pauses at the breakpoint again, now with `visit = 2`.
7. Click the red dot to remove the breakpoint, and press **Continue**. The program runs to its end.
8. For single commands without a program, run **Actuate: Open Python Console**. Each statement
   runs on the controller:

   ```python
   import robot
   robot.get_joints()
   robot.move_to_target("Home")
   ```

   ![The Python console in the panel with the three statements and their answers, and the robot at
   Home in the viewer](../images/vscode-python-console.png)

   The last statement moves the robot. The console answers only while no program is running.

### 5. Create and run a path

A path is a list of waypoints that runs without a program (chapter [13](../paths/)).

1. Close the panel and the program. In the Actuate view, open **Paths**, press **New Path** and
   enter `inspection`.
2. Drag the targets **Ready**, **Above Part** and **Part**, one after the other, onto the path.
   Open the path to see its waypoints, each with its kind of move.
3. Right-click a waypoint to change it.

   ![The path inspection with the waypoints Ready, Above Part and Part, and the menu of the third
   waypoint: Move to Waypoint, Run from Here, Show In 3D View, Edit in 3D View, Set Move Type, Set
   Blend, Add Current Position, Remove Waypoint. The path is drawn beside the robot](../images/vscode-path.png)

   For waypoint 2, choose **Set Move Type...** and **Joint**, then **Set Blend...** and enter `50`.
   The robot may now round that corner by 50 mm. Without a value the controller's default applies.
4. Point at the path and press **Run Path**. The robot goes through the three waypoints and stops
   at the last one. In the trace, the corner above the part is rounded.

   ![The path with "joint, blend 50.0" at its second waypoint, and the robot at its last one in the 3D
   View](../images/vscode-path-run.png)

5. **Run from Here** on waypoint 2 runs the rest of the path from there. **Move to Waypoint** on
   waypoint 1 takes the robot back to its start.

### 6. Place a table in the cell

1. Move the robot to **Ready**, and run **Actuate: Show Cell in 3D View**.
2. Press **Setup**, then **Add box**. A box appears with handles to drag it, and its values beside
   the view.
3. Enter the values of a table under the part:

   | | X | Y | Z |
   |---|---|---|---|
   | **Size, mm** | 300 | 300 | 250 |
   | **Centre, mm** | 300 | 320 | |

   Set **Name** to `table`, and press **On the floor**, which sets the height of the centre to
   125 mm. **Collision: Checked** means that the robot keeps clear of the box.

   ![The 3D View in Setup with the box table beside the robot, and its name, size, centre,
   frame, colour and collision fields](../images/vscode-cell-setup.png)

4. Press **Save**. The message *Saved. The controller uses it now.* appears at the bottom. The box
   is written to `"scene"` in `cell.json` (chapter [8](../scene-and-collision/)).
5. Press **Leave Setup**, then **Show**, **Collision** in the view. The light blue spheres are the shape
   of the arm for the collision check, and the outlined box is the table's. The controller compares
   these, not the drawn models. If `inspection` is still selected in **Paths**, its last waypoint is now
   red: the table is in its way. `Esc` in the **Paths** view takes the path out of the 3D view.

   ![The robot covered by light blue spheres, the outlined table, and the path with its third waypoint
   in red](../images/vscode-cell-collision.png)

### 7. Correct a refused move

The top of the table is at 250 mm, and `Part` was taught at about 240 mm: inside the table.

1. Open `visit_part.py` and press **Run Program**. The robot moves to `Above Part` and stops there.
   The controller checks each move before it starts, and has refused the next one. Look at two
   places: the end of line 8 in the editor, which says *refused* in red, and the output:

   ```text
   MoveError: collision: irb1200/link_6 would come within 10 mm of scene/table (margin 10 mm),
   73% of the way along the move to a waypoint (line 8)
   ```

   ![Line 8 of the program marked "refused: collision", the robot above the table, and the
   MoveError in the output](../images/vscode-refused.png)

   The message names the part of the robot (`link_6`), what it would come too close to
   (`scene/table`), the distance it must keep (10 mm), how far along the move this happens, and the
   line of the program.
2. Decide what is wrong: the target, the way to it, or the cell. Here it is the target, which is
   too low. If the table were in the wrong place, you would correct it in **Setup**. If the target were
   right and only the way to it blocked, **Plan Move** would look for a way round
   ([above](#planning-a-way-to-a-target)).
3. In the **Jog** drawer, choose **Cartesian** and **Step**, and a step of **10** mm. Press **−**
   beside **Z** until the robot goes no further. Jogging is checked in the same way, and stops
   before the table, in this example at 279.8 mm.

   ![The Jog drawer in Step mode with a step of 10 and Z at 279.79 mm, and the robot just above the
   table](../images/vscode-refused-jog.png)

4. Press **+** beside **Z** once, for some room.
5. In the **Targets** view, right-click **Part**, choose **Teach Here** and confirm with **Teach**.
   The target now has the present pose.
6. Run the program again. It visits the part three times and ends without an error, and line 8 is
   no longer marked.

   ![The same program without the red mark, and the trace of the run down to the top of the
   table](../images/vscode-refused-fixed.png)

Other refusals, such as a joint limit or a pose out of reach, are shown in the same places.
