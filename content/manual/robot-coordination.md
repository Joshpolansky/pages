---
title: "Coordinating Robots"
description: "Each robot of a cell runs its own program. The cell module is what those programs share: values, signals, zones, meeting points and moves that start..."
chapter: "20"
weight: 20
---

Each robot of a cell runs its own program. The `cell` module is what those programs share: values,
signals, zones, meeting points and moves that start together. This chapter describes them, and what
happens to the others when a robot stops, is late or never arrives.

The controller keeps the robots physically apart whether or not the programs coordinate
([chapter 19](../robot-separation/)). The `cell` module is for the order of the work.

## Programs of several robots

```python
import cell
import robot

print(cell.name())       # "duo"
print(cell.robots())     # ["left", "right"]
print(cell.me())         # "left": the robot this program drives
```

`robot` is always the program's own robot. The programs do not share Python variables: each run has
its own modules, also when both robots import the same file.

A program that several robots share can use `cell.me()` to tell them apart:

```python
import cell

SIDE = {"left": 1, "right": -1}[cell.me()]
print("side", SIDE)
```

### Starting them together

**Run together** in the web GUI starts the open program's name on every robot: each robot its own
file of that name, or the shared one. The button is **Stop all** while another robot's program
runs. Over HTTP, on any robot's port:

| Route | |
|---|---|
| `POST /api/cell/run` | `{"path": "demo.py"}` starts that program on every robot. |
| `POST /api/cell/stop` | Stops every robot's program. |
| `GET /api/cell/programs` | Each robot's programs, and whether one runs. |

Nothing starts if one robot has no program of that name, is running one, or its file has a syntax
error. The message names the robot:

```
Nothing started: left: Script not found: nope.py
```

The programs start one after the other, a moment apart. They can also be started one by one, in any
order: every wait below holds until the partner comes.

### Walkthrough: two arms take turns

