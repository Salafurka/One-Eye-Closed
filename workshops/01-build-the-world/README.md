**English** | [Polski](README.pl.md) · [Course](../README.md) · [Workshop files](../workshop-files/README.md)

# 01 / SPACE - BUILD THE WORLD

Unreal Engine as a real-time artistic medium. The objective is not to finish a game but to learn the workflow from an empty level to a working scene. An avatar tests scale, composition, movement and collision.

## Workshop project in action

**[▶ Watch the project in Play Mode](https://drive.google.com/file/d/1MTKlSBRj1RCXzAawKJAbyLgdjvB7_xJx/view?usp=drivesdk)**

Preview the scene before starting the exercises. Pay attention to spatial scale, avatar movement and viewpoint composition in Play Mode. [Module 02](../02-inside-the-world/README.md) develops the interactive mechanisms.

## 1. Engine and project organisation

Unreal combines an editor, rendering, physics and interaction logic. It is used in film, virtual production, architecture, XR and installations. Blueprints provide node-based scripting. Nanite and Lumen are examples of UE5 rendering systems; choose them according to the target platform and performance.

| Panel | Purpose |
| --- | --- |
| Viewport | Work in the scene |
| World Outliner | Actor list and hierarchy |
| Details | Selected actor properties |
| Content Browser | Project assets, materials and levels |

## 2. Scene, objects and transforms

![Scene and assets](images/scene-assets.jpg)

Start with a floor, primitives (cube, sphere, plane) and a few assets. Place assets from the Content Browser or import your own FBX/glTF models. Fab is another source, subject to asset licences. W/E/R select move, rotate and scale. Compare World and Local axes; examine pivot, snapping, duplication and hierarchy. Unreal's default unit is one centimetre.

**Exercise:** build a small space with a central object and a passage. Test viewpoint and scale before adding detail.

## 3. Texture → Material → Material Instance

![Material examples](images/materials.jpg)

A texture stores data such as Base Color, Normal or Roughness. A Material defines surface shading. A Material Instance changes exposed parent-material parameters without rebuilding the shader graph.

Create a material with Base Color, Roughness and Metallic. Expose parameters and make two instances, one matte and one glossy. Optionally add Emissive for a visually luminous surface; do not assume it automatically lights the entire scene.

## 4. Lighting and atmosphere

Directional Light, Sky Atmosphere, fog and Post Process change the character of a space without changing its geometry. Create two variants by changing colour, intensity, fog and exposure. Watch for auto-exposure when comparing. This echoes the Utopia and Dystopia of One Eye Closed.

<table><tr><td><img src="images/utopia.jpg" width="440" alt="Utopia"></td><td><img src="images/dystopia.jpg" width="440" alt="Dystopia"></td></tr></table>

## 5. Open World + Third Person

![Third Person as a test tool](images/third-person.jpg)

Open World provides space, landscape and atmosphere; World Partition helps organise larger worlds. Third Person provides a Character, camera, input and GameMode / Default Pawn. Place a Player Start, enter Play and test movement and scale. The avatar is a mobile test instrument, not necessarily a game character.

## 6. Collision and Simulate Physics

![Collision and avatar testing](images/collision.jpg)

Collision determines whether objects block, overlap or pass through one another. Simulate Physics delegates body motion to the physics engine. Put several spheres above a static floor, enable physics on the spheres and test in Play. If the character falls through the floor, inspect the collision mesh and presets first.

## 7. From scene to experience

The slide-deck workflow: level and assets → materials and lighting → Blueprints → Timeline/Spline/Sequencer → VR Pawn and tracking → Niagara/media/Gaussian Splatting → optimisation. Module 02 develops animation and particles further.

![First BeginPlay event](images/begin-play.jpg)

**Final exercise:** make two contrasting atmospheres in one scene, navigate with the avatar and test physics. Save the map and material instances. The result should work in Play; it need not be a finished artwork.

Source: *BUILD THE WORLD* presentation, pp. 2-13; workshop programme, p. 2. Illustrations are selected from the slides; exercises extend the source material.

**[ Next module →](../02-inside-the-world/README.md)**
