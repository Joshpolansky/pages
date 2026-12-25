---
title: "Glossary"
description: ""
chapter: "B"
weight: 1066
---

| Term | Meaning |
|---|---|
| **Active frame** | The frame a program's poses are in when a call names none. It is the robot's base until it is set. [Chapter 6](../frames/) |
| **Admission** | How a cell with several robots treats a move into another robot's space: `timed` refuses it, `reserve` lets it wait. [Chapter 19](../robot-separation/) |
| **Automatic mode** | The operating mode in which programs run at full speed and nobody jogs. [Chapter 9](../limits/) |
| **Base** | A robot's own fixed frame, at its foot. |
| **Belt** | A moving frame that is a conveyor. [Chapter 33](../moving-frames/) |
| **Blend, round radius** | How far before a waypoint, in mm, the path may leave the straight way to round the corner. [Chapter 12](../motion/) |
| **Body** | A part that collision checking compares: a robot link, a tool, a held part, a scene box. [Chapter 8](../scene-and-collision/) |
| **Carrier** | A thing in the cell that moves with the robots on it, on one plan. [Chapter 34](../carriers/) |
| **Cell** | One installation, real or simulated: robots, tools, devices, scene. A folder with a `cell.json`. [Chapter 4](../projects-and-cells/) |
| **Cell frame** | The frame `cell`, the root of all frames of a cell. |
| **Client** | A program that uses the controller over the network: the web GUI, the VS Code extension, the phone page, the Stream Deck, an AI assistant, your own. |
| **Configuration** | One of the sets of joint values that reach the same pose. |
| **Controller** | The program `robot_server`. It plans and runs motion, runs programs, drives the hardware and serves the clients. Not to be confused with the *robot controller*, the maker's cabinet of an industrial arm. |
| **Driver** | The part of the controller that talks to one kind of robot hardware. [Appendix C](../robots-and-drivers/) |
| **Dynamic limits** | The highest speed, acceleration and jerk of each joint and of the tool, from `dynamics.json`. [Chapter 9](../limits/) |
| **EGM** | Externally Guided Motion, the ABB option through which another computer sends the robot its joint positions. [Chapter 10](../hardware/) |
| **Emergency stop** | A software stop that also refuses further motion until it is reset. Not a safety function. [Chapter 15](../stops/) |
| **Equipment** | What a robot package says is built into the robot, such as a gripper. [Chapter 5](../robot-packages/) |
| **Extra axis** | A servo on a driver's bus that is not one of the robot's joints, such as a jaw. |
| **Flange** | The robot's end, where tools are mounted. Also the name of the tool that is no tool. |
| **Following** | The state in which the hardware goes where the controller commands. When it does not follow, motion is refused. [Chapter 10](../hardware/) |
| **Frame** | A named coordinate system: position and orientation relative to a parent. [Chapter 6](../frames/) |
| **Hardware profile** | The settings of a driver that a robot package provides, over which the cell puts its own. |
| **Held part** | A box a program says the tool holds, so that it is checked for collisions. [Chapter 8](../scene-and-collision/) |
| **Home** | A robot's named rest position. |
| **IK, inverse kinematics** | Finding the joint values that put the tool at a pose. *No IK solution*: the pose is out of reach. |
| **`io` entry** | A device of the cell in `cell.json`: a fieldbus, a robot controller's services, a camera, a simulated device. |
| **Jerk** | The rate at which acceleration changes, deg/s³ or mm/s³. |
| **Jog** | Moving the robot by hand from a client, for as long as a button is held or by a step. [Chapter 11](../jogging/) |
| **Joint move** | A move in which each joint goes straight to its value. The tool's path is a curve. |
| **Linear move** | A move in which the tool's point goes along a straight line. |
| **Limit monitor** | Compares every motion with the dynamic limits and reports what exceeds them. [Chapter 9](../limits/) |
| **Lookahead** | How much motion is planned ahead of the robot while a program streams waypoints. [Chapter 12](../motion/) |
| **Manual reduced mode** | The operating mode in which the tool moves at most at 250 mm/s. A real cell starts in it. [Chapter 9](../limits/) |
| **Margin** | The distance, in mm, below which two bodies count as colliding. |
| **MCP** | Model Context Protocol, through which AI assistants use the controller's tools. [Chapter 27](../mcp-server/) |
| **Motion thread** | The thread that computes the robots' positions. [Chapter 31](../tick-timing/) |
| **Moving frame** | A frame that something other than a robot moves. Belts are the only kind. [Chapter 33](../moving-frames/) |
| **Package** | See *robot package*. |
| **Payload** | The mass and the centre of gravity of what the arm carries. [Chapter 7](../tools-and-payload/) |
| **Point** | One digital or analog input or output, by name. [Chapter 10](../hardware/) |
| **Pose** | Position and orientation: `[x, y, z, rx, ry, rz]` in mm and XYZ Euler degrees. [Chapter 3](../conventions/) |
| **Program** | A Python file the controller runs. In the browser demo, JavaScript. [Chapter 17](../programs/) |
| **Project** | A folder with the cells, shared data and robot packages that belong together. [Chapter 4](../projects-and-cells/) |
| **Real mode, sim mode** | Whether a robot drives hardware or is only computed. [Chapter 3](../conventions/) |
| **Redundancy** | The spare freedom of an arm with seven joints: its elbow can move while the tool stands still. [Chapter 5](../robot-packages/) |
| **Rendezvous** | A place in the programs of several robots where each waits until all are there. [Chapter 20](../robot-coordination/) |
| **Repro file** | A file that holds everything needed to repeat a motion that went wrong. [Chapter 30](../logs-and-repros/) |
| **Reservation** | The space a robot's planned path passes through, kept free of other robots. [Chapter 19](../robot-separation/) |
| **Ride** | The time in which a program's robot follows a part on a belt. [Chapter 33](../moving-frames/) |
| **Robot package** | The folder that describes a robot model. [Chapter 5](../robot-packages/) |
| **RWS** | Robot Web Services, the HTTP interface of an ABB robot controller. [Chapter 10](../hardware/) |
| **Saved path** | A list of waypoints in a file, run as one motion. [Chapter 13](../paths/) |
| **Scene** | The fixed things in a cell, as boxes and 3D models. [Chapter 8](../scene-and-collision/) |
| **Shared-space monitor** | Keeps the robots of a cell apart. [Chapter 19](../robot-separation/) |
| **Signal** | A named flag that programs of several robots set and wait for. For an ABB controller, one of its inputs or outputs. |
| **Singular pose** | A pose in which the arm cannot move the tool in some direction, because axes line up or the arm is stretched. |
| **Speed override** | A factor from 0 to 1 on the speed of every motion. [Chapter 3](../conventions/) |
| **Swivel** | The angle of the elbow of a seven-joint arm about the line from shoulder to wrist. |
| **Target** | A pose or joint position saved under a name. [Chapter 4](../projects-and-cells/) |
| **TCP** | Tool centre point: the point of the active tool that poses refer to. [Chapter 7](../tools-and-payload/) |
| **Tick** | One step of the motion thread. [Chapter 31](../tick-timing/) |
| **Tool** | A named frame on the flange, with an optional shape and mass. |
| **Trigger** | An action started at a point on the path. [Chapter 14](../triggers/) |
| **URDF** | The file format that describes a robot's links and joints. |
| **User data, user variables** | Values that programs and clients share and that are kept in a file. [Chapter 18](../user-data/) |
| **Virtual controller** | The controller the VS Code extension starts on your computer for a simulated cell. |
| **Waypoint** | A pose or joint position that a motion passes. [Chapter 12](../motion/) |
| **Zone** | A named part of a program that one robot at a time may be in. [Chapter 20](../robot-coordination/) |
