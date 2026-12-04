import bpy, math, sys
from mathutils import Vector
who, expr, out = sys.argv[-3], sys.argv[-2], sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(name, rgb, rough=0.42, sss=0.0, metal=0.0, coat=0.3):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (1, .4, .25)
        b.inputs["Subsurface Scale"].default_value = 0.05
    return m
def hexc(h): h=h.lstrip('#'); return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))

def sph(loc, scale, m, seg=64):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg//2, location=loc)
    o = bpy.context.object; o.scale = scale; o.data.materials.append(m)
    bpy.ops.object.shade_smooth(); return o
def capsule(loc, r, h, m, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=64, location=loc, rotation=rot)
    o = bpy.context.object; o.data.materials.append(m)
    bv = o.modifiers.new("b", 'BEVEL'); bv.width = r*0.9; bv.segments = 12; bv.limit_method='NONE'
    bpy.ops.object.shade_smooth(); return o
def arc(points, m, depth=0.035):
    cu = bpy.data.curves.new("c", 'CURVE'); cu.dimensions='3D'; cu.bevel_depth=depth; cu.bevel_resolution=6
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(points)-1)
    for bp, p in zip(sp.bezier_points, points):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    cu.use_fill_caps = True
    o = bpy.data.objects.new("c", cu); sc.collection.objects.link(o); o.data.materials.append(m); return o
def rbox(loc, dims, m, rot=(0,0,0), bevel=0.06):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o = bpy.context.object
    o.scale = [d/2 for d in dims]; bpy.ops.object.transform_apply(scale=True)
    bv = o.modifiers.new("b",'BEVEL'); bv.width=bevel; bv.segments=8
    o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o

INK = mat("ink", hexc('#141414'), 0.25, coat=0.8)
WHITE = mat("white", (1,1,1), 0.2)
def eyes(z, y, dx, s=0.13, happy=False):
    for sx in (-1, 1):
        if happy:
            arc([Vector((sx*dx-0.12, y, z-0.02)), Vector((sx*dx, y-0.02, z+0.08)), Vector((sx*dx+0.12, y, z-0.02))], INK, 0.03)
        else:
            sph((sx*dx, y, z), (s*0.8, s*0.5, s), INK)
            sph((sx*dx-0.04, y-0.06, z+0.05), (0.035,0.03,0.035), WHITE)

if who == "boss":
    skin, shirt = mat("skin", hexc('#FFC9A0'), 0.5, sss=0.15), mat("shirt", hexc('#FF4D4D'), 0.55, coat=0.1)
    hair = mat("hair", hexc('#1d1a18'), 0.5)
    gold = mat("gold", hexc('#F2C14E'), 0.2, metal=1.0, coat=0)
    head = sph((0,0,1.55), (0.95,0.88,0.85), skin)
    sph((0,0.12,1.9), (0.9,0.8,0.5), hair)
    for sx in (-1,1): sph((sx*0.86,0.05,1.55), (0.12,0.2,0.32), skin)  # ears
    sph((0,-0.82,1.48), (0.13,0.1,0.11), skin)                    # nose
    for sx in (-1,1):                                              # angry brows
        rbox((sx*0.33,-0.74,1.86), (0.34,0.08,0.09), INK, rot=(0,math.radians(-22*sx),0), bevel=0.035)
    eyes(1.66, -0.76, 0.32, 0.12)
    if expr == "shout":
        mm = mat("mouth", hexc('#8E1B22'), 0.4)
        sph((0,-0.74,1.15), (0.3,0.12,0.2), mm)
        sph((0,-0.8,1.08), (0.15,0.06,0.07), mat("tongue", hexc('#FF7A8A'), 0.5))
    else:
        arc([Vector((-0.2,-0.8,1.18)), Vector((0,-0.83,1.12)), Vector((0.2,-0.8,1.18))], INK, 0.03)
    sweat = mat("sweat", hexc('#4DD4FF'), 0.05, coat=1.0)
    sph((0.82,-0.35,1.88), (0.09,0.07,0.15), sweat)
    capsule((0,0,0.48), 0.62, 0.95, shirt)                         # body
    sph((0,0,0.95), (0.46,0.4,0.15), skin)                         # neck
    # collar + gold chain
    for sx in (-1,1): rbox((sx*0.2,-0.5,0.92), (0.32,0.06,0.22), shirt, rot=(0,math.radians(30*sx),0), bevel=0.03)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.36, minor_radius=0.035, location=(0,-0.18,0.86), rotation=(math.radians(70),0,0))
    ch = bpy.context.object; ch.data.materials.append(gold); bpy.ops.object.shade_smooth()
    # arms; right arm raised with phone
    capsule((-0.72,-0.05,0.45), 0.17, 0.6, shirt, rot=(0,math.radians(15),0))
    sph((-0.8,-0.08,0.13), (0.16,0.16,0.16), skin)
    capsule((0.75,-0.25,0.85), 0.17, 0.6, shirt, rot=(math.radians(-35),math.radians(-30),0))
    sph((0.86,-0.55,1.12), (0.16,0.16,0.16), skin)
    rbox((0.86,-0.64,1.32), (0.3,0.05,0.52), INK, rot=(math.radians(-12),0,math.radians(-10)), bevel=0.05)
