---
title: "Installation and First Run"
description: "Anyone can use Actuate in a web browser, without installing anything: that is the browser demo, described first. The controller and the VS Code extension..."
chapter: "2"
weight: 2
---

Anyone can use Actuate in a web browser, without installing anything: that is the browser demo,
described first. The controller and the VS Code extension are not publicly available. The rest of
the chapter is for readers who were given a copy: it gets the controller running in simulation,
opens it in the web GUI and the VS Code extension, and runs a first program that moves the
simulated robot. No robot hardware is needed for any of it.

## The browser demo

The demo is at <https://joshpolansky.github.io/Actuate/>. It is the web GUI with the controller
and the motion planner compiled to WebAssembly and running in the page itself: there is no
server, and the robots are simulated.

1. Open the page. On the first visit it shows a choice of examples: click **Joint tour**. The same
   choice is under **Examples** in the top bar later.
2. Click **Run**. The arm visits four saved poses, then goes through them again without stopping.
   The editor marks the line that runs, the green trace in the 3D view is the path of the tool, and
   the **Output** panel shows what the program prints.

   ![The demo's Program workspace while Joint tour runs: the program with the running line marked, the arm with the green trace of its tool, and two printed lines in the Output panel](../images/installation-demo-program.png)

3. When the program has ended, click **Robot** in the top bar. Hold the **+** button beside **J1**: the
   arm turns about its base for as long as the button is held. The values in the **Jog** panel and at
   the lower left of the 3D view follow it.

   ![The demo's Robot workspace: the Jog panel with a minus and a plus button for each joint, J1 at 41.88 degrees, and the arm turned to the side](../images/installation-demo-jog.png)

4. Go back to **Program**, change a target name in a `move_to_target` line, for example `Reach 1` to
   `Reach 3`, and run it again. The names are in the **Targets** panel at the right.

The menu at the left of the top bar selects the robot, for example `rodot`, `fr3`, `irb1200` or
`so101`. Each keeps its own programs, targets and settings, and `?robot=fr3` in the address opens
the page with that one. Under **Cells** the menu also has two cells:

| Cell | Address | |
|---|---|---|
| `Belt Picking` | `?cell=belt` | A robot that picks parts from a moving belt ([chapter 33](../moving-frames/)). |
| `Two-Arm Carry` | `?cell=fr3_carry` | Two arms that carry one box ([chapter 34](../carriers/)). The jog panel has a choice of arm. |

Under **Fix the cell** are two exercises, `Blocked Path` and `Wrong Elbow`: each holds a program that is
refused, for you to correct ([chapter 28](../browser-demo/#lessons)).

What the demo does not do:

- **Programs are JavaScript, not Python.** The embedded Python interpreter does not run in a
  browser. The demo's example programs and the programs you write there are JavaScript.
- **One robot at a time**, outside the two cells. A cell cannot be made or changed there. A
  package's own scene is shown, and the arm keeps clear of it.
- **No hardware.** No driver, serial port or network device can be reached.
- **No HTTP, WebSocket or MCP access.** Other clients (the extension, the phone page, the
  Stream Deck) cannot connect to it.
- **Storage is the browser's.** Programs, targets, paths and settings are kept in the
  browser's local storage only. *Settings > Backup > Reset* starts over.

[Chapter 28](../browser-demo/) describes the demo in full. Python programs, real robots,
cells of your own and the other clients need the controller itself.

## Getting the controller

The controller and the VS Code extension are not offered to the public. To ask about access, write
to [actuate@ajoshp.com](mailto:actuate@ajoshp.com).

### Unpacking

The controller is one program, `robot_server`, with the files it needs. It exists for Windows x64
(`win32-x64`), macOS on Apple silicon (`darwin-arm64`) and Linux x64 (`linux-x64`), as
`actuate-controller-<platform>.zip` (Windows) or `.tar.gz` (macOS, Linux). The archive holds:

| Path | |
|---|---|
| `bin\robot_server.exe` (`bin/robot_server` on macOS and Linux) | The controller |
| `data\web` | The web GUI |
| `data\robots` | The bundled robot packages |
| `python` | The Python runtime that programs run on |

Nothing else needs to be installed. Unpack it anywhere, keep the folders together, and run the
controller from its `bin` folder.




### Checking the controller

```powershell
.\robot_server.exe --version
```

The first line names the controller's version, and the others the Python runtime it needs and the one
it found (abridged):

```
actuate-controller 0.1 (41d31254)
python-required 3.14
python 3.14.3
```

The exit code is 3 when the Python runtime is missing or broken.

## Starting a simulated controller

A cell is a folder with a `cell.json` (chapter 4). Make one for the `rodot` robot package, a
small six-joint arm that comes with the controller, in simulation:

```powershell
New-Item -ItemType Directory -Force C:\actuate\first\programs | Out-Null
Set-Content C:\actuate\first\cell.json @'
{
  "version": 1,
  "name": "first",
  "robot": { "package": "rodot", "mode": "sim" }
}
'@
```

Everything else has a default: programs in `programs`, targets in `targets`, the robot's
dynamic limits from its package, and port 8080.

> **Use a simulation cell.** A controller started on a cell with `"mode": "real"` opens its
> hardware driver and can move the robot. To try such a cell without the robot, set
> `"mode": "sim"` in a copy (chapter 3).

Start the controller on the cell, from the controller's `bin` folder:

```powershell
.\robot_server.exe --project C:\actuate\first
```

The log shows the cell, its mode and the absence of a driver (abridged; each line also
carries a time and a source location):

```
[info] Project 'first' at C:/actuate/first/
[info] Cell 'first': rodot, sim
[info] Hardware driver: none (simulation only)
[info] Robot initialized with 6 joints
[info] MCP endpoint /mcp on (this machine only)
```

The log also prints a *Python Virtual Environment Setup* message, at error level, when the
programs folder has no Python virtual environment. It is advice for programs that need
extra Python packages; the controller runs without one ([chapter 17](../programs/)).

The controller listens on port 8080 unless the cell's `server_config.json` names another.
To use another port, pass `--port`:

```powershell
.\robot_server.exe --project C:\actuate\first --port 18120
```

To stop the controller, type `q` and Enter in its console, or press Ctrl+C.

On macOS and Linux the clients can also restart the controller on its cell and open another
cell of the project (chapter 4). On Windows, stop it and start it again.

The command-line options (`robot_server --help`):

| Option | Meaning |
|---|---|
| `--project <dir>` | The cell folder, with `cell.json` at its root. Default: the data folder named in `server_config.json`, else `..\data` |
| `--port <n>` | The HTTP and WebSocket port. Default: `server_config.json`, else 8080 |
| `--server-settings <dir>` | Read `server_config.json` from this folder instead of the cell's. A cell opened from the web GUI is started this way |
| `--fallback <dir>` | The cell folder to run if this one does not start |
| `--emit-stub <path>` | Write the type stub of the `robot` module (`robot.pyi`) to `<path>`, and `__builtins__.pyi` to the project, then exit |
| `--version` | Print the version and check the Python runtime, then exit |

## Opening the web GUI

Open `http://localhost:8080/` in a browser (use the port you started the controller on). The
page is served by the controller itself.

![The web GUI on a new cell: the workspaces and the run controls in the top bar, an empty editor at the left, the 3D view above the Output panel in the middle, and the targets at the right](../images/installation-web-gui.png)

- The **top bar** has the robot's name and the cell's at the left, then the workspaces **Program**,
  **Robot**, **Cell** and **Analyze**, and at the right the program list, **Run** and the speed. While a
  program runs, **Run** is **Stop**.
- The **3D view** shows the robot. *Connected* at its top says that the page receives the
  controller's data; at the bottom are the joints (degrees) and the active TCP (mm).
- **Robot** has the jog controls ([chapter 11](../jogging/)) and the panel that saves targets.
- **Cell** shows every robot of the cell in one scene, with the clearance between them and what
  their programs wait for. It moves no robot. Its **Setup** button places the cell's boxes, 3D models,
  frames and simulated robots, and saves them to `cell.json` and `frames.json` (chapter 8).
- **Analyze** charts the last motions ([chapter 29](../data-and-traces/)).
- The **Output** panel shows what programs print and log.

[Chapter 22](../web-gui/) describes the page in full.

The controller accepts connections on every network interface (`"host": "0.0.0.0"` in
`server_config.json`), so other machines on the network can open the same page at the PC's
address. There is no login: anyone who can reach the port can use the controller. Web pages
from other sites cannot: the controller refuses a browser request that does not come from its
own page or from this computer (chapter 4, "server_config.json").

## Running a first program

In the web GUI, in the **Program** workspace:

1. Click **New program**. The editor opens a new file, `program_1.py`.
2. Click the name above the text and change it to `first_move.py`.
3. Replace the text with this program:

   ```python
   import robot

   robot.log(f"Start: joints {robot.get_joints()}")

   robot.set_speed(0.5)                          # half of full speed
   robot.move_to_joints([0, -30, 60, 0, 45, 0])  # degrees, one value per joint

   tcp = robot.get_tcp()                          # [x, y, z, rx, ry, rz], mm and degrees
   robot.log(f"TCP: {tcp}")

   tcp[2] += 20                                   # 20 mm up
   robot.move_to_tcp(tcp)                         # a straight line to the new pose

   robot.log(f"Done: joints {robot.get_joints()}")
   ```

   It makes a joint move to a posed configuration, reads the tool's pose, and moves the tool 20 mm up
   in a straight line. Each move returns when the robot has arrived.
4. Click **Save**. The file is written to the cell's `programs` folder; a program made there in
   another editor appears in the program list as well.
5. Click **Run**. The robot moves in the 3D view, the editor marks the line that runs, and the top bar
   shows *Program runs at 50%* because of `set_speed`.

When the program has ended, the 3D view shows the path of the tool, an arc for the joint move and a
short vertical line for the straight one, and the **Output** panel has the three log lines:

![The first program after its run: the program in the editor, the arm in its end pose with the green trace, and the lines Start, TCP and Done in the Output panel](../images/installation-first-program.png)

```
Start: joints [0.0, -38.6, 69.8, 0.0, -63.1, 0.0]
TCP: [88.09160801165721, 0.0, 42.12335298427344, -0.0, 74.99999999999999, 0.0]
Done: joints [0.0, -21.798337491016486, 41.384328716769005, 0.0, 55.414008767162095, 0.0]
```

**Stop** ends a running program, and *Force stop the program* under **...** one that does not answer
it; [chapter 15](../stops/) describes what each does to the motion. When a program ends with an
error instead, the panel says *The program stopped* and gives the message
([chapter 32](../troubleshooting/#an-example-from-message-to-fix)).

The same task in VS Code is in [chapter 23](../vscode-extension/).

The same program can be started over HTTP, here from PowerShell:

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:8080/api/python/run `
    -ContentType application/json -Body '{"path": "programs/first_move.py"}'
```

The path is relative to the cell folder. The program runs in the background;
`GET /api/python/status` reports whether it is still running and what it printed.

## Opening the VS Code extension




The extension is a file, `actuate-vscode-<version>-<platform>.vsix`, and is not publicly available
(see [Getting the controller](#getting-the-controller)). Install it from that file (**Extensions: Install from VSIX...** in VS Code,
or `code --install-extension <file>.vsix`). It needs VS Code 1.101 or later, desktop. The
Python extension (Pylance) is optional and gives completions for the `robot` module.

The file for your platform includes the controller and its Python runtime. To use a
controller you unpacked instead, set `actuate.controllerPath` in your **user** settings to its
`robot_server.exe`. A workspace cannot set it.

Then do one of these:

- **Open the cell folder** (`C:\actuate\first`) in VS Code. When the
  workspace is trusted, the extension starts its own controller on the cell (the *virtual
  controller*) and connects. It uses the cell's port; if a controller you started is
  already on that port, the extension asks before starting on another one. The controller's
  log is in the *Actuate Controller* output.
- **Run the command Actuate: Open Example Project** to copy the extension's example project to a folder
  of your choice, then open that folder.
- **Connect to a running controller** by URL, such as `http://localhost:8080`, from the
  *Remote controllers* row under *Setup* in the extension's *Cell* view.

Open `programs\first_move.py` and press **Run Program** in the editor's title bar, or F5 to
run it in the debugger. Output goes to the *Actuate Program* output. The extension's other
views (programs, targets, variables, the 3D robot viewer with jogging) are described in
[chapter 23](../vscode-extension/).
