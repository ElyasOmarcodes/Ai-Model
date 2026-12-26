"""BunyanCode 3D blocks: the mark and the eight services as solid pieces standing on one foundation.
Everything is modelled here by code and rendered with Blender Cycles (pip install bpy shapely).
python blocks.py OUT_DIR [size] [samples] [scene ...]   -> OUT_DIR/<scene>.png with a transparent ground"""
import json, math, pathlib, sys
import bpy

HERE = pathlib.Path(__file__).resolve().parent
GEOM = json.loads((HERE / "geom.json").read_text())["P"]
HEX = dict(green="#009458", navy="#013543", mint="#0FE8B3", teal="#0A5B6B", white="#F1F6F4", paper="#D3DEDA", deep="#01222C")
MAT = {}


def linear(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in v] + [1]


def material(name):
    if name not in MAT:
        m = bpy.data.materials.new(name)
        p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        p.inputs["Base Color"].default_value = linear(HEX[name]); p.inputs["Roughness"].default_value = .5
        p.inputs["Specular IOR Level"].default_value = .16
        MAT[name] = m
    return MAT[name]


# ---- shapes -----------------------------------------------------------------------------------------------
def solid(rings, depth, at=(0, 0, 0), turn=(0, 0, 0), mat="navy", soft=.022):
    """a flat shape (outer ring and holes) made `depth` thick, with softened edges. It lies on the ground plane; `at` is the middle of its underside"""
    c = bpy.data.curves.new("s", "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"
    c.extrude = depth / 2 - soft; c.bevel_depth = soft; c.bevel_resolution = 3; c.offset = -soft
    for ring in rings:
        s = c.splines.new("POLY"); s.points.add(len(ring) - 1); s.use_cyclic_u = True
        for p, (x, y) in zip(s.points, ring): p.co = (x, y, 0, 1)
    c.materials.append(material(mat)); o = bpy.data.objects.new("s", c); bpy.context.collection.objects.link(o)
    o.rotation_euler = turn
    lift = o.rotation_euler.to_matrix() @ __import__("mathutils").Vector((0, 0, depth / 2))
    o.location = [a + b for a, b in zip(at, lift)]
    return o


def cham(w, h, c=None, x=0, y=0):
    """the rectangle with cut corners: the shape of the brand"""
    c = min(w, h) * .16 if c is None else c; a, b = w / 2, h / 2
    return [(x + p, y + q) for p, q in ((-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c))]


def disc(r, x=0, y=0, n=48, a0=0, a1=360):
    full = a1 - a0 >= 360
    return [(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / (n if full else n - 1))), y + r * math.sin(math.radians(a0 + (a1 - a0) * i / (n if full else n - 1)))) for i in range(n)]


UP = (math.pi / 2, 0, 0)                     # stands and looks towards the reader


def face(rings, depth, x, y, z, mat, soft=.02):
    """a standing shape: ring coordinates are x and height; y is its front side"""
    return solid(rings, depth, (x, y + depth, z), UP, mat, soft)


def bar(w, h, d, x, y, z, mat, c=None, soft=.02):
    """standing block with cut corners; x, z = its lower middle, y = its front"""
    return face([cham(w, h, c, 0, h / 2)], d, x, y, z, mat, soft)


def slab(w, l, h, x, y, z, mat, c=None, soft=.022):
    """lying block with cut corners; z = its underside"""
    return solid([cham(w, l, c)], h, (x, y, z), (0, 0, 0), mat, soft)


