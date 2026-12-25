---
title: "Hand Guiding"
description: "In hand guiding a person moves the arm by pushing it. The arm holds its position until it is pushed, and then follows along a line, in a plane or in all..."
chapter: "16"
weight: 16
---

In hand guiding a person moves the arm by pushing it. The arm holds its position until it is pushed,
and then follows along a line, in a plane or in all three directions. It is started by a program and is
available on arms with STS serial servos, such as the SO-101
([chapter 10](../hardware/)).





## Starting and ending

```python
import robot

robot.guide(axis="z")        # up and down only
robot.sleep(30)              # 30 s to push the arm
robot.guide_stop()           # it holds where it stands
print(robot.get_joints())
```

`guide` returns at once, and the arm can be pushed while the program goes on.

| Call | The arm follows |
|---|---|
| `robot.guide()` | X, Y and Z |
| `robot.guide(axis="z")` | One axis: `x`, `y` or `z` |
| `robot.guide(plane="xy")` | A plane: `xy`, `yz` or `xz` |
| `robot.guide(direction=[1, 1, 0])` | A line in this direction |

- `frame`: `"world"` (default) or `"tool"`, the tool's axes as they are when guiding starts.
- `torque`: the limit of each joint's torque during guiding, 1 to 100 percent. Default 35. At a much
  lower value the joints that carry the arm's weight reach the limit, and the arm sags.

`robot.guiding()` returns whether the arm is being guided.

**Take your hands off the arm for the first half second.** The servos settle at their lower torque in
that time. A push during it is taken for the arm's own weight and is not followed.

Guiding starts only with the motors on, at rest, with nothing queued. It ends:

- with `robot.guide_stop()`;
- when the program ends;
- before any move or jog;
- when the motors are switched off;
- when the arm runs away (below).

The torque limit is then put back, and the arm holds where it stands.

## How it behaves

- **Only the TCP's position is guided.** A push in a direction that is not allowed is resisted and
  springs back. The line or plane passes through the TCP as it was at the start. On an arm with fewer
  than six joints the tool's orientation follows from the arm.
- The push is read from how far it bends the joints away from their commanded positions. The arm has no
  force sensor. It begins to follow at about 1.25 mm of bend and stops below 0.4 mm.
- The arm follows at up to 150 mm/s.
- **Joint limits** are kept, less 1 degree. A joint at its limit stays there while the others go on where
  they can.
- **Runaway.** When the arm moves at its top speed for longer than 0.75 s (1.2 s on the SO-101), or a
  joint is more than 10 degrees from its commanded position, guiding ends and the log says
  `Guiding by hand ended: it ran away`. Pulling the arm quickly for that long also ends it.

On the SO-101, an arm stretched out far can shake slightly when it is held lightly.

## Settings

The behaviour depends on the servos and is tuned in the robot package's hardware profile
([chapter 5](../robot-packages/)). The bundled SO-101 package has values for that arm.

| Key | Unit | |
|---|---|---|
| `position_gain`, `integral_gain` | | The servos' own position control. They apply outside guiding too, except that the integral gain is 0 while guiding |
| `guide_gain` | 1/s | Speed for each mm of push. Higher is lighter to push, and less stable |
| `guide_max_speed` | mm/s | The top speed |
| `guide_servo_delay_ms`, `guide_servo_lag_ms` | ms, per joint | How a servo trails its command |
| `guide_servo_play_deg` | degrees, per joint | How far short of its command a servo stops |
| `guide_joint_weights` | per joint | How much each joint takes part. 1 is full |
| `guide_runaway_ms`, `guide_runaway_deg` | ms, degrees | When guiding ends as a runaway |
| `guide_reverse_smoothing_ms` | ms | How slowly the arm turns back after moving |

The servo delays, lags and play must not be larger than the servos' real values. Otherwise the
controller takes the arm's own movement for a push and the arm accelerates by itself. Change them only
with a hand on the power switch.

## Errors

| Message | |
|---|---|
| `This robot cannot be guided by hand` | A simulated robot, or hardware without this function |
| `Guiding starts only at rest, with nothing queued` | Wait for the motion to finish |
| `The hardware is not following the controller` | The motors are off, or the driver is not connected |
| `Give one of axis, plane and direction, or none for X, Y and Z free` | More than one was given |

## Limits

- Hand guiding is not a safety function. The arm is powered, and its force is limited only by `torque`.
- It is not available on an industrial robot behind its own controller, such as an ABB robot over EGM.
- There is no button, HTTP route or MCP tool for it.
- A controller that is ended by force during guiding leaves the servos at the lower torque limit until
  the next guiding ends or the servos lose power.
- In a cell with several robots, the space a guided arm can reach may be kept free of the others
  ([chapter 19](../robot-separation/)).
