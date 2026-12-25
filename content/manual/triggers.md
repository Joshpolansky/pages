---
title: "Triggers"
description: "A trigger does something at a place on the path while the robot moves past it: it switches an output, takes a picture or calls a function of the program. An..."
chapter: "14"
weight: 14
---

A trigger does something at a place on the path while the robot moves past it: it switches an
output, takes a picture or calls a function of the program. An output switched by an ordinary call
changes when the program reaches that line, which in a streaming program is before the robot gets
there ([chapter 12](../motion/)). A trigger is tied to the path.




## Defining triggers

A trigger has a name, an action and a **lead**: how long its device takes to act, in milliseconds.
The controller fires it that much before the tool reaches the place, so the device acts as the tool
is there.

### In cell.json

```json
"triggers": {
  "glue_on":  { "action": "on",      "targets": ["glue_valve"], "lead_ms": 20 },
  "glue_off": { "action": "off",     "targets": ["glue_valve"], "lead_ms": 12 },
  "strobe":   { "action": "pulse",   "targets": ["strobe_out"], "pulse_ms": 50 },
  "snapshot": { "action": "capture", "targets": ["wrist"],      "lead_ms": 2 }
}
```

| Key | |
|---|---|
| `action` | `on`, `off` or `pulse` for outputs; `capture` for cameras |
| `targets` | The names of the outputs or cameras. [Chapter 10](../hardware/) describes both |
| `lead_ms` | 0 to 1000 ms. Default 0 |
| `pulse_ms` | For `pulse`: how long the output stays on, more than 0 to 60000 ms |
| `capture` | For `on` and `pulse`: cameras with a hardware trigger that the output fires (below) |

An output's `on_stop` value is what a stop sets it to, for example to close a valve. `on_start` is
its value when the controller starts.

### In a program

```python
import robot

robot.define_trigger("camera", lead_ms=35)
```

A trigger defined in a program has no device of its own: it calls the program's function (below). It
exists for that run.

## Placing triggers

`robot.add_trigger(name, distance)` places a trigger `distance` mm from the **trigger reference**. The
distance is measured along the straight lines between the waypoints, across as many moves as it takes.

```python
import robot

robot.move_to_joints([-38.66, -31.32, 83.49, -45.37, -61.38, 25.88])
robot.set_trigger_reference()                          # where the robot stands
robot.add_trigger("glue_on", 5)
robot.add_trigger("glue_off", 90)                      # 30 mm into the second line
robot.add_linear_waypoint([230, -40, 120, 0, 0, 0])    # 60 mm
robot.add_linear_waypoint([230, 40, 120, 0, 0, 0])     # 80 mm
robot.run_waypoints()
```

- `set_trigger_reference()` measures from the last waypoint added, or from where the robot stands
  when there is none. A program starts with the reference where the robot stands.
- `set_trigger_reference(next=True)` measures from the next waypoint added. A negative distance then
  places the trigger before that waypoint:

```python
import robot

robot.define_trigger("near")
robot.on_trigger("near", lambda event: print("fired at", event.distance, "mm"))
robot.move_to_joints([-38.66, -31.32, 83.49, -45.37, -61.38, 25.88])
robot.set_trigger_reference(next=True)
robot.add_trigger("near", -20)                         # 20 mm before the end of the line
robot.add_linear_waypoint([230, -40, 120, 0, 0, 0])
robot.run_waypoints()
```

**Add a trigger before the waypoints it falls on.** In a streaming program the robot moves as soon as
a waypoint is added. A trigger whose place the robot has already passed does not fire, and the program
gets an error:

```
MoveError: Trigger 'near' at 5 mm was not fired: the robot had already passed its point
```

`add_trigger` returns the trigger's number, which identifies it in events and pictures.
`robot.clear_triggers()` forgets the triggers that have not fired. A name that is not defined raises
`ValueError`.

**At a rounded corner** the tool leaves the straight lines. A trigger there fires at the matching place
on the rounding. One exactly at the corner's waypoint fires where the tool passes nearest to it.

