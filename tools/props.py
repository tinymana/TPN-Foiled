"""Things the bunker needs that weren't in the Blender scene: the locked door, filing cabinets, CLASSIFIED boxes, clocks, a shelf of beans, a homemade dish and the phone.
They go where the original cameras barely look, so the two-shot stays as it was designed. Only the phone is in plain sight."""
import bpy, math
from mathutils import Vector, Euler
M = lambda n: bpy.data.materials[n]
def put(o, mat, name, bev=.012):
    o.name = name; o.data.materials.clear(); o.data.materials.append(M(mat))
    if bev:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 2
    return o
def box(x, y, z, sx, sy, sz, mat, rz=0, name='PROP', bev=.012):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z), rotation=(0, 0, rz)); o = bpy.context.object; o.scale = (sx, sy, sz); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); return put(o, mat, name, bev)
def cyl(x, y, z, r, h, mat, rot=(0, 0, 0), name='PROP', n=28, bev=.006): bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=(x, y, z), rotation=rot, vertices=n); o = bpy.context.object; bpy.ops.object.shade_smooth_by_angle(angle=.7); return put(o, mat, name, bev)
def text(s, x, y, z, size, mat, rot, name='PROP'):
    bpy.ops.object.text_add(location=(x, y, z), rotation=rot); o = bpy.context.object; o.data.body = s; o.data.size = size; o.data.align_x = 'CENTER'; o.data.align_y = 'CENTER'; o.data.extrude = .003; o.data.font = next(a.data.font for a in bpy.data.objects if a.type == 'FONT' and a.name.startswith('ON AIR')); return put(o, mat, name, 0)
