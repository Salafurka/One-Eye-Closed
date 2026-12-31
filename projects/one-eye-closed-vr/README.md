# One Eye Closed | VR

**Paweł Sołoducha / Pablo Salafurka · 2026**  
Virtual reality and projection · Unreal Engine · OSC

**English** · [Polski](README.pl.md) · [Main project](../../README.md)

![One Eye Closed application start screen](images/cover-start-screen.jpg)

## Art Note

The exhibition's central installation is built around the simultaneous existence of two opposing realities. The participant immersed in Utopia experiences an idealised vision of the future, while the audience observes their movements and viewpoint in Dystopia. The two realities are spatially synchronised, yet neither side has a complete picture of the situation.

The closed eye of the title is a metaphor for limited and selective perception. The installation explores the discrepancy between individual experience and its public representation, privacy and surveillance, and the sense of autonomy and technological mechanisms of control. It asks to what extent the reality we perceive is shaped by our own choices and to what extent by filters imposed upon us.

## Tech Note

The installation consists of two independent, spatially matched 3D environments created in Unreal Engine. The first renders Utopia for the participant wearing a Meta Quest 3 headset, while the second renders Dystopia for public projection. The participant's position and orientation are transmitted between the systems via OSC over a local network, allowing the virtual cameras to share a viewpoint while rendering visually distinct worlds. Separate rendering makes it possible to independently design each environment's architecture, lighting, effects and media layers.

## Public and exhibition editions

The public edition is an adaptation of the exhibition edition. Selected visual elements have been replaced or removed, and unused assets have been removed to reduce archive size and respect applicable redistribution terms, according to the author. The artistic concept and interaction mechanisms are preserved.

The public editions of One Eye Closed | VR and World News share the mechanisms for image generation, playback and interaction, without the library of news recordings used at the exhibition as a means of artistic expression. Users can supply their own media for which they hold the necessary rights.

## Download the projects

