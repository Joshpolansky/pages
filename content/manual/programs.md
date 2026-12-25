---
title: "Writing and Running Programs"
description: "A program is a Python file that the controller runs. It moves the robot, works its gripper and its inputs and outputs, and reads and writes the cell's data...."
chapter: "17"
weight: 17
---

A program is a Python file that the controller runs. It moves the robot, works its gripper and
its inputs and outputs, and reads and writes the cell's data. This chapter describes where
programs are kept, how they are run, stopped and debugged, and what a program can do about an
error. Chapter 21 ([Python API reference](../python-api/)) lists every call.

## How a program runs

The controller contains the Python interpreter (CPython). A program runs inside the controller
process, on a thread of its own, beside the motion planner and the server. It is not sent to
the robot and not compiled.

```python
import robot

HOME = [0, -30, 60, 0, 45, 0]          # degrees, one value per joint

robot.log("Starting")
robot.move_to_joints(HOME)

pose = robot.get_tcp()                 # [x, y, z, rx, ry, rz], mm and degrees
pose[2] += 20
robot.move_to_tcp(pose, tcp_speed=50)  # a straight line, at most 50 mm/s

robot.move_to_joints(HOME)
robot.log("Done")
```

- `import robot` gives the program the robot it runs on. The other modules are `cell`,
  `frames`, `camera` and `abb`. `UserData` is there without an import
  ([chapter 18](../user-data/)).
- One program runs at a time on each robot. In a cell with several robots each robot runs its
  own ([chapter 20](../robot-coordination/)).
- Everything in Python's standard library can be used. Installed packages need a virtual
  environment (below).
- Any part of a program may take as long as it needs. The motion does not depend on the
  program's timing: a move that has been sent runs to its end, whatever the program does.

The browser demo runs JavaScript programs instead ([chapter 28](../browser-demo/)).

## Program folders

A cell's programs are the `.py` files in its program folders. `programs` in `cell.json` names one
folder or a list; without it the folder is `programs`. The project's `shared/programs` comes
after them. [Chapter 4](../projects-and-cells/) describes the setting. In a cell with several
robots each robot has a program folder of its own, such as `left/programs`.

- **The first folder is the cell's own.** A new program is created there.
- **Every folder is on Python's path**, the cell's own first. A program can import a module from
  any of them.
- **A program that exists is saved and deleted where it is.** Saving a shared program changes it
  for every cell of the project.

### Names

A program is named by its file name. When two folders hold the same file name, the earlier
folder's file has the plain name, and the later one is named by its path from the cell folder:

```json
{ "scripts": ["Dance.py", "../../shared/programs/Dance.py", "Paces.py"] }
```

A name with a folder is accepted only when it is one of the program folders and a file name. No
other path reaches a file.

### Helper modules

A file that a program imports is an ordinary module:

```python
# programs/helpers.py
import robot

def lift(mm):
    pose = robot.get_tcp()
    pose[2] += mm
    robot.move_to_tcp(pose)
```

```python
import robot
import helpers

robot.move_to_joints([0, -30, 60, 0, 45, 0])
helpers.lift(20)
```

Modules in the program folders are imported again for each run. An edit takes effect at the next
run, and what a module keeps in its variables is not carried over. Values that must survive go
in `UserData` or a file.

### Files a program writes

`image.save("shots/part.png")` of the `camera` module writes under the cell's folder. A relative
path given to Python's own `open()` is relative to the controller's working folder, not to the
program or the cell. Use an absolute path, or one built from `__file__`:

```python
from pathlib import Path

log = Path(__file__).parent / "measurements.csv"
with log.open("a") as file:
    file.write("1.0,2.0\n")
```

### Python packages

Packages such as numpy are used from a virtual environment. The controller looks for a folder
named `python_env`, `venv`, `.venv` or `python_venv` in the cell's own programs folder, then in
each folder above it, and uses the first it finds. Make it with the Python version the controller
was built with (`robot_server --version` prints it):

```powershell
cd C:\actuate\first\programs
python -m venv python_env
python_env\Scripts\python -m pip install numpy
```

The environment is looked for when the controller starts: restart the controller after making
one. Without one the controller logs a *Python Virtual Environment Setup* message at start, at
error level, and programs run with the standard library.

### Examples

