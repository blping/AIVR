# BC CAVE · Web walkthrough v1

Double-click `Start BC CAVE.cmd`, or run `python serve.py` and open `http://127.0.0.1:8765/`. The local server listens only on loopback. The browser requires WebGL 2.

- **Walkthrough** moves to the shared Level 6 viewpoint. Use WASD to move and drag to look. Right-drag, middle-drag, or Shift-drag pans. The wheel moves forward or backward.
- **Section** clips the displayed model and selection pass. Choose the axis, move the slider, and reverse the cut if needed.
- Click visible geometry to highlight the selected element. Use the layer controls to show electrical, cold water, fire protection and other systems. Additional GLBs load on demand.

## Scene package

`web-viewer/scene/scene.json` references 11 Level 6 GLBs and contains the model revision, coordinate convention and shared viewpoints. GLB nodes carry display names and source element IDs scoped to their layer. They use Y-up, right-handed metre coordinates, with a single shared origin. The supplied FBX exports contain more levels, and this build covers Level 6 only.

To rebuild with the original `BC CAVE.zip`, run `python importer/build_scene.py "C:\path\BC CAVE.zip"` with NumPy installed. The included converter is for this FBX bundle. The NWD still requires an authorized Navisworks export or a separately approved Autodesk conversion workflow. The installed Navisworks Freedom can view it as a source reference.

## Unity handoff

In a separate Unity project with Unity glTFast installed, copy `unity-player/Level6SceneLoader.cs` into Assets, add it to an empty scene root and set the manifest URL. On the serving PC the loopback default is suitable for the Editor. For Quest 3, use a reachable approved HTTPS endpoint, configure the Unity Android/OpenXR project and build and test on a physical headset. Assign the XR Origin to `Viewer Root` to reuse the walkthrough coordinates. The source component is an integration starting point. This delivery has no built APK or physical Quest test.