## Calling a function

`robot.on_trigger(name, function)` calls a function each time the trigger fires. It works for triggers
of `cell.json` as well, in addition to their action.

```python
import robot

def report(event):
    print(event.name, event.distance, [round(v, 1) for v in event.tcp])

robot.define_trigger("mark", lead_ms=30)
robot.on_trigger("mark", report)

robot.move_to_joints([-38.66, -31.32, 83.49, -45.37, -61.38, 25.88])
robot.set_trigger_reference()
for distance in (10, 30, 50):
    robot.add_trigger("mark", distance)
robot.add_linear_waypoint([230, -40, 120, 0, 0, 0])
robot.run_waypoints()
```

| Field of the event | |
|---|---|
| `name` | The trigger |
| `distance` | As it was added, mm |
| `tcp` | The planned tool pose at the trigger's place, mm and degrees |
| `lead_ms` | The trigger's lead, ms |
| `due_in_ms` | Time until the moment the trigger was due, ms. About 0; negative when the call is late |
| `waypoint` | The waypoint the move leads to, counted from 0. -1 for `move_to_tcp` |

The function runs on the program's own thread. It is called at once while the program waits in a
robot call, and otherwise between two of its instructions. One function runs at a time, so a slow one
delays the next. An exception in it is raised in the program. For an exact moment, use an output of
`cell.json`: the controller switches it without the program.

## Pictures along the path

A `capture` trigger takes a picture as the robot passes. The robot does not stop for it.

```python
import camera
import robot

robot.move_to_joints([-38.66, -31.32, 83.49, -45.37, -61.38, 25.88])
robot.set_trigger_reference()
robot.add_trigger("snapshot", 10)
robot.add_trigger("snapshot", 50)
robot.add_linear_waypoint([230, -40, 120, 0, 0, 0])
robot.run_waypoints()

for shot in camera.captures("wrist"):
    if shot.error:
        print("no picture at", shot.distance, "mm:", shot.error)
    else:
        print(shot.distance, [round(v, 1) for v in shot.tcp])
        shot.image.save(f"shots/{shot.id}.png")
```

`camera.captures(name)` returns the pictures taken so far and not yet read.
`camera.wait_capture(name)` waits for the next one. A picture has `image` or `error`, and `trigger`,
`id`, `distance`, `waypoint` and `tcp`, the planned tool pose at its place. The controller keeps the
last 32 pictures of a camera.

There are two ways to fire a camera, depending on the camera's own `trigger` setting:

- **`software` or `freerun`**: the action `capture`, as above. The controller asks the camera for the
  picture.
- **`hardware`**: an output is wired to the camera. The action is `pulse` or `on`, and the key
  `capture` names the cameras whose pictures it causes. The moment then depends on the output, not on
  the network.

```json
"triggers": {
  "strobe": { "action": "pulse", "targets": ["cam_trig"], "pulse_ms": 5, "capture": ["wrist"] }
}
```



Pictures are lost when triggers follow each other faster than the camera can take pictures. A
`camera.grab()` while a trigger is due delays that trigger's picture.

## Limits

- Triggers are for linear moves added with `add_linear_waypoint` or made with `move_to_tcp`. On a joint
  move the tool does not follow the line the distance is measured on.
- `run_waypoints([...])` with a list of poses and `run_path` do not fire triggers, and give no error.
  Add the waypoints one by one.
- While waypoints are streamed, a trigger inside a corner's rounding is only exact when the waypoint
  after the corner was added before it fired. A lead above about 50 ms can be off when a waypoint is
  added after the trigger fired. Batch mode has neither limit.
- A stop forgets the triggers that have not fired. What earlier ones switched stays, except for outputs
  with an `on_stop` value.
- Changing the tool forgets them too ([chapter 7](../tools-and-payload/)).
- Triggers are placed from programs only: there is no HTTP route, MCP tool or saved-path key for them.