| Environment | Download | Size checked 31 Dec 2026 |
| --- | --- | --- |
| Utopia | [OneEyeClosed_5_5_Utopia.zip](https://drive.google.com/file/d/1OpzTrafKkNS46reokULImDYMv8u-AjrG/view) (7.49 GB) | Updated archive |
| Dystopia | [OneEyeClosed_5_5_Dystopia.zip](https://drive.google.com/file/d/1QeMHlUjbdz-B3-ndSAEi5QZNKmBHfmhd/view) (8.40 GB) | Updated archive |

**[Step-by-step VR / OSC tutorial](../../docs/technical-procedures/vr-osc-sync.md)** · [Instrukcja po polsku](../../docs/technical-procedures/vr-osc-sync.pl.md)

The large archives remain on Google Drive. This repository provides documentation and reusable educational procedures. The updated archive metadata was checked on 31 December 2026 through a connected Drive account; anonymous access was not tested. The archive contents have not been inspected; both archive filenames suggest UE 5.5, but check `EngineAssociation` and plugin requirements in the `.uproject` file.

## Artistic concept

One Eye Closed brings together two spatially corresponding but semantically opposed environments created in Unreal Engine. The VR participant experiences Utopia while the audience watches Dystopia projected from the same synchronised viewpoint. Both images arise from the participant's movement, yet neither observer can access the two perspectives simultaneously. The separation is not simply a technical effect but the central artistic mechanism.

The title refers to selective perception: an apparently complete experience may be shaped by what remains outside the observer's field of view. The installation asks who determines our perceptual filters, what the social exchange of private information costs, and how AI and technology shape our understanding of utopia and dystopia. The contrast is not a prediction of two possible futures so much as a way to make the mediated character of present-day reality tangible.

## Utopia

Utopia is the private dimension of the installation. Designed as a vision of harmony and references to nature, the environment combines luminous, iridescent surfaces, fluid architectural forms and richly layered organic structures. Its visual language offers an idealised image of reality accessible only to the participant wearing the VR headset during the encounter. The apparent harmony is also a filter: the participant's experience is incomplete, since the contrasting public representation is withheld from view.

<table>
  <tr>
    <td width="50%"><img src="images/utopia/utopia-01.webp" width="440" alt="Utopia - view 01"></td>
    <td width="50%"><img src="images/utopia/utopia-02.webp" width="440" alt="Utopia - view 02"></td>
  </tr>
  <tr>
    <td width="50%"><img src="images/utopia/utopia-03.webp" width="440" alt="Utopia - view 03"></td>
    <td width="50%"><img src="images/utopia/utopia-04.webp" width="440" alt="Utopia - view 04"></td>
  </tr>
  <tr>
    <td width="50%"><img src="images/utopia/utopia-05.webp" width="440" alt="Utopia - view 05"></td>
    <td width="50%"><img src="images/utopia/utopia-06.webp" width="440" alt="Utopia - view 06"></td>
  </tr>
  <tr>
    <td width="50%"><img src="images/utopia/utopia-07.webp" width="440" alt="Utopia - view 07"></td>
    <td width="50%"><img src="images/utopia/utopia-08.webp" width="440" alt="Utopia - view 08"></td>
  </tr>
  <tr>
    <td width="50%"><img src="images/utopia/utopia-09.webp" width="440" alt="Utopia - view 09"></td>
    <td width="50%"><img src="images/utopia/utopia-10.webp" width="440" alt="Utopia - view 10"></td>
  </tr>
  <tr>
    <td width="50%"><img src="images/utopia/utopia-11.webp" width="440" alt="Utopia - view 11"></td>
    <td width="50%"><img src="images/utopia/utopia-12.webp" width="440" alt="Utopia - view 12"></td>
  </tr>
</table>

## Dystopia

Dystopia is the public counterpart of Utopia. Its industrial architecture, dense vertical structures and omnipresent news screens evoke mechanisms of surveillance, dehumanisation and information overload. The multiplicity of media narratives competes for attention, turning the environment into a metaphor for control over perception. The audience sees the movements of the participant translated into this contrasting reality through a synchronised camera viewpoint, without access to the private image inside the headset. Dystopia thus exposes the tension between individual experience and its public representation.

*These images document the exhibition edition. News screen areas have been locally blurred for publication of the documentation.*

<table>
  <tr>
    <td width="50%"><img src="images/dystopia/dystopia-01.webp" width="440" alt="Dystopia - view 01"></td>
    <td width="50%"><img src="images/dystopia/dystopia-02.webp" width="440" alt="Dystopia - view 02"></td>
  </tr>
  <tr>
    <td width="50%"><img src="images/dystopia/dystopia-03.webp" width="440" alt="Dystopia - view 03"></td>
    <td width="50%"><img src="images/dystopia/dystopia-04.webp" width="440" alt="Dystopia - view 04"></td>
  </tr>
  <tr>
    <td width="50%"><img src="images/dystopia/dystopia-05.webp" width="440" alt="Dystopia - view 05"></td>
    <td width="50%"><img src="images/dystopia/dystopia-06.webp" width="440" alt="Dystopia - view 06"></td>
  </tr>
  <tr>
    <td width="50%"><img src="images/dystopia/dystopia-07.webp" width="440" alt="Dystopia - view 07"></td>
    <td width="50%"><img src="images/dystopia/dystopia-08.webp" width="440" alt="Dystopia - view 08"></td>
  </tr>
  <tr>
    <td width="50%"><img src="images/dystopia/dystopia-09.webp" width="440" alt="Dystopia - view 09"></td>
    <td width="50%"><img src="images/dystopia/dystopia-10.webp" width="440" alt="Dystopia - view 10"></td>
  </tr>
  <tr>
    <td width="50%"><img src="images/dystopia/dystopia-11.webp" width="440" alt="Dystopia - view 11"></td>
    <td width="50%"><img src="images/dystopia/dystopia-12.webp" width="440" alt="Dystopia - view 12"></td>
  </tr>
</table>

## Architecture

```mermaid
flowchart LR
    H[Meta Quest 3] --> A[PC 1 / Utopia]
    A --> V[VR image]
    A -->|OSC UDP / camera pose and presence| B[PC 2 / Dystopia]
    B --> P[Projection]
```

Independent UE instances render locally; the network carries camera transforms rather than video. UE-to-UE communication was confirmed during production on 30 November 2026. Headset-presence blanking was developed in the final stages. The exact final Blueprint configuration, port and message format still require inspection. The guide provides a separate educational reference protocol that can be built from scratch.

## Start here

1. Read the [tutorial](../../docs/technical-procedures/vr-osc-sync.md) and try the small two-scene exercise without downloading the full archives.
2. For the complete environments, download and extract the archives separately onto a local SSD; allow space for extracted projects and UE caches.
3. Verify engine version, plugins and dependencies before opening. Work on a copy.
4. Prepare Quest Link on PC 1, projection on PC 2 and a private Ethernet connection. Match sender IP/port to receiver settings.
5. Test camera alignment, projection activation/blanking, network interruption, frame timing and safe operation.

## Troubleshooting and further development

The tutorial includes step-by-step sender/receiver Blueprints, a reference OSC message schema, headset-presence heartbeat and fail-safe black screen, coordinate mapping, network diagnostics and a [UDP listener](examples/Listen-OscUdp.ps1).

Final project settings, screenshots, measured performance and complete dependency list will be added after verification. No third-party asset licence is granted by the presence of that asset in this project. Author-owned repository code is licensed as described in [Licensing](../../LICENSING.md); artworks and third-party assets are excluded from the blanket licence.

Realised as part of a scholarship from the Polish Minister of Culture and National Heritage.
