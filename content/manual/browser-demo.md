---
title: "The Browser Demo"
description: "The browser demo is the web GUI with the controller and the motion planner compiled to run inside the page. There is no server and no robot. It is published..."
chapter: "28"
weight: 28
---

The browser demo is the web GUI with the controller and the motion planner compiled to run inside
the page. There is no server and no robot. It is published at
<https://joshpolansky.github.io/Actuate/>.

Use it to try the GUI, the planner and the example programs. To write programs for a robot, use a
controller (chapter [2](../installation/)).

## How it works

The planner, the inverse kinematics, the limits and the collision check are the controller's own
code, compiled to WebAssembly. The page plays the planned motion in the 3D view. Programs are
JavaScript and run in the page. After the page has loaded, nothing is sent to a server: programs,
targets, paths and settings are kept in the browser's local storage.

## Use

The page opens with a choice of examples the first time. **Examples** in the top bar shows them
again. Choose one, then press **Run**.

The list at the left of the top bar changes the robot or the cell. Changing it loads the page
again. Each entry keeps its own programs, targets, paths and settings, and has an address of its own:

| Entry | Address | |
|---|---|---|
| Rodot | no addition | A six-joint desktop arm. Its examples include some with loose boxes and a tool camera |
| Franka Research 3 | `?robot=fr3` | A seven-joint arm |
| ABB IRB 1200 | `?robot=irb1200` | A six-joint arm |
| Fanuc M-900iB/700 | `?robot=m900ib700` | A heavy six-joint arm. Its first example restacks a pallet |
| SO-101 | `?robot=so101` | A five-joint arm with a gripper |
| Belt Picking | `?cell=belt` | An IRB 1200 that picks parts from a moving belt (chapter [33](../moving-frames/)) |
| Two-Arm Carry | `?cell=fr3_carry` | Two FR3 arms that carry one box (chapter [34](../carriers/)). The jog panel has a choice of arm |
| Blocked Path, Wrong Elbow | `?cell=lesson_blocked_path`, `?cell=lesson_wrong_elbow` | [Lessons](#lessons): a program to put right |

The list may contain further robots. The rest of the page is the web GUI, described in chapter
[22](../web-gui/), without the parts that need a controller.

### Walkthrough: a first program

1. Open <https://joshpolansky.github.io/Actuate/>. In the list of examples, choose **Blended
   square**. Its program opens at the left.
2. Press **Run**. The tool goes round a square twice, first with the default rounding of the
   corners, then in smooth mode. Look at the green trace in the 3D view, and at the times the
   program prints under **Output**.

   ![The example Blended square after a run: the program at the left, the Rodot arm with the green
   trace of the square, and the times of both laps in the output](../images/demo-example.png)

3. Change the program: in line 13, set `left = -40, right = 40`, and press **Run** again. The
   square is now 80 mm wide.
4. Press **Save** to keep the change in this browser. The original examples can be restored later:
   see [Keeping and removing your work](#keeping-and-removing-your-work).

## What works and what does not

| | In the demo |
|---|---|
| Joint, linear and blended moves, splines, waypoints | Yes |
| Jogging in joints, in the base and in the tool frame | Yes |
| Saving targets, user variables | Yes, in the browser |
| Saved paths ([chapter 13](../paths/)) | Yes, in the browser. Each robot comes with one to run. In a cell with several robots, for the first robot only. A program cannot run one |
| Planning a way round obstacles ([chapter 22](../web-gui/#planning-a-way-to-a-target)) | Yes, for robots with six joints or more. The simulation stands still while it searches, for up to about two seconds; **Cancel** has no effect during that time |
| Limits and corner rounding (*Settings > Motion limits*) | Yes. **Reset to defaults** restores them |
| Collision check with the robot itself and a scene the package brings | Yes |
| Charts of the last motions | Yes |
| Physics boxes, gripper and tool camera | For the robots whose package has them |
| Several robots, belts, carriers | Only in the two cells listed above |
| Python programs, the Python console, debugging | No. Programs are JavaScript |
| Program preview, last-run records | No |
| The **Cell** workspace, **Setup**, making or changing a cell | No |
| Hardware, cameras, inputs and outputs | No |
| HTTP, WebSocket and MCP, and with them the VS Code extension, the phone page and the Stream Deck | No |
| *Settings > Robot*, *Data logging*, *Server* | No |

## Programs

A program is JavaScript. The commands have the names of the Python module's (chapter
[21](../python-api/)), with the same units: degrees, mm, and a speed factor from 0 to 1.

```javascript
await robot.set_speed(0.5);
await robot.move_to_joints([0, -30, 60, 0, 45, 0]);   // degrees

const tcp = await robot.get_tcp();                    // [x, y, z, rx, ry, rz], mm and degrees
tcp[2] += 20;
await robot.move_to_tcp(tcp);                         // a straight line, 20 mm up

robot.log(`TCP: ${await robot.get_tcp()}`);
```

Calls of the robot take time, so a program waits for them with `await`. The page adds a missing
`await` before a `robot.` call or a user variable (`UserData.<name>`). Write it wherever the
result is used, as above.

Only part of the Python module exists in the demo. **Commands** in the Program workspace lists the
commands and shows how each is written. There is no `import`, no file access and none of Python's
libraries. The `cell` object, `robot.track` and `robot.gripper` exist only in the two cells.

`robot.plan_to` finds a way round what is in the scene, as in Python. `plan.run()` needs its own `await`:

```javascript
const plan = await robot.plan_to("Right Stand");      // or robot.joints([...]), robot.tcp([...])
robot.log(`${plan.moves} moves, ${plan.seconds} s`);
await plan.run();
```

A demo program does not run on the controller. Moving one to Python means rewriting it, although
its robot calls stay mostly the same. The web GUI of a controller can run `.js` files, in the
page, against that controller.

## Lessons

A lesson is a cell whose program does not work, for you to put right. There are two, listed under
*Fix the cell* in the list of robots and cells, and marked *Fix it yourself* among the examples:

| Lesson | Address | What is wrong |
|---|---|---|
| Blocked Path | `?cell=lesson_blocked_path` | The arm would hit a wall on its way between two stands |
| Wrong Elbow | `?cell=lesson_wrong_elbow` | The arm pose saved with a target leans the arm into a clamp |

The refusal is the controller's own (chapter [8](../scene-and-collision/)). The panel at the
left shows the goal and says after each run whether it passed. **Hint** gives hints one at a time,
and **Show solution** explains a solution, which can then be loaded. The check looks at what the
arm did, so any change that works passes. **Reset** puts the program, targets, paths, variables,
settings and robot back as they were.

The lessons are for the browser demo only, not for the web GUI of a controller.

### Walkthrough: Blocked Path

1. Open <https://joshpolansky.github.io/Actuate/?cell=lesson_blocked_path> and close the list of
   examples. The program visits the blue stand, then goes over the wall to the green one.
2. Press **Run**. The arm reaches the blue stand and stops there. The panel says *Not passed* and
   gives the refusal: in the move of line 8, the link `link_4` would come within 10 mm of the wall.

   ![The lesson Blocked Path after its first run: "Not passed" and the refusal in the panel at the
   left, the arm at the blue stand in front of the orange wall](../images/demo-lesson-refused.png)

3. Line 8 moves to the target `Over Wall`. In the **Targets** list, click its name. Its Z is 200
   mm, which is too low for the arm to pass over the wall.
4. Press **Edit**, enter `400` for **Z** and press **Save**.

   ![The target Over Wall in the Targets list, being edited, with Z set to
   400](../images/demo-lesson-edit.png)

5. Press **Run** again. For a few seconds after saving, a message can cover the key: wait until it
   has gone. The panel now says *Passed*, and the trace shows the way over the wall.

   ![The lesson after the second run: "Passed" in the panel, and the green trace from one stand to
   the other over the wall](../images/demo-lesson-passed.png)

## Keeping and removing your work

Everything is kept in this browser, on this computer, for this address. It is lost when the
browser's site data is cleared, and is not kept in a private window.

- *Settings > Backup > Export* writes settings, waypoints, targets, paths, programs and
  variables to a file. *Import* reads one.
- *Settings > Backup > Reset* deletes what the browser keeps for the demo and restores the
  examples.

## Limits

- **Simulation only.** The motion is what the planner computed. There is no arm, load or servo
  behind it.
- **Timing depends on the browser.** The motion runs in the page, and a slow computer or a page in
  the background slows it. In *Belt Picking* the belt goes on meanwhile, and the program can then
  end with a message such as *the end of the window comes before its moves on the part are done*.
  This happened when the demo was tried without a graphics card. Run it again with the page in
  front.
- **Large download.** The page loads the planner, the robot model and the editor. The physics and
  the camera examples load more when they are first used.
- **Not a test of a program for hardware.** Test it in Python on a simulated controller, with the
  cell's own limits, tools and scene.
