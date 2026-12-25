---
title: "Data Collection and Traces"
description: "The controller offers four sources of data about a motion:"
chapter: "29"
weight: 29
---

The controller offers four sources of data about a motion:

| Source | What it holds | Resolution | Use it for |
|---|---|---|---|
| Telemetry | Commanded motion, written to an InfluxDB database | Every cycle of the motion thread | Long recordings, dashboards |
| Live stream | Commanded and measured state, over a WebSocket | 1 ms and slower, 10 ms by default | Displays, short recordings, no database |
| Run record | What a program did: its moves, their paths, its warnings | One record per run | Finding out which line did what |
| Hardware trace | What was sent to the hardware and what it reported | Every cycle of the driver | Tracking error, servo load |

All values are in degrees, mm and seconds, as in [chapter 3](../conventions/).

## Telemetry

Telemetry writes the commanded motion to an [InfluxDB](https://www.influxdata.com/) 2.x server.
It is off until it is enabled.

### Configuration

`telemetry_config.json` in the robot's own folder. For a cell with one robot that is normally the
cell folder. In a cell with several robots each has its own file.

```json
{
    "version": 1,
    "telemetry": {
        "enabled": true,
        "influxUrl": "http://localhost:8086",
        "org": "workshop",
        "bucket": "robot_telemetry",
        "token": "",
        "robotId": "robot_1",
        "batchSize": 5000,
        "metrics": {
            "tcpVelocity": false,
            "trajectoryKeypoints": false
        }
    }
}
```

| Key | Default | Meaning |
|---|---|---|
| `enabled` | `false` | Whether telemetry is written |
| `influxUrl` | `"http://localhost:8086"` | The InfluxDB server |
| `org`, `bucket` | `"pathplanner"`, `"robot_telemetry"` | Where to write |
| `token` | a placeholder | The API token. Leave it empty and set `ACTUATE_INFLUX_TOKEN` instead, see below |
| `robotId` | `"robot_1"` | The `robot_id` tag of every point |
| `batchSize` | `1000` | Points per write request, at least 1 |
| `flushIntervalMs` | `100` | The longest time (ms) a point waits before it is sent |
| `maxBufferSize` | `100000` | Points held in memory while the server is slow or away |
| `dropOnFull` | `true` | With a full buffer: `true` drops the oldest point, `false` drops the new one |
| `relativeTimestamps` | `false` | `false` stamps a point with the PC's clock. `true` stamps it with the time into its motion, counted from the moment telemetry started, so that every motion begins at the same instant |
| `metrics` | see below | Which values are written |

A key that is left out keeps its default. The file is read when the controller starts, so **a change
needs a restart**. The web GUI's settings and `POST /api/settings/telemetry/save` write the file,
and they too take effect at the next start.

`metrics`, on by default: `jointPositions`, `jointVelocities`, `tcpPosition`, `tcpVelocity`,
`pathVelocity`, `pathAcceleration`, `trajectoryState`, `trajectoryKeypoints`.
Off by default: `jointAccelerations`, `jointJerk`, `tcpAcceleration`, `tcpJerk`, `pathJerk`,
`rotationalVelocity`, `rotationalAcceleration`, `rotationalJerk`.

Environment variables take precedence over the file: `INFLUXDB_URL`, `INFLUXDB_ORG`,
`INFLUXDB_BUCKET` and `INFLUXDB_TOKEN`. `ACTUATE_INFLUX_TOKEN` is used when the file's `token` is
empty.

> **Keep the token out of the file.** `GET /api/settings/telemetry/persisted` returns the file as
> it is, with the token, to any client that can reach the controller. A token in the environment
> is not returned.

### What is written

Every point has the tag `robot_id`.

| Measurement | When | Fields |
|---|---|---|
| `robot_state` | Every cycle of a motion | `is_moving`; `joint_pos_0`, `joint_vel_0` and so on, one per joint **counted from 0**; `tcp_x`, `tcp_y`, `tcp_z`, `tcp_rx`, `tcp_ry`, `tcp_rz`; `tcp_vx` to `tcp_vrz`; `path_velocity`, `path_acceleration`; `reference_position`; `trajectory_time`. With the metrics that are off by default also `joint_acc_0`, `joint_jerk_0`, `tcp_ax`, `tcp_jx`, `path_jerk` and `rotational_*` |
| `debug_info` | With every `robot_state` | `current_block_index`, `source_line` (the program line of the move), `trajectory_time` |
| `trajectory_keypoint` | When a motion is planned, and `trajectoryKeypoints` is on | The planned speed at points along the path |

The values are the commanded ones. What the hardware measured is in the hardware trace and in the
live stream.

A query for the first joint of the last five minutes, in Flux:

```text
from(bucket: "robot_telemetry")
  |> range(start: -5m)
  |> filter(fn: (r) => r._measurement == "robot_state" and r._field == "joint_pos_0")
```




### How much data it is

While the robot moves, a point is written at every cycle of the motion thread, and the thread runs
without a pause ([chapter 31](../tick-timing/)). On a desktop PC a motion of a few seconds makes
around a hundred thousand points, some tens of MB. Points are made faster than they are sent, so
the buffer absorbs the difference and is written out after the motion. A motion that fills
`maxBufferSize` loses points: raise `maxBufferSize` for long motions, and `batchSize` to send
faster. There is no setting for a lower rate. `debug_info` cannot be turned off.

After more than 10 failed writes, telemetry stops until the controller is restarted, and the log
says `InfluxDB client has encountered more than 10 failed writes - stopping telemetry`. The
robot's motion is not affected.

## The live stream

`ws://<host>:<port>/ws` sends a `robot_data` message every 10 ms to every client. The web GUI
draws from it. It holds the commanded joints and TCP, their velocity, acceleration and jerk, the
state of the motion and, when the hardware measures, `measuredJoints` and `measuredTcp`.
[Chapter 26](../http-api/) describes the connection and the other messages.

| Field | Meaning |
|---|---|
| `timestamp` | The PC's clock, ms since 1970 (UTC) |
| `time`, `refPosition` | Time (s) into the motion, and the position along its path |
| `runningMotion`, `emergency` | Whether a motion runs; whether the emergency stop is latched |
| `joints`, `tcp`, `tool` | The commanded joints (degrees), the TCP in the robot's base frame, and the active tool |
| `measuredJoints`, `measuredTcp` | What the hardware measured. Absent when nothing measures |
| `jointVelocity`, `jointAcceleration`, `jointJerk` | Per joint |
| `tcpVelocity`, `pathVelocity`, `angularVelocity`, each also as `…Acceleration` and `…Jerk` | Of the TCP, along the path, and of the tool's rotation |
| `speed`, `guarding`, `jog`, `parameters`, `scrub`, `debug` | The speed override, the operating mode, the running jog, the motion settings, and what the web GUI needs for its views |

A client changes the interval with
`{"command": "setBroadcastInterval", "interval": 20}`, from 1 to 60000 ms. There is one interval for
all clients of the robot: a recorder that asks for 1 ms makes the web GUI receive 1 ms too, and
the setting stays when the recorder leaves.

### Recording the stream

This script writes joints and TCP to CSV. It needs Node.js 22 or newer and no packages.

```js
// record.mjs:  node record.mjs ws://localhost:8080/ws > motion.csv
const ws = new WebSocket(process.argv[2]);
ws.onopen = () => ws.send(JSON.stringify({ command: "setBroadcastInterval", interval: 20 }));
ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  if (data.type !== "robot_data") return;
  console.log([data.timestamp, data.runningMotion, ...data.joints, ...data.tcp].join(","));
};
```

Stop it with Ctrl+C. The stream is a sample of the motion at the chosen interval. Use telemetry
when every cycle counts.

## Run records

Each run of a program **file** is recorded: every move with its line, its status (`done`, `stopped`
or `refused`), the target and a thinned copy of the path it took, the settings the run changed,
and the limit warnings. The newest 5 runs of each program are kept.

```text
GET /api/programs/pick.py/runs              the runs that are kept
GET /api/programs/pick.py/last-run          the newest
GET /api/programs/pick.py/last-run?run=…    one of them
```

| Field | Meaning |
|---|---|
| `program`, `robot`, `mode`, `run` | What ran, on which robot, `sim` or `real`, and the record's name |
| `file_hash` | A hash of the program's text. It tells whether the file changed since |
| `started`, `ended`, `result` | `result` is `finished`, `stopped` or `error` |
| `motions` | One entry per move: `line`, `file`, `call`, `status`, `error`, `target_pose`, `path` in the cell frame |
| `limit_warnings`, `limit_warning_count` | What exceeded a limit: `what`, `peak`, `limit`, `percent`, `time`, `line` |
| `settings` | The motion settings at the start, and each change |
| `capped`, `dropped_motions` | Whether the record reached its size limit, and how many moves are missing |

The files are in `Logs/program_runs`, beside the log ([chapter 30](../logs-and-repros/)). Code
sent as text rather than as a file is not recorded. The web GUI and the VS Code extension draw the
last run in their 3D views.

`GET /api/motion/plan` gives the motion that is planned or running at this moment: its points in the
base frame, or in another with `?frame=`. Its `version` changes with each new plan.

## Charts in the web GUI

The **Analyze** workspace charts the last motions without any configuration. The values are those of the
live stream, and they are kept in the page only: they are gone when it is closed or reloaded.

1. Open the web GUI and run a program. The page has to be open while the robot moves.
2. Click **Analyze** in the top bar. The list at the right of the chart holds the last five motions, by
   time and duration, with the newest shown. A program's run is one motion.
3. Choose **Joints** or **Tool**, and **Position**, **Speed**, **Acceleration** or **Jerk**. The number at
   the right of a curve is its peak. For a joint, the percentage is its share of the joint's limit, and
   the dashed line is the limit.

   ![The speed of the six joints over a program of two moves, 3.64 s long: in the first all joints move and J3 reaches 100 percent of its limit, in the second only J1 moves, at its limit of 70 deg/s; a line marks the time 1.39 s](../images/data-analyze.png)

4. Point at a time to see the arm there in the 3D view, and its values at the left of each curve. A click
   holds that time until **Let go**. **Table** gives the numbers for it.

In the picture, J3 just reaches its speed limit in the first move, and in the second J1 runs at its limit
for part of the way: a higher limit for J1 would shorten that move. For values to keep, use a run record, telemetry or a recorder of the
stream. Runs in VS Code are in [chapter 23](../vscode-extension/).

## The hardware trace

With a driver that is traced, the controller keeps the last 30000 cycles of what it sent and what
the hardware answered. `GET /api/hardware/trace?seconds=60` returns them as CSV, for up to 3600 s
back.

```powershell
Invoke-WebRequest "http://localhost:8080/api/hardware/trace?seconds=30" -OutFile trace.csv
```

| Columns | Meaning |
|---|---|
| `t`, `dt` | Time of the cycle and its length, s |
| `following` | 1 when the hardware followed the commands |
| `c1`, `c2`, … | Commanded joint, degrees |
| `v1`, … | Commanded joint velocity, deg/s |
| `m1`, … | Measured joint, degrees. Empty when it was not read in this cycle |
| `e1`, …, `a1`, … | Load in percent and current in A, from drivers that read them |
| `tg1`, …, `tp1`, …, `kg` | For a robot with masses, beside those readings: the torque that holds the arm against gravity there, the plan's torque (N·m), and the payload's mass (kg) |
| `b1`, …, `px`, `py`, `pz`, `ax`, `ay`, `az`, `gs` | While the arm is guided by hand ([chapter 16](../hand-guiding/)): each joint's deflection, the push, the part of it that is followed, and the guided speed |

- STS serial servos report position, load and current only with `read_ms` set
  ([chapter 10](../hardware/)).
- Without such a driver, also in simulation, the answer is 409,
  `The controller drives no hardware that is traced`.
- `seconds` outside 0 to 3600 is refused with 400.




## Limits

- Telemetry has no lower rate than every cycle, and no metric for measured values.
- The live stream has one interval for all clients.
- A trace, a run record and the live stream are per robot. Read each robot at its own port.
- There is no recording of camera pictures. A program can save them itself.
