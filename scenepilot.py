# SPDX-License-Identifier: GPL-3.0-or-later
"""Create a camera move from the current view camera toward a selected target."""
import math

import bpy
from mathutils import Vector

bl_info = {
    "name": "ScenePilot",
    "author": "ScenePilot contributors",
    "version": (1, 0, 0),
    "blender": (3, 6, 0),
    "location": "3D Viewport > Object > ScenePilot",
    "category": "Camera",
}


def pose(start, target, t, move, amount):
    """Return camera position for normalized time t, with smooth start and stop."""
    u = t * t * (3 - 2 * t)
    delta = target - start
    right = delta.cross(Vector((0, 0, 1))).normalized()
    if move == "PUSH":
        return start + delta * (u * amount)
    if move == "SLIDE":
        return start + right * (delta.length * u * amount)
    return start + Vector((0, 0, delta.length * u * amount))


def create(context, move, amount, duration, framing, cut):
    scene = context.scene
    source = scene.camera
    subject = context.active_object
    if not source or source.type != "CAMERA" or source.data.type != "PERSP":
        raise ValueError("Set a perspective scene camera first")
    if not subject or subject == source or not subject.select_get():
        raise ValueError("Select a target object other than the scene camera")
    start = source.matrix_world.translation.copy()
    target = subject.matrix_world.translation.copy()
    delta = target - start
    if math.hypot(delta.x, delta.y) < 0.0001:
        raise ValueError("Move the camera sideways away from the target's vertical axis")
    first = scene.frame_current
    last = first + duration
    if last > scene.frame_end:
        raise ValueError("Move the playhead earlier or extend the scene end frame")
    if cut and any(m.camera and first <= m.frame <= last for m in scene.timeline_markers):
        raise ValueError("This range already has a camera cut. Choose a clear range")
    render = scene.render
    aspect = render.resolution_x * render.pixel_aspect_x / (
        render.resolution_y * render.pixel_aspect_y)
    lens = source.data
    horizontal = lens.sensor_fit == "HORIZONTAL" or (
        lens.sensor_fit == "AUTO" and aspect >= 1)
    width = lens.sensor_width if lens.sensor_fit != "VERTICAL" else lens.sensor_height
    if not horizontal:
        width *= aspect
    for frame in range(duration + 1):
        distance = (pose(start, target, frame / duration, move, amount) - target).length
        if not lens.clip_start < distance < lens.clip_end:
            raise ValueError("Target would be clipped. Adjust clipping or distance")

    data = bpy.data.cameras.new("ScenePilot Lens")
    data.sensor_fit = "HORIZONTAL"
    data.sensor_width = 36
    data.lens = lens.lens * 36 / width
    data.clip_start, data.clip_end = lens.clip_start, lens.clip_end
    data.shift_x = {"LEFT": 1/6, "CENTER": 0, "RIGHT": -1/6}[framing]
    data.show_composition_thirds = True
    camera = bpy.data.objects.new("ScenePilot " + move.title(), data)
    context.collection.objects.link(camera)
    camera.rotation_mode = "QUATERNION"
    previous = None
    for i in range(duration + 1):
        position = pose(start, target, i / duration, move, amount)
        rotation = (target - position).to_track_quat("-Z", "Y")
        if previous is not None and previous.dot(rotation) < 0:
            rotation.negate()
        previous = rotation
        camera.location = position
        camera.rotation_quaternion = rotation
        for path in ("location", "rotation_quaternion"):
            camera.keyframe_insert(data_path=path, frame=first + i)
    if cut:
        scene.timeline_markers.new("ScenePilot cut", frame=first).camera = camera
        if last < scene.frame_end and not any(
                m.camera and m.frame == last + 1 for m in scene.timeline_markers):
            scene.timeline_markers.new("ScenePilot return", frame=last + 1).camera = source
        scene.camera = camera
    scene.frame_set(first, subframe=scene.frame_subframe)
    return camera


class SCENEPILOT_OT_shot(bpy.types.Operator):
    bl_idname = "object.scenepilot_shot"
    bl_label = "ScenePilot: Create Shot"
    bl_options = {"REGISTER", "UNDO"}

    move: bpy.props.EnumProperty(name="Move", items=[
        ("PUSH", "Dolly", "Positive moves toward the target"),
        ("SLIDE", "Truck", "Positive moves to camera right"),
        ("LIFT", "Crane", "Positive moves upward")])
    amount: bpy.props.FloatProperty(name="Travel", subtype="PERCENTAGE",
        default=25, min=-80, max=80, description="Percentage of starting distance")
    duration: bpy.props.IntProperty(name="Frame intervals", default=48, min=2, max=600)
    framing: bpy.props.EnumProperty(name="Target position", items=[
        ("CENTER", "Center", ""), ("LEFT", "Left third", ""), ("RIGHT", "Right third", "")])
    cut: bpy.props.BoolProperty(name="Cut to shot and back", default=False)

    @classmethod
    def poll(cls, context):
        return context.mode == "OBJECT"

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self)

    def execute(self, context):
        try:
            create(context, self.move, self.amount / 100, self.duration, self.framing, self.cut)
        except ValueError as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        return {"FINISHED"}


def menu(self, context):
    self.layout.operator(SCENEPILOT_OT_shot.bl_idname)


def register():
    bpy.utils.register_class(SCENEPILOT_OT_shot)
    bpy.types.VIEW3D_MT_object.append(menu)


def unregister():
    bpy.types.VIEW3D_MT_object.remove(menu)
    bpy.utils.unregister_class(SCENEPILOT_OT_shot)


if __name__ == "__main__":
    register()
