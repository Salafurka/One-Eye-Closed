# 03 / SYSTEM - GENERATE ITSELF

**English** | [Polski](README.pl.md) · [Course](../README.md) · [Workshop programme (PL, PDF)](../workshop-program/One_Eye_Closed_Program_Warsztatow.pdf) · [Workshop files](../workshop-files/README.md)

**TouchDesigner / Generative Art / Creative Coding / OSC / AI / Gaussian Splatting**

A four-hour workshop module on creating real-time audiovisual systems and connecting digital environments. This chapter expands the technical foundations of the One Eye Closed workshops; the example networks illustrate how these systems work.

## 1. What is generativity?

Generativity is the practice of designing a system that produces images, sound, geometry or other results according to rules. Rather than manually designing each frame, the artist defines relationships, conditions and constraints through which the artwork evolves. Its output may change with time, internet data, sound, participant movement or the previous state of the system.

Generativity is not synonymous with artificial intelligence. Mathematical functions, cellular automata, noise and feedback can create complex forms without AI models. A generative system can be deterministic, stochastic or interactive.

| Concept | Meaning |
| --- | --- |
| Procedural | Form emerges from rules and parameters rather than manual editing of every element. |
| Parametric | Changing a value affects the system's appearance or behaviour. |
| Emergence | Complex patterns can emerge from simple local relationships. |
| Interactivity | Environmental or participant signals affect the process. |
| Real-time | Output updates while the system is running. |

[World Pulse](../../projects/world-pulse/README.md) is an example in which data and gestures drive generative structures. [PingPong AI](../../projects/pingpong-ai/README.md) uses recursive image reinterpretation through AI models.

## 2. What is TouchDesigner?

TouchDesigner is a visual programming environment developed by Derivative for real-time multimedia systems. It combines 2D and 3D graphics, audio, data processing, interfaces, cameras, sensors and network communication. It is used in art installations, digital scenography, projection mapping, music visualisation and interactive systems.

Programming primarily takes place through **nodes (operators)**. Each operator generates, processes, analyses or routes a particular type of data. Their connections form a dependency network. Python and GLSL allow users to extend these networks with custom code.

![Example TouchDesigner network](images/TouchDesigner_NODES_2.png)

### Essential network concepts

- **OP (Operator)** - the general name for a node, not an additional family. A name such as Noise TOP identifies its function and data type.
- **Network Editor** - the workspace for building networks. Press Tab to open the operator creation dialog.
- **Parameter** - an operator setting, such as resolution, position or effect intensity.
- **Input / Output** - incoming and outgoing data. Wires normally connect compatible data types; conversions or parameter relationships connect different families.
- **Viewer** - a preview of the output: an image, channel graph, geometry or table.
- **Cook** - the computation of an operator. The network updates necessary dependencies when inputs, parameters or time change.
- **Timeline** - project time, useful for animation and synchronisation.
- **Null** - a stable output point that makes subsequent connections and references clearer.
- **Flags** - operator state controls for viewing, displaying, rendering or bypassing processing; available flags depend on the operator family.

![Operator network connections](images/TouchDesigner_NODES.png)

## 3. Operator families: TOP, CHOP, SOP, POP, COMP, MAT, DAT

| Family | Data type | Common operators |
| --- | --- | --- |
| TOP (Texture Operator) | 2D images, textures, video | Noise, Movie File In, Composite, Feedback, Displace |
| CHOP (Channel Operator) | Numeric channels, audio, control signals | Constant, LFO, Audio File In, Math, Filter, Select |
| SOP (Surface Operator) | Points, vertices and 3D geometry | Grid, Sphere, Transform, Merge |
| POP (Point Operator) | GPU-processed points, primitives and attributes | Point Generator, Noise, Grid |
| COMP (Component) | Scene components, interfaces and nested networks | Base, Container, Geometry, Camera, Light, Window |
| MAT (Material Operator) | Materials and shaders | Phong, PBR, Constant, GLSL |
| DAT (Data Operator) | Text, tables, scripts and messages | Table, Text, Select, Script, Execute |

### TOP - images and textures

TOPs generate and process images and textures, typically on the GPU. Noise TOP creates smooth noise fields, Movie File In TOP loads images and videos, Composite TOP combines layers, Level TOP adjusts brightness and contrast, and Displace TOP uses a second texture as a pixel displacement map. Render TOP transforms a 3D scene into an image that can be processed by further TOPs.

![TOP creation menu](images/TOP.png)

### CHOP - signals, audio and animation

A CHOP stores named channels of numeric values over time. A channel can represent the X position of a hand, an audio level or a value controlling a light. LFO creates periodic signals, Math remaps ranges, Select picks channels, Lag and Filter smooth changes, and Trigger and Logic help build events. Audio Device In receives sound from an audio device, while Audio Spectrum analyses its frequency content. CHOPs can drive parameters in other families, but they are not images.

