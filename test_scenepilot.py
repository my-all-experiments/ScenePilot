# SPDX-License-Identifier: GPL-3.0-or-later
import os
import sys
import bpy
from bpy_extras.object_utils import world_to_camera_view

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scenepilot as sp

sp.register()
ctx = bpy.context
scene = ctx.scene
source = scene.camera
target = ctx.active_object.matrix_world.translation.copy()
start = source.matrix_world.translation.copy()
scene.frame_set(10)
for size in [(1920, 1080), (1080, 1920)]:
    scene.render.resolution_x, scene.render.resolution_y = size
    for move in ('PUSH', 'SLIDE', 'LIFT'):
        for side, x in [('LEFT', 1/3), ('CENTER', .5), ('RIGHT', 2/3)]:
            cam = sp.create(ctx, move, .25, 24, side, False)
            for frame in (10, 22, 34):
                scene.frame_set(frame)
                p = world_to_camera_view(scene, cam, target)
                assert abs(p.x - x) < .0001 and abs(p.y - .5) < .0001, p
                travel = (cam.matrix_world.translation - start).length
                assert abs(travel - (target-start).length * .25 * (frame-10)/24) < .0001
                assert scene.camera == source
            scene.frame_set(10)
assert bpy.ops.object.scenepilot_shot(cut=True, duration=24) == {'FINISHED'}
assert scene.camera != source
count = len(scene.objects)
try:
    sp.create(ctx, 'LIFT', .25, 24, 'CENTER', True)
except ValueError as e:
    assert 'camera cut' in str(e)
else:
    raise AssertionError("Overlapping camera cut accepted")
assert len(scene.objects) == count
scene.frame_set(35)
assert scene.camera == source
sp.unregister()
print("ScenePilot passed", bpy.app.version_string)
