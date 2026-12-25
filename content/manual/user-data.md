---
title: "User Data"
description: "User variables are named values that belong to a robot and outlast its programs: a count, an offset, a part type, a switch. Programs read and write them as..."
chapter: "18"
weight: 18
---

User variables are named values that belong to a robot and outlast its programs: a count, an
offset, a part type, a switch. Programs read and write them as `UserData`, a person sees and
edits them in the web GUI and in VS Code, and other systems reach them over HTTP and MCP. They are
kept in a file, so they are there again after a restart.

## In a program

`UserData` is there in every program without an import. A variable is an attribute of it:

```python
UserData.parts_done = 0              # creates the variable, an int
UserData.approach_mm = 25.0          # a float
UserData.part_type = "blue"          # a string
UserData.dry_run = True              # a bool

UserData.parts_done += 1
if not UserData.dry_run:
    print("cutting")
print(UserData.parts_done, UserData.part_type)
```

- Every read gives the variable's present value, also when a client has just changed it.
- Reading a variable that does not exist raises `AttributeError`. `getattr` with a default
  avoids it, for a program that may run before the variable was made:

  ```python
  offset = getattr(UserData, "offset_z", 0.0)
  ```

- `UserData.list_variables()` returns every variable: `{"parts_done": {"type": "int", "value":
  "1"}, ...}`, the value as text.
- `UserData.delete_variable("parts_done")` deletes one, and returns `False` when there is none.
- `dir(UserData)` lists the names.

### Types

A variable is a `string`, an `int`, a `float` or a `bool`.

**An assignment sets the type as well as the value.** `UserData.count = 3.7` turns an `int`
variable into a `float`, and `UserData.offset = 3` turns a `float` into an `int`. To keep a
`float`, write `3.0`, or `float(value)`.

- An `int` is 32 bits: a larger number raises `TypeError`.
- Any other value is stored as its text: a list `[1, 2]` becomes the string `"[1, 2]"`, and `None`
  the string `"None"`. For a list or a dict, store JSON and read it back:

  ```python
  import json

  UserData.tray = json.dumps([[0, 0], [40, 0], [80, 0]])
  slots = json.loads(UserData.tray)
  print(slots[1])
  ```

- A `float` read by a client has six decimals (`"12.500000"`).

A variable can list the values it accepts (below). Another one raises `ValueError`:

```
ValueError: User variable 'gripper_command' does not accept 'half'
```

### Waiting for a variable

There is no call that waits for a variable. A program looks at it in a loop:

```python
import robot

UserData.start = False
print("waiting for start")
while not UserData.start:
    robot.sleep(0.1)
print("started")
```

For programs of the same cell, signals and shared values do this without a loop
([chapter 20](../robot-coordination/)); for a button, a sensor or a PLC, `robot.io.wait` does
([chapter 21](../python-api/)).

## The variables file

`variables` in `cell.json` names the file, usually `UserVariables.json`. In a cell with several
robots each robot has its own file in its own folder, so **variables are per robot**: `UserData.count`
on the left robot is not the right robot's. Values all robots share go in `cell.shared`, which is
in memory only.

```json
{
  "version": 1,
  "name": "UserVariables",
  "variables": [
    { "key": "depth",
      "data": { "name": "depth", "type": 3, "value": 12.5, "controlType": 1, "minValue": 0, "maxValue": 50,
                "description": "Cut depth, mm" } }
  ]
}
```

| Key | |
|---|---|
| `type` | 0 string, 1 int, 2 bool, 3 float |
| `controlType` | How the web GUI shows it: 0 input field, 1 slider, 2 button, 3 toggle, 4 spark chart |
| `minValue`, `maxValue` | The slider's range |
| `description` | What the variable means |
| `allowedValues` | The only values accepted, as text |

- The order in the file is the order the clients show.
- A change is written within about 5 s, not at once. A controller that is killed may lose the last
  seconds.
- The controller reads the file again when it is edited on disk.
- A **volatile** variable is held in memory only. It is never in the file and is gone after a
  restart.

## The web GUI

The **Variables** panel lists the robot's variables with their values. A value is edited in place,
with the control the variable names:

| Control | |
|---|---|
| Input field | The value as text. |
| Slider | For an `int` or `float`, between its minimum and maximum (0 and 100 when not set). |
| Toggle switch | On and off, for a `bool`. |
| Button | Switches a number between its minimum and maximum. |
| Spark chart | The recent values of a number, as a small graph. |

A new variable is made by entering its name in the last row. It is a `string` at first; **Config** sets its
type, value, control and range, and deletes it. The rows are dragged to change their order.

The slider's range is only the slider's. A program or another client can set a value outside it.

### Walkthrough: change a value while a program runs

The program lifts the tool by a height that a person sets. A simulated `rodot` is used.

1. In the **Program** workspace, open the **Variables** tab on the right. If the columns do not fit, drag the
   border of the panel to the left.
