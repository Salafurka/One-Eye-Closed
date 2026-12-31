**English** | [Polski](README.pl.md) · [Course](../README.md) · [Workshop files](../workshop-files/README.md)

# 02 / PRESENCE - INSIDE THE WORLD

One scene, multiple layers of control: time, logic, response and external data. Character position becomes an input to the environment. This chapter combines the original agenda with the expanded slide topics: media, Movie Render Queue, Motion Design, Niagara and OSC.

![Workshop scene](images/workshop-scene.jpg)

## Workshop project in action

**[▶ Watch the project in Play Mode](https://drive.google.com/file/d/1MTKlSBRj1RCXzAawKJAbyLgdjvB7_xJx/view?usp=drivesdk)**

A screen recording of a walkthrough in the Unreal Engine scene developed during the workshops (118.8 MB, MP4). According to the author, it demonstrates character movement, Niagara particles, target following, Cloners and environmental responses. It accompanies the downloadable workshop project, rather than documenting workshop participants.

While watching, consider how character position affects particles, object movement and local environmental changes. Then open a copy of the project, find the relevant actors and Blueprints, change one parameter and compare the result in Play Mode. The recording is a visual reference, not a step-by-step tutorial.

**[Download the UE project (4.01 GB)](https://drive.google.com/file/d/19lFNerCxS80eH8KuBtW1Ev4fvM2DMsLv/view)** · [Project setup guide](../workshop-files/README.md)

## 1. Time: Sequencer

![Sequencer](images/sequencer.jpg)

A Level Sequence is an asset in the Content Browser. Tracks organise properties, keyframes record values over time, and Playback Range defines the playback/render interval. Add an actor and Transform Track, set two Location/Rotation/Scale keyframes, then add a camera and Camera Cuts. Test playback. Movie Render Queue (enable the relevant plugin) exports sequences with a chosen map, range, resolution and format. The older Render Movie Settings UI shown in the slides is a different export path, not the MRQ interface.

## 2. Logic: Event, Flow, Data, Action

| Layer | Examples |
| --- | --- |
| Event | BeginPlay, Tick, Begin/End Overlap, Input, Custom Event |
| Flow | Branch, Sequence, loops |
| Data | Float, Bool, Vector, Rotator, String, object reference |
| Action | Play, Set, Spawn, Activate |

White execution wires define order; coloured pins transfer typed values. A Level Blueprint belongs to a map; Blueprint Classes are reusable.

![Starting a sequence](images/level-blueprint.jpg)

**Exercise:** place a Level Sequence Actor, obtain its Sequence Player and call Play on BeginPlay. Then trigger the sequence on entry into a Trigger Volume.

## 3. Media in space

![Media Player and video texture](images/media.jpg)

`File Media Source → Media Player → Media Texture → Material → Mesh`

Create a movie source and Media Player with Media Texture. Connect the texture to a material and assign it to a plane. Keep your own packaged videos in `Content/Movies`. Open Source and play via Blueprint; test entry into a trigger. Use media you have permission to publish.

## 4. Tracking: distance, triggers and movement

`Get Player Character → Get Actor Location` obtains XYZ position. `Get Velocity` supplies a velocity vector; its length gives scalar speed. Compute Distance to an actor and map it to 0-1 using Map Range Clamped. Box Collision/Trigger Volume with Begin/End Overlap signals entry/exit. Combine distance-based response with discrete events.

## 5. Niagara: Target to Player

<table><tr><td><img src="images/niagara-blueprint.jpg" width="440" alt="Niagara Blueprint"></td><td><img src="images/niagara-output.jpg" width="440" alt="Particle output"></td></tr></table>

1. Create a Niagara User Parameter of type Position named `User.Target_Player`.
2. Obtain player position in Blueprint and use Set Niagara Variable (Position) on the intended Niagara component.
3. Bind the parameter in Niagara to a module using it as a target or force centre. Setting the variable alone is not enough.
4. Update as the character moves, e.g. on Tick. Check world versus local coordinate space.

## 6. Motion Design: Cloner + Effector

![Effector influence region](images/cloner-effector.jpg)

Cloner distributes mesh instances such as grass; Mesh Layout can use a Sample Actor. Effector changes transforms locally, with Magnitude and falloff controlling influence. Enable Motion Design if required. Link the Effector to the Cloner, set Scale/Offset, attach it to the character or update it with `Event Tick → Set Actor Location` using `Get Player Character → Get Actor Location`. This produces a local growth/reveal effect following the avatar.

## 7. Look At, Follow, Physics

![Object responding to the player](images/look-at-follow.jpg)

- Look At: Start = object location, Target = player location, Find Look At Rotation → Set Actor Rotation. Check mesh forward axis.
- Follow: VInterp To (Current, Target, Delta Time, Interp Speed) → Set Actor Location. Add a target offset and avoid jumps.
- Physics: when Simulate Physics is active, avoid overriding the body's transform each frame. Use forces, torque or constraints, or separate a rotating visual child from the physics root.

## 8. OSC: TouchDesigner data

![OSC Server](images/osc-server.jpg)

![Message routing](images/osc-routing.jpg)

Enable OSC. On BeginPlay create an OSC Server, set Receive IP, port and Start Listening. Retain the reference, bind a receive event, inspect its address and read a float. Examples from the slides: `/lvl/light1` → Set Intensity on a light component; `/lvl/noise` → Set Niagara Variable (Float) named `User.Noise`. In Niagara, bind this user parameter to the intended input, such as noise strength.

![OSC controlling Niagara parameters](images/osc-niagara.jpg)

**Final exercise:** a scene with animation, video and particles responding to the character. Add one externally driven parameter. See the [OSC bridge guide](../workshop-files/README.md#osc-bridge-touchdesigner--unreal) and module 03.

Sources: *INSIDE THE WORLD* slides, pp. 2-11; programme, p. 3; prior technical discussions of 21 and 25 October 2026 about `User.Noise` and Effector tracking. Exercises are teaching adaptations, not a verified inventory of the project ZIP.

**[ Next module →](../03-generate-itself/README.md)**