![CHOP creation menu](images/CHOP.png)

### SOP - 3D geometry

SOPs construct and modify geometry, primarily through CPU-based operations. Grid or Sphere creates a surface, Transform moves, rotates or scales it, and Merge combines geometry. Geometric data consists of points, vertices, primitives and attributes such as position or normals. To produce a lit image, place the geometry inside an appropriate Geometry COMP and render the scene.

![SOP creation menu](images/SOP.png)

### POP - GPU geometry processing

POPs are a newer operator family for creating and modifying collections of points, primitives and attributes on the GPU. They can support particle systems, point clouds, data visualisation and dynamic geometry. Point Generator POP creates point distributions, while Noise POP can transform point positions. POPs are not limited to particles and are not automatically equivalent to Gaussian Splatting. Availability depends on the TouchDesigner version.

![POP creation menu](images/POP.png)

### COMP - components and project structure

COMPs organise networks into reusable modules and can contain other operators and have their own parameters. Base COMP groups logic, Container COMP builds interfaces, Geometry COMP represents a 3D object, Camera COMP defines the viewpoint, Light COMP provides illumination, and Window COMP presents results in a separate window.

![COMP creation menu](images/COMP.png)

### MAT - materials and shaders

MATs define how surfaces are rendered. Phong MAT offers conventional lighting and highlights, PBR MAT uses physically inspired parameters such as roughness and metallic, Constant MAT provides colour independent of lighting, and GLSL MAT supports custom shader code. A texture from a TOP can be used by a material, for example as a colour map.

![MAT creation menu](images/MAT.png)

### DAT - data, text and Python

DATs store and process text, tables, scripts and network data. Table DAT holds a small table of values, Text DAT can contain Python code, Execute DAT responds to events, and OSC In DAT exposes incoming messages. DATs are useful for API integration, configuration, logging, control logic and automation. The Python reference op('table1') retrieves an operator by name or path.

![DAT creation menu](images/DAT.png)

## 4. Connecting signals and parameters

A typical system has three stages: **input → processing → output**. Mouse, microphone, sensor or network data does not have to produce an image immediately. First select the relevant channel, remap its values, smooth abrupt changes and connect the result to a visualisation parameter.

| Parameter mode | Function |
| --- | --- |
| Constant | A manually set value. |
| Expression | A value calculated by an expression, for example Python. |
| Export | A CHOP signal directly drives a parameter. |
| Bind | A parameter linked to another value, enabling shared control and write-back where supported. |

Examples of parameter expressions:

    absTime.seconds * 0.1
    op('null1')['low'].eval()

The first expression changes a value over time; the second retrieves the current value of the low channel. Dragging a CHOP channel onto a parameter and selecting Export CHOP is an alternative control method.

Conversions such as TOP to CHOP, CHOP to TOP, DAT to CHOP and CHOP to DAT change the representation of data. For example, an image can become a source of numeric values, and numeric channels can become a texture.

## 5. Generative mechanisms

| Mechanism | Function |
| --- | --- |
| Noise | An evolving field of values, useful for organic movement and deformation. |
| Feedback | Earlier output becomes part of the next step, producing image memory, trails and patterns. |
| Displacement | Changes pixel or geometry positions according to a value map. |
| Compositing | Combines images from multiple sources through blending and masking. |
| Instancing | Creates multiple geometry instances controlled by data such as position and colour. |
| Sonification | Maps data to sound parameters; audio analysis enables the reverse direction, controlling visuals through sound. |

Example signal flows:

    Noise TOP → Level TOP → Null TOP
    Source image + Noise TOP → Displace TOP → Null TOP
    Feedback TOP → Transform TOP → Level TOP → Composite TOP → Null TOP

In the last network, the final Null is selected as the Feedback TOP's Target TOP, and a fresh source feeds the other Composite input. This is an image-memory mechanism, not a conventional cyclic wire connection. Resetting Feedback and gradually attenuating earlier imagery help manage accumulation.

### Rendering 3D

Place SOP or POP geometry inside a Geometry COMP. A MAT defines its appearance, a Camera COMP establishes the viewpoint, and a Light COMP provides illumination. Render TOP produces the scene image. Further TOP processing can modify that image, Window COMP can present it, and Movie File Out TOP can record it.

## 6. OSC - communication between TouchDesigner and Unreal Engine

**Open Sound Control (OSC)** is a communication protocol for applications and devices. In a typical setup it carries control values such as position, light intensity, animation parameters, events or text rather than a finished image or audio stream. TouchDesigner uses OSC CHOPs with UDP transport and OSC DATs for handling messages.