2. Click **New variable...**, type `lift_mm` and press Enter.
3. Click **Config** in its row. Set the type to *Float*, the value to `10` and the control type to *Slider*.
   Tick **Set Min/Max Values** and enter `0` and `40`. Click **Save Changes**.

   ![The Configure Variable form for lift_mm: Float, 10, Slider, from 0 to 40](../images/user-data-configure.png)

4. Make a program `lift.py`, save it and click **Run**:

   ```python
   import robot

   HOME = [0, -30, 60, 0, 45, 0]

   robot.move_to_joints(HOME)
   base = robot.get_tcp()
   for cycle in range(1, 21):
       lift = UserData.lift_mm
       robot.log(f"cycle {cycle}: lift {lift} mm")
       pose = list(base)
       pose[2] += lift
       robot.move_to_tcp(pose)
       robot.move_to_tcp(base)
   ```

5. Drag the slider of `lift_mm` while the program runs. The cycle in progress ends with the old height; the
   next one reads the new value.

   ![The Variables panel with the slider of lift_mm at 36.3, and the output changing from lift 10.0 mm to lift 36.3 mm](../images/user-data-running.png)

6. Click **Stop**. The variable keeps its value for the next run.

[Chapter 23](../vscode-extension/) shows the same in VS Code.

In VS Code the **Variables** view lists the same variables: **New Variable...**, **Edit Value** and
**Delete Variable**. The editor completes the names after `UserData.` and shows a variable's
value on hover.




## HTTP

| Route | |
|---|---|
| `GET /api/user-variables` | `{"success": true, "variables": [...]}` |
| `GET /api/user-variables/<name>` | One; 404 when there is none. |
| `POST /api/user-variables` | Creates one, or replaces it: `name`, `type` and `value`, and the optional keys below. |
| `PUT /api/user-variables/<name>` | Changes the keys given. `{"value": "3"}` keeps the type. |
| `DELETE /api/user-variables/<name>` | Deletes it. |
| `POST /api/user-variables/reorder` | `{"order": ["depth", "count"]}`, with every name once. |

```
POST /api/user-variables
{ "name": "depth", "type": "float", "value": "12.5", "description": "Cut depth, mm",
  "controlType": "slider", "minValue": 0, "maxValue": 50 }
```

```json
{ "success": true, "message": "Variable created/updated successfully",
  "variable": { "name": "depth", "type": "float", "value": "12.500000", "controlType": "slider",
                "minValue": 0.0, "maxValue": 50.0, "description": "Cut depth, mm" } }
```

- **`value` is always text**, also for a number or a bool: `"12.5"`, `"true"`. A JSON number is
  refused.
- The optional keys are `controlType` (`input`, `slider`, `button`, `toggle`, `spark`), `minValue`
  with `maxValue`, `description`, `volatile` and `allowedValues`.
- A name is a Python identifier: letters, digits and `_`, not starting with a digit, and not a
  Python keyword. Another is a 400, and so is a value that is not of the type or not an allowed
  one:

  ```
  Value 'c' is not one of the allowed values: a, b
  ```

- These routes work while a program runs. A program sees the new value at its next read.

A change is also sent to every client on the WebSocket, as a `user_variable_change` message
([chapter 26](../http-api/)).

## MCP

| Tool | |
|---|---|
| `list_user_variables`, `get_user_variable` | The variables, with type, value and description. |
| `set_user_variable` | Sets a value, and creates the variable when there is none. An existing one keeps its type. Not offered when the MCP "allow motion" setting is off, since a variable may drive a device. |
| `wait_for_user_variable` | Waits until the variable has a value, or one of several. `timeout_s` is 10 s when not given, at most 120. |

See [chapter 27](../mcp-server/).

## Devices driven by variables

A device can be offered to programs and clients as a pair of variables: one that commands it and one
that reports its state. A robot with a gripper has such a pair:

| Variable | |
|---|---|
| `gripper_command` | `open` or `close`. Setting it moves the gripper. |
| `gripper_state` | `open`, `moving`, `closed` or `holding`. Set by the gripper. |

```python
import robot

UserData.gripper_command = "open"
robot.sleep(1)
UserData.gripper_command = "close"
while UserData.gripper_state not in ("closed", "holding"):
    robot.sleep(0.05)
print(UserData.gripper_state)
```

Both are volatile and list their allowed values. Only a change of `gripper_command` is a command:
setting the value it already has moves nothing. `robot.gripper` is the same gripper, with
positions, speed and force ([chapter 10](../hardware/)).

The same convention suits a device of one's own: a program or an external client that watches
the command variable, moves the device and sets the state. Give the variables a `description`,
`allowedValues` and `volatile`, so that people and AI agents can see how they are used.

## Limits

- Four simple types. No lists or structures.
- No lock: `UserData.count += 1` reads, then writes. A client's change between the two is lost.
- The range of a slider is not enforced: it only limits the slider in the web GUI.
- Variables are not timed with the motion. For an action at a point on the path use a trigger
  ([chapter 14](../triggers/)).