def build():
    # --- left wall (x = -4.92): the door nobody talks about
    W = -4.9; face = (math.pi / 2, 0, math.pi / 2)
    box(W, -.15, 1.22, .10, 1.36, 2.44, 'Gunmetal', bev=.03); box(W + .06, -.15, 1.2, .08, 1.16, 2.26, 'Nickel', bev=.04)
    for z in (.45, 1.2, 1.95): box(W + .11, -.15, z, .03, 1.02, .07, 'Gunmetal')
    for y in (-.64, .34):
        for z in (.2, .75, 1.6, 2.2): cyl(W + .115, y, z, .032, .04, 'Aged brass', (0, math.pi / 2, 0))
    bpy.ops.mesh.primitive_torus_add(major_radius=.17, minor_radius=.022, location=(W + .2, -.15, 1.28), rotation=(0, math.pi / 2, 0)); put(bpy.context.object, 'Pushpin', 'PROP', 0); cyl(W + .15, -.15, 1.28, .035, .14, 'Nickel', (0, math.pi / 2, 0))
    for a in range(3): box(W + .2, -.15, 1.28, .02, .33, .026, 'Pushpin').rotation_euler = (a * math.pi / 3, 0, 0)
    for k, z in enumerate((.95, 1.62, 1.78)): box(W + .13, .36, z, .05, .13, .13, 'Aged brass', bev=.02); bpy.ops.mesh.primitive_torus_add(major_radius=.045, minor_radius=.011, location=(W + .13, .36, z + .08), rotation=(0, math.pi / 2, 0)); put(bpy.context.object, 'Nickel', 'PROP', 0)
    box(W + .12, -.15, 1.86, .02, .72, .3, 'Manila'); text('DO NOT\nOPEN', W + .135, -.15, 1.86, .12, 'Pushpin', face)
    cyl(W + .12, -.15, 2.62, .07, .16, 'Signal', name='PROP_DOORLAMP')
    # clocks above the door side
    for i, (lab, h, m) in enumerate((('HERE', 2.6, 37), ('NEPAL', 4.4, 22), ('THE MOON', 11.1, 5))):
        y = -1.95 + i * .0; y = 1.0 + i * .62; z = 3.05
        cyl(W + .03, y, z, .24, .07, 'Rubber', (0, math.pi / 2, 0)); cyl(W + .05, y, z, .205, .07, 'Porcelain', (0, math.pi / 2, 0)); text(lab, W + .03, y, z - .36, .1, 'Manila', face)
        for L, w, a in ((.11, .022, h / 12), (.16, .014, m / 60)): t = a * 2 * math.pi; o = box(W + .095, y + math.sin(t) * L / 2, z + math.cos(t) * L / 2, .008, w, L, 'Rubber', bev=0); o.rotation_euler = (-t, 0, 0)
        for k in range(12): t = k * math.pi / 6; cyl(W + .09, y + math.sin(t) * .175, z + math.cos(t) * .175, .009, .01, 'Rubber', (0, math.pi / 2, 0), n=8, bev=0)
    # filing cabinets and boxes in the left corner
    for i, y in enumerate((1.02, 1.66)):
        box(-4.48, y, .8, .66, .58, 1.6, 'Field jacket', bev=.02)
        for d in range(4): box(-4.14, y, .22 + d * .385, .03, .5, .34, 'Field jacket', bev=.012); box(-4.11, y, .28 + d * .385, .03, .2, .03, 'Nickel'); box(-4.118, y, .17 + d * .385, .012, .16, .07, 'Manila', bev=0)
    box(-4.5, 1.02, 1.79, .52, .5, .36, 'Manila', .12); text('CLASSIFIED', -4.228, 1.03, 1.8, .085, 'Pushpin', (math.pi / 2, 0, math.pi / 2 + .12))
    def crate(x, y, z, sx, sy, sz, rz, t, size=.1):
        box(x, y, z, sx, sy, sz, 'Manila', rz, bev=.01); box(x, y, z + sz / 2, sx * 1.02, sy * .14, .01, 'Oatmeal', rz, bev=0); d = Vector((0, -sy / 2 - .006, 0)); d.rotate(Euler((0, 0, rz))); text(t, x + d.x, y + d.y, z, size, 'Pushpin', (math.pi / 2, 0, rz))
        e = Vector((sx / 2 + .006, 0, 0)); e.rotate(Euler((0, 0, rz))); text(t, x + e.x, y + e.y, z, size * .9, 'Pushpin', (math.pi / 2, 0, rz + math.pi / 2))
    crate(-4.35, -1.35, .3, .7, .6, .6, .2, 'CLASSIFIED'); crate(-4.42, -1.3, .82, .56, .5, .42, -.12, 'VERY\nCLASSIFIED', .085); crate(-3.95, -2.05, .24, .6, .52, .48, .5, 'FOIL', .13)
    # --- right wall (x = 4.92): food for the end of the world, and a homemade dish
    X = 4.66; back = (math.pi / 2, 0, -math.pi / 2)
    for z in (.5, 1.1, 1.7, 2.3): box(X, .35, z, .46, 2.2, .04, 'Walnut')
    for y in (-.72, 1.42): box(X + .18, y, 1.2, .05, .05, 2.4, 'Gunmetal'); box(X - .2, y, 1.2, .05, .05, 2.4, 'Gunmetal')
    cans = ['Pushpin', 'Field jacket', 'Tobacco cord', 'Nickel', 'Petrol fleece', 'Pushpin', 'Manila']
    for s, z in enumerate((.52, 1.12, 1.72)):
        for k in range(8):
            y = -.55 + k * .262; h = .2 + .05 * ((k * 3 + s) % 2); cyl(X - .06, y, z + h / 2 + .005, .092, h, 'Nickel'); cyl(X - .06, y, z + h / 2 + .005, .095, h * .74, cans[(k * 5 + s * 2) % 7], bev=0)
            if (k + s) % 3 == 0: cyl(X - .06, y, z + h + .105, .09, .19, cans[(k + s) % 7], bev=.006)
    text('BEANS', X - .237, .35, 1.7, .05, 'Manila', back); box(X - .24, .35, 1.1, .015, .7, .1, 'Manila', bev=0); text('BEANS (EMERGENCY)', X - .252, .35, 1.1, .055, 'Pushpin', back)
    for k in range(3): cyl(X, -.4 + k * .5, 2.5, .13, .34, 'Porcelain')
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.62, location=(3.95, -1.6, 1.25), segments=40, ring_count=20); d = bpy.context.object; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.bisect(plane_co=(3.95, -1.6, 1.0), plane_no=(0, 0, 1), clear_outer=True); bpy.ops.object.mode_set(mode='OBJECT')
    so = d.modifiers.new('s', 'SOLIDIFY'); so.thickness = .02; bpy.ops.object.shade_smooth(); d.rotation_euler = (.75, 0, -.9); put(d, 'Kitchen foil', 'PROP', 0); cyl(4.0, -1.55, .4, .035, .9, 'Nickel'); cyl(4.0, -1.55, .03, .28, .05, 'Gunmetal')
    crate(4.45, -2.2, .22, .6, .5, .44, -.3, 'CLASSIFIED', .085)
    # --- the phone: the body is part of the room, the handset moves by itself when it rings
    px, py, pz = 0.0, -.56, 1.05
    box(px, py, pz + .035, .5, .36, .05, 'Manila', .05); box(px, py, pz + .085, .46, .34, .05, 'Tobacco cord', -.04)                       # two old phone books under it
    bpy.ops.mesh.primitive_cube_add(size=1, location=(px, py, pz + .2)); b = bpy.context.object; b.scale = (.36, .28, .17); bpy.ops.object.transform_apply(location=False, scale=True, rotation=False)
    for v in b.data.vertices:
        if v.co.z > 0: v.co.x *= .72; v.co.y = v.co.y * .55 + .03
    put(b, 'Pushpin', 'PHONE_BODY', .025); rot = (math.radians(52), 0, 0); cyl(px, py - .1, pz + .205, .085, .02, 'Porcelain', rot, 'PHONE_BODY'); cyl(px, py - .112, pz + .214, .032, .025, 'Pushpin', rot, 'PHONE_BODY')
    for k in range(10): t = math.radians(40 + k * 28); v = Vector((math.cos(t) * .06, math.sin(t) * .06, .012)); v.rotate(Euler(rot)); cyl(px + v.x, py - .1 + v.y, pz + .205 + v.z, .0115, .006, 'Rubber', rot, 'PHONE_BODY', 12, 0)
    for s in (-1, 1): box(px + s * .1, py + .03, pz + .3, .035, .09, .04, 'Pushpin', name='PHONE_BODY')
    h = cyl(px, py + .03, pz + .355, .026, .36, 'Pushpin', (0, math.pi / 2, 0), 'PHONE_HAND')
    for s in (-1, 1): cyl(px + s * .175, py + .03, pz + .325, .06, .075, 'Pushpin', (0, 0, 0), 'PHONE_HAND', bev=.018)
    # a little work light on each side wall, so the corners read on the security camera
    for x, c, e in ((-3.6, (1, .62, .32), 70), (3.7, (.55, .8, 1), 55)):
        l = bpy.data.lights.new('corner', 'AREA'); l.energy = e; l.color = c; l.size = .6; o = bpy.data.objects.new('corner', l); bpy.context.scene.collection.objects.link(o); o.location = (x, -.6, 3.7); o.rotation_euler = (Vector((x * 1.35, 0, 1.3)) - o.location).to_track_quat('-Z', 'Y').to_euler()