An OSC message consists of an address and typed arguments. The OSC address identifies the meaning of the signal, for example /audio/low; a float argument may have the value 0.75. An OSC address is not an IP address. IP identifies the destination computer, while a port number identifies the listening endpoint.

| Element | Example |
| --- | --- |
| Destination IP | 127.0.0.1 (same computer) or the receiver's LAN address |
| UDP port | 10000 (illustrative, matching the archival screenshot) |
| OSC address | /audio/low (example path) |
| Data | Float 0.75, Int 1, String "start" |

![Audio analysis and OSC Out network](images/Nodes_OSC_Out_2.png)

The surviving screenshot shows Audio File In → Audio Analysis → Null → Select → OSC Out. The selected low channel represents low-frequency analysis. The sender settings in the screenshot are localhost, port 10000 and Float (32 bit). An Unreal receiver can use this value to control light intensity, a material parameter, Niagara particle emission or another scene property.

![OSC Out CHOP settings](images/Nodes_OSC_Out.png)

### TouchDesigner → Unreal Engine

1. Prepare a control channel in TouchDesigner, for example Constant CHOP → Math CHOP → Null CHOP → OSC Out CHOP. OSC Out DAT also allows custom addresses and typed arguments.
2. Set the IP of the Unreal computer and its listening port. For a single computer, use localhost.
3. Enable the OSC plugin in Unreal Engine (Edit → Plugins), then create an OSC server in Blueprint listening on the chosen port. Set the listening address to suit the local network interface.
4. Bind the message-receiving event, check the address and extract the argument according to its type. Pass the value to the function or variable controlling the scene.
5. Test reception with a constant first, then connect actual audio, tracking or data signals.

### Unreal Engine → TouchDesigner

Create an OSC client in Unreal Engine and send messages to the TouchDesigner computer's IP. In TouchDesigner, OSC In CHOP receives numeric channels, while OSC In DAT exposes incoming messages and arguments. Camera position or Unreal Engine scene events can drive visual effects.

    TD: data analysis → OSC Out → UDP → UE: OSC Server → Blueprint
    UE: camera / scene state → OSC Client → UDP → TD: OSC In → effects

For two-way communication, assign separate receiving ports and prevent unintended message feedback loops. For position synchronisation, agree on units, axes and rotation format (Unreal normally uses centimetres). UDP does not guarantee delivery or order, so consider smoothing, signal loss and fallback values.

**If signals do not arrive:** check IP, port, firewall rules for the application and UDP traffic, server activity, exact OSC path and argument type. For multiple computers, also check LAN connectivity. Do not permanently disable the firewall.

[Full setup guide and workshop files](../workshop-files/README.md) · [Synchronising two UE projects through OSC](../../docs/technical-procedures/vr-osc-sync.md)

## 7. AI and Gaussian Splatting as generative material

A generated image can be an input to a TOP network rather than a finished result. Feedback, displacement and compositing can transform it, while subsequent images can arrive from an AI source. Live integration requires a separate generation source and attention to latency and update rate.

Gaussian Splatting represents space through spatial Gaussian primitives and differs from conventional polygon meshes. Marble / World Labs is an example of a tool for generating spatial representations from visual material. Working with such spaces in TouchDesigner or Unreal Engine requires a compatible renderer/importer or conversion to a mesh. A conventional POP point cloud does not automatically reproduce the same rendering as Gaussian Splatting.

## 8. Performance and project organisation

- Set a target resolution and FPS; live performance depends on GPU and CPU capabilities.
- Large textures, costly operators and repeated CPU ↔ GPU transfers can reduce frame rate.
- Use Performance Monitor to diagnose expensive stages and minimise unnecessary cooking.
- Name operators clearly, organise stages in Base COMPs and expose outputs through Null or Out operators.
- .toe files contain TouchDesigner projects; .tox files store components. External media, models and resources may need to be supplied separately.
- OP Snippets and operator documentation show example networks and parameter behaviour.

## Documentation and sources

- [TouchDesigner official documentation](https://docs.derivative.ca/)
- [Operator families](https://docs.derivative.ca/Operator_Family) · [POPs](https://docs.derivative.ca/Learning_About_POPs) · [Rendering](https://docs.derivative.ca/Rendering)
- [Feedback TOP](https://docs.derivative.ca/Feedback_TOP) · [OSC](https://docs.derivative.ca/OSC) · [OSC Out CHOP](https://docs.derivative.ca/OSC_Out_CHOP) · [OSC In CHOP](https://docs.derivative.ca/OSC_In_CHOP)
- [Unreal Engine - OSC Plugin Overview](https://dev.epicgames.com/documentation/unreal-engine/osc-plugin-overview-for-unreal-engine)
- One Eye Closed workshop programme and archived TouchDesigner operator and network images.