def tube(points, r, mat, res=12):
    c = bpy.data.curves.new("t", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 8; c.use_fill_caps = True
    s = c.splines.new("POLY"); s.points.add(len(points) - 1)
    for p, q in zip(s.points, points): p.co = (*q, 1)
    c.materials.append(material(mat)); o = bpy.data.objects.new("t", c); bpy.context.collection.objects.link(o); s.use_smooth = True
    return o


# ---- the parts of the brand -------------------------------------------------------------------------------
def mark(h, x, y, z, depth=.5, look="color"):
    """the logo itself, solid. y = its front, z = its foot. look: color, ondark or white, as in logo/"""
    k = h / 964; f = lambda ps: [((a - 627.5) * k, (1109 - b) * k) for a, b in ps]
    white = look == "white"
    col = {"face-top": "green", "face-left": "teal" if look == "ondark" else "navy", "face-bottom": "mint"}
    for n, m in col.items(): face([f(GEOM[n])], depth, x, y, z, "white" if white else m, .016 * h / 3)
    back = [(417, 364), (820, 364), (820, 467), (545, 467), (780, 642), (545, 812), (820, 812), (820, 913), (417, 913)]
    face([f(back)], depth * .72, x, y + depth * .28, z, "green" if white else "white", .01)
    for n in ("code-lt", "code-slash", "code-gt"):
        face([f(GEOM[n])], depth * .16, x, y + depth * .14, z, "white" if white else "navy" if n == "code-lt" else "green", .006)


def foundation(n=4, m=4, step=1.0, lights=((0, 1, "mint"),), base="navy", thick=.34):
    """the ground every scene stands on: tightly joined blocks. Its upper side is z = 0"""
    for i in range(n):
        for j in range(m):
            mat = next((c for a, b, c in lights if (a, b) == (i, j)), base)
            slab(step * .965, step * .965, thick, (i - (n - 1) / 2) * step, (j - (m - 1) / 2) * step, -thick, mat, step * .13, .03)


# ---- scenes -----------------------------------------------------------------------------------------------
def s_mark():
    foundation(4, 3, lights=((0, 0, "mint"), (3, 1, "green")))
    mark(3.5, 0, -.35, 0, .85)


def s_markdark():
    foundation(4, 3, lights=((0, 0, "mint"), (3, 1, "green")), base="teal")
    mark(3.5, 0, -.35, 0, .85, "ondark")


def podium(look, a, b, base="navy"):
    foundation(6, 5, lights=((0, 0, "mint"), (5, 2, "mint"), (1, 4, "white")), base=base)
    slab(4.6, 3.2, .42, .2, .35, 0, a, .3); slab(3.7, 2.4, .42, .2, .45, .42, b, .26)
    mark(3.9, .2, .1, .84, .95, look)
    for x, y, z, m in ((-2.45, -1.95, 0, "white" if look == "white" else "green"), (-1.35, -2.0, 0, "mint"), (2.45, -1.6, 0, "white")): slab(.94, .9, .5, x, y, z, m, .13)
    slab(.94, .9, .5, -2.45, -1.95, .5, "mint" if look == "white" else "white", .13)


def s_launch(): podium("white", "teal", "mint")
def s_launchcolor(): podium("color", "teal", "white")


def s_software():
    foundation(4, 4, lights=((3, 0, "mint"),), base="teal")
    slab(3.1, 3.1, .5, 0, 0, 0, "mint", .4)
    for i in range(3):
        for j in range(3): slab(.32, .32, .3, -.95 + i * .95, -.95 + j * .95, .5, "navy", .06)
    slab(3.1, 3.1, .5, 0, 0, .8, "white", .4)
    for i in range(3):
        for j in range(3): slab(.32, .32, .3, -.95 + i * .95, -.95 + j * .95, 1.3, "navy", .06)
    slab(3.1, 3.1, .56, 0, 0, 1.6, "green", .4)
    k = 1 / 118                                                              # </> of the logo, on the upper block
    for n, m in (("code-lt", "white"), ("code-slash", "mint"), ("code-gt", "white")):
        solid([[((a - 576.5) * k, (642 - b) * k) for a, b in GEOM[n]]], .26, (0, 0, 2.16), (0, 0, 0), m, .02)


def s_web():
    foundation(4, 4, lights=((0, 0, "mint"), (3, 2, "green")))
    bar(3.7, 2.9, .42, 0, .3, 0, "navy", .26); bar(3.42, 2.16, .06, 0, .25, .14, "white", .16)
    for i, m in enumerate(("green", "mint", "white")): face([disc(.085)], .07, -1.5 + i * .27, .24, 2.61, m)
    bar(2.2, .2, .06, .55, .25, 2.51, "teal", .06)
    bar(1.72, 1.02, .3, -.72, .02, 1.12, "green", .15); bar(1.2, .17, .1, 1.0, .18, 1.86, "navy", .05); bar(1.2, .17, .1, 1.0, .18, 1.57, "paper", .05); bar(.82, .28, .2, .81, .08, 1.14, "mint", .08)
    for i, m in enumerate(("paper", "teal", "paper")): bar(.98, .66, .16, -1.09 + i * 1.09, .14, .28, m, .1)
    arrow = [(0, 0), (0, -1.05), (.25, -.82), (.42, -1.2), (.62, -1.11), (.45, -.74), (.78, -.72)]
    face([arrow], .26, .95, -.9, 1.32, "white", .025)


def s_mobile():
    foundation(4, 4, lights=((3, 1, "mint"), (0, 3, "green")))
    bar(2.15, 4.0, .42, 0, .2, 0, "navy", .3); bar(1.9, 3.72, .06, 0, .15, .14, "white", .22)
    bar(.62, .13, .06, 0, .1, 3.6, "navy", .05)
    bar(1.6, .82, .26, 0, -.05, 2.6, "green", .13)
    for i, m in enumerate(("mint", "teal", "teal", "paper", "paper", "green")):
        bar(.72, .72, .2, -.44 + (i % 2) * .88, 0, 1.74 - (i // 2) * .8 + .05, m, .11)
    bar(.92, .92, .4, 1.62, -.7, 0, "mint", .14); bar(.92, .92, .4, 1.62, -.7, .92, "white", .14)
    plus = [(-.09, -.27), (.09, -.27), (.09, -.09), (.27, -.09), (.27, .09), (.09, .09), (.09, .27), (-.09, .27), (-.09, .09), (-.27, .09), (-.27, -.09), (-.09, -.09)]
    face([plus], .08, 1.62, -.78, 1.38, "green")


def s_network():
    foundation(5, 5, .84, lights=((2, 0, "white"), (4, 4, "mint")))
    slab(1.45, 1.45, .5, 0, 0, 0, "teal", .2); slab(1.45, 1.45, .5, 0, 0, .54, "white", .2); slab(1.45, 1.45, .5, 0, 0, 1.08, "mint", .2)
    for z, m in ((0, "mint"), (.54, "green"), (1.08, "navy")):
        for i in range(3): face([disc(.06)], .05, -.42 + i * .22, -.765, z + .25, m, .008)
    for x, y, m, h in ((-1.62, -1.62, "mint", .62), (1.62, -1.62, "white", .62), (-1.62, 1.62, "white", .9), (1.62, 1.62, "mint", .9)):
        slab(.8, .8, h, x, y, 0, m, .13); slab(.46, .46, .14, x, y, h, "navy", .08)
        tube([(x, y * .75, .15), (x, y * .28, .15), (x * .85, y * .13, .15), (x * .3, y * .13, .15)], .075, "mint" if m == "white" else "white")
    tube([(0, 0, 1.5), (0, 0, 2.35)], .06, "white")
    for r in (.36, .66): tube([(math.cos(math.radians(a)) * r, 0, 2.3 + math.sin(math.radians(a)) * r) for a in range(28, 153, 4)], .062, "mint" if r < .5 else "white")
    face([disc(.13)], .2, 0, -.1, 2.3, "white")


def shield(w, h):
    return [(-w / 2, h * .84), (0, h), (w / 2, h * .84), (w / 2, h * .42), (w * .3, h * .17), (0, 0), (-w * .3, h * .17), (-w / 2, h * .42)]


def s_security():
    foundation(4, 4, lights=((0, 1, "mint"), (3, 3, "green")), base="teal")
    slab(2.5, 1.5, .38, 0, .1, 0, "mint", .24)
    face([shield(2.9, 3.5)], .55, 0, -.1, .34, "white", .03); face([shield(2.34, 2.84)], .16, 0, -.2, .67, "green", .025)
    face([[(-.72, 1.42), (-.44, 1.7), (-.12, 1.38), (.5, 2.02), (.78, 1.74), (-.12, .82)]], .24, 0, -.4, .67, "white", .02)
    for x, m in ((-1.55, "green"), (1.55, "white")): slab(.86, .86, .55, x, -1.5, 0, m, .13)


def s_ai():
    foundation(4, 4, lights=((0, 3, "green"),))
    for i in range(5):
        t = -1.0 + i * .5
        for x, y, w, l in ((t, 0, .2, 3.86), (0, t, 3.86, .2)): slab(w, l, .16, x, y, .1, "mint", .05, .012)
    slab(3.0, 3.0, .5, 0, 0, 0, "teal", .36); slab(2.3, 2.3, .34, 0, 0, .5, "white", .28); slab(1.72, 1.72, .5, 0, 0, .84, "green", .22)
    solid([[(-.72, -.42), (-.5, -.42), (-.43, -.22), (-.05, -.22), (.02, -.42), (.24, -.42), (-.12, .46), (-.36, .46)], [(-.36, -.03), (-.24, .28), (-.12, -.03)]], .16, (0, 0, 1.34), (0, 0, 0), "white", .012)
    solid([cham(.21, .88, .04, .5, .02)], .16, (0, 0, 1.34), (0, 0, 0), "white", .012)


def cloud_shape(k=1):
    """a cloud with the cut corners of the brand"""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    one = unary_union([Polygon(cham(w, h, c, x, y)) for w, h, c, x, y in ((3.3, 1.0, .3, 0, .5), (1.75, 1.75, .5, .3, .98), (1.15, 1.15, .34, -.85, .85))])
    return [(x * k, y * k) for x, y in one.exterior.coords[:-1]]


def s_cloud():
    foundation(4, 4, lights=((3, 0, "mint"), (0, 2, "green")))
    for i, m in enumerate(("teal", "white", "teal")):
        slab(2.9, 1.9, .44, 0, .15, i * .5, m, .2)
        for j in range(3): face([disc(.065)], .05, -1.05 + j * .24, -.83, i * .5 + .22, ("mint", "green", "mint")[i], .008)
        bar(1.1, .1, .05, .65, -.83, i * .5 + .17, "navy" if i != 1 else "paper", .03, .008)
    for x in (-.8, 0, .8): tube([(x, .15, 1.4), (x, .15, 2.1)], .09, "mint")
    face([cloud_shape(1.02)], .95, .02, -.3, 1.98, "white", .05)
    face([[(-.17, 0), (.17, 0), (.17, .42), (.42, .42), (0, .9), (-.42, .42), (-.17, .42)]], .14, .1, -.42, 2.36, "green", .015)


def s_support():
    foundation(4, 4, lights=((0, 0, "mint"), (3, 3, "white")))
    slab(2.7, 1.3, .36, 0, .45, 0, "teal", .22)
    y = .45; R = 1.18; z0 = .86
    tube([(math.cos(math.radians(a)) * R, y, z0 + .55 + math.sin(math.radians(a)) * R * 1.05) for a in range(0, 181, 5)], .15, "white")
    for s in (-1, 1):
        o = solid([cham(1.15, 1.35, .22)], .5, (s * 1.0, y, z0 + .2), (math.pi / 2, 0, math.pi / 2 * s), "navy", .04)
        solid([cham(.92, 1.1, .18)], .26, (s * .76, y, z0 + .2), (math.pi / 2, 0, math.pi / 2 * s), "mint", .04)
    tube([(-1.3, y - .3, z0 - .2), (-1.3, y - .75, z0 - .52), (-1.02, y - 1.0, z0 - .66), (-.55, y - 1.05, z0 - .68)], .065, "mint")
    bub = [(-.72, .3), (-.58, .16), (-.3, .16), (-.38, -.16), (.02, .16), (.72, .16), (.86, .3), (.86, 1.0), (.72, 1.14), (-.58, 1.14), (-.72, 1.0)]
    face([bub], .3, .95, -1.35, .17, "white", .03)
    for i in range(3): face([disc(.095)], .06, .69 + i * .33, -1.4, .82, "navy", .01)


def s_city():
    """all eight services around the logo, on one foundation"""
    global foundation
    step, own = 4.55, foundation
    own(14, 14, 1.0, lights=((0, 0, "mint"), (13, 3, "green"), (4, 0, "white"), (0, 8, "green"), (9, 0, "green"), (0, 4, "white"), (13, 9, "mint"), (13, 0, "white"), (8, 4, "mint"), (4, 9, "green")))
    foundation = lambda *a, **k: None
    try:
        for f, i, j in ((s_cloud, -1, 1), (s_mobile, 0, 1), (s_web, 1, 1), (s_security, -1, 0), (s_support, 1, 0), (s_ai, -1, -1), (s_network, 0, -1), (s_software, 1, -1), (None, 0, 0)):
            had = set(bpy.data.objects)
            if f: f()
            else: slab(4.0, 3.0, .5, 0, .1, 0, "mint", .3); slab(3.3, 2.3, .5, 0, .1, .5, "white", .26); mark(4.4, 0, -.35, 1.0, 1.05)
            e = bpy.data.objects.new("e", None); bpy.context.collection.objects.link(e)
            for o in set(bpy.data.objects) - had - {e}: o.parent = e
            e.location = (i * step + (.45 if f is s_web else 0), j * step, 0)
    finally: foundation = own


SCENES = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
#            turn, tilt, width of the view, height of its middle
VIEW = dict(mark=(24, 70, 6.0, 1.45), markdark=(24, 70, 6.0, 1.45), launch=(28, 66, 8.2, 1.9), launchcolor=(28, 66, 8.2, 1.9), software=(38, 58, 6.5, 1.0), web=(30, 66, 6.4, 1.1), mobile=(30, 66, 6.6, 1.55), network=(38, 58, 6.6, .75),
            security=(28, 66, 6.5, 1.45), ai=(38, 54, 6.4, .45), cloud=(30, 66, 6.6, 1.5), support=(28, 66, 6.4, 1.15), city=(38, 58, 20.5, 1.2))


def studio(name, size, samples):
    turn, tilt, wide, mid = VIEW[name]; sc = bpy.context.scene
    a, t = math.radians(turn), math.radians(tilt); far = 30
    cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = wide * 1.12; co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co)
    co.location = (-math.sin(a) * math.sin(t) * far, -math.cos(a) * math.sin(t) * far, mid + math.cos(t) * far); co.rotation_euler = (t, 0, -a); sc.camera = co
    def area(at, size_, power, to=(0, 0, 1)):
        from mathutils import Vector
        l = bpy.data.lights.new("l", "AREA"); l.size = size_; l.energy = power; o = bpy.data.objects.new("l", l); sc.collection.objects.link(o)
        o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    k = max(1, wide / 8)                                                     # a wide scene has its lamps further away and as bright
    for at, big, power in (((-7, -5, 10), 4.5, 1050), ((8, -7, 5), 7, 230), ((3, 8, 7), 5, 260)): area([c * k for c in at], big * k, power * k * k)
    w = bpy.data.worlds.new("w"); sc.world = w
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.86, .95, .95, 1); bg.inputs[1].default_value = .5
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -.345 * 1)); bpy.context.object.is_shadow_catcher = True
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True; sc.cycles.max_bounces = 6
    sc.render.film_transparent = True; sc.render.resolution_x, sc.render.resolution_y = (size * 3 // 2, size) if name == "city" else (size, size); sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"


def render(name, out, size=1600, samples=96):
    bpy.ops.wm.read_factory_settings(use_empty=True); MAT.clear()
    SCENES[name](); studio(name, size, samples)
    bpy.context.scene.render.filepath = str(pathlib.Path(out).resolve() / f"{name}.png"); bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    a = sys.argv[1:]; out, size, samples = a[0], int(a[1]) if len(a) > 1 else 1600, int(a[2]) if len(a) > 2 else 96
    pathlib.Path(out).mkdir(parents=True, exist_ok=True)
    for n in a[3:] or SCENES: render(n, out, size, samples); print("done", n, flush=True)