`examples.json` in the robot's own programs folder lists the programs the web GUI offers under
**Examples**. Without it, the robot package's own list is used; without either, there is no
gallery.

```json
{
  "version": 1,
  "examples": [
    { "program": "pick_and_place.py", "title": "Pick and place",
      "about": "Take a part from the feeder and set it in the tray.", "image": "images/pick.webp" }
  ]
}
```

`program` and `image` are relative to the folder. `"needs": ["physics", "camera"]` switches on
the 3D view's simulated boxes or its tool camera when the example is opened, and
`"together": true` marks a program every robot of the cell has.

## Running a program

| Client | Run | Stop |
|---|---|---|
| Web GUI | Select the program, **Run** | **Stop**; **Force stop the program** in the **...** menu |
| VS Code | **Run Program** in the editor's title bar | **Stop Program**, **Kill Program** |
| HTTP | `POST /api/python/run` | `POST /api/python/stop`, `POST /api/python/kill` |
| MCP | `run_program` | `stop_program` |

The clients are described in [chapter 22](../web-gui/), [chapter 23](../vscode-extension/) and
[chapter 27](../mcp-server/).

In a cell with several robots, **Run together** in the web GUI starts the program of that name on
every robot, and **Stop all** stops them all ([chapter 20](../robot-coordination/)).

### Walkthrough: write, preview, run and stop

This uses the web GUI and a simulated `rodot`. [Chapter 23](../vscode-extension/) does the same in
VS Code.

1. Open the controller's address in a browser and choose the **Program** workspace.
2. Click **+** next to the program list. Give the program the name `move_parts.py` in the field above
   the code, and enter this text:

   ```python
   import robot

   HOME = [0, -30, 60, 0, 45, 0]
   PICK = [120, -50, 60, 0, 75, 0]
   PLACE = [120, 50, 60, 0, 75, 0]

   robot.move_to_joints(HOME)
   for part in range(1, 6):
       robot.log(f"part {part}")
       robot.move_to_tcp(PICK)
       robot.move_to_tcp(PLACE)
   robot.move_to_joints(HOME)
   robot.log("done")
   ```

   ![The Program workspace with the text of move_parts.py in the editor, marked Unsaved, and the robot in the 3D view](../images/programs-editor.png)

3. Click **Save**, or press Ctrl+S. The word next to the button changes from *Unsaved* to *Saved*. A
   program that is run without saving works too, but its run is not recorded.
4. Open the **Preview** tab and tick **3D**. Nothing moves. Each move of the program is listed with its
   line, and the poses are drawn in the 3D view. *loop* marks a move that may run several times.
   Joint positions are listed and not drawn.

   ![The Preview tab with four moves, and the points of lines 10 and 11 in the 3D view](../images/programs-preview.png)

5. Go back to **Editor** and click **Run**. The editor marks the line the program is at in orange, and the line
   whose motion the robot is executing in blue. When every move waits, as
   here, the two are usually the same line, which is then grey with both colours at its edges. What the program logs appears under **Output**.

   ![The program running: line 10 is marked, the output shows part 1 and part 2, and the Run button has become Stop](../images/programs-running.png)

6. Click **Stop**. The robot brakes along its path, and the button becomes **Run** again. The output stays.
7. Change the first number of `PICK` to `900`, which the robot cannot reach. Save, and click **Run**. The
   robot moves to `HOME`, and the next move is refused. The error and its line are in the
   output, and also appear as messages at the top right.

   ![The output with "The program stopped" and the MoveError of line 10](../images/programs-error.png)

8. Open **Preview** again. Line 10 is now marked *refused*, with the reason, from the record of the last
   run.

### Over HTTP

```
POST /api/python/run      {"path": "programs/first_move.py"}
```

`path` is a path from the cell folder, or a name, which is looked for in the program folders in
order. The answer comes once the program has started. With `"async": false` it comes when the
program has ended, with its `output`, its `error` if it had one, and `executionTime` in seconds.

| Answer | When |
|---|---|
| 200 | The program was started. A syntax error is not found here: it is the program's `error` in the status. |
| 400 | A path outside the program folders, or not a Python file. |
| 404 | `Script not found: ...` |
| 409 | `Another script is already running` |

`GET /api/python/status` reports the running program, or the last one:

```json
{
  "running": false, "canExecute": true, "path": "programs/first_move.py",
  "output": "before\n",
  "error": "MoveError: J1 would reach 400.00, past its mechanical limit of 180.00, 100% of the way along the move to a waypoint (line 3)\n\nAt:\n  ...first_move.py(3): <module>\n",
  "limit_warnings": 0, "abandoned": 0
}
```

- `error` is left out when the program ended without one. After a stop it is `Script execution
  interrupted by user`.
- `limit_warnings` counts the run's warnings of the limit monitor ([chapter 9](../limits/)).
- `abandoned` counts programs that did not answer a stop (below).

`GET /api/python/output?start=<n>` gives the output lines from line `n` on, with `newIndex`, the
number to ask for next. `GET /api/python/execution-location` gives the file and line the program is at.

The program files are read and written with `GET /api/python/scripts`, and `GET`, `PUT` and
`DELETE /api/python/scripts/<name>`; `PUT` takes `{"content": "..."}`. A name that contains a
folder is URL-encoded: `..%2F..%2Fshared%2Fprograms%2FDance.py`.

### Statements

The web GUI's Console and the extension's Python console run single statements in the controller's
interpreter, as `POST /api/python/execute {"script": "..."}` does. A name set in one
statement is there in the next. Programs run from a file never see those names. A run setting,
such as `robot.set_speed`, ends with the statement that set it: put it in one statement with the
moves it is for. A statement is refused (409) while a program runs.

## Moves that wait and moves that do not

`move_to_joints`, `move_to_tcp`, `move_to_target`, `run_waypoints` and `run_path` return when the
robot has arrived. Each has an `_async` form that returns at once, while the robot moves:

```python
import robot

HOME = [0, -30, 60, 0, 45, 0]
robot.move_to_joints(HOME)

robot.move_to_joints_async([40, -30, 60, 0, 45, 0])
robot.gripper.open()                       # while the arm moves
robot.wait_for_motion_finished()
robot.move_to_joints(HOME)
```