The example cell `fr3_duo` is used, in simulation. Both arms bring a part to one station. Their programs,
`left/programs/demo.py` and `right/programs/demo.py`, enter the zone `station` ([below](#zones)) before
they go there.

1. Open the web GUI on either robot and select `demo.py` in the **Program** workspace.
2. Click **Run together**. Both arms start. The button becomes **Stop all**; **Stop** is for the robot shown
   only.
3. Watch the top of the page of the arm that comes second. While the other one is at the station, the orange
   mark names what is waited for, who has it, and for how long. The program stands at the line with
   `cell.zone`, and after 5 s the output says so too.

   ![The left arm's program at line 28, "with cell.zone", with the mark "station, right, 10 s" at the top and the same in the output](../images/robot-coordination-zone.png)

4. Open the **Cell** workspace. It shows both arms, what each does, and under *Shared* the zone with the
   robot inside and the one waiting.

   ![The Cell workspace: the right arm at the station, the left arm waiting, and the zone station held by right](../images/robot-coordination-cell.png)

5. When the right arm has left the station, the left one goes in by itself, and *Shared* shows `left` in the zone.
6. Click **Stop all**. Both arms brake and the zone is free.

[Chapter 23](../vscode-extension/) shows the VS Code extension.

## Shared values

`cell.shared` is one dictionary for all programs of the cell:

```python
import cell

cell.shared["part_ready"] = True
with cell.shared.lock():
    cell.shared["count"] = cell.shared.get("count", 0) + 1
print(cell.shared["count"], cell.shared.copy())
```

- It has the methods of a `dict`: `get`, `update`, `pop`, `setdefault`, `keys`, `values`, `items`,
  `clear`, `copy`, `in`, `len` and `del`.
- Values are numbers, text, `True`, `False`, `None`, lists, and dictionaries with text keys. Another
  value raises `TypeError`.
- A value is copied when it is stored and when it is read. Changing a list that was read does not
  change the shared one: store it again.
- Each call is complete in itself. `with cell.shared.lock():` makes several one: the other robots'
  calls wait until the block ends. `lock(timeout=5)` raises `TimeoutError` after 5 s.
- It is in memory only. It outlasts the programs and is gone after a restart of the controller. For
  values that must stay, use `UserData` ([chapter 18](../user-data/)).

## Signals

A signal is a name that is set or not set:

```python
# left
import cell

cell.signal("part_placed")
```

```python
# right
import cell

cell.wait("part_placed", timeout=30, clear=True)
print("taking it")
```

| Call | |
|---|---|
| `cell.signal(name)` | Sets it. |
| `cell.wait(name, timeout=None, clear=False, from_robot=None)` | Waits until it is set. |
| `cell.is_set(name)` | Whether it is set. |
| `cell.clear(name)` | Clears it. |

- **A signal latches.** It stays set until it is cleared, so a wait that comes later returns at
  once. It also stays set after the programs have ended: clear it at the start of a program that
  must not see the last run's.
- `clear=True` clears it as the wait returns, so that each signal lets one waiter go on.
- `from_robot="left"` names the robot that will set it. The wait then ends with an error when that
  robot's program is stopped or fails during the wait.

A client sets or clears a signal with `POST /api/cell/signal {"name": "part_placed", "set": true}` on
any robot's port, and an AI agent with the MCP tool `cell_signal`.

## Zones

A zone lets one program in at a time:

```python
import cell
import robot

with cell.zone("station", timeout=60):
    print(cell.me(), "is in")
    robot.sleep(0.5)
print("out")
```

- Programs enter in the order they asked.
- The zone is left when the `with` block ends, and also when the program ends, fails or is stopped.
- **A zone is only a name.** It has no place in the cell. A program that moves there without the
  `with` is not held back.
- A program inside a zone cannot enter the same zone again: `RuntimeError`.

Move the arm out of the shared place before the block ends. A block that ends with the arm still at
the station lets the other robot start towards it.

## Rendezvous

`cell.rendezvous(name)` waits until every robot of the cell has reached it, and then all go on:

```python
import cell

cell.rendezvous("both_ready", timeout=60)
print(cell.me(), "goes on")
```

`robots=["left", "right"]` waits only for those. The list has to contain the program's own robot. The
same name can be used again for the next cycle.

## Moves that start together

`sync="lift"` on a move holds the robot, planned and at rest, until every robot of the tag has its
move ready. All of them then start on the same clock tick:

```python
import cell
import robot

joints = robot.get_joints()
joints[-1] += 10
robot.move_to_joints(joints, sync="lift")
print(cell.me(), "done")
```

- Every move call takes it: `move_to_joints`, `move_to_tcp`, `move_to_target` and its variants,
  `run_waypoints`, `run_path`, and their `_async` forms.
- **Only the start is common.** Each robot follows its own plan and ends when that ends. For two arms
  that hold one object use a carrier ([chapter 34](../carriers/)).
- The program's own earlier moves finish first: a synchronised move starts from rest.

A tag waits for every robot of the cell. `sync` in `cell.json` names others:

```json
"sync": { "lift": ["left", "right"] },
"sync_timeout": 30
```

`sync_timeout` is the longest a robot waits for its partners, in s; 30 when not given, and 0 waits
until it is stopped. `released` in `GET /api/cell/coordination` lists each tag's last start, with the
tick on which each robot began.

## Other work instead of waiting

These need a cell with `"monitor": {"admission": "reserve"}`
([chapter 19](../robot-separation/#reservations)). Without it they raise `ValueError`.

`if_free=True` on a move runs it only if no other robot holds space it needs:

```python
import robot

joints = robot.get_joints()
joints[-1] += 10
if robot.move_to_joints(joints, if_free=True):
    print("moved")
else:
    print("the space is taken: do something else")
```

It returns `True` once the move has run (`_async` forms: once it has started), and `False` at once
when the space is taken. In that case nothing was queued and the robot has not moved. Any other
refusal raises as usual.

`robot.run_first_free` takes several moves and runs the first whose space is free:

```python
import robot

here = robot.get_joints()
row_a = here[:-1] + [here[-1] + 10]
row_b = here[:-1] + [here[-1] - 10]

which = robot.run_first_free([robot.joints(row_a), robot.joints(row_b)], timeout=20)
print("ran row", "ab"[which])
```

- The moves are described with `robot.joints(q)`, `robot.tcp(pose, frame=None)`,
  `robot.target(name)` (a joint move), `robot.target_linear(name)`, `robot.waypoints(poses)` and
  `robot.path(name, start=0)`. These only describe a move; nothing runs.
- 1 to 32 moves, in order of preference. One that cannot be planned is left out, and the log says
  why. If none can be planned, `robot.MoveError` names each and its reason.
- While all of them are taken it waits, and runs the first that comes free. `timeout` in s replaces
  the cell's `reserve_timeout`; after it, `robot.MoveTimeout`.
- It returns the index of the move that ran. `run_first_free_async` returns it once the move has
  started.

Both ask what is free now. The other robot's next move is not known yet, so the move after a free one
may still have to wait.

## When a robot stops, is late or does not come

Every wait in this chapter ends at once when its own program is stopped. The other robots' programs
run on while one waits.

| What happens | The programs that wait |
|---|---|
| The `timeout` passes | `TimeoutError`, naming what it waited for: `waited 10 s for signal handoff`, `waited 30 s for zone table (left holds it)`, `waited 30 s at rendezvous swap for right`. For a synchronised move, `robot.MoveTimeout`: `waited 30 s for sync lift (right)`. |
| The partner is stopped, or its program ends with an error, while they wait | `RuntimeError` naming it: `right was stopped before it reached swap`, `right ended with an error before it reached swap`. A synchronised move gets `robot.MoveError`. |
| The partner had been stopped or had failed before the wait began | They wait, for a later program of that robot, or until the timeout. |
| The partner's program ends normally without coming | The same. |
| The partner holds a zone or the lock of `cell.shared`, and is stopped or fails | It is released, and the next one enters. |
| The robot that should set a signal is stopped | They wait on, unless the wait names it in `from_robot`. |
| The wait names a robot the cell does not have | `ValueError` |
| The space a move needs does not come free (reservations) | See [chapter 19](../robot-separation/#when-the-space-does-not-come-free). |

**A stop of one program does not stop the others.** They go on until they reach a wait for that
robot. To stop all, use **Stop all** or `POST /api/cell/stop`. A program that ends with an error
releases its zones with the arm where it stands.

A wait that lasts longer than 5 s says so in the program's output, and again every 30 s:

```
waiting for right at sync lift (5 s)
waiting for left to leave zone table (5 s)
```

A partner that stopped a moment too early is not noticed, so give waits a `timeout` in programs that
run unattended, and handle both cases:

```python
import cell
import robot

try:
    cell.rendezvous("swap", timeout=2)
except TimeoutError as error:
    robot.log(f"Partner missing: {error}")
except RuntimeError as error:
    robot.log(f"Partner stopped: {error}")
```

## Status

`GET /api/cell/coordination` on any robot's port, and the MCP tool `cell_status`, report the
shared values, the signals, each zone with the robot inside and those waiting, the rendezvous and
tags in progress, and what each robot waits for. The Cell panel of the web GUI shows them too.

## Example

Two arms take turns at one station. The same program runs on both:

```python
import cell
import robot

HOME = robot.get_joints()
AT_STATION = HOME[:-1] + [HOME[-1] + 20]     # stands for the station's joints
CYCLES = 2

cell.rendezvous("start", timeout=30)

for n in range(CYCLES):
    with cell.zone("station", timeout=60):
        robot.move_to_joints(AT_STATION)
        robot.sleep(0.2)
        robot.move_to_joints(HOME)           # out of the station before the zone is left
    with cell.shared.lock():
        cell.shared["parts"] = cell.shared.get("parts", 0) + 1
    robot.log(f"{cell.me()}: {n + 1} of {CYCLES}, {cell.shared['parts']} in all")

cell.rendezvous("end", timeout=60)
```

## Limits

- Coordination is within one cell and one controller. There is no messaging between controllers.
- A synchronised start is on one tick of the controller's clock. The controllers of real robots add
  their own delay.
- If a robot's joints change while its synchronised move is held, the move is planned again and may
  start a few ticks after the others.
- `cell.shared`, signals and zones are not saved. After a restart they are empty.
