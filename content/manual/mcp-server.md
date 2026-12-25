---
title: "The MCP Server"
description: "The controller has a server for the Model Context Protocol (MCP), the protocol by which AI assistants use tools. An assistant connected to it can read the..."
chapter: "27"
weight: 27
---

The controller has a server for the Model Context Protocol (MCP), the protocol by which AI
assistants use tools. An assistant connected to it can read the robot's state, plan and run paths,
save targets, and write and run programs. This chapter describes how to connect one, what it may
do, and every tool.

> **An assistant can move the robot.** With the default settings a connected assistant may run
> motion and programs without anyone confirming it, on real hardware too. Connect one to a real
> robot only while a person watches it with the emergency stop within reach, or switch motion off
> ([Configuration](#configuration)). Nothing in this chapter is a safety function.

## How it works

The server is part of the controller, at the address `/mcp` on each robot's port. The assistant
calls *tools*. A tool is a named function with arguments, such as `move_to_target`. What the tools
do goes through the same controller as every other client: the same limits, the same collision
check, the same programs.

- In a cell of several robots each robot's address serves that robot.
- While an assistant acts, the other clients show a message, *AI agent: ...*, with what it does.
- Joints are in degrees, poses `[x, y, z, rx, ry, rz]` in mm and degrees (chapter
  [3](../conventions/)).
- A refused call returns an error whose text says why.

The transport is Streamable HTTP. The server answers each request with JSON and offers no event
stream. It accepts the protocol versions from 2025-03-26 to 2025-11-25, with a session, and
2026-07-28 without one.

## Connecting an assistant

Start the controller, then add its address to the assistant as an HTTP MCP server. In most clients
this is an entry in a JSON file:

```json
{
  "mcpServers": {
    "actuate": { "type": "http", "url": "http://localhost:8080/mcp" }
  }
}
```

In Claude Code, the command does the same:

```powershell
claude mcp add --transport http actuate http://localhost:8080/mcp
```

With a token, the client sends it as a header:

```json
{
  "mcpServers": {
    "actuate": {
      "type": "http",
      "url": "http://192.0.2.20:8080/mcp",
      "headers": { "Authorization": "Bearer <token>" }
    }
  }
}
```

Begin with a question that moves nothing, such as "describe the robot". `get_robot_info` tells the
assistant whether it has a real robot (`hardware`).




## Access

| | |
|---|---|
| No token set | Only programs on the controller's own computer may call. Others get 403 |
| Token set | Any computer may call that sends `Authorization: Bearer <token>`. Without it, or with a wrong one, the answer is 401. This also applies to the controller's own computer |
| Web pages | Only pages served from the controller's own computer, whatever the token |

The checks of chapter [26](../http-api/#access) apply as well. The token protects the MCP
address only. The rest of the API has no login, and an assistant that can run commands on a
computer in the same network can use it directly. The connection is not encrypted, so the token
can be read on the network.

## Configuration

In `server_config.json`, under `"server"`:

| Key | Default | |
|---|---|---|
| `mcpEnabled` | `true` | `false` switches the server off. `/mcp` then answers 404 |
| `mcpAllowMotion` | `true` | `false` removes the tools that move the robot or change something. The tables below say which |
| `mcpToken` | none | The access token |

```json
{
  "version": 1,
  "server": { "port": 8080, "mcpAllowMotion": false }
}
```

The settings are read when the controller starts. They can also be changed while it runs, with
`POST /api/settings/server/save`, and are then used at once. That request replaces the whole
section: read the warning in chapter [26](../http-api/#settings) first. The web GUI's settings
page does not show these keys.

## Tools

The last column says when a tool is offered: *always*, or only while motion is allowed
(`mcpAllowMotion`). An argument in brackets is optional.

### State

| Tool | | Offered |
|---|---|---|
| `get_robot_state` | Joints, tool pose, whether the robot moves, the speed override, motors, hardware, emergency stop and last error | Always |
| `get_robot_info` | The cell, the robot, its joint limits, its tools, and whether it is real or simulated | Always |
| `solve_ik` | Joints for a pose, without moving. `tcp`, [`seed`] | Always |
| `get_trace` | Where the tool went since `clear_trace`: length, duration and bounds, and how near it came to the waypoints of the last `run_path`. [`format`]: `summary`, `points` or `plot`, a picture | Always |
| `clear_trace` | Starts a new trace | Always |

The trace has a point every 0.1 mm or 0.1°, and keeps the last 32768. `points` returns 200 by
default and 2000 at most. A `plot` is seen from the side named by `view` and is 480 pixels wide by
default (128 to 1024).

### Motion

The moves wait until the robot is there, 30 s by default and 120 s at most (`timeout_s`), or
return at the start with `"wait": false`. After the time the move goes on, and the answer says so.
They are refused while a program runs, the robot is jogged or it is moving.

| Tool | | Offered |
|---|---|---|
| `move_to_joints` | A joint move. `joints` | With motion |
| `move_to_tcp` | A straight move, or with `"motion": "joint"` a joint move, to a pose. `tcp`, [`frame`] | With motion |
| `move_to_target` | A move to a saved target. `name`, [`motion`] | With motion |
| `run_path` | A motion through `waypoints`, joints or poses, with rounded corners. [`mode`]: `linear`, `smooth` or `spline` | With motion |
| `check_path` | Plans such a path without moving: whether it is possible, and how long it takes | Always |
| `set_speed_override` | `speed`, more than 0 and at most 1. Also acts on a running move | With motion |
| `set_tool` | Changes the active tool. `name` | With motion |
| `stop_motion` | Brakes along the path and waits for rest | Always |
| `kill_motion` | Stops at once and drops the motion. It does not latch the emergency stop | Always |
| `reset_emergency_stop` | Resets a latched emergency stop | With motion |

> **An assistant can reset the emergency stop.** `reset_emergency_stop` is offered with the
> default settings. An assistant cannot latch it: only a person does, from another client. Do not
> rely on the latch to keep a connected assistant from moving the robot. Switch motion off, or use
> the robot's own emergency stop.

### Targets and limits

| Tool | | Offered |
|---|---|---|
| `list_targets`, `get_target` | The saved targets, and one by `name` | Always |
| `save_target` | Saves the present position. `name`, [`global`], [`overwrite`] | With motion |
| `delete_target` | `name` | With motion |
| `get_dynamics` | The speed, acceleration and jerk limits, and the corner rounding | Always |
| `set_dynamics` | Changes them until the controller restarts | With motion |

### Programs

| Tool | | Offered |
|---|---|---|
| `list_programs`, `read_program` | The program files, and one file's text | Always |
| `write_program` | Writes a program file. `name`, `content`, [`overwrite`]: an existing file is kept unless it is `true` | With motion |
| `run_program` | Runs a Python program and returns what it printed. `name`, [`wait`], [`timeout_s`] | With motion |
| `get_program_status` | Whether a program runs, its line, output and error. [`since`]: the output line to begin at | Always |
| `stop_program` | Stops the program and its motion | Always |
| `program_preview` | What a program's moves go to, without running it, and its last run. `name`, [`robot`] | Always |

A program can do what Python can on the controller's computer: read and write files, and use the
network. The speed and collision checks of the controller apply to its moves only.

### User variables and the cell

| Tool | | Offered |
|---|---|---|
| `list_user_variables`, `get_user_variable` | The user variables (chapter [18](../user-data/)) | Always |
| `set_user_variable` | Sets one, or creates it. `name`, `value` | With motion |
| `wait_for_user_variable` | Waits for a value, 10 s by default and 120 s at most. `name`, `value` or `any_of` | Always |
| `cell_status` | The zones, signals and values the robots' programs share (chapter [20](../robot-coordination/)) | Always |
| `cell_signal` | Sets or clears a signal. `name`, `set` | Always |

> **`cell_signal` is offered without motion too.** A program that waits for the signal goes on
> when an assistant sets it, and may then move a robot.

### Devices

| Tool | | Offered |
|---|---|---|
| `set_power` | Switches the motors. `on`. An arm on its own servos goes limp without power and can fall | With motion |
| `get_gripper` | The gripper's state | With a gripper |
| `move_gripper` | `position` in percent, 0 open to 100 closed, or `mm`. [`speed`], [`force`] in percent, [`wait`] | With a gripper and motion |
| `activate_gripper` | Activates a gripper that needs it | With a gripper and motion |
| `get_io` | The input and output points | With points |
| `set_io` | Sets an output. `name`, `value` | With points and motion |
| `wait_io` | Waits for a point: `value`, `above` or `below`. [`timeout`] 10 s by default, 30 s at most | With points |
| `capture_image` | A picture from a camera. `camera`, [`format`], [`max_size`] in pixels | With a camera |
| `set_hardware_following` | Switches whether the hardware follows the controller. `following` | With such hardware, and motion |

`set_power`, `move_gripper`, `activate_gripper` and `set_io` are refused while a program runs.




## Resources and prompts

A client can also read these documents:

| Resource | |
|---|---|
| `actuate://api/python` | The commands of the `robot` module, with examples |
| `actuate://robot/dynamics` | The robot's limits |
| `actuate://robot/urdf` | The robot's description |
| `actuate://programs/{name}` | A program's text |

and offers these prompts, texts that start a task: `write_program` (`task`), `inspect_robot` and
`plan_path` (`description`).

## When a call is refused

| State | |
|---|---|
| Emergency stop latched | Moves and `run_program`, until it is reset. The gripper, the motors, outputs, signals and hardware following are not refused |
| Manual reduced mode | Only `move_to_joints`, `move_to_tcp`, `move_to_target`, `run_path` and `run_program` |
| A program runs | Moves, `set_dynamics`, `set_tool` and the devices above |
| The motors are off | Moves, and a gripper on the same servos |
| A pose out of reach, a collision | The controller's reason is returned, and nothing moves |
| An argument the tool does not have | *Invalid arguments*, with the name |

> **Manual reduced mode does not keep an assistant from acting on the cell.** In this mode it can
> still open or close the gripper, switch the motors, set outputs and the cell's signals, switch
> hardware following and reset the emergency stop. `mcpAllowMotion` off removes these tools,
> except `cell_signal`. While someone works at the robot, switch the server off with `mcpEnabled`.

## Limits

- **No confirmation.** The controller does not ask anyone before it carries out a call. Whether
  the assistant asks is up to the assistant.
- **No jogging, no belts.** There are no tools for jogging, saved paths, the scene, frames or
  moving frames. A program can use what the `robot` module offers.
- **Limits last until a restart.** `set_dynamics` does not write the file.
- **One token** for every client, with all rights or none.