else:
    skin = mat("skin", hexc('#FFE0C8'), 0.5, sss=0.15)
    hair = mat("hair", hexc('#2a1a12'), 0.35, coat=0.6)
    blazer = mat("blazer", hexc('#4D6BFF'), 0.5, coat=0.2)
    shirt = mat("shirt", (1,1,1), 0.6)
    book = mat("book", hexc('#FFE14D'), 0.45)
    red = mat("red", hexc('#FF4D4D'), 0.4)
    head = sph((0,0,1.6), (0.82,0.78,0.86), skin)
    sph((0,0.12,1.72), (0.93,0.85,0.96), hair)                     # bob back
    sph((0,-0.3,2.12), (0.78,0.55,0.35), hair)                     # bangs
    for sx in (-1,1): sph((sx*0.78,-0.15,1.22), (0.2,0.32,0.42), hair)  # side bob
    eyes(1.62, -0.72, 0.28, 0.13, happy=(expr=="smile"))
    blush = mat("blush", hexc('#FF9AA8'), 0.7)
    for sx in (-1,1): sph((sx*0.45,-0.66,1.42), (0.12,0.04,0.07), blush)
    if expr == "talk":
        sph((0,-0.74,1.28), (0.12,0.06,0.09), mat("mouth", hexc('#8E1B22'), 0.4))
    else:
        arc([Vector((-0.13,-0.76,1.33)), Vector((0,-0.79,1.26)), Vector((0.13,-0.76,1.33))], INK, 0.025)
    capsule((0,0,0.5), 0.55, 0.95, blazer)
    rbox((0,-0.5,0.62), (0.3,0.12,0.6), shirt, bevel=0.05)          # shirt V
    sph((0,0,0.98), (0.3,0.28,0.12), skin)
    # round glasses (her signature) - thin gold frames
    gold = mat("gold", hexc('#F2C14E'), 0.2, metal=1.0, coat=0)
    for sx in (-1,1):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.018, location=(sx*0.28,-0.8,1.62), rotation=(math.radians(90),0,0))
        g = bpy.context.object; g.data.materials.append(gold); bpy.ops.object.shade_smooth()
    # arms + ledger
    capsule((0.68,-0.05,0.45), 0.15, 0.6, blazer, rot=(0,math.radians(-15),0))
    sph((0.75,-0.1,0.14), (0.14,0.14,0.14), skin)
    capsule((-0.55,-0.4,0.62), 0.15, 0.55, blazer, rot=(math.radians(-60),math.radians(40),0))
    rbox((-0.42,-0.72,0.62), (0.55,0.08,0.7), book, rot=(math.radians(-15),0,math.radians(15)), bevel=0.04)
    sph((-0.25,-0.8,0.62), (0.14,0.14,0.14), skin)
    # pin badge
    sph((0.32,-0.55,0.75), (0.07,0.03,0.07), red)

# studio
bpy.ops.object.light_add(type='AREA', location=(-3,-4,4.5)); L=bpy.context.object; L.data.energy=900; L.data.size=4
L.rotation_euler = (math.radians(50),0,math.radians(-35))
bpy.ops.object.light_add(type='AREA', location=(3.5,-2,2.5)); R=bpy.context.object; R.data.energy=350; R.data.size=2
R.rotation_euler = (math.radians(65),0,math.radians(55))
bpy.ops.object.light_add(type='AREA', location=(0,3,3.5)); K=bpy.context.object; K.data.energy=600; K.data.size=3
K.rotation_euler = (math.radians(-45),0,0)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.95,0.9,0.75,1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
bpy.ops.object.camera_add(location=(0.9,-7.2,1.6), rotation=(math.radians(88),0,math.radians(7)))
cam = bpy.context.object; sc.camera = cam; cam.data.lens = 70
sc.render.film_transparent = True
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=48; sc.cycles.use_denoising=True
sc.render.resolution_x = sc.render.resolution_y = 900
sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -1.1
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
