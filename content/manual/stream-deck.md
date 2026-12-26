---
title: "The Stream Deck"
description: "A plugin for the Elgato Stream Deck app turns the keys of a Stream Deck into operator keys: run a program, stop, jog, set the speed, go to a target, and..."
chapter: "25"
weight: 25
---

A plugin for the Elgato Stream Deck app turns the keys of a Stream Deck into operator keys: run a
program, stop, jog, set the speed, go to a target, and switch the motors, RAPID and gripper of an
ABB robot controller. Each key shows the controller's live state.







## How it works

The plugin runs inside the Stream Deck app, on the computer the deck is plugged into. It is a
client of the controller like the web GUI, over HTTP and the WebSocket (chapter
[26](../http-api/)). The controller needs no configuration for it.

## Installation

The plugin needs the Stream Deck app 7.1 or later. It comes as a file, `.streamDeckPlugin`, and is
not offered for public download: chapter [2](../installation/) says whom to ask. Double-click
the file, and the Stream Deck app installs the plugin. To remove it, use the app's own list of
plugins.

The actions then appear in the app under **Actuate**. Drag them onto keys.

## Configuration

Every key's settings contain a section **Controller (all keys)** with the address and the port,
`127.0.0.1` and `8080` at first. It is one setting for the whole plugin, and the panel says
whether a controller answers there. In a cell of several robots, the port selects the robot
(chapter [4](../projects-and-cells/)), so one deck works one robot at a time.

A key reads `NO LINK` while no controller answers. The plugin tries again once a second. **Stop
Motion** and **Emergency Stop** send their request even then. Every other key waits for the
connection.

## The keys

| Action | Shows | A press | Settings |
|---|---|---|---|
| **Run Program** | `RUN` and the program, or `STOP` in green while one runs | Runs the program, or stops the running one | The program, as a path in the cell (`programs/pick.py`). Empty: the one that ran last |
| **Stop Motion** | Red while the robot moves or a program runs | Stops the motion, a jog and the program | |
| **Emergency Stop** | Amber, or red with `hold to reset` while latched | Latches the controller's emergency stop at once. When latched, holding the key for 1 s resets it | |
| **Speed** | The speed override, or the value the key sets | Sets the override, or steps it | Set, step up or step down, and the value in % |
| **Jog** | Axis, direction and jog speed. Green while it jogs | The robot moves while the key is held | Axis 1 to 6, direction, and joint, TCP or as the Jog Mode key says |
| **Jog Mode** | `JOINT` or `TCP` | Switches the jog keys that follow it | |
| **Jog Speed** | The jog speed | Steps it: 5, 10, 25, 50, 100 % | |
| **Go To Target** | The target. Green while the move runs | Moves there while the key is held | The target's name, joint or linear, and whether it moves only while held |
| **Gripper** | `OPEN`, `CLOSED`, `HOLDING` and the opening. Red on a fault | Opens or closes. A gripper that is not activated yet: holding for 1 s activates it | |
| **Motors** | The state of the robot controller | Motors off at once. Motors on: hold for 1 s | |
| **RAPID** | `RAPID RUN` or `RAPID STOP` | Stops at once. To start: hold for 1 s | |
| **PP to Main** | | Moves RAPID's program pointer to main | |

While a 1 s hold counts, the key reads `keep holding`. Letting go early does nothing.

**Gripper**, **Motors**, **RAPID** and **PP to Main** need a cell with an `io` entry of type
`rws`, an ABB robot controller (chapter [10](../hardware/)). Without one they read `NO RWS` or
`NO GRIP`, also when the cell has a gripper of another kind.

A key flashes the Stream Deck's warning triangle when the controller refused or did not answer.
The reason is in the plugin's log, `com.actuate.robot.sdPlugin/logs/com.actuate.robot.0.log`.

> **The Emergency Stop key is a software stop.** It latches every robot of the cell through the
> Stream Deck app and the network; the reset is for the connected robot only. It is
> not a safety device and does not replace the robot's emergency stop circuit.

## A layout for 15 keys

The file `Actuate.streamDeckProfile` holds this layout for a 15-key deck. It is separate from the
plugin: ask for it with the plugin. A double click imports it as a new profile. Then set the
program of **Run Program** and the target of **Go To Target**.

Main page:

```
[ Run Program ] [ Speed down ] [ Speed 50 %  ] [ Speed up     ] [ Emergency Stop ]
[ Motors      ] [ RAPID      ] [ Gripper     ] [ Go To Target ] [ Stop Motion    ]
[ next page   ] [ PP to Main ] [             ] [              ] [                ]
```

Jog page, whose keys follow the **Jog Mode** key:

```
[ 1 - ] [ 1 + ] [ 4 - ] [ 4 + ] [ Jog Mode      ]
[ 2 - ] [ 2 + ] [ 5 - ] [ 5 + ] [ Jog Speed     ]
[ 3 - ] [ 3 + ] [ 6 - ] [ 6 + ] [ previous page ]
```

In joint mode the jog keys read `J1-` to `J6+`, in TCP mode `X-` to `Rz+`.

## How a jog ends

| What happens | What stops the robot | How soon it starts to brake |
|---|---|---|
| The key is released, its page is left, or the deck is unplugged | The plugin | At once |
| The Stream Deck app hangs with the key held | The plugin, which asks the app for an answer twice a second | Within 1.5 s |
| The plugin ends, or loses its connection | The controller, when the connection closes | At once |
| The plugin hangs | The controller, when the plugin's heartbeat is missing | After 2 to 3 s |

Jogging is described in chapter [11](../jogging/), and the controller's rules for a jog in
chapter [26](../http-api/#jogging).

## Limits

- **Go To Target is not watched by the controller.** Releasing the key stops the motion. If the
  plugin or the Stream Deck app ends during the move, the robot goes on to the target.
- **Six axes.** The jog keys have axis 1 to 6. The seventh joint of an arm such as the FR3 has no
  key.
- **One controller port** for all keys.
- **Motors and grippers** that are not on an ABB robot controller cannot be worked from the deck.
