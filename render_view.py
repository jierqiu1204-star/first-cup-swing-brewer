"""Render a single documented view using Blender. No model saves or online access."""
from pathlib import Path
import bpy
import sys

# name, width, height, swing angle, carafe travel, lid angle, section
VIEWS = {
    '1': ('01_Portrait', 1800, 2040, 0, 0, 0, False),
    '2': ('02_Cistern', 1800, 2040, 0, 0, 54, False),
    '3': ('03_Refill', 1800, 2040, 90, 0, 0, False),
    '4': ('04_Section', 2100, 1680, 0, 0, 0, True),
    '5': ('05_Underside', 2040, 1632, 90, 260, 0, False),
}

def one(key, preview):
    root = Path(__file__).resolve().parent
    name, width, height, swing, pull, lid, section = VIEWS[key]
    output = root / ('drafts' if preview else 'replay') / (name + '.png')
    if output.exists():
        raise FileExistsError('Move the previous render out of the way first: ' + str(output))
    output.parent.mkdir(exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(root / 'GT_23274.blend'), load_ui=False, use_scripts=False)
    scene = bpy.context.scene
    control = scene.objects['Control']
    inspection = scene.objects['Inspection']
    control['setting'] = float(swing)
    control['serve'] = float(pull)
    control['lid'] = float(lid)
    inspection['section'] = section
    control.update_tag()
    inspection.update_tag()
    scene.camera = next(o for o in scene.objects if o.type == 'CAMERA' and o.name.startswith('0' + key))
    # In the service view park the jug and remove it from the camera's line of sight.
    if key == '5':
        for collection in scene.collection.children:
            if collection.name[:2] in ('09', '10'):
                collection.hide_render = True
    bpy.context.view_layer.update()
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 25 if preview else 100
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 1
    scene.cycles.device = 'CPU'
    if preview:
        scene.cycles.samples = 5
        scene.cycles.use_adaptive_sampling = False
    scene.render.filepath = str(output)
    print('RENDER', name, width, height, scene.render.resolution_percentage, 'percent',
          scene.cycles.samples, 'samples', swing, pull, lid, section, flush=True)
    if bpy.ops.render.render(write_still=True) != {'FINISHED'} or not output.is_file():
        raise RuntimeError('No image produced')
    print('SAVED', name + '.png', output.stat().st_size, 'bytes', flush=True)

if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if len(args) not in (1, 2) or args[0] not in VIEWS or args[1:] not in ([], ['draft']):
        raise SystemExit('usage: -- 1|2|3|4|5 [draft]')
    one(args[0], bool(args[1:]))
