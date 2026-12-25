---
title: "Introduction"
description: "Actuate is a robot controller. It plans and executes the motion of an industrial or desktop robot arm, runs Python programs that command the arm, and offers..."
chapter: "1"
weight: 1
---

Actuate is a robot controller. It plans and executes the motion of an industrial or desktop
robot arm, runs Python programs that command the arm, and offers the robot's state and
commands to several clients over the network.

## The parts

**The controller.** One process, `robot_server`, runs a cell: the robot or robots in it, their
hardware drivers, programs and data. It computes where each robot should be many times a second
([chapter 31](../tick-timing/)), sends joint setpoints to the hardware (or to its own simulation), and
checks every motion against the robot's limits. It serves an HTTP API, a WebSocket and an MCP endpoint on
one port.

**The motion planner.** Moves are planned before they run: joint moves, linear moves of the
tool, and paths through several waypoints with blending between them. Trajectories are
jerk-limited and held to the velocity, acceleration and jerk limits of each joint and of the
tool's Cartesian motion (`dynamics.json`, chapter 9).

**Python programs.** A program is a Python file. It imports the `robot` module and calls it to
move the arm, read its state, save targets and talk to devices:

```python
import robot

robot.move_to_joints([0, -30, 60, 0, 45, 0])
print(robot.get_tcp())
```

Programs run inside the controller, in its embedded Python interpreter, so they can use the
standard library and installed Python packages. [Chapter 17](../programs/) describes writing
and running programs; [chapter 21](../python-api/) lists every call.

**The clients.** Every client talks to the controller over its network API. None of them
holds state of its own that the controller does not have.

| Client | What it is for | Chapter |
|---|---|---|
| Web GUI | The controller's own page: 3D view, cell setup, jogging, programs, targets, settings | [22](../web-gui/) |
| VS Code extension | Writing, running and debugging programs; targets, jogging, 3D view | [23](../vscode-extension/) |
| Phone page | A touch page at `/phone`: jog, targets, programs, motors, gripper | [24](../phone-page/) |
| Stream Deck plugin | Keys that run programs, jog, set speed and switch motors | [25](../stream-deck/) |
| HTTP and WebSocket | The API every client above uses, for your own software | [26](../http-api/) |
| MCP | The Model Context Protocol at `/mcp`, for AI assistants | [27](../mcp-server/) |

The controller can also run inside a web page, with simulated robots and no installation: the
browser demo ([chapter 2](../installation/#the-browser-demo)).

## Terms

These terms are used throughout the manual.

**Cell.** One physical workspace: the robot or robots in it, their hardware, programs,
targets and settings. A cell is a folder with a `cell.json` file at its root. One controller
process runs one cell.

**Project.** A folder of cells and what they share. Cells live in `<project>/cells/<name>/`.
A project may also be a single cell, with `cell.json` at the project's root.

**Shared folder.** The project's `shared/` folder. It holds programs every cell can run and
import (`shared/programs`) and targets every cell can use (`shared/targets`). A cell finds it
by convention; `cell.json` can name another folder or turn it off (chapter 4).

**Robot package.** The description of a robot model: its URDF (kinematics and, where given,
masses), `robot.json` (joint names and units, tool link, hardware profiles), default dynamic
limits, 3D models and starter targets. A cell names a package in `cell.json`, for example
`"robot": { "package": "rodot" }` (chapter 5).

**Target.** A saved robot position with a name. A joint target stores joint values; a
Cartesian target stores a tool pose, optionally in a named frame. Programs and clients move
to targets by name (`robot.move_to_target("Home")`). Targets are kept per robot model, per
cell and per project (chapter 4).

**Frame.** A named coordinate frame in the cell's frame tree. The root is `cell`; each robot
adds its base, flange and tool; user frames, such as a table or a fixture, are defined in
`frames.json` (chapter 6). A pose is always stated in some frame; without one it is in the
robot's base frame.

**TCP.** The tool centre point: the point and orientation of the active tool. Every pose the
controller takes or reports, such as `robot.get_tcp()` or the target of `robot.move_to_tcp`,
is the pose of the TCP.

**Tool.** A named frame on the robot's flange, defined in `cell.json` by its pose on the
flange and, optionally, its mass and centre of gravity. One tool is active at a time. With no
tools defined, the active tool is `flange`, the robot's tool link itself (chapter 7).

**Program.** A Python file in one of the cell's program folders, run by the controller. A
program is named by its file name, for example `basic_movement.py`
([chapter 17](../programs/)).

**Point.** A named digital or analog input or output of the cell, such as `part_present` or
`clamp` (chapter 10).

**Carrier.** A shared motion that moves several robots holding one part
([chapter 34](../carriers/)).

**Moving frame.** A frame that travels, such as a conveyor belt, which a robot can follow
([chapter 33](../moving-frames/)).

Appendix B, the [glossary](../glossary/), lists these and the other terms of the manual.

## How this manual is organised

| Part | Chapters | Contents |
|---|---|---|
| I. Getting Started | 1 to 3 | This introduction, installation and a first run, units and conventions |
| II. Setting Up a Cell | 4 to 10 | Projects and cells, robot packages, frames, tools, scene and collision, limits, hardware |
| III. Moving the Robot | 11 to 16 | Jogging, motion, paths, triggers, stops, hand guiding |
| IV. Programs | 17 to 21 | Writing and running programs, user data, several robots, the Python API reference |
| V. Clients and Integration | 22 to 28 | Web GUI, VS Code extension, phone page, Stream Deck, HTTP and WebSocket, MCP, browser demo |
| VI. Operation | 29 to 32 | Data collection, logs and repro files, tick timing, troubleshooting |
| VII. Moving Frames and Carriers | 33 and 34 | Following a conveyor belt, moving several robots as one |
| Appendices | A to C | Configuration file reference, glossary, supported robots and drivers |

Features that are not finished are described where they belong and marked **In
development**, with what is not yet settled.

## Safety

Actuate drives real robots. A cell in real mode (chapter 3) moves the physical arm, and
everything that moves the simulated robot moves the real one. The emergency stop in the
clients is a software stop that goes through the network and the controller process. It is
not a safety function and does not replace the robot's hardware emergency stop circuit,
which must be installed, tested and within reach. Check programs, speeds and targets in
simulation before running them on hardware, and keep people out of the robot's reach while
it can move.

The operating modes, manual reduced and automatic (chapter 9), limit speed and refuse some
commands. They are not a safety function either.
