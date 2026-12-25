---
title: "Projects and Cells"
description: "A cell is one physical workspace and the folder that describes it. A project is a folder of cells and what they share. This chapter describes the cell..."
chapter: "4"
weight: 4
---

A **cell** is one physical workspace and the folder that describes it. A **project** is a
folder of cells and what they share. This chapter describes the cell folder, its `cell.json`,
the shared folder, where programs and targets are kept, and a cell with several robots.

## Layout

```
my-project/
  shared/                      shared by every cell of the project
    programs/                  programs and modules every cell can run and import
    targets/
      irb1200.json             targets for every cell that runs an IRB 1200
      global.json              targets for any robot
    models/                    3D models every cell can place (chapter 8)
    frames.json                frames every cell uses (chapter 6)
  cells/
    line-1/
      cell.json                the cell's manifest
      programs/                the cell's own programs
      targets/irb1200.json     the cell's own targets
      dynamics.json            optional: motion limits (chapter 9)
      limits.json              optional: position limits (chapter 9)
      frames.json              optional: the cell's frames (chapter 6)
      paths/                   optional: saved paths (chapter 13)
      models/                  optional: 3D models of the scene (chapter 8)
      UserVariables.json       user variables (chapter 18)
      controller_settings.json optional: motion thread priority (chapter 31)
      telemetry_config.json    optional: telemetry to InfluxDB (chapter 29)
      server_config.json       optional: port and network settings
    line-2/ ...
  robots/                      optional: robot packages of the project's own (chapter 5)
```

A project may also be a single cell, with `cell.json` at the project's root and its own
`shared/` folder beside it.

The controller runs one cell. `--project` names the cell folder, the one that holds
`cell.json` (chapter 2).

Every file is plain JSON with `"version": 1` at the top. The files are the source of truth: a
running controller writes some of them (taught targets, variables, frames) and reads them
again when they are edited on disk. They belong in version control.

## cell.json

The smallest cell names a robot package and a mode:

```json
{
  "version": 1,
  "name": "first",
  "robot": { "package": "rodot", "mode": "sim" }
}
```

The keys, all optional except `version` and `robot`:

| Key | Contents | Chapter |
|---|---|---|
| `version` | Always `1`. | |
| `name` | The cell's name. Default: the folder's name. | |
| `description` | Free text. JSON has no comments. | |
| `robot` | The robot: `package`, `mode`, and overrides of the package's `home` and `tool_link`. For a seven-joint arm also `redundancy`. | 3, 5 |
| `robots` | Several robots, instead of `robot`. | below |
| `hardware` | This site's hardware settings, over the package's hardware profile. Read in real mode only. | 10 |
| `tools`, `tool` | The tools on the flange and the one active at start. | 7 |
| `dynamics` | The cell's dynamics file. Default `dynamics.json`; without the file, the package's. | 9 |
| `targets` | The targets folder. Default `targets`. | below |
| `programs` | The programs folder, or a list of folders. Default `programs`. | below |
| `variables` | The user variables file, such as `UserVariables.json`. | [18](../user-data/) |
| `paths` | The saved paths folder. Default `paths`. | [13](../paths/) |
| `shared` | The shared folder, or `false` for none. Default: found by convention. | below |
| `scene` | Boxes and 3D models around the robot. | 8 |
| `collision` | Collision checking: margin, allowed pairs, on or off. | 8 |
| `limit_monitor` | `"warn"` or `"error"`: what a dynamic limit exceeded does to the program. | 9 |
| `monitor` | The shared-space monitor and reservations of a cell with several robots. | [19](../robot-separation/) |
| `guarding` | The cell's operating mode, manual reduced or automatic, and the reduced speed. | 9 |
| `sync`, `sync_timeout` | Which robots a synced move waits for, and for how long (default 30 s; `0`: no limit). | [20](../robot-coordination/) |
| `carriers` | Shared motions that move several robots as one. Simulation only. | [34](../carriers/) |
| `moving_frames` | Conveyor belts the robots can follow. Simulation only. | [33](../moving-frames/) |
| `io` | The cell's interfaces: an ABB robot controller, cameras, a PLC, an EtherCAT bus, simulated points. | 10 |
| `inputs`, `outputs` | The cell's named digital and analog points. | 10 |
| `triggers` | Path triggers. | [14](../triggers/) |
| `abb` | Which `io` entry the `abb` module and routes use. | 10 |
| `gripper` | The robot's gripper; simulated in sim mode. | 10 |

