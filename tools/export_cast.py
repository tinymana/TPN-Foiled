"""Turns Lenny and Hank into light, jointed web models: one mesh per joint and material. The Blender arms have no joints, so this gives them shoulders, elbows and wrists.
   python -I tools/export_cast.py FOILED_Yeti.blend work_dir"""
import bpy, sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blend_common import select, flatten
from mathutils import Matrix, Vector
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
CAST = {'lenny': ('Lenny Leek', -1.32, 1), 'hank': ('Hank Doubt', 1.32, 130)}
num = lambda n: int(n.rsplit('.', 1)[1]) if '.' in n else 0
base = lambda n: n.split('.')[0].strip()
for who, (full, cx, first) in CAST.items():
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src), use_scripts=False); flatten(); S = bpy.context.scene; random.seed(7)
    D = bpy.data.objects; root, head, jaw = (D[f'{full} | {k}'] for k in ('CONTROLS', 'Head', 'Jaw'))
    J = {}
    def joint(n, parent, at, rot=None):
        e = D.new('J_' + n, None); S.collection.objects.link(e); e.parent = parent; e.matrix_world = Matrix.Translation(at) @ (rot.to_matrix().to_4x4() if rot else Matrix()); J[n] = e; bpy.context.view_layer.update(); return e
    C = [o for o in bpy.data.collections[full].all_objects if not o.hide_render]
    body = joint('Body', root, Vector((cx, .05, .55)))
    for s, k in (('L', -1), ('R', 1)):
        a = joint('Shoulder_' + s, body, Vector((cx + k * .42, .02, 1.53))); b = joint('Elbow_' + s, a, Vector((cx + k * .77, -.32, 1.085))); joint('Wrist_' + s, b, Vector((cx + k * .50, -.78, 1.15)))
    heads = [o for o in C if o.type == 'MESH' and o.parent == head]
    eyes = sorted([o for o in heads if base(o.name) == 'Eye'], key=lambda o: o.matrix_world.translation.x)
    for s, e in zip('LR', eyes): joint('Pupil_' + s, head, e.matrix_world.translation, e.matrix_world.to_euler())
    if who == 'hank':
        for s, e in zip('LR', eyes): joint('Brow_' + s, head, e.matrix_world.translation + Vector((0, -.15, .24)), e.matrix_world.to_euler())
        for s, e in zip('LR', eyes): joint('Lid_' + s, head, e.matrix_world.translation, e.matrix_world.to_euler())
    else: joint('Hat', head, Vector((-1.36, 0, 2.52)), head.matrix_world.to_euler())
    bpy.context.view_layer.update()
    mid = lambda o: sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector()) / 8
    def home(o):
        b, n, p = base(o.name), num(o.name), o.parent
        if '| nap' in o.name: return home(p)
        if p == jaw: return jaw
        if p == head:
            s = min('LR', key=lambda s: (J['Pupil_' + s].matrix_world.translation - o.matrix_world.translation).length)
            if b in ('Pupil',) or o.data.materials[0].name == 'Catchlight': return J['Pupil_' + s]
            if b == 'Brow': return J['Brow_' + min('LR', key=lambda s: (J['Pupil_' + s].matrix_world.translation - mid(o)).length)]
            if b == 'Sleepy eyelid': return J['Lid_' + s]
            if b == 'Folded foil': return J['Hat']
            return head
        if b == 'Felt' and first <= n < first + 17 and n != first + 8:
            i = (n - first) % 9; s = 'L' if mid(o).x < cx else 'R'; return J[('Shoulder_', 'Elbow_', 'Elbow_')[i] + s] if i < 3 else J['Wrist_' + s]
        if o.name.startswith('Shag | wrist'): return J['Wrist_' + ('L' if mid(o).x < cx else 'R')]
        return body
    geo = [o for o in C if o.type in ('MESH', 'CURVE', 'FONT')]; to = {o.name: home(o) for o in geo}; kinds = {o.name: 'nap' if '| nap' in o.name else 'fur' if o.name.startswith(('Shag', 'Brow')) else 'foil' if 'foil' in o.name else 'tag' if o.name == 'LEEK' else 'body' for o in geo}
    for o in geo:
        if o.data.users > 1: o.data = o.data.copy()
    select(geo); bpy.ops.object.convert(target='MESH'); geo = list(bpy.context.selected_objects); groups = {}
    for o in geo:
        p = to[o.name]; mw = o.matrix_world.copy(); o.data.transform(p.matrix_world.inverted() @ mw); o.parent = p; o.matrix_parent_inverse = Matrix(); o.matrix_basis = Matrix()
        if kinds[o.name] == 'nap': o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
        groups.setdefault((p.name, o.data.materials[0].name, kinds[o.name]), []).append(o)
    final = []
    for (p, m, kind), obs in groups.items():
        for o in obs:
            for u in list(o.data.uv_layers): o.data.uv_layers.remove(u)
        select(obs)
        if len(obs) > 1: bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active; nm = {root.name: 'Root', head.name: 'Head', jaw.name: 'Jaw'}.get(p, p[2:]); o.name = o.data.name = f"{kind}~{m.replace(' ', '_')}~{nm}"; final.append(o)
    root.name, head.name, jaw.name = 'J_Root', 'J_Head', 'J_Jaw'
    hm = head.matrix_world.copy(); head.parent = body; head.matrix_parent_inverse = Matrix(); head.matrix_world = hm; bpy.context.view_layer.update()
    root.location.x = 0; bpy.context.view_layer.update()
    select([root, head, jaw, *J.values(), *final])
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, who + '_raw.glb'), export_format='GLB', use_selection=True, export_animations=False, export_yup=True, export_texcoords=False, export_materials='EXPORT', export_image_format='NONE')
    print(who, 'parts', len(final), 'faces', sum(len(o.data.polygons) for o in final), flush=True)
    for o in sorted(final, key=lambda o: -len(o.data.polygons)): print('  ', o.name, len(o.data.polygons))
