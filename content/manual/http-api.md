---
title: "The HTTP and WebSocket API"
description: "Every client of the controller uses the same interface: HTTP requests for commands and files, and a WebSocket for the live state and for jogging. Your own..."
chapter: "26"
weight: 26
---

Every client of the controller uses the same interface: HTTP requests for commands and files, and
a WebSocket for the live state and for jogging. Your own programs can use it too, in any language.
This chapter describes who may connect, the conventions, the WebSocket and every route.

Robot programs that run inside the controller use the Python module instead (chapter
[21](../python-api/)). AI agents use MCP (chapter [27](../mcp-server/)).

## Addresses

The server listens on port 8080 unless `--port` or `server_config.json` says otherwise (chapter
[2](../installation/)). In a cell of several robots each robot has a server of its own, on its
own port, and the routes of a port act on that robot (chapter [4](../projects-and-cells/)). The
routes under `/api/cell/` concern the whole cell and are the same on every port.

The connection is not encrypted. To use HTTPS, put a reverse proxy in front of the server and list
its name in `allowedHosts`.

## Access

> **There is no login.** Any program that can reach the port can run programs on the controller's
> computer, change files of the cell and move the robot. The server listens on every network
> interface by default. Restrict it to this computer (`"host": "127.0.0.1"`) or to a network whose
> devices you trust, and never make the port reachable from the internet.

What the server does check protects against web pages: a page of any site could otherwise send
requests to the controller through the browser of a person who visits it. Every request, and every
WebSocket, must pass two checks.

| Header | Accepted |
|---|---|
| `Host` | `localhost`, an IP address, the computer's own name, that name with `.local`, and the names in `allowedHosts` |
| `Origin` | No `Origin` at all (programs, curl, the VS Code extension, the Stream Deck plugin). A page on this computer. A page of the same host as `Host`, on any port. A VS Code webview. The entries of `corsAllowedOrigins` |

A request that fails a check gets status 403, and nothing is done:

```json
{ "success": false, "error": "Origin not allowed: https://example.com. ..." }
```

A page opened from a file sends `Origin: null` and is refused. It has to be served from an
address.