- `robot.wait_for_motion_finished()` returns when no move is running or queued. It does not raise
  the error of a move that was refused (see [below](#errors-of-a-move-that-does-not-wait)).
- `robot.run_waypoints()` with nothing collected waits in the same way, and does raise it.
- `robot.wait_for_motion_start()` returns once the robot moves. It does not return while nothing
  has been sent.
- `robot.is_motion_running()` says whether the robot is moving now. Right after an `_async` call
  it is still `False`: the move is being planned.
- A second `_async` move is queued behind the first.

The waypoint calls (`add_waypoint`, `add_joint_waypoint`, `add_linear_waypoint`) send each
waypoint as it is added by default, and the program runs ahead of the robot. A line after one of
them, such as an output being set, therefore runs before the robot gets there.
[Chapter 12](../motion/) describes waypoints and the lookahead, and
[chapter 14](../triggers/) actions tied to a point on the path.

`robot.sleep(seconds)` pauses the program, not the robot. `time.sleep` works too; a stop ends
either at once.

### Functions called during a program

A function given to `robot.on_trigger` runs on the program's own thread, inside one of its waits
or between two of its lines. A program may also start threads with `threading`. They belong to
the program: a stop ends their waits, and once the program has ended every `robot` call of such a
thread raises `robot.ProgramStopped`. A program that needs a thread's result joins the thread
before it ends.

## Messages

| Call | Goes to |
|---|---|
| `print(...)` | The program's output, in every client. |
| `robot.log(text)` | The program's output, and the controller's log. `text` must be a string. |
| `robot.toast(text, type="info", duration=4000)` | A short message on the screen of the connected clients, for `duration` ms. `type` is `info`, `success`, `warning` or `error`. |

```python
import robot

count = 12
print("parts:", count)
robot.log(f"parts: {count}")
robot.toast("Tray is full", "warning", 6000)
```

## Errors

A call that cannot do what it was asked raises an exception. Uncaught, it ends the program.
**It does not stop the robot**: moves that were sent before it, with `_async` or as streamed
waypoints, run to their end. Call `robot.stop_motion()` in a handler where the arm must stop.

| Exception | Raised when |
|---|---|
| `robot.MoveError` | A move is refused, or the controller itself stops it: a position limit, a collision, another robot in the way, a pose out of reach, a synced partner that was stopped. Not when a client stops the motion ([below](#a-motion-that-a-client-stops)). A `RuntimeError`. |
| `robot.MoveTimeout` | A move waited too long to start: for its space, or for a synced partner. A `MoveError` and a `TimeoutError`. |
| `ValueError` | A wrong argument: a pose that is not 6 numbers, a speed out of range, a frame or tool the cell does not have, a change that is allowed only at rest. Nothing moves. |
| `KeyError` | A target, carrier or belt the cell does not have. Nothing moves. |
| `TimeoutError` | A wait with a `timeout` ran out: an input, a signal, a zone, a picture. |
| `robot.GripperError` | The gripper refused, did not answer, reports a fault or did not stop in time; or the robot has none. |
| `robot.IoError` | An input or output whose device is down. |
| `RuntimeError` | Anything else that failed: a path that does not resolve, motors that cannot be switched on, a stopped partner in a `cell` wait. |
| `robot.ProgramStopped` | The program was stopped. Not an `Exception` (below). |

A refused move leaves the robot at rest where it was, and the program may go on:

```python
import robot

HOME = [0, -30, 60, 0, 45, 0]
robot.move_to_joints(HOME)
try:
    robot.move_to_joints([400, -30, 60, 0, 45, 0])
except robot.MoveError as error:
    robot.log(f"Not moved: {error}")
robot.move_to_joints(HOME)
```

```
Not moved: J1 would reach 400.00, past its mechanical limit of 180.00, 100% of the way along the move to a waypoint (line 6)
```

### Errors of a move that does not wait

An `_async` move or a streamed waypoint is planned after its call has returned. If the
controller refuses it, the error is raised once, in a later `robot` call:

```python
import robot

robot.move_to_joints([0, -30, 60, 0, 45, 0])
try:
    robot.move_to_joints_async([400, -30, 60, 0, 45, 0])   # returns
    robot.run_waypoints()                                  # waits, and raises MoveError
except robot.MoveError as error:
    robot.log(f"Not moved: {error}")
```

- `robot.wait_for_motion_finished()` is the exception: it returns normally after a refused move, and
  the `robot` call after it raises. Inside a `try`, wait with `robot.run_waypoints()`, or call
  `robot.check_interrupt()` after the wait.
- Plain Python lines between the two calls are not interrupted.
- A timeout that arrives this way is a `MoveError`, not a `MoveTimeout`.
- When the program's last line has run, the program waits until every move it sent has been
  planned. A refusal is then the error it ends with. It does not wait for the moves to finish:
  they run on after the program has ended.

### A motion that a client stops

A client can stop or kill the motion without stopping the program (`POST /api/motion/stop` and
`/api/motion/kill`, [chapter 15](../stops/)). **No exception is raised.** The call that waits for the move returns as if
the robot had arrived, moves that were queued behind it are dropped, and the program goes on from where the
robot stands. `except robot.MoveError` does not notice it.

A program that must not go on from the wrong place compares the position after the move:

```python
import math
import robot

def move_joints(joints):
    robot.move_to_joints(joints)
    off = max(abs(a - b) for a, b in zip(robot.get_joints(), joints))
    if off > 0.1:                          # degrees
        raise RuntimeError(f"stopped {off:.1f} degrees before the goal")

def move_tcp(pose):                        # a pose in the robot's base frame
    robot.move_to_tcp(pose)
    off = math.dist(robot.get_tcp()[:3], pose[:3])
    if off > 0.5:                          # mm; the orientation is not compared
        raise RuntimeError(f"stopped {off:.1f} mm before the goal")

move_joints([0, -30, 60, 0, 45, 0])
move_tcp([120, 50, 60, 0, 75, 0])
```

The tolerances suit a simulated robot. A real one may need larger ones. For a list of waypoints, compare
with the last one.

### Limit warnings

`robot.limit_warnings()` lists the motions of this run that exceeded a dynamic limit. With
`"limit_monitor": "error"` in `cell.json` the first one is also raised as a `RuntimeError`. A
motion is not stopped by it. See [chapter 9](../limits/).

## Stopping a program

A stop raises `robot.ProgramStopped` in the program, wherever it is: in a move, a sleep, or plain
Python code. The robot brakes along its path ([chapter 15](../stops/)).

`ProgramStopped` is a `BaseException`, so `except Exception:` does not catch it. `finally` blocks
and a handler for it run:

```python
import robot

try:
    while True:
        robot.move_to_joints([30, -30, 60, 0, 45, 0])
        robot.move_to_joints([-30, -30, 60, 0, 45, 0])
except robot.ProgramStopped:
    print("stopped")
    raise
finally:
    UserData.cycle_running = False
```

In such a handler `robot`, `cell` and `robot.io` calls raise `ProgramStopped` again. `UserData`
and plain Python work. An output that must change on a stop has `on_stop` in `cell.json`.

**Stop or force stop.** Both raise the same exception. A stop gives the program 2 s to end, a
force stop (kill) 0.5 s and does not brake the robot along its path.

**A program that does not end.** A program that catches the stop and goes on is given up on after
that time. The stop counts as done and the next program may start. The old program still runs
in the background, but every `robot` and `UserData` call it makes raises `ProgramStopped`, and
what it prints goes to the controller's log. `abandoned` in the status counts these programs.
Only a restart of the controller ends them.

An emergency stop stops the program too.

## What a program's end resets

A program's settings are its own. However it ends, these are back to what they were when it
started:

- speed, velocities, accelerations, blend and segment settings, waypoint and path modes, the
  lookahead, the redundancy rule;
- the active frame (`robot.set_frame`) and the collision switch (`robot.set_collision`);
- path triggers and their functions;
- the held part and the payload (`robot.hold`, `robot.set_payload`), which are cleared, also when
  the part is still in the gripper. The next program has to state them again.

These stay as the program left them: the active tool, targets and frames it saved, `UserData`,
`cell.shared`, signals, outputs, the gripper, and an attachment to a carrier.
[Chapter 12](../motion/) describes the settings, and `GET /api/run-settings` shows those in force.

## Debugging

The VS Code extension has a debugger for programs: **F5** or **Debug Program** starts the open
file, and **Attach Debugger to Running Program** joins one that runs already. It has
breakpoints, pause, step over, in and out, the variables of each frame, and evaluation of an
expression. The breakpoint *Uncaught Exceptions* pauses at the line that raised, before the program
ends. The web GUI has no debugger.

**A paused program does not pause the robot.** Moves that were sent run on. Stop the motion
itself if it has to stand still. An expression evaluated while paused runs in the program: one
that calls `robot.move_to_joints` moves the robot.

The debugger is on the HTTP server, so another client can use it:

| Route | |
|---|---|
| `GET`, `POST`, `DELETE /api/python/debug/breakpoints` | `POST {"programs/first_move.py": [4, 9]}` sets the breakpoints of a file. `DELETE` clears all. A line that never runs is accepted and never stops. |
| `POST /api/python/debug/options` | `{"breakOnUncaught": true}` |
| `POST /api/python/debug/pause`, `.../continue` | 409 when no program runs, or it is not paused. |
| `POST /api/python/debug/step` | `{"kind": "over"}`, `"in"` or `"out"` |
| `GET /api/python/debug/state` | `state` (`paused`, `running`...), `reason` (`breakpoint`, `step`, `exception`...), `path`, `line` and `frames` |
| `GET /api/python/debug/frames/<n>/variables` | The variables of a frame; `?scope=globals` for the globals. |
| `POST /api/python/debug/evaluate` | `{"expression": "total + i", "frame": 0}` |

`"stopOnEntry": true` in `POST /api/python/run` pauses at the first line.




## Seeing what a program does

- **Program pointer.** While a program runs, the clients mark the line it is at and the line whose
  motion the robot is executing.
- **Preview.** `GET /api/programs/<name>/preview` reads the program without running it and lists
  what each move goes to: a target, a pose or joints written in the program, a saved path, or
  `computed` for a value only a run can tell. The clients show it beside the lines.
- **Last run.** Each run of a program file is recorded: every motion with its line, its target
  pose and planned path in the cell frame (mm, degrees), whether it was `done`, `stopped` or
  `refused` and why, and the run's result. `GET /api/programs/<name>/last-run` gives the newest
  record and `GET /api/programs/<name>/runs` lists those kept, 5 per robot and program. Statements
  run in a console are not recorded.

## Limits

- One program at a time per robot. A program cannot start another program.
- Python runs in one interpreter for the whole cell. A program that computes for a long time
  slows the programs of the other robots, but not the motion of any.
- A program that never ends and catches its stop runs until the controller restarts.
- `robot.get_time()` counts seconds from an arbitrary start. Use it for differences; use
  `time.time()` for the time of day.
