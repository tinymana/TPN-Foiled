"""Turns the bunker into a web set with its Cycles light baked in. Two pieces, so the desk and wall behind the hosts get the sharper light map.
   pip install bpy    then:   python -I tools/export_set.py FOILED_Yeti.blend work_dir [texture size] [samples] [look]
   "look" only renders test pictures of the added props."""
import bpy, sys, os, time, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blend_common import select, flatten
import props
src, out = sys.argv[1], sys.argv[2]; SIZE = int(sys.argv[3]) if len(sys.argv) > 3 else 3072; SPP = int(sys.argv[4]) if len(sys.argv) > 4 else 64; LOOK = 'look' in sys.argv
os.makedirs(out, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src), use_scripts=False); S = bpy.context.scene
props.build(); cast = {o for c in bpy.data.collections if c.name in ('Lenny Leek', 'Hank Doubt') for o in c.all_objects}
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.use_denoising = True
def camera(n, loc, rot, lens):
    c = bpy.data.cameras.new(n); c.lens = lens; o = bpy.data.objects.new(n, c); S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o
if LOOK:
    S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 960, 540, 100; S.cycles.samples = 24; S.render.image_settings.file_format = 'JPEG'
    for o in cast: o.hide_render = 'nap' in o.name or 'Shag' in o.name or o.hide_render
    shots = [('a', bpy.data.objects['05 | Surveillance']), ('b', camera('R', (-4, -4, 4.09), (1.141, 0, -.785), 26)), ('c', bpy.data.objects['01 | Two shot'])]
    for n, c in shots: S.camera = c; S.render.filepath = f'{out}/look_{n}.jpg'; bpy.ops.render.render(write_still=True)
    sys.exit()
# what the shiny things reflect: one photo of the room, taken from between the hosts and the cameras
pano = camera('ENV', (0, -2.6, 2.3), (math.pi / 2, 0, 0), 50); pano.data.type = 'PANO'; pano.data.panorama_type = 'EQUIRECTANGULAR'
for o in cast: o.hide_render = True
S.camera = pano; S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 512, 256, 100; S.cycles.samples = 96; S.render.image_settings.file_format = 'HDR'; S.render.filepath = os.path.join(out, 'env.hdr'); bpy.ops.render.render(write_still=True)
for o in cast:                                         # they stay for the bake, so their soft shadow is on the desk and the wall. The loose fuzz isn't needed for that
    o.hide_render = '| nap' in o.name
def merge(obs, name):
    for o in obs:
        if o.data.users > 1: o.data = o.data.copy()
    select(obs); bpy.ops.object.convert(target='MESH'); obs = list(bpy.context.selected_objects)
    select(obs); bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); select(obs); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); select(obs)
    if len(obs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = o.data.name = name; return o
mat = lambda o: o.data.materials[0].name if o.data.materials and o.data.materials[0] else ''
geo = [o for o in S.objects if o.type in ('MESH', 'CURVE', 'FONT') and o not in cast and not o.hide_render]
LIVE = {'Original logo': 'LOGO', 'Signal': 'SIGNAL', 'Amber': 'AMBER'}; parts = {}
for o in geo:
    n = o.name.split('.')[0]; m = mat(o); x = o.matrix_world.translation
    d = o.dimensions
    if n == 'PHONE_HAND': k = 'PHONE'
    elif n == 'ON AIR': k = 'ONAIR'
    elif n == 'PROP_DOORLAMP': k = 'DOORLAMP'
    elif m == 'Scope': k = 'SCREEN_' + ('L' if x.x < -1 else 'R' if x.x > 1 else 'C')
    elif m == 'Trace': o.hide_render = True; continue                                   # the page draws live waves
    elif m in LIVE: k = LIVE[m]
    else: k = 'ROOM' if m == 'Concrete' or n == 'PROP' or max(d) > 7.5 else 'SET'
    parts.setdefault(k, []).append(o)
print({k: len(v) for k, v in parts.items()}, flush=True)
P = {k: merge(v, k) for k, v in parts.items()}
for k, o in P.items():
    if k != 'LOGO':
        for l in list(o.data.uv_layers): o.data.uv_layers.remove(l)
S.cycles.samples = SPP; S.cycles.use_adaptive_sampling = False; S.cycles.max_bounces = 5; S.cycles.diffuse_bounces = 3; S.cycles.sample_clamp_indirect = 3; S.render.bake.margin = 8; S.render.bake.use_pass_direct = S.render.bake.use_pass_indirect = S.render.bake.use_pass_color = True
for k in ('SET', 'ROOM'):
    o = P[k]; uv = o.data.uv_layers.new(name='LM'); o.data.uv_layers.active = uv; uv.active_render = True
    select([o]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0008, area_weight=0., scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    n = SIZE if k == 'SET' else SIZE * 2 // 3; img = bpy.data.images.new('BAKE' + k, n, n, float_buffer=True, alpha=False); img.colorspace_settings.name = 'Non-Color'; mine = []
    for m in o.data.materials:
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = img; mine.append((m, t))
        for x in m.node_tree.nodes: x.select = False
        t.select = True; m.node_tree.nodes.active = t
    select([o]); t = time.time(); bpy.ops.object.bake(type='DIFFUSE'); print(k, len(o.data.polygons), 'faces, bake', round(time.time() - t), 's', flush=True)
    a = np.empty(n * n * 4, np.float32); img.pixels.foreach_get(a); np.save(os.path.join(out, k.lower() + '.npy'), a.reshape(n, n, 4)[::-1, :, :3].astype(np.float16))
    for m, t in mine: m.node_tree.nodes.remove(t)
flatten(); select(list(P.values()))
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'set_raw.glb'), export_format='GLB', use_selection=True, export_animations=False, export_yup=True, export_normals=True, export_texcoords=True, export_materials='EXPORT', export_image_format='NONE'); print('done', flush=True)
