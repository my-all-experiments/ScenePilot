# ScenePilot

Create a short camera move around a stationary subject in Blender. Choose where the subject appears in the frame and decide whether to cut into the shot on the timeline.

## First shot in the default scene

1. Choose **Code > Download ZIP** on GitHub and extract the archive.
2. In Blender, open **scenepilot.py** in the Scripting workspace Text Editor and click **Run Script** once per session. For persistent installation, install the single Python file as a legacy add-on and enable ScenePilot.
3. Return to Layout. Keep the default camera and select the cube in Object Mode. Move to frame 10.
4. Choose **Object > ScenePilot: Create Shot** in the 3D Viewport. Select **Truck**, **25%**, **48** frame intervals and **Left third**. Enable **Cut to shot and back**.
5. Press **Numpad 0** to see the camera view. Scrub frames 10 through 58. The new camera moves sideways while keeping the cube origin on the left third. At frame 59 Blender switches back to the original camera.

## Controls

| Move | Positive travel | Negative travel |
| --- | --- | --- |
| Dolly | Approach | Pull away |
| Truck | Camera right | Camera left |
| Crane | Rise | Descend |

Travel is a percentage of the starting distance from the scene camera to the selected object origin. Motion eases in and out. The script creates a separate camera with editable location and quaternion keyframes at every frame. It leaves the source camera's animation intact.

With cuts off, select the new ScenePilot camera in the Outliner and use **Ctrl + Numpad 0** to make it active. With cuts on, the tool adds a camera marker at the start and a return marker one frame after the move when the timeline allows. It rejects overlapping camera cuts and preserves an existing cut on the return frame. Use **Undo** to remove a shot immediately after creation.

## Limits

Use a perspective scene camera and an active target in a visible collection. The tool samples both positions at the playhead. It aims at the target origin, ignoring the source camera's tilt, roll and lens shifts. It does not follow a moving subject, measure object extents or avoid obstacles. For an offset aim point, select an Empty. Keep the camera off the target's vertical axis. Rebuild the move after changing render aspect ratio.

## Verification

From this directory with Blender on your PATH, run:

    blender --background --factory-startup --python-exit-code 1 --python test_scenepilot.py

Tested on Blender 3.6.0, 5.0.1 and 5.2.1 LTS. The tests check 18 combinations of movement, framing and orientation at three frames each, plus camera switching and overlapping cuts. They use the default cube and camera. No external assets or packages are needed.

## Project notes

This initial implementation and its tests were generated with OpenAI Codex. Bug reports are welcome. Include the Blender version, frame range, render dimensions and steps to reproduce.

Licensed under [GNU GPL version 3 or later](LICENSE).
