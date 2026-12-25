---
title: "The Phone Page"
description: "The phone page is a small page for operating a robot from a phone on the same network. It jogs, moves to saved targets, switches an ABB robot controller's..."
chapter: "24"
weight: 24
---

The phone page is a small page for operating a robot from a phone on the same network. It jogs,
moves to saved targets, switches an ABB robot controller's motors and RAPID, works its gripper,
and runs programs. It has fewer functions than the web GUI (chapter [22](../web-gui/)) and
larger keys.





## Opening the page

1. Start the controller. It listens on every network interface unless `"host"` in
   `server_config.json` says otherwise. Windows Firewall may ask once whether `robot_server` may
   accept connections: allow it on private networks.
2. Find the PC's address on the network, for example with `ipconfig`: the IPv4 address of the
   Wi-Fi or Ethernet adapter.
3. On a phone in the same network, open `http://<that address>:8080/phone`, with the controller's
   port.

To use it without the browser's bars on an iPhone, add it to the home screen from Safari's
**Share** menu.

The page can also be opened by the PC's name. Any other name, such as one from the router's DNS,
must be listed in `"allowedHosts"` (chapter [26](../http-api/#access)). In a cell of several
robots each robot has its own page, on its own port.

There is no login. Anyone on the network who can reach the port can open the page and move the
robot. Use it only on a network you trust.

## The screens

![Three screens of the phone page side by side: Jog with a minus and a plus key per joint, Targets
with "home" selected and the Hold to move key, and Run with the list of
programs](../images/phone-page.png)

The robot's name, the state of the motors and the connection are at the top of every screen, above
the **Stop** key. The four screens are chosen at the bottom, or at the top when the phone is held
sideways.

| Screen | |
|---|---|
| **Jog** | **Joint**, or Cartesian in **Base**, **Tool** or **Other** (the cell and its named frames). **Move** runs while a key is held, **Step** by one step at most. In a Cartesian frame there are move keys and rotate keys. The speed is 25 % when the page opens. The tool's pose, in mm and degrees, is shown above |
| **Targets** | The targets the robot sees, each with its kind of move. Select one to see how far away it is, in mm or in degrees of the joint with the longest way, then keep **Hold to move** pressed. **Save current as...** saves the present position as a joint target |
| **Robot** | Motors on and off, start and stop RAPID, set the program pointer to main, and the gripper of the ABB robot controller. It needs an `io` entry of type `rws` in `cell.json` (chapter [10](../hardware/)) |
| **Run** | Choose a program, then **Start**, **Pause**, **Continue** and **Stop program**. The running line and the error of a failed program are shown |

**Pause** pauses the program at its next line, as the debugger does. A move that is already queued
finishes.

In the frame **Tool** the tool's position is always zero, so the pose shown stays in the base.

## Walkthrough: jog, move to a target, run a program

The cell here is the one made in chapter [23](../vscode-extension/#walkthroughs): a simulated
IRB 1200 with the targets `Above Part` and `Part` and the program `visit_part.py`. Any simulated
cell with a target and a program will do.

1. Open the page. The top line shows the robot, *Simulated* and *Connected*. If it says that the
   robot is not simulated, the keys move the real arm.
2. On **Jog**, with **Joint** and **Move** chosen, hold **J1+**. The key turns yellow, the top
   line says *Moving*, and the angle beside the key counts up. Lift the finger: the robot brakes
   and stops.
3. Choose **Targets** and touch **Ready**. The box below the list says what kind of move it is and
   how far, for example *Joint move, largest joint 53.9°*. Keep **Hold to move** pressed until the
   robot stops by itself. The box then says *At this target*. If you let go earlier, the robot
   brakes and stops on the way, and holding the key again continues. Braking takes time: the
   simulated robot, at full speed, moved on for about half a second and 45° of joint 1. A short
   move can therefore reach its target although the key was released.
4. Choose **Run**, touch `visit_part.py` and press **Start**. The box shows *Running* and the line
   of the program. **Pause**, **Stop program** and the red **Stop** work at any time. At the end
   the box says *Stopped*.

![Three screens of the phone page: Jog with J1+ held and the state Moving, Targets with Above Part
selected and the text "At this target", and Run with visit_part.py running at line
10](../images/phone-walkthrough.png)

## Stop

**Stop** ends the held key, the jog, the motion in progress and the running program. The robot
brakes along its path (chapter [15](../stops/)). **Stop** does not latch the controller's
emergency stop, does not stop RAPID and does not switch the motors off.

> **Stop is not an emergency stop.** It goes through the phone, the network and the controller
> program. It must not be relied on to protect anyone, and does not replace the robot's emergency
> stop circuit.

While another client has latched the controller's emergency stop, the page says so and its motion
keys are off. The page cannot reset the latch, and neither can the web GUI: use the VS Code
extension (chapter [23](../vscode-extension/)) or `POST /api/reset-emergency` (chapter
[26](../http-api/#emergency-stop-and-operating-mode)).

## Motion only while a key is held

Every key that moves the robot does so only while a finger is on it. The motion stops when:

- the finger is lifted, or the phone takes the touch away (a system gesture, a call);
- a second finger touches a motion key. Nothing starts again until every finger is up;
- the page is hidden, the screen locks or the browser loses the focus;
- the connection drops;
- the controller has not heard from the page for 400 ms.

The last rule is the controller's own, and holds when the phone or its browser hangs. While a key
is down the page reports every 100 ms. If it stops reporting, the robot moves on for up to 0.4 s
and then brakes. Jog slowly near anything the robot could touch. The rule is available to any
client: see [Held motion](../http-api/#held-motion) in chapter 26.

If the network is too slow for this, the page says *Stopped by the controller: the connection is
too slow to hold a key*.

## Limits

- **Any client may move the robot at any time.** The page takes no exclusive control. Another held
  motion takes the place of the one before it.
- **Only the ABB gripper.** The gripper keys work a gripper on an ABB robot controller. A gripper
  of another kind, or a simulated one, is reported as absent on this page, though programs and the
  other clients can use it.
- **Motors of an arm without a robot controller** cannot be switched here. Use the VS Code
  extension or `POST /api/power`.
- **No 3D view, no editing** of programs, and no settings.
- **Vibration** on a key press depends on the browser. Safari on an iPhone does not support it.