`devices`, `sim` and `demo` may also appear: they are for other tools, and the controller does
not read them. [Appendix A](../configuration-reference/) lists every key with its type, unit
and default. The VS Code extension checks `cell.json` against its schema as it is edited.

An unknown key inside a block that the controller checks (`collision`, `tools`, `monitor`,
`guarding`, a hardware driver's keys) is an error. An error in `cell.json` stops the controller at start, with a
message that names the key and the value:

```
cell.json: monitor.admission must be "timed" or "reserve", not "reserved"
cell.json: monitor: unknown key "admision" (enabled, margin, max_interval, guided_reach, budget, admission, reserve_timeout)
cell.json: monitor.reserve_timeout must be seconds, not "30"
cell.json: sync "lift": the cell has no robot "rihgt" (left, right)
```

### Edits while the controller runs

Most of `cell.json` is read again when the file is edited: the scene, collision checking, the
robot block. `monitor`, `guarding`, `sync`, `sync_timeout`, `carriers`, `moving_frames` and `tools`
are not: they take effect at the next start. An edit to one of them is logged and shown in the GUI:

```
cell.json: monitor changed; it takes effect when the cell restarts
```

If the edited value would stop the next start, the message adds the error and "the cell will
not start with it".

### Mode

`robot.mode` is `"sim"` or `"real"` (chapter 3). In sim mode the `hardware` block is not
read, so a cell for a real robot can be run in simulation by changing `mode` alone. `io` is the
cell's, not the robot's: `mode` does not simulate it. Give an `io` entry `"simulate": true` to
keep its device closed (chapter 10).

### Making a cell

- **By hand**: a folder in `<project>/cells/` with a `cell.json`.
- **In VS Code**: **Actuate: New Cell** asks for a name and makes an empty cell with one robot, or
  a copy of a cell. Every robot of the new cell is in sim mode, also when the copied one was real.

### Opening another cell

`GET /api/cells` lists the project's cells: the folders beside this one that hold a `cell.json`.
Each has `refused`, why it cannot be opened (empty when it can). On macOS and Linux the controller
can start again by itself, on the same cell or another one, on the same port:

```
POST /api/cell/restart {"cell": "line-2"}      without "cell": this cell again
```

In the web GUI the list beside the robot's name opens another cell, and **Restart the cell** is in
the **...** menu and in *Cell > Setup*. What programs hold in memory (`cell.shared`, signals) is
lost. The request is refused, with the reason:

- while a program runs or a robot moves;
- when the cell asked for does not load;
- when the running cell or the one asked for has a real robot or a real `io` entry: start the
  controller on such a cell yourself.

On Windows the controller cannot do this: `GET /api/cells` answers `"restart": false`, and the
request is refused with "This controller cannot start again by itself: restart it where it was
started".




## The shared folder

By convention, a cell at `<project>/cells/<name>/` uses `<project>/shared/`, and a project
that is one cell uses its own `shared/`. `cell.json` can say otherwise:

```json
"shared": "../../common"
```

```json
"shared": false
```

The first names another folder, relative to the cell; the second turns sharing off. The
folder need not exist: its parts are used when they are there, and created when something is
first saved into them. The controller logs the shared folder it uses at start (`Project
shared folder: ...`).

## Programs

`programs` names one folder, or a list with the cell's own first:

```json
"programs": "programs"
```

```json
"programs": ["programs", "../../common/scripts"]
```

- Paths are relative to the cell folder. An absolute path is accepted.
- The first folder is the cell's own: new programs are created there, and the generated
  `robot.pyi` stub is written there.
- The project's `shared/programs` is added after the listed folders without being named.
- Every folder is on Python's path, the cell's own first, so a program can `import` a module
  from any of them.
- A folder that does not exist is logged at start (`Programs folder not found, skipped`) and
  left out. The cell's own folder is created by the first save.

**Names.** A program is named by its file name. Where two folders hold the same file name,
the earlier folder's file has the plain name and the later one is named by its path from the
cell:

```
cells/line-1/programs/Dance.py     ->  Dance.py
shared/programs/Dance.py           ->  ../../shared/programs/Dance.py
shared/programs/Paces.py           ->  Paces.py
```

**Saving.** A program that exists is saved where it is: saving `Paces.py` above changes the
shared file for every cell. A program that no folder has is created in the cell's own
folder.

## Targets

A target is a named position (chapter 1). The targets folder (`targets` by default) holds:

- `targets/<robot>.json`: the targets of one robot model, by package id, such as
  `targets/irb1200.json`;
- `targets/global.json`: targets for any robot (an older place, still read).

A target name is looked up for the active robot in this order:

1. the cell's `targets/<robot>.json`;
2. the cell's `targets/global.json`;
3. the project's `shared/targets/<robot>.json`;
4. the project's `shared/targets/global.json`;
5. the robot package's starter targets (read-only).

The first match is used. The scopes clients show are `robot` (1), `global` (2), `project` (3
and 4) and `package` (5).

### The file format

```json
{
  "version": 1,
  "data": {
    "Home": {
      "datatype": "RobotPosition", "name": "Home", "type": "joint",
      "joints": [0, -38.6, 69.8, 0, -63.1, 0]
    },
    "pick_a": {
      "datatype": "RobotPosition", "name": "pick_a", "type": "cartesian", "frame": "fixture_a",
      "tcp": { "position": { "x": 0, "y": 0, "z": 50 }, "rotation": { "rx": 180, "ry": 0, "rz": 0 } }
    }
  }
}
```

- `type` is `joint` (by `joints`, degrees, one per joint) or `cartesian` (by `tcp`, mm and
  XYZ Euler degrees).
- `frame`, on a Cartesian target only, is the frame `tcp` is stated in (chapter 6). Without
  it, the robot's base.
- A Cartesian target carries no tool: a move to it puts the active tool at the pose
  (chapter 7). A joint target does not depend on the tool.


### Teaching

| Where | Writes |
|---|---|
| The web GUI's **Teach** panel (**Save target**, in the *Robot* workspace); **Teach New Target** in the extension's Targets view; `robot.save_target(name, data)`; `POST /api/targets` | the cell's `targets/<robot>.json` |
| The same panel with **Share with every cell of the project**; **Teach New Project Target** in the extension; `"global": true` in `save_target` or `POST /api/targets` | the project's `shared/targets/<robot>.json` |

A project target that exists is changed and deleted where it is. With `"shared": false`
there are no project targets, and `"global": true` writes the cell's `targets/global.json`.

```python
import robot

robot.save_target("above_bin", {"type": "joint", "joints": robot.get_joints()})
robot.save_target("pick", {"type": "cartesian", "tcp": robot.get_tcp(), "global": True})
robot.move_to_target("above_bin")
```

A shared pose means the same thing in two cells only if they run the same robot at the same
base position. Nothing checks the base position. Joint targets per robot model share well.

### Several controllers on one project

The controllers of two cells can run at the same time and use the same shared files. The
files are read again when they change on disk and written at once on a save, so each
controller sees the other's targets. A client sees its own controller's saves at once and
another controller's at its next load of the list.

## Several robots in one cell

A cell is one workspace. When several robots share it, `cell.json` lists them under
`"robots"` instead of `"robot"`:

```json
{
  "version": 1,
  "name": "line",
  "robots": [
    { "name": "left",  "package": "irb1200", "mode": "sim", "base": [0, 0, 0, 0, 0, 0] },
    { "name": "right", "package": "irb1200", "mode": "sim", "base": [1400, 0, 0, 0, 0, 180] }
  ]
}
```

A cell with `"robot"` is read as a list of one robot, named after its package, with its base
at the cell's origin and the cell's folder as its own.

### A robot's entry

Each entry has the keys of `robot` (`package`, `mode`, `tool_link`, `home`, `redundancy`) and
the keys that belong to one robot: `hardware`, `gripper`, `tools`, `tool`, `abb`, `triggers`,
`programs`, `targets`, `variables`, `dynamics`, `paths`. In a cell with `"robots"`, those keys
are never at the top level; one there is an error. Also:

| Key | |
|---|---|
| `name` | Letters, digits, `-` and `_`. Default: the package id. Unique, ignoring case, and not the name of a folder the cell uses (`programs`, `targets`, `shared`, `robots`, `paths`, `cells`). |
| `optional` | `true` lets the cell start when this robot is real and does not start (below). Default `false`. |
| `base` | The robot's base in the cell frame, `[x, y, z, rx, ry, rz]` in mm and XYZ Euler degrees. Default: the origin. It is the frame `<name>/base` (chapter 6). |
| `port` | The robot's port (below). |
| `folder` | The robot's own folder in the cell. Default: its name. It holds what a cell folder holds for one robot: `dynamics.json`, `limits.json`, `controller_settings.json`, `telemetry_config.json`, `programs/`, `targets/`, `UserVariables.json`, `paths/`. Paths in the entry are relative to it. `"."` is the cell's own folder, for one robot of the cell. Two robots never share a folder. |

The other keys stay at the top, once for the whole cell: `name`, `description`, `version`,
`shared`, `scene`, `collision`, `limit_monitor`, `monitor`, `guarding`, `sync`, `sync_timeout`,
`carriers`, `moving_frames`, `io`, `inputs` and `outputs`.

**Converting a cell.** To add a robot to a cell with `"robot"`, run **Actuate: Convert Cell to
Several Robots** in VS Code. It says first what it moves: the robot's keys into an entry of
`"robots"`, and its files into the robot's folder. Simulated robots can then be added, placed and
removed in *Cell > Setup* (chapter 8); real ones are written into `cell.json` by hand.

### Adding a robot in the 3D view

This starts with a cell that has one simulated robot in a `"robots"` list:

```json
{
  "version": 1,
  "name": "two",
  "robots": [
    { "name": "left", "package": "rodot", "mode": "sim" }
  ]
}
```

1. Start the controller on the cell and open the web GUI. Click **Cell**, then **Setup**.
2. Click **Add robot** and choose *Rodot (rodot)*. A second arm appears, in yellow because it is not
   saved yet, and its entry opens at the right.
3. Set **Name** to `right`, **Base** X to 500 and Y to 0, and **Turn** Z to 180. The arm can also be
   dragged by the arrows at its base. The two now face each other, 500 mm apart.

   ![Setup with two arms: left with its blue ring, and the new arm in yellow at X 500, with its name, base and turn in the panel at the right](../images/projects-add-robot.png)

4. Click **Save**. The entry is written to `cell.json`, and the panel says that the robots take effect
   when the cell restarts. Until then the new robot is not simulated and cannot be moved.
5. Stop the controller and start it on the cell again. On macOS and Linux, *Restart the cell* under
   **...** does it.
6. Reload the page and click **Cell**. Both robots are listed, each with its own colour, and
   **Clearance** gives the smallest distance between them. The list at the left of the top bar opens
   the page of the other robot, which has the next port.

   ![The Cell workspace after the restart: left with a blue ring and right with an orange one, both at rest, and a clearance of 242 mm between them](../images/projects-two-robots.png)

The new entry in `cell.json`:

```json
{ "name": "right", "package": "rodot", "mode": "sim", "base": [500, 0, 0, 0, 0, 180] }
```

Adding boxes to a cell and testing moves against them is in
[chapter 8](../scene-and-collision/#example-a-post-in-the-way). VS Code has the same Setup in its
Cell Viewer ([chapter 23](../vscode-extension/)).

### Ports

The first robot uses the cell's port: `--port`, else `server_config.json`, else 8080. It has no
`port` of its own. Every other robot uses its `port`, or the cell's port plus its index in the
list. No two robots may have the same port.

### Running

One controller process runs every robot of the cell, on one clock. Each robot has its own
server on its own port, and a client talks to one robot exactly as it talks to a one-robot
controller.

- A robot whose hardware does not open does not start, and never runs in simulation instead.
- **A real robot that does not start stops the whole cell from starting**, because it still
  stands in the room and the other robots cannot be checked against it:

  ```
  The cell did not start: robot "right" (real) did not start, and the other robots would move through its space unchecked. Bring it up, or set "optional": true on it in cell.json "robots" to run the cell without it
  ```

  With `"optional": true` on that robot the others start, and nothing checks them against it:
  keep its space clear.
- A simulated robot that does not start never holds the cell. If no robot starts, the controller
  exits with an error.
- A robot that fails while running is stopped and refuses motion; the others run on, and its port
  still answers. Restart the controller to run it again.
- Every robot has its own `gripper` and `robot.gripper`, simulated in sim mode (chapter 10). A
  `robotiq_rws` gripper is for the first robot only: on a later robot in real mode, that robot
  does not start.
- Every robot reads and sets the cell's `inputs` and `outputs`. Cameras, the `abb` module and
  path triggers are for the first robot only.
- A robot's package cannot be switched from a client in a cell with `"robots"`: edit
  `cell.json`.
- Each robot runs its own programs ([chapter 20](../robot-coordination/)). `import robot` in a
  program is the robot whose port started it.

`GET /api/cell/robots`, on any robot's port, lists the robots:

```json
{
  "cell": "line",
  "robots": [
    { "name": "left",  "port": 8080, "mode": "sim", "state": "running", "programs": true, "self": true },
    { "name": "right", "port": 8081, "mode": "sim", "state": "running", "programs": true }
  ]
}
```

`self` marks the robot whose port answered. `state` is `running` or `failed`, with `error`
saying why.

The robots are kept apart by the shared-space monitor, set with `monitor`
([chapter 19](../robot-separation/)).

### Errors

The errors name the robot:

```
cell.json: has both "robot" and "robots"; use one
cell.json: "gripper" belongs to a robot in a cell with "robots"; move it into one of them
cell.json: robots[1]: the name "irb1200" is also robots[0]'s; give each robot its own "name"
cell.json: robots[0] "left": the first robot uses the cell's port (--port, else server_config.json, else 8080); remove "port"
```

## server_config.json

Optional, in the cell folder. It sets the port and the network settings of the controller's
server:

```json
{
  "version": 1,
  "server": { "host": "0.0.0.0", "port": 8080 }
}
```

`host` `0.0.0.0` accepts connections on every network interface; `127.0.0.1` accepts them from this
computer only. `--port` on the command line overrides `port`. The file is read at start.

| Setting | Default | Meaning |
|---|---|---|
| `host` | `"0.0.0.0"` | The address the server listens on. |
| `port` | 8080 | The first robot's port. |
| `corsAllowedOrigins` | `[]` | Pages on other sites that may use the controller, as `https://name:port`. `"*"` is ignored, with a warning. |
| `allowedHosts` | `[]` | Names the controller may be reached by, besides `localhost`, IP addresses and the computer's own name. `"*"` accepts any, for a controller behind a reverse proxy. |
| `allowCredentials` | `false` | Adds `Access-Control-Allow-Credentials: true` to replies to an allowed page. |
| `mcpEnabled` | `true` | Serve the MCP endpoint `/mcp` ([chapter 27](../mcp-server/)). |
| `mcpAllowMotion` | `true` | Offer the MCP tools that move the robot, or change something in the cell or its files. `cell_signal` is offered in any case. |
| `mcpToken` | `""` | The token MCP clients on other computers must send. Empty: clients on this computer only. |

[Appendix A](../configuration-reference/) lists the remaining keys, which name folders for a
controller started without `--project`.

### Who may use the controller

**There is no login.** Any program that can reach the port can use the whole API: move the robot,
run and change programs. Keep the port on a trusted network, or set `host` to `127.0.0.1`.

Web pages are checked, so that a page on another site cannot command the robot through a browser on
the network. A request passes when both hold:

1. The `Host` it names is `localhost`, an IP address, this computer's name (with or without
   `.local`), or listed in `allowedHosts`.
2. It has no `Origin` header (programs, the VS Code extension and the Stream Deck plugin send
   none), or the origin is a page on this computer, a page served from the same host as the
   controller, a VS Code webview, or listed in `corsAllowedOrigins`.

Any other request is answered with 403 and does nothing:

```json
{"success": false, "error": "Origin not allowed: ..."}
```

A page opened from a file has no origin that can be listed: serve it from a web server.