The MCP endpoint has a check of its own, which is stricter (chapter
[27](../mcp-server/#access)).

### Settings

`server_config.json` in the cell folder, under `"server"`. All keys are optional.

| Key | Default | |
|---|---|---|
| `host` | `"0.0.0.0"` | The address to listen on. `"0.0.0.0"` is every network interface, `"127.0.0.1"` only this computer |
| `port` | `8080` | The port of the first robot |
| `allowedHosts` | `[]` | Further names the server may be reached by, such as `"robot.example.com"`. `"*"` accepts any |
| `corsAllowedOrigins` | `[]` | Web pages of other servers that may use the API, written exactly as `"https://name:port"`. `"*"` is ignored |
| `allowCredentials` | `false` | Lets those pages send cookies |
| `staticRoot` | the installed one | The folder of the web GUI's files |
| `mcpEnabled`, `mcpAllowMotion`, `mcpToken` | `true`, `true`, none | The MCP server (chapter [27](../mcp-server/#configuration)) |

```json
{
  "version": 1,
  "server": {
    "host": "0.0.0.0",
    "port": 8080,
    "allowedHosts": ["robot.example.com"],
    "corsAllowedOrigins": ["https://dashboard.example.com"]
  }
}
```

The settings are read when the controller starts. The three `mcp` keys, when saved over HTTP, are
used at once.

> **Saving replaces the section.** `POST /api/settings/server/save` writes the keys it is given
> and returns the others to their defaults. A save without `mcpToken` removes the token, and one
> without `mcpAllowMotion` allows motion again. Read `GET /api/settings/server/persisted` first,
> change what you need, and send all of it. The token is read as `********`, and sending that
> keeps it.

### Roles and tokens

> **In development.** Not available. The controller has no roles, and apart from the MCP token no
> tokens. No setting turns this on: what [Access](#access) says above applies.

It is planned that every request and every WebSocket carries a token, and that the token has a
role. Each role includes the one before it.

| Planned role | May |
|---|---|
| Viewer | Read the state, the logs and the programs |
| Operator | Jog and move the robot, run programs, work the motors, the gripper and the outputs, teach targets |
| Engineer | Write programs, change limits, tools and dynamics, change the operating mode |

Stopping the robot is to stay open to every client that is allowed to connect. A token is to be
required as soon as the server listens on more than its own computer, and not before. The MCP
token is to become one of these tokens.

Also planned is that in manual reduced mode one client at a time holds control of the motion.

Not settled: when this will be built, and whether the VS Code extension stores tokens or asks for
them. Names and details may change. The tokens are meant for a trusted network: the connection
stays unencrypted, so a token can be read on it.

### What the answers disclose

`GET /api/project`, `GET /api/python/environment` and some error messages contain folder names of
the controller's computer. Program files, and backups made from them, are sent as plain text.

## Conventions

- Bodies are JSON, with `Content-Type: application/json`, in UTF-8.
- Joints are in degrees (mm for a prismatic joint). A pose is `[x, y, z, rx, ry, rz]`, in mm and
  in degrees as XYZ Euler angles (chapter [3](../conventions/)). Poses are in the robot's base
  unless a `frame` is given (chapter [6](../frames/)).
- `speed` is a factor of the limits, more than 0 and at most 1. `tcp_speed` is in mm/s.
- A name in an address is URL-encoded: `Path 1` is `Path%201`.

| Status | |
|---|---|
| 200 | Done or accepted. Some routes answer 200 with `"success": false` and the reason in the body: read both |
| 202 | Accepted, and it happens after the answer |
| 400 | The body or a value is wrong |
| 403 | Not allowed (above) |
| 404 | No such route, target, program, or no such device in this cell |
| 409 | Refused in the present state: the emergency stop is latched, a program runs, the robot moves |
| 422 | Understood, but not possible: a pose out of reach, a program with a syntax error |

The reason of a refusal is in `error` or `message`.

### Examples

In PowerShell:

```powershell
$robot = "http://localhost:8080"
Invoke-RestMethod "$robot/api/joints"

$move = @{ joints = @(0, -20, 20, 0, 60, 0); speed = 0.5 } | ConvertTo-Json
Invoke-RestMethod "$robot/api/joints/move" -Method Post -ContentType "application/json" -Body $move
```

In Python, on any computer that can reach the controller, moving to a pose and waiting for the
end:

```python
import json, time, urllib.request

ROBOT = "http://localhost:8080"

def call(path, body=None):
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(ROBOT + path, data, {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=10) as answer:
        return json.load(answer)

goal = [400, 0, 400, 180, 0, 180]
if not call("/api/ik", {"tcp": goal})["success"]:
    raise SystemExit("out of reach")
call("/api/tcp/move", {"tcp": goal, "tcp_speed": 200})
time.sleep(0.2)
while call("/api/status")["runningMotion"]:
    time.sleep(0.1)
print(call("/api/tcp"))
```

> **An accepted move is not a finished one.** The motion routes answer as soon as the move is
> queued. It is planned after that, and a move that cannot be planned (a pose out of reach, a
> joint beyond its limit, a collision) is reported in the controller's log and to the clients on
> the WebSocket, not in the answer. Check a pose with `POST /api/ik` or `POST
> /api/collision/check` before, and compare the position after.

## The WebSocket

Connect to `ws://<address>:<port>/ws`. The server sends the robot's state at once and then
continuously. Every message is one JSON object. Messages to the client have a `type`, messages to
the server a `command`.

### Messages from the server

| `type` | |
|---|---|
| `robot_data` | The state, every 10 ms by default: `time`, `joints`, `tcp`, `tool`, `runningMotion`, `emergency`, `speed`, `guarding`, `jog`, `parameters`, and the velocity, acceleration and jerk of the joints, the TCP, the path and the rotation. With hardware also `measuredJoints` and `measuredTcp` |
| `toast` | A message for the operator: `message`, `toastType` (such as `error`) and `duration` in ms |
| `user_variable_change` | A user variable got a new value |
| `targets_changed`, `variables_changed`, `paths_changed`, `settings_changed`, `robot_changed` | Something was changed, by a client or in the files. Read it again over HTTP |
| `hold_lapsed` | A held motion was stopped because the client stopped reporting. `after_ms` is the time allowed |
| `jog_rejected` | A jog was refused: `message` and `status`, as over HTTP |
| `jog_response`, `jog_heartbeat_ack`, `move_target_response`, `motion_stop_response`, `status_update` | Answers to the commands below |

Units are those of the conventions above, with seconds: velocities in deg/s and mm/s,
accelerations per s², jerks per s³.

The server keeps at most 1024 messages waiting for a connection that reads too slowly, and drops
the oldest.

### Commands to the server

| `command` | Other keys | |
|---|---|---|
| `getRobotStatus` | | Sends one `robot_data` |
| `setBroadcastInterval` | `interval`, 1 to 60000 ms | The time between two `robot_data`. It applies to **every** client of this server |
| `jog_start` | below | Starts a jog |
| `jog_heartbeat` | | Keeps a jog running |
| `jog_stop` | | Stops the jog |
| `jog_config` | | Returns the jog's settings |
| `move_target` | `name`, `move`: `"joint"` or `"linear"`, `hold` | Moves to a saved target |
| `hold` | | Keeps a held motion running |
| `motion_stop` | | Stops the motion along its path |
| `setJointPosition` | `joint` (from 0), `position` | Sets a joint of a simulated robot **without a motion** |
| `setTCPPosition` | `x`, `y`, `z`, `rx`, `ry`, `rz` | The same for the pose |

A command the server does not know is ignored without an answer.

### Jogging

Jogging is available on the WebSocket only. Chapter [11](../jogging/) describes what the jogs
do.

```json
{ "command": "jog_start", "axis": 0, "direction": 1, "speed": 0.25, "cartesian": false, "hold": true }
```

| Key | |
|---|---|
| `axis` | The joint, or with `cartesian` X, Y, Z, RX, RY, RZ, counted from 0 |
| `direction` | `1` or `-1` |
| `speed` | Factor of the jog speed, 0 to 1. Default 0.5 |
| `cartesian` | `true` to jog the tool. Default `false` |
| `frame` | The frame of a Cartesian jog: `base`, `tool`, `cell` or a named frame |
| `mode`, `value`, `target` | A jog of a limited step, or to a value or position (chapter [11](../jogging/)). Without `mode` the jog is continuous |
| `hold` | See below |

Without `hold`, the client sends `jog_heartbeat` at least every second. If none arrives, the
controller stops the jog after 2 to 3 s. In the measurement for this chapter the robot was at rest
3.3 s after the last heartbeat.

A jog also stops when the connection that started it closes. The robot was at rest 0.26 s later.

### Held motion

With `"hold": true`, a jog or a `move_target` runs only while the client keeps sending
`{"command": "hold"}`. Send it every 100 ms while the key is down. When 400 ms pass without one,
the controller stops the motion and sends `hold_lapsed`. This is the way to build a hold-to-run
key: it also stops when the client hangs. The phone page works like this (chapter
[24](../phone-page/)).

### Camera pictures

`ws://<address>:<port>/ws/camera/<name>` sends a camera's pictures as binary JPEG messages. In the
address `max` is the longest side in pixels (default 1280), `quality` 1 to 100 (default 75) and
`fps` 0.1 to 60 pictures per second (default 10). Answer each picture with any message to get the
next one. Without an answer the next comes after 2 s.

## Routes

The tables name every route of the controller. `<name>` stands for a value in the address. Where
several methods are listed, `GET` reads and the others change.

### Pages and files

| Route | |
|---|---|
| `GET /` , `GET /assets/<path>` | The web GUI (chapter [22](../web-gui/)) |
| `GET /phone` | The phone page (chapter [24](../phone-page/)) |
| `GET /api` | A line of text: the server answers |
| `GET /api/docs` | An older overview page. It is out of date: use this chapter |
| `GET /robots/<id>/<path>` | A robot package's files, such as its URDF and meshes |
| `GET`, `PUT /cell/models/<file>` | A model file of the scene. `PUT` stores the body: `?shared=1` in the shared folder, `?replace=1` over an existing file |
| `POST /mcp` | The MCP server (chapter [27](../mcp-server/)). `GET` and `DELETE` answer 405 |
| `/ws`, `/ws/camera/<name>` | The WebSockets |
| `GET`, `POST /api/test/toast` | Shows a message on every client: `message`, `type`, `duration` in ms |

### State

| Route | |
|---|---|
| `GET /api/status` | `runningMotion`, `emergency`, `speed`, `tool`, `numJoints`, the time and position on the running motion |
| `GET /api/project` | The open cell, its robot, mode, tools and hardware |
| `GET /api/joints` | The joints |
| `GET /api/tcp` | The pose of the active tool. `?frame=<name>` gives it in that frame |
| `GET /api/joints/velocity`, `/api/joints/acceleration`, `/api/joints/jerk` | Per joint |
| `GET /api/tcp/velocity`, `/api/tcp/acceleration`, `/api/tcp/jerk` | Of the tool, per axis |
| `GET /api/path/velocity`, `/api/path/acceleration`, `/api/path/jerk` | Along the path |
| `GET /api/angular/velocity`, `/api/angular/acceleration`, `/api/angular/jerk` | Of the tool's rotation |
| `GET /api/run-settings` | The speeds, accelerations and segmentation in force |

### Kinematics and tools

| Route | |
|---|---|
| `POST /api/ik` | Joints for a pose: `tcp`, optional `seed`. The robot does not move |
| `POST /api/kinematics/fk` | The pose for `joints` |
| `POST /api/kinematics/solutions` | The different joint positions that reach a `pose`. Optional `seeds`, the number of starts tried (64) |
| `POST /api/kinematics/configurations` | The arm poses that reach a `pose`, such as elbow up or down |
| `GET`, `POST /api/tool` | The active tool. `POST` `{"name": "gripper"}` changes it, at rest (chapter [7](../tools-and-payload/)) |
| `GET`, `POST /api/redundancy` | The rule for the spare joint of a seven-joint arm (chapter [5](../robot-packages/)) |
| `POST /api/redundancy/apply` | Moves the spare joint to where the rule wants it. It can answer 200 although the controller then refuses the move, for example while the emergency stop is latched |

### Motion

These routes move the robot, except the ones that say otherwise. Chapter [12](../motion/)
describes the moves.

While the emergency stop is latched, while the hardware does not permit motion, and for a robot
attached to a carrier, the robot does not move. These routes then answer 409: `/api/joints`,
`/api/joints/move`, `/api/tcp`, `/api/tcp/move`, `/api/motion/start`, `/api/waypoints/run`,
`/api/jog/start`, `/api/targets/<name>/move`, and `run` and `move` of a saved path. The others
still answer 200. A waypoint added in `stream` mode, for example, is accepted and then refused by
the controller, which reports it as an error. Read `emergency` in `GET /api/status` first.

| Route | |
|---|---|
| `POST /api/joints/move` | A joint move: `joints`, optional `speed`, `tcp_speed` |
| `POST /api/tcp/move` | A straight move of the tool: `tcp`, optional `frame`, `speed`, `tcp_speed` |
| `POST /api/motion/start` | Several poses in one motion: `{"targets": [[...], [...]]}`, optional `frame` |
| `POST /api/motion/stop` | Brakes along the path (chapter [15](../stops/)) |
| `POST /api/motion/kill` | Stops at once and drops the motion. It does not latch the emergency stop |
| `POST /api/joints`, `POST /api/tcp` | Sets the position of a simulated robot **without a motion**: `joints` or `tcp` |
| `POST /api/speed` | The speed override: `{"speed": 0.5}` |
| `POST /api/waypoints/joint`, `/api/waypoints/tcp` | Adds a waypoint: `joints` or `tcp` |
| `POST /api/waypoints/run` | Runs the waypoints added |
| `POST /api/waypoints/clear` | Drops the waypoints, and stops a running motion |
| `POST /api/waypoints/mode` | `{"mode": "batch"}` waits for `run`, `"stream"` starts as waypoints arrive |
| `POST /api/waypoints/path_mode` | `linear`, `smooth` or `spline`, as `mode` |
| `GET`, `POST /api/motion/lookahead` | How far a streamed motion plans ahead: `seconds`, `waypoints`. `GET` also gives the queue |
| `GET /api/motion/plan` | The planned path of the running motion, for drawing: `?frame=`, `?since=`, `?max_points=` (500) |
| `GET`, `POST /api/segmentation/keypoint` | Planning by keypoints on or off. No motion |
| `GET /api/time/status` | The time on the running motion and its length, in s |
| `POST /api/time/auto-advance`, `/api/time/current` | Holds the motion (`enabled`), and moves to a `time` on it. For inspecting a simulated motion |

> **The speed is not limited to 1 here.** `POST /api/speed` accepts more than 1, for a real robot
> too, and the motion then exceeds the speed and acceleration limits it was planned with. Only
> manual reduced mode holds the speed to 1. Send values from 0 to 1.

### Targets and paths

| Route | |
|---|---|
| `GET /api/targets` | The targets the robot sees |
| `POST /api/targets` | Saves one. `"global": true` saves it for the whole project |
| `PUT`, `DELETE /api/targets/<name>` | Changes or deletes one. `?scope=` names which, when several have the name |
| `POST /api/targets/<name>/move` | Moves there, by the target's kind |
| `POST /api/targets/<name>/move/linear`, `/api/targets/<name>/move/joint` | Moves there in a straight line, or with a joint move |
| `GET /api/paths` | The saved paths (chapter [13](../paths/)) |
| `GET`, `PUT`, `DELETE /api/paths/<name>` | One path |
| `POST /api/paths/<name>/run` | Runs it. `{"start": 2}` from that waypoint |
| `POST /api/paths/<name>/move` | Moves to one waypoint: `index` |
| `POST /api/paths/<name>/rename` | `{"to": "..."}` |
| `POST /api/paths/<name>/preview`, `/route`, `/configurations` | The path's points, its planned route, and the arm poses it can start with. No motion |
| `GET /api/plan` | `available`: whether the controller can plan a way round obstacles for this robot |
| `POST /api/plan` | Starts a search from where the arm stands: `{"target": "Place"}`, `{"pose": [...]}` (base) or `{"joints": [...]}`. Answers 202 with an `id`. No motion |
| `GET /api/plan/<id>` | `state` (`searching`, `ready`, `failed`, `cancelled`), then `duration`, `moves`, the `path`, and `current`: whether it would run now |
| `GET /api/plan/<id>/preview` | The joints along the plan, its points and the tool's line. No motion |
| `POST /api/plan/<id>/run` | Runs it, or answers 409 with why not |
| `POST /api/plan/<id>/cancel`, `DELETE /api/plan/<id>` | Ends the search; drops the plan |

### Programs

Chapter [17](../programs/) describes programs, chapter [18](../user-data/) user variables.

| Route | |
|---|---|
| `GET /api/python/scripts` | The program files |
| `GET`, `PUT`, `POST`, `DELETE /api/python/scripts/<name>` | One program: `content`. `PUT` and `POST` write it |
| `POST /api/python/run` | Runs a file: `{"path": "programs/pick.py"}`. It answers when the program has started. `"async": false` waits for the end, `"stopOnEntry": true` pauses at the first line |
| `POST /api/python/execute` | Runs text: `script`, `async` |
| `GET /api/python/status` | Whether a program runs, which, and its error |
| `GET /api/python/output` | What it printed. `?start=` is the line to begin at: pass the last answer's `newIndex` |
| `GET /api/python/execution-location` | The line being executed |
| `POST /api/python/stop` | Stops the program and its motion |
| `POST /api/python/kill` | For a program that does not end on a stop: kills its motion, and abandons it if it still runs after 0.5 s |
| `GET /api/python/environment`, `/api/python/venv/status` | The Python installation in use |
| `GET /api/programs/<name>/preview` | What each move goes to, without running (chapter [17](../programs/)) |
| `GET /api/programs/<name>/runs`, `/api/programs/<name>/last-run` | The recorded runs, and one of them (`?run=`) |
| `GET /api/programs/files/<path>` | A file of the cell's own program folder, by its name in that folder |
| `GET`, `POST /api/user-variables` | The user variables. `POST` creates one: `name`, `type` (`string`, `int`, `float`, `bool`), `value` as text |
| `GET`, `PUT`, `DELETE /api/user-variables/<name>` | One variable |
| `POST /api/user-variables/reorder` | `{"order": ["a", "b"]}` |

Debugging, as the VS Code extension does it (chapter [23](../vscode-extension/#debugging)):

| Route | |
|---|---|
| `GET`, `POST`, `DELETE /api/python/debug/breakpoints` | The breakpoints |
| `POST /api/python/debug/options` | `breakOnUncaught`: pause at an error |
| `POST /api/python/debug/pause`, `/api/python/debug/continue` | |
| `POST /api/python/debug/step` | `{"kind": "over"}`, `"in"` or `"out"` |
| `GET /api/python/debug/state` | Whether the program is paused, and its call stack |
| `GET /api/python/debug/frames/<n>/variables` | The variables of a stack level |
| `POST /api/python/debug/evaluate` | Evaluates `expression` in a stack level, `frame` |

### Emergency stop and operating mode

| Route | |
|---|---|
| `POST /api/emergency-stop` | Latches the emergency stop of every robot in the cell: their motion and programs stop, and their moves are refused until the reset. `unconfirmed`, when present, names robots whose stop had not finished within 1 s. See below for what it does not cover |
| `POST /api/reset-emergency` | Resets it for this robot only. Nothing moves |
| `GET /api/guarding`, `POST /api/guarding/mode` | The cell's operating mode, `auto` or `manual_reduced`. In manual reduced the tool moves at 250 mm/s at most (chapter [9](../limits/)) |

> **The emergency stop covers the robots' motion and programs, not the whole cell.** When it is latched, the outputs
> with an `on_stop` value take that value and running pulses end. It does not switch the motors
> off, and it does not stop a RAPID program on an ABB robot controller. While it is latched, the
> controller still accepts gripper commands, **Motors On** (`POST /api/power`), outputs and the
> cell's signals, over HTTP and from an AI assistant. `POST /api/python/run` still starts a
> program: its moves are refused, but not its other commands.

> **These are software functions**, not safety functions. They do not replace the robot's
> emergency stop circuit or its safety-rated operating modes.

### Hardware and devices

| Route | |
|---|---|
| `GET`, `POST /api/power` | The motors: `{"on": true}`. `supported` is `false` where there is nothing to switch (chapter [10](../hardware/)) |
| `POST /api/hardware/following` | `{"enabled": false}` stops the hardware following the controller |
| `GET /api/hardware/trace` | The commanded and measured joints of the last `?seconds=` (60, at most 3600), as CSV |
| `GET /api/gripper` | The gripper's state (chapter [7](../tools-and-payload/)) |
| `POST /api/gripper/move` | `position` in percent, 0 open to 100 closed, or `mm`. Optional `speed` and `force` in percent |
| `POST /api/gripper/activate` | Activates a gripper that needs it |
| `GET /api/io`, `GET /api/io/<name>` | The input and output points of the cell, or one |
| `POST /api/io` | Sets an output: `name`, `value` |
| `POST /api/io/pulse` | Switches an output on for a time: `name`, `seconds` |
| `GET /api/cameras` | The cameras |
| `GET /api/camera/<name>/snapshot` | One picture: `?format=jpeg` or `png`, `?max=` the longest side in pixels, `?quality=` 1 to 100 (85) |
| `GET`, `POST`, `PUT /api/rws/<path>` | An ABB robot controller: `status`, `motors`, `rapid/start`, `rapid/stop`, `rapid/reset`, `gripper`, `variables/<name>`, `signals/<name>` (chapter [10](../hardware/)) |

The routes of a device the cell does not have answer 404 or 409.





### Collision, limits and dynamics

| Route | |
|---|---|
| `GET`, `POST /api/collision` | The collision check's state. `{"enabled": false}` switches it off, `true` on again. Not saved: a restart or an edit of `cell.json` restores the cell's value (chapter [8](../scene-and-collision/)) |
| `GET /api/collision/geometry` | The shapes compared |
| `POST /api/collision/check` | Checks one pose: `joints` |
| `GET`, `POST /api/limits` | The joint position limits in use (chapter [9](../limits/)) |
| `POST /api/limits/save`, `/api/limits/reload` | Writes them to `limits.json`, or reads it again |
| `GET`, `POST /api/dynamics` | The speed, acceleration and jerk limits in use |

### Settings

Each group has some of these actions: `persisted` reads the file, `runtime` reads what is in use,
`apply` uses values without saving them, `save` writes the file, and `reload` reads it again.

| Group | Routes |
|---|---|
| `dynamics.json` | `GET /api/settings/dynamics/persisted`, `GET /api/settings/dynamics/runtime`, `POST /api/settings/dynamics/apply`, `/api/settings/dynamics/save`, `/api/settings/dynamics/reload` |
| Named waypoints | `GET /api/settings/waypoints/persisted`, `GET /api/settings/waypoints/runtime`, `POST /api/settings/waypoints/apply`, `/api/settings/waypoints/save`, `/api/settings/waypoints/reload` |
| Planner | `GET /api/settings/controller/persisted`, `POST /api/settings/controller/apply`, `/api/settings/controller/save` |
| Data logging | `GET /api/settings/telemetry/persisted`, `POST /api/settings/telemetry/save` |
| Server | `GET /api/settings/server/persisted`, `POST /api/settings/server/save` ([Access](#access)) |

### Robot packages

| Route | |
|---|---|
| `GET /api/robots`, `GET /api/robots/<id>` | The packages found, and one of them (chapter [5](../robot-packages/)) |
| `GET`, `POST /api/project/robot` | The cell's package. `POST` `{"id": "irb1200"}` changes it, and rewrites `cell.json`. Refused in a cell that lists several robots |
| `POST /api/project/robot/dynamics` | Copies the package's dynamics into the cell |
| `POST /api/robots/<id>/targets/copy` | Copies the package's default targets into the cell: `names`, `overwrite` |
| `POST /api/robots/load` | Deprecated. Use `POST /api/project/robot` |

### The cell

| Route | |
|---|---|
| `GET /api/cell/robots` | The cell's robots with their ports and states |
| `GET /api/cell/monitor` | The distances between the robots (chapter [19](../robot-separation/)) |
| `GET /api/cell/programs` | The programs and running program of each robot |
| `POST /api/cell/run` | Runs the program `path` on every robot, or on none if one cannot |
| `POST /api/cell/stop` | Stops every robot's program |
| `GET /api/cell/coordination` | The zones, signals and values the programs share (chapter [20](../robot-coordination/)) |
| `POST /api/cell/signal` | Sets or clears a signal: `name`, `set` |
| `GET`, `PUT /api/cell/scene` | The scene: boxes, models, robot bases (chapter [8](../scene-and-collision/)) |
| `GET /api/cell/models` | The model files that the scene can use |
| `GET`, `DELETE /api/cell/objects` | The loose objects shown in the scene. With `?since=` and the `version` of an earlier answer, unchanged objects are left out |
| `DELETE /api/cell/objects/<id>` | Removes one object |
| `GET /api/cell/moving_frames`, `POST /api/cell/moving_frames/<name>/speed` | The belts, and a belt's `speed` in mm/s (chapter [33](../moving-frames/)) |
| `GET /api/cell/carriers`, `POST /api/cell/carriers/<name>/detach` | The carriers, and detaching a `robot` from one, or all (chapter [34](../carriers/)) |
| `GET`, `PUT /api/frames` | The named frames. `PUT` saves one: `name`, `pose`, `parent` |
| `GET /api/frames/<name>` | One frame. `?in=` gives it in another frame |
| `POST /api/frames/teach` | Calculates a frame from three points: `name`, `origin`, `x_point`, `xy_point` (chapter [6](../frames/)) |
| `GET /api/cells` | The cells of the project, and whether this controller can restart into another one |
| `POST /api/cell/restart` | Restarts the controller on the same cell, or on `cell`. Refused with real hardware, while a program runs and while a robot moves. Not available on Windows |




## Limits

- **No users, no login, no encryption.** See [Access](#access), and what is planned under [Roles
  and tokens](#roles-and-tokens).
- **No exclusive control.** Two clients can command one robot at the same time. A later request
  takes effect after or over an earlier one.
- **A missing settings file** makes some `persisted` routes answer with an error, 500 for the
  planner's.
- **No versions.** The routes have no version number, and may change with a new release of the
  controller.
- **No real-time interface.** Requests are answered as the computer finds time. Do not close a
  control loop over this API.
- **A failed plan is not in the answer** to the move that caused it (above).
