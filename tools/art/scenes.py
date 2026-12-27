"""The story locations. usage: python3 scenes.py <scene> <width> <spp> <outdir> [draft]"""
import sys, json, time; sys.path.insert(0, ".")
from props import *
import props, items
import numpy as np
from bpy_extras.object_utils import world_to_camera_view as wcv

class S:
    surf = []; obst = []; hid = []; scale = 1.12
def top(x0, x1, y0, y1, z, w=1., hmax=.5): S.surf.append(dict(k="top", x0=x0, x1=x1, y0=y0, y1=y1, z=z, w=w, hmax=hmax))
def wall(x0, x1, z0, z1, y=0, w=1.): S.surf.append(dict(k="wall", x0=x0, x1=x1, z0=z0, z1=z1, y=y, w=w))
def put(gr, x, y, z, yaw=0, r=None):
    g, rad = gr[0], gr[1]; g.root.location = (x, y, z); g.root.rotation_euler = (g.root.rotation_euler.x, g.root.rotation_euler.y, yaw); S.obst.append((x, y, z, r if r is not None else rad)); return g
def free(x, y, z, r, k=1.): return all(abs(z - oz) > .25 or math.hypot(x - ox, y - oy) > (r + o) * k for ox, oy, oz, o in S.obst)
def fill(x0, x1, y0, y1, z, makers, n, yaw=.6, k=.95):
    for _ in range(n):
        m = R.choice(makers); gr = m(); r = gr[1]
        for t in range(40):
            x, y = u(x0 + r, max(x0 + r, x1 - r)), u(y0 + r * .8, max(y0 + r * .8, y1 - r * .8))
            if free(x, y, z, r, k): put(gr, x, y, z, u(-yaw, yaw)); break
        else:
            for o in gr[0].meshes(): bpy.data.objects.remove(o)
def shelf(x0, x1, y0, y1, z, mat, t=.025): box(x1 - x0, y1 - y0, t, mat, ((x0 + x1) / 2, (y0 + y1) / 2, z - t), .004)
def deco(n): return lambda: vase() if n in props.AVOID else (lambda g: (g, max(g.size.x, g.size.y) * g.scale / 2))(items.build(n))
def bstack(n=3): return lambda: bookstack(n)[:2]
wallmat = lambda t, rx, ry: image(t + ".png", .85, .12, repeat=(rx, ry), age=.35)

def flame(loc, h, r, power=14):
    b = NB("flame"); z = b.n("SeparateXYZ", Vector=b.n("TexCoord").outputs["Generated"]).outputs[2]
    e = b.n("Emission", Color=b.ramp(z, [(0, hx("#ff5a10")), (.35, hx("#ff8a20")), (.8, hx("#ffb040"))]), Strength=power); tr = b.n("BsdfTransparent"); lw = b.n("LayerWeight", Blend=.35)
    k = b.math("MULTIPLY", b.math("POWER", b.math("SUBTRACT", 1., lw.outputs[1]), 1.6), b.ramp(z, [(.0, (.5,)), (.2, (1,)), (1, (.15,))])); mx = b.n("MixShader", Fac=k); b.t.links.new(tr.outputs[0], mx.inputs[1]); b.t.links.new(e.outputs[0], mx.inputs[2]); b.t.links.new(mx.outputs[0], b.out.inputs[0])
    pts = [(loc[0] + .02 * sin(i * 1.3 + loc[0] * 40), loc[1], loc[2] + h * i / 6) for i in range(7)]; o = tube(pts, r, b.m, radii=[.5, 1, .95, .75, .5, .25, .04], bres=8); o.visible_shadow = False; return o

def fireplace(x, y, w=1.5, mz=1.28):
    st = stone("#a39a8a", 2, False); br = brick("#7a3526"); oy = y - .22
    for s in (-1, 1): box(.3, .26, mz - .1, br, (x + s * (w / 2 - .15), y - .13, 0), .006)
    box(w - .6, .26, .32, br, (x, y - .13, mz - .42), .006); box(w - .5, .02, mz, paint("#17110d", .95, .5), (x, y - .035, 0)); box(w, .4, .03, st, (x, y - .3, 0), .008)
    for s in (-1, 1): box(.02, .4, mz, brick("#3a1d16", "#4a4038", rot=(H, 0, H)), (x + s * (w / 2 - .29), y + .08, 0))
    wd = wood("#4a2815", "X", .35, .4); box(w + .3, .36, .06, wd, (x, y - .16, mz), .012); moulding(x - w / 2 - .06, x + w / 2 + .06, y - .26, mz - .09, wd)
    ir = iron(rough=.6)
    for s in (-1, 1): lathe([(0, 0), (.03, 0), (.012, .04), (.016, .16), (.028, .19), (.012, .23), (.022, .27), (0, .29)], brass(), 24, 4, (x + s * .27, y - .12, .03)); box(.014, .35, .014, ir, (x + s * .22, y - .02, .1))
    bk = wood("#3a2418", "X", .95, f=2, worn=.3)
    for i, (dx, dy, z, r, a) in enumerate(((-.0, .02, .14, .045, .05), (.04, -.08, .14, .04, -.1), (.0, -.03, .215, .042, .16), (-.03, .08, .2, .035, -.2))): cyl(r, .52, bk, (x - .26 * cos(a) + dx, y - .06 + dy * .6 - .26 * sin(a), z), (0, H, a), .004)
    for i in range(26): ball(u(.008, .02), glow("#ff4a0c", u(3, 9)), (x + u(-.22, .22), y - .08 + u(-.05, .08), u(.04, .09)), (1, 1, .6), seg=8)
    for i in range(9): flame((x + u(-.2, .2), y - .06 + u(-.04, .06), .16), u(.16, .34), u(.022, .045))
    point((x, y - .16, .3), 14, "#ff7a28", .1); area((x, y - .25, .35), (x, y - 2, .25), .5, 16, "#ff8a3a", .3)
    S.obst.append((x, y - .3, .03, .42))
    top(x - w / 2 - .1, x + w / 2 + .1, y - .31, y - .06, mz + .06, 1.4, .3)

def tree(x, y, h=2.3, seed=5, power=26):
    r = random.Random(seed); root, tips = fir(h, (x, y, .12), False, seed, 1.25, .33)
    box(.34, .34, .16, wood("#5b3b22", "X", .7), (x, y, 0), .01); cols = ["#8d0f16", "#b98a2a", "#c9c6c0", "#1f4a34", "#6a0f14"]
    for i, (p, a, f) in enumerate(tips):
        q = Vector((x, y, .12)) + p
        if q.y > y + .15: continue
        if r.random() < .3: rr = r.uniform(.022, .036); ball(rr, metal(r.choice(cols), .1, .1, dark="#200"+"505"), q + Vector((0, -.012, -.05))); 
        if r.random() < .5: ball(.0085, glow("#ffc27a", power), q + Vector((r.uniform(-.05, .05), -.02, r.uniform(-.03, .03))), seg=10)
    for z in (.5, .95, 1.4, 1.85): point((x + r.uniform(-.2, .2), y - .55 * (1 - z / h) - .12, z), .8, "#ffb468", .08)
    bm = star(5, .1, .045); extrude([bm], .03, gold(), .006, (x, y, h + .2), (H, 0, 0)); S.obst.append((x, y, 0, .3))

def bookcase(x0, x1, y, zs, mat, d=.28, htop=2.5, fillp=.62, cl=None):
    for x in (x0, x1): box(.03, d, htop, wood("#3d2012", "Z", .35, .3), (x, y - d / 2, 0), .004)
    box(x1 - x0, .012, htop, wood("#351b0f", "Z", .5), ((x0 + x1) / 2, y - .006, 0))
    for i, z in enumerate(zs):
        shelf(x0 + .015, x1 - .015, y - d, y - .01, z, mat); hh = (zs[i + 1] if i + 1 < len(zs) else htop) - z - .04; w = x1 - x0; x = x0 + .03
        while x < x1 - .1:
            if R.random() < fillp: b = min(x1 - .02, x + u(.16, .42)); books(x, b, y - d + .03, z, min(.25, hh)); S.obst.append(((x + b) / 2, y - d / 2, z, (b - x) / 2)); x = b + .01
            else:
                g = R.choice(cl or [jar, tin, candle_off, bstack(2), lambda: deco("teapot")(), vase])(); x += g[1]; 
                if x + g[1] < x1 - .02: put(g, x, y - d * .5, z, u(-.4, .4)); x += g[1] + u(.02, .14)
                else: [bpy.data.objects.remove(o) for o in g[0].meshes()]; break
        top(x0 + .05, x1 - .05, y - d + .02, y - .07, z, .55 * w, hh)
def candle_off(): return candle(lit=False)
def vase():
    c = R.choice(("#2d4a5c", "#7a2a1c", "#d8cdb8", "#3a4a38", "#8a6a3a")); r = u(.045, .07); h = u(.14, .24); return Group(lathe([(0, 0), (r * .6, 0), (r, h * .35), (r * .85, h * .62), (r * .35, h * .82), (r * .5, h), (r * .42, h), (r * .28, h * .82), (0, h * .5)], ceramic(c, .15, speckle=.2), 48, 6), name="vase"), r
def stocking(x, y, z, c, c2="#e8dcc0"): blob([(0, 0, .3 - .04 * i, .062, .026, .05) for i in range(6)] + [(-.02 * i, 0, .075 - .006 * i, .055, .028, .05) for i in range(5)], knit(c, f=7), .012, (x, y, z - .36), it=8); lathe([(.05, .28), (.075, .285), (.08, .32), (.076, .36), (.05, .365)], knit(c2, f=7), 32, 4, (x, y, z - .36), s=(1, .5, 1))

# ================================================================ the places
def parlor(day=False):
    w = wood("#5b3018", "X", .35, .4); wz = wood("#4a2614", "Z", .35, .4)
    floor(5.2, 3.6, wood("#6b4023", "X", .3, .5)); box(5.4, .05, 2.9, wallmat("wall_green" if not day else "wall_red", 11, 6), (0, .32 if False else .03, 0), 0)
    for i in range(17): box(.29, .03, .72, wz, (-2.45 + i * .306, -.005, .08), .012); box(.2, .035, .56, wood("#3f2010", "Z", .35, .4), (-2.45 + i * .306, -.008, .16), .012)
    box(5.4, .05, .1, w, (0, -.01, 0), .01); moulding(-2.7, 2.7, 0, .8, w, .08, .05); moulding(-2.7, 2.7, 0, 2.55, w, .14, .1)
    fireplace(0, -.02); mz = 1.34
    garland([(-.92, -.36, mz + .02), (-.6, -.37, mz - .1), (-.3, -.37, mz - .02), (0, -.37, mz - .12), (.3, -.37, mz - .02), (.6, -.37, mz - .1), (.92, -.36, mz + .02)], 74, .36, lights=16, berries=30)
    for i, (x, c) in enumerate(((-.5, "#6a0d13"), (-.24, "#1f3f30"), (.27, "#6a0d13"), (.52, "#d6c8a8"))): stocking(x, -.36, mz - .09, c, "#e8dcc0" if c != "#d6c8a8" else "#6a0d13")
    frame(.86, .5, "vista.png", (0, -.02, 1.72)); put(mantelclock(), 0, -.17, mz)
    for x in (-.66, .7): put(candle(.17, .024, True), x, -.16, mz)
    put(candle(.12, .024, True), -.5, -.2, mz); put(vase(), .42, -.15, mz); put(bookstack(2)[:2], -.3, -.15, mz)
    bookcase(-2.2, -1.05, 0, (.12, .5, .84, 1.17, 1.5, 1.84, 2.16), wood("#4a2614", "X", .35, .4))
    window(.8, 1.45, (1.52, -.0, .95), paint("#d8cfbc", .4), "vista.png", 1.0 if not day else 4.2, crop=(.5, .8, .2, .1)); 
    for s in (-1, 1): curtain(.3, 1.9, (1.52 + s * .56, -.12, .7), cloth("#5a1a1c", weave=700, sheen=1.), 5)
    cyl(.014, 1.6, brass(), (.74, -.13, 2.6), (0, H, 0))
    tree(1.62, -.85, 2.15)
    for (x, y) in ((1.02, -.95), (1.3, -1.32), (1.72, -1.5), (2.05, -1.15), (.95, -1.4), (1.98, -1.66)): g = gift(); put(g, x, y, 0, u(-.5, .5))
    put(gift(.17, .15, .1), 1.3, -1.32, .17 if False else 0) if False else None
    box(2.7, 1.55, .012, image("rug_red.png", .95, .5, age=.3), (-.15, -1.5, 0), .004)
    armchair((-1.72, -1.02, 0), .85, "#4a2a20"); S.obst.append((-1.72, -1.02, 0, .5))
    tb = wood("#5b2d17", "X", .22, .8); cyl(.27, .025, tb, (-.95, -1.12, .56), bev=.008, steps=56); lathe([(.0, 0), (.16, .0), (.16, .02), (.04, .06), (.022, .15), (.035, .3), (.02, .5), (.07, .56)], tb, 32, 4, (-.95, -1.12, 0)); S.obst.append((-.95, -1.12, 0, .2))
    put(lamp_oil(.32, True, 5), -1.05, -1.05, .585); put(papers_("newspaper", 1, .17), -.86, -1.16, .585, .3, .0); put(deco("teacup")(), -.82, -1.05, .585)
    top(-1.15, -.75, -1.32, -.95, .585, .7, .3); top(-1.3, 1.6, -1.95, -.62, .012, 2.6, .5)
    fill(.55, .95, -.95, -.6, 0, [lambda: wbasket(.13, .12)], 1); fill(-1.2, .9, -1.9, -.75, .012, [bstack(3), bstack(2), lambda: papers_("map", 1, .3), deco("nutcracker"), lambda: papers_("music", 2), lambda: gift(.18, .14, .1), lambda: wbasket(.1, .09)], 9)
    wall(-1.0, -.55, 1.5, 2.4, .0, .5); wall(.55, 1.02, 1.5, 2.4, .0, .5); wall(-.62, .62, .98, 1.18, -.27, .35)
    frame(.2, .27, "photo.png", (-.78, -.02, 1.98), "#3d1c0f", gilt=False); frame(.24, .18, "vista.png", (.79, -.02, 2.02), tint="#c9a77d")
    if day: area((1.5, -.2, 1.8), (.3, -1.6, .4), 1.1, 60, "#ffe9cf", 1.6); area((0, -4, 3), (0, 0, .9), 3, 46, "#fff0de"); world("#cfdcf0", .35)
    else: area((1.5, -.2, 1.8), (.4, -1.5, .4), 1., 9, "#7f9fe0", 1.5); area((-.5, -4.2, 3.1), (0, 0, .9), 3, 34, "#ffd2a0"); world("#3a4a70", .22)
    camera((0, -4.6, 2.05), (0, -.2, 1.0), 35); area((1.3, -3.4, 2.6), (1.6, -.8, .9), 1., 26, "#ffe0b8")
PARLOR = "watch magnifier chess_king spectacles teacup letter thimble thread locket candy_cane star_ornament cardinal skeleton_key playing_card pipe walnut music_box perfume feather die ornament holly ribbon_spool photograph handbell scissors".split()

def workshop():
    pl = wood("#6b4a30", "Z", .7, worn=.35); planks_wall(5.4, 2.9, .0, pl, .15); floor(5.2, 3.4, wood("#4f3420", "X", .7, worn=.4))
    bz = .84; bt = wood("#7a4f2c", "X", .55, .15, worn=.25)
    for i in range(6): box(4.4, .128, .06, bt, (0, -.12 - .13 * i, bz - .06), .006)
    dr = wood("#5a3820", "X", .5); 
    for i, x in enumerate((-1.75, -1.1, .95, 1.6)):
        box(.62, .7, bz - .08, wood("#4a2d18", "Z", .5), (x, -.42, 0), .008)
        for k in range(4): box(.55, .03, .155, dr, (x, -.785, .03 + k * .183), .008); [Group(ball(.016, brass(), (0, -.018, 0)), cyl(.022, .004, brass(), (0, -.003, 0), (H, 0, 0))).place((x + s * .13, -.8, .11 + k * .183)) for s in (-1, 1)]
    shelf(-.75, .62, -.6, -.1, .3, pl); shelf(-2.2, 2.2, -.24, .0, 1.86, bt, .03); shelf(-.85, 2.2, -.2, .0, 2.24, bt, .028)
    for x in (-2, -.8, .5, 1.9): box(.03, .2, .03, iron(), (x, -.1, 1.8)); tube([(x, -.02, 1.66), (x, -.2, 1.82)], .008, iron(), smooth=False)
    window(.95, .95, (-1.45, -.0, .98), paint("#8f9a90", .6, chips=.5), "vista.png", 1.1, (3, 3), crop=(.45, .8, .5, .15))
    for (x, z, r, t) in ((-.62, 1.5, .13, "clock1"), (1.18, 1.52, .15, "clock4"), (1.72, 1.28, .11, "clock2"), (1.72, 1.6, .09, "clock3"), (-.62, 1.14, .09, "clock3")): wallclock(r, (x, -.02, z), t, R.choice(("#5b2d17", "#3a1d10", "#7a4a26")))
    cuckoo((1.42, -.07, 1.0) if False else (.84, -.07, 1.42), .9)
    box(1.1, .02, .74, wood("#8a6a44", "X", .8), (.08, -.015, 1.03), .004)
    for k, x, z, s in (("hammer", -.36, 1.28, 1), ("screwdriver", -.2, 1.42, .9), ("screwdriver", -.12, 1.42, .75), ("wrench", .32, 1.38, .9), ("wrench", .42, 1.4, .7), ("pliers", .2, 1.14, .85), ("screwdriver", .5, 1.44, .7)): tool(k, (x, -.045, z), s); 
    for x in (-.36, -.2, -.12, .2, .32, .42, .5): cyl(.004, .05, iron(), (x, -.02, 1.6 if x < 0 else 1.56), (H, 0, 0))
    b = brass()
    def gears(n=6): return Group([Group(items.REG["gear"]["fn"]()).place((u(-.09, .09), u(-.06, .06), .008 + i * .007), u(0, 3), u(.05, .1)).root for i in range(n)], name="gears"), .12
    def lay(n):
        g, r = gears(n)
        for c in g.root.children:
            for q in c.children: q.rotation_euler = (q.rotation_euler.x - H, q.rotation_euler.y, q.rotation_euler.z); 
        return g, r
    def drawers():
        m = wood("#6a4426", "X", .45, .3); o = [box(.34, .2, .26, m, bev=.006)]
        for i in range(3):
            for j in range(3): o += [box(.1, .01, .072, wood("#80552f", "X", .5), (-.11 + i * .11, -.103, .012 + j * .082), .003), ball(.007, b, (-.11 + i * .11, -.113, .048 + j * .082), seg=10), box(.045, .003, .018, paint("#e2d5b4"), (-.11 + i * .11, -.109, .058 + j * .082), 0)]
        return Group(o, name="drawers"), .19
    def vise():
        i = iron(c="#33434a", rough=.5, tarnish=.5); return Group(box(.1, .14, .06, i, bev=.01), box(.13, .05, .1, i, (0, .03, .06), .01), box(.13, .035, .1, i, (0, -.06, .06), .01), cyl(.012, .16, iron(c="#77777a"), (0, -.06, .08), (H, 0, 0)), cyl(.006, .13, iron(c="#77777a"), (-.065, -.21, .08), (0, H, 0))), .09
    def dome():
        g = Group(cyl(.1, .025, wood("#3a1d10", "X", .25, .7), bev=.006), lathe([(.088, .025), (.088, .2), (.06, .27), (0, .285)], see(ball(.0005, glass(thin=True))).data.materials[0], 48, 4), at(disc("clock4", .042), (0, -.02, .16)), ring(.043, .004, b, (0, -.02, .16), (H, 0, 0)), box(.09, .06, .01, b, (0, 0, .1)), box(.09, .06, .008, b, (0, 0, .21)), [cyl(.004, .19, b, (x, y, .025)) for x in (-.038, .038) for y in (-.022, .022)], [ball(.015, b, (.03 * cos(a), .03 * sin(a), .06)) for a in (0, 1.57, 3.14, 4.71)]); return g, .1
    put(drawers(), .0, -.17, bz); put(drawers(), .36, -.18, bz); put(vise(), -.62, -.72, bz); put(dome(), .75, -.24, bz); put(mantelclock(.2, .26, "clock3"), 1.08, -.22, bz, -.2); put(lay(8), .3, -.62, bz, 0); put(lay(6), -.2, -.55, bz)
    put(lamp_oil(.36, True, 6), -.32, -.24, bz); put(papers_("ledger", 1, .3), .02, -.62, bz, .15, .0); put(candle(.1, lit=True), 1.55, -.62, bz)
    fill(-1.9, -.5, -.75, -.1, bz, [jar, tin, bstack(2), deco("oil_can"), lambda: crate(.2, .14, .1), candle_off, lambda: lay(5), bottle], 15); fill(.5, 1.95, -.75, -.1, bz, [jar, dome, lambda: lay(5), deco("hourglass"), tin, bottle, lambda: crate(.2, .14, .1)], 9)
    fill(-2.1, 2.1, -.22, -.03, 1.86, [jar, tin, lambda: mantelclock(.17, .22, R.choice(("clock1", "clock2", "clock3"))), bstack(2), bottle, lambda: crate(.2, .14, .12), jar, vase], 24, .3); fill(-.8, 2.1, -.18, -.02, 2.24, [tin, bottle, jar, lambda: crate(.24, .14, .14), bstack(3)], 12, .3)
    fill(-.72, .6, -.55, -.15, .3, [lambda: crate(.28, .2, .16), jar, tin, lambda: wbasket(.11, .1)], 6)
    lathe([(.02, .2), (.035, .19), (.05, .12), (.19, .0), (.195, -.004), (.185, .0), (.04, .11)], paint("#1f4a3e", .25, coat=.6), 56, 0, (.25, -.62, 1.98)); ball(.032, glow("#ffd9a0", 30), (.25, -.62, 2.0)); cyl(.003, .9, paint("#111111"), (.25, -.62, 2.17)); point((.25, -.62, 1.95), 24, "#ffc37a", .04)
    top(-1.95, 1.95, -.78, -.1, bz, 4, .4); top(-2.1, 2.1, -.2, -.04, 1.86, 1.2, .3); top(-.75, 2.1, -.17, -.03, 2.24, .7, .22); top(-.7, .58, -.57, -.15, .3, .9, .4); top(-1.6, 1.6, -1.5, -.95, 0, 1., .4); wall(-.42, .58, 1.06, 1.74, -.026, 1.1); wall(-.9, -.5, 1.0, 1.75, -.01, .3); wall(1.0, 2.05, 1.0, 1.8, -.01, .5)
    box(1.7, .7, .01, image("rug_blue.png", .95, .5, age=.6), (-.1, -1.4, 0), .003); area((-1.45, -.2, 1.6), (-.6, -1.4, .7), .9, 22, "#9ab6ee"); area((.6, -4.2, 3.2), (0, 0, 1), 3, 38, "#ffe0b8"); world("#4a5a78", .22); camera((0, -4.4, 1.95), (0, -.1, 1.1), 35.5)
WORKSHOP = "watch skeleton_key gear screwdriver pliers hammer padlock wrench oil_can hourglass magnifier thimble spring_ tuning_fork corkscrew coin compass light_bulb pocketknife cardinal spinning_top die thread metronome harmonica paintbrush toy_train spoon chess_rook".replace(" spring_", "").split()

def lane():
    bm = brick("#7a3a2a", "#8f877c"); [box(b_ - a_, .2, z1 - z0, bm, ((a_ + b_) / 2, .1, z0), 0) for a_, b_, z0, z1 in ((-2.9, -1.55, 0, 3.4), (.62, 2.9, 0, 3.4), (-1.55, .62, 0, .62), (-1.55, .62, 1.92, 3.4))]; dk = paint("#1f3a34", .4, coat=.3, chips=.25); gd = gold(rough=.35)
    # shop bay window with a warm display inside
    x0, x1, y = -1.55, .62, -.32; box(x1 - x0 + .1, .42, .5, dk, ((x0 + x1) / 2, -.12, .1), .01)
    for i in range(6): box(.3, .03, .34, paint("#25463e", .4, coat=.3), (x0 + .22 + i * .346, -.34, .18), .012)
    box(x1 - x0 + .16, .5, .05, dk, ((x0 + x1) / 2, -.12, .6), .01); box(x1 - x0 + .16, .5, .3, dk, ((x0 + x1) / 2, -.12, 1.92), .012); box(x1 - x0, .02, 1.3, wood("#6b4426", "Z", .5), ((x0 + x1) / 2, .19, .62)); box(x1 - x0, .5, .02, wood("#7a5030", "X", .5), ((x0 + x1) / 2, .0, .645))
    for x in [x0 + (x1 - x0) * i / 4 for i in range(5)]: box(.05, .05, 1.28, dk, (x, y, .65), .008)
    box(x1 - x0, .035, .03, dk, ((x0 + x1) / 2, y, 1.42), .006); see(box(x1 - x0, .004, 1.27, frost(), ((x0 + x1) / 2, y + .01, .65), 0))
    shelf(x0 + .05, x1 - .05, .0, .18, 1.2, wood("#7a5030", "X", .5), .02); shelf(x0 + .05, x1 - .05, .04, .18, 1.55, wood("#7a5030", "X", .5), .02)
    textobj("HARTWELL  ·  CLOCKS & WATCHES", .125, .012, gd, ((x0 + x1) / 2, -.375, 2.07), (H, 0, 0)); snowlump(x1 - x0 + .26, .56, .11, ((x0 + x1) / 2, -.14, 2.21), seed=2); icicles(x0, x1, -.37, 1.925, 26, .1)
    fill(x0 + .08, x1 - .08, -.24, .14, .665, [lambda: mantelclock(.2, .27, "clock1"), lambda: mantelclock(.17, .22, "clock4"), candle_off, lambda: gift(.14, .12, .09), vase, deco("snow_globe"), deco("nutcracker"), jar, deco("lantern")], 15, .3); fill(x0 + .08, x1 - .08, .02, .17, 1.2, [lambda: mantelclock(.16, .2, "clock3"), tin, jar, deco("music_box"), bstack(2)], 9, .2); fill(x0 + .08, x1 - .08, .05, .17, 1.55, [tin, jar, bottle, lambda: mantelclock(.14, .18, "clock2")], 9, .2)
    for x in (-1.2, -.5, .3): point((x, -.1, 1.85), 11, "#ffb765", .05)
    garland([(x0 - .02, -.42, 1.92), (-1.2, -.43, 1.8), (-.85, -.43, 1.9), (-.47, -.43, 1.78), (-.1, -.43, 1.9), (.28, -.43, 1.8), (x1 + .05, -.42, 1.92)], 80, .34, True, lights=22, berries=20)
    # door
    dx = 1.18; box(.98, .1, 2.2, dk, (dx, -.02, .1), .01); dw = paint("#6a1c1a", .35, coat=.5, chips=.2); box(.76, .06, 1.96, dw, (dx, -.07, .14), .008); 
    for z, h in ((.24, .5), ): box(.56, .02, h, paint("#7d2522", .35, coat=.5), (dx, -.1, z), .014)
    box(.54, .02, .78, glow("#e88a3a", 1.1), (dx, -.09, 1.02), 0); 
    for i in range(1, 3): box(.02, .03, .78, dw, (dx - .27 + i * .18, -.1, 1.02), .003); box(.54, .03, .02, dw, (dx, -.1, 1.02 + i * .26), .003)
    ball(.03, brass(), (dx + .31, -.15, .94)); wr = [(dx + .2 * cos(a * pi / 8), -.14, 1.42 + .2 * sin(a * pi / 8)) for a in range(17)]; garland(wr, 44, .3, False, 5, 7, 14); tool("bow", (dx, -.24, 1.14), 1.1)
    snowlump(1.1, .3, .1, (dx, -.06, 2.31), seed=6); box(1.2, .5, .1, stone("#8d8a84", 1, False), (dx, -.3, 0), .02); snowlump(.4, .3, .05, (dx - .42, -.42, .1), seed=8); 
    wm = iron(rough=.5); lantern_ = items.build("lantern"); lantern_.root.location = (.7, -.2, 1.42); lantern_.root.scale = (lantern_.scale * 1.05,) * 3; tube([(.7, 0, 1.74), (.7, -.2, 1.78), (.7, -.2, 1.68)], .009, wm); point((.7, -.2, 1.52), 4, "#ffa850", .03)
    # lamp post
    lx = -1.93; lathe([(0, 0), (.12, 0), (.12, .06), (.07, .1), (.06, .4), (.075, .43), (.035, .5), (.028, 1.7), (.05, 1.75), (.03, 1.8), (.07, 1.86), (0, 1.86)], wm, 24, 0, (lx, -.95, 0)); lathe([(.07, 1.86), (.11, 2.14)], glass("#fff2dc", .15), 4, 0, (lx, -.95, 0), (0, 0, pi / 4)); lathe([(.14, 2.14), (.12, 2.18), (.04, 2.27), (0, 2.33)], wm, 4, 0, (lx, -.95, 0), (0, 0, pi / 4)); ball(.035, glow("#ffd08a", 60), (lx, -.95, 1.99)); point((lx, -.95, 1.99), 30, "#ffbe72", .05); snowlump(.24, .24, .06, (lx, -.95, 2.2), seed=9); tool("bow", (lx, -1.02, 1.5), 1.2)
    garland([(lx + .05 * cos(a * .8), -.95 + .05 * sin(a * .8), .5 + a * .04) for a in range(30)], 40, .22, True, 6, 10)
    # street
    def g(x, y): 
        from mathutils import noise
        return .05 + .05 * noise.noise(Vector((x * 1.6, y * 1.6, 3))) + .02 * noise.noise(Vector((x * 7, y * 7, 1))) + .14 * max(0, -y - 2.) + .1 * math.exp(-((y + .5) / .16) ** 2) * (1 if x < .55 else .1)
    terrain(7, 3.6, g, 200, snow(1.6), (0, -1.9, 0)); S.g = g
    for (x, y, h, sd) in ((-1.72, -.55, 1.0, 3), (1.98, -.5, 1.25, 4)): fir(h, (x, y, .22), True, sd, 1.1, .32); lathe([(0, 0), (.13, 0), (.18, .24), (.2, .24), (.2, .28), (0, .28)], copper(tarnish=.9), 40, 0, (x, y, .02)); S.obst.append((x, y, .1, .26))
    bw = wood("#5a3a22", "X", .7, worn=.3)
    for i in range(3): box(1.05, .085, .03, bw, (-.55, -.86 - i * .1, .42), .006); 
    for i in range(3): box(1.05, .025, .085, bw, (-.55, -.77 + .012 * i, .5 + i * .1), .006)
    for x in (-1.02, -.08): tube([(x, -1.08, .05), (x, -1.06, .4), (x, -.8, .42), (x, -.74, .8)], .018, wm); tube([(x, -.74, .05), (x, -.8, .42)], .018, wm, smooth=False)
    snowlump(.5, .28, .06, (-.86, -.96, .45), seed=11); 
    put(barrel(.2, .5), .62, -.82, .05); snowlump(.4, .4, .1, (.62, -.82, .53), seed=12); put(crate(.42, .3, .26), 1.62, -.95, .06, .2); put(crate(.34, .26, .2), 1.7, -.95, .32, -.15); put(crate(.36, .3, .24), .98, -1.32, .06, -.4); put(gift(.24, .18, .14), -.45, -.95, .45, .2); put(gift(.16, .14, .1), -.42, -.97, .59, -.2); put(wbasket(.14, .12), .3, -1.15, .08)
    # sled
    sl = wood("#8a4a22", "Y", .4, .3); q = [box(.07, .8, .02, sl, (-.16 + .08 * i, 0, .16), .004) for i in range(5)] + [tube([(s * .15, .4, .03), (s * .15, -.3, .03), (s * .15, -.5, .08), (s * .15, -.52, .2), (s * .15, -.4, .22)], .012, paint("#8a1a18", .3)) for s in (-1, 1)] + [box(.4, .04, .02, sl, (0, y, .14)) for y in (-.25, .25)]; Group(q).place((-1.35, -1.72, .08), -.7); S.obst.append((-1.35, -1.72, .08, .32))
    top(-1.0, .0, -1.08, -.84, .45, .8, .4); top(-1.7, 1.75, -1.95, -1.05, .06, 3., .4); top(x0 + .08, x1 - .08, -.25, .1, .665, 2., .4); top(x0 + .08, x1 - .08, .03, .16, 1.2, .8, .3); top(.75, 1.6, -.5, -.15, .1, .3, .3); top(1.55, 1.85, -1.05, -.86, .52, .3, .4); wall(.66, .74, .5, 1.3, -.01, .0); wall(-1.5, 1.6, 2.36, 2.7, -.005, .35); wall(1.72, 2.05, 1.2, 2.3, -.005, .7); wall(-2.05, -1.66, 1.2, 2.2, -.005, .6); wall(.88, 1.48, .4, .75, -.11, .25)
    area((-3, -4.5, 5), (0, -.5, .5), 4, 85, "#8aa6e8"); area((3.5, -3.5, 3), (0, -.5, .6), 2, 22, "#6f8fdc"); world("#3f5a96", .55); camera((0, -4.8, 1.85), (0, -.1, 1.08), 36)
LANE = "ice_skate mitten horseshoe jingle_bell pinecone snowshoe binoculars holly star_ornament skeleton_key milk_bottle whistle trumpet spectacles candy_cane cardinal coin camera feather button letter watch toy_train kettle padlock".split()

def depot():
    floor(5.4, 3.4, wood("#6a4a30", "X", .55, worn=.35), .11); box(5.6, .05, 3, paint("#b9a577", .7, .3, .6, .5), (0, .03, 0), 0); gr = paint("#23453a", .4, .15, coat=.3, chips=.35); 
    for i in range(36): box(.143, .02, .92, gr, (-2.55 + i * .147, -.005, .1), .006, seg=1)
    w = wood("#5a3319", "X", .35, .4); box(5.6, .04, .1, w, (0, -.01, 0), .01); moulding(-2.8, 2.8, 0, 1.0, w)
    # ticket office
    cx = -.35; box(1.5, .1, 1.7, wood("#4f2b15", "Z", .35, .4), (cx, -.03, .95), .01); box(1.24, .06, 1.02, paint("#1a130d", .9), (cx, -.062, 1.22), 0); box(1.2, .01, 1, image("ledger.png", .9, tint="#3a2a18"), (cx, .0, 1.2)) if False else None
    box(1.24, .02, 1.02, glow("#a8622a", .35), (cx, -.095, 1.22), 0); shelf(cx - .6, cx + .6, -.2, -.1, 1.72, w, .02)
    ph = wood("#7a4a28", "X", .5); box(1.24, .02, 1.02, wood("#5a3319", "X", .55), (cx, -.1, 1.22), 0); point((cx, -.17, 2.12), 1.6, "#ffb765", .03); point((cx, -.3, 2.3), 5, "#ffb765", .05)
    for i in range(9): box(.012, .07, .98, ph, (cx - .6 + i * .15, -.145, 1.24), .002)
    for j in range(8): box(1.22, .07, .012, ph, (cx, -.145, 1.24 + j * .14), .002)
    for i in range(8):
        for j in range(7):
            for k in range(R.randrange(0, 4)): box(u(.08, .12), .05, .003, paint(R.choice(("#e6dabb", "#d2bf92", "#c9a98a", "#b9c0b4")), .85), (cx - .525 + i * .15, -.15, 1.253 + j * .14 + k * .008), 0, (0, u(-.12, .12), 0))
    for i in range(13): cyl(.0065, .98, brass(), (cx - .57 + i * .095, -.2, 1.24))
    for z in (1.25, 1.72 - .1, 2.2): box(1.24, .018, .022, brass(), (cx, -.2, z), .004)
    box(.34, .02, .24, brass(), (cx, -.205, 1.24), .01); lathe([(0, 0), (.1, 0), (.1, .01), (0, .01)], paint("#120d09"), 32, 0, (cx, -.218, 1.32), (H, 0, 0))
    box(1.62, .16, .16, w, (cx, -.05, 2.24), .012); textobj("TICKETS", .12, .012, gold(), (cx, -.14, 2.325), (H, 0, 0)); box(1.75, .52, .05, wood("#6b3a1c", "X", .25, .7), (cx, -.3, 1.0), .012); box(1.6, .42, .9, wood("#4f2b15", "Z", .35, .4), (cx, -.26, .1), .008)
    for i in range(4): box(.32, .02, .66, wood("#5f361b", "Z", .3, .5), (cx - .57 + i * .38, -.475, .22), .014)
    fill(cx - .8, cx + .8, -.52, -.28, 1.05, [deco("inkwell"), lambda: papers_("ledger", 1, .24), lambda: candle(.08), bstack(2), deco("handbell"), tin], 6, .3); 
    for (x, z, ww, t) in ((.92, 1.35, .44, "timetable"), (1.42, 1.5, .36, "poster_skate"), (-1.62, 1.4, .46, "poster_train")): asp = {"timetable": 1.43}.get(t, 1.433); frame(ww, ww * asp, t + ".png", (x, -.02, z), "#3d2010", gilt=False, fw=.028)
    wallclock(.17, (.92, -.03, 2.26), "clock4", "#3a1d10"); 
    # stove
    sx = 1.72; ir = iron(rough=.5, tarnish=.4); lathe([(0, .2), (.2, .2), (.23, .24), (.19, .3), (.2, .6), (.17, .85), (.22, .9), (.2, .93), (.09, .98), (.07, 1.02), (.07, 2.9)], ir, 48, 0, (sx, -.62, 0)); [lathe([(0, 0), (.02, 0), (.03, .1), (.05, .22), (0, .22)], ir, 16, 3, (sx + .15 * cos(a), -.62 + .15 * sin(a), 0)) for a in (.8, 2.4, 3.9, 5.5)]; box(.2, .03, .17, ir, (sx, -.815, .42), .01)
    for i in range(4): box(.03, .012, .1, glow("#ff6a1a", 14), (sx - .06 + i * .04, -.834, .455), .002)
    ring(.18, .01, brass(), (sx, -.62, .88)); point((sx, -.95, .5), 7, "#ff7a2a", .06); k = items.build("kettle"); k.root.location = (sx, -.62, .975); S.obst.append((sx, -.62, .97, .2)); S.obst.append((sx, -.62, 0, .28))
    # bench with luggage
    bw = wood("#7a4a26", "X", .3, .5); 
    for i in range(4): box(1.25, .09, .028, bw, (.92, -.3 - i * .098, .44), .006)
    for i in range(4): box(1.25, .025, .085, bw, (.92, -.2 + .01 * i, .52 + i * .098), .006)
    for x in (.33, 1.5): box(.05, .42, .44, wood("#5a3319", "Z", .3, .5), (x, -.42, 0), .01); box(.05, .05, .92, wood("#5a3319", "Z", .3, .5), (x, -.18, 0), .008); box(.055, .42, .035, bw, (x, -.42, .66), .01)
    put(suitcase(.46, .17, .32, "#6b3f22"), .72, -.42, .468, .1, .2); put(suitcase(.3, .13, .2, "#3a2a20"), 1.22, -.42, .468, -.2, .14)
    for (x, y, z, W, D, HH, c, a) in ((-1.62, -.72, 0, .72, .3, .42, "#4a3020", .12), (-1.66, -.7, .42, .56, .24, .3, "#7a4a28", -.08), (-1.58, -.68, .72, .42, .2, .22, "#5a1f1a", .1), (-1.95, -1.25, 0, .4, .2, .5, "#6a5030", .5), (-1.12, -1.28, 0, .5, .2, .34, "#33403a", -.3), (.25, -1.3, 0, .56, .22, .36, "#7a4a28", .25)): put(suitcase(W, D, HH, c), x, y, z, a, W * .42)
    put(gift(.24, .2, .16), .95, -1.25, 0, .3); put(crate(.36, .26, .22), 1.35, -1.4, 0, -.2); put(wbasket(.13, .13), -.55, -1.1, 0); g = plant(.3); put(g, -1.58, -.68, .94)
    garland([(cx - .82, -.17, 2.42), (cx - .4, -.18, 2.33), (cx, -.18, 2.4), (cx + .4, -.18, 2.33), (cx + .82, -.17, 2.42)], 50, .3, lights=12, berries=16)
    for x in (-1.2, .35): lathe([(.03, .1), (.05, .08), (.16, .0), (.15, .0), (.04, .07)], ceramic("#e8e2d0"), 48, 0, (x, -.75, 2.5)); ball(.035, glow("#ffdca0", 40), (x, -.75, 2.5)); point((x, -.75, 2.44), 17, "#ffcf90", .05)
    top(cx - .82, cx + .82, -.54, -.27, 1.05, 1.6, .3); top(cx - .55, cx + .55, -.185, -.12, 1.72, .0, .15); top(.38, 1.46, -.62, -.28, .468, 1.2, .3); top(-1.6, 1.5, -1.75, -.75, 0, 3., .4); top(-1.95, -1.3, -.85, -.55, .42, .3, .3); top(-1.85, -1.4, -.8, -.58, .72, .35, .3); wall(-2.1, -1.2, 1.15, 2.5, -.005, .9); wall(.55, 1.7, 1.1, 2.55, -.005, 1.2); wall(-1.6, 1.6, .25, .9, -.016, .1)
    area((-1, -4.2, 3.2), (0, 0, 1), 3, 40, "#ffe4c0"); area((3, -2, 2.4), (0, -.5, .6), 1.2, 16, "#86a4e6"); world("#4a5a80", .25); camera((0, -4.7, 2.0), (0, -.1, 1.2), 34)
DEPOT = "whistle ticket watch binoculars camera fountain_pen compass spectacles harmonica pocketknife coin letter domino violin trumpet corkscrew skeleton_key playing_card matchbox stamp pipe toy_train ring mitten feather photograph handbell".split()

def store():
    planks_wall(5.6, 3, .03, paint("#5f7466", .6, chips=.3), .16); floor(5.4, 3.4, wood("#7a5535", "X", .55, worn=.35)); wd = wood("#6b4224", "X", .45, .25); wz = wood("#5a361c", "Z", .45, .25); d = .3
    zs = (.95, 1.27, 1.58, 1.89, 2.2)
    for x in (-2.15, -1.05, .05, 1.15, 2.2): box(.03, d, 2.6, wz, (x, -d / 2, 0), .004)
    mk = {0: [tin, tin, jar], 1: [jar, jar, bottle], 2: [tin, tin, bottle], 3: [lambda: candle(lit=False), lambda: gift(.15, .12, .1), tin, jar]}
    for bay, (a, b) in enumerate(((-2.13, -1.07), (-1.03, .03), (.07, 1.13), (1.17, 2.18))):
        for i, z in enumerate(zs):
            shelf(a, b, -d, 0, z, wd); k = (bay + i) % 5
            if k == 4: books(a + .05, a + .5, -d + .05, z, .22); S.obst.append((a + .27, -.15, z, .24)); fill(a + .52, b, -d + .02, -.02, z, [vase, deco("teapot"), jar], 3, .3)
            elif k == 1: 
                for q in range(2): m = R.choice(LABS); [put(tin(m, .052, .125), a + .08 + .115 * j + q * .56, -.09, z, u(-.2, .2)) for j in range(4 if q == 0 else 4)]
                fill(a, b, -d + .01, -.14, z, [jar, tin], 4, .3)
            else: fill(a, b, -d + .01, -.01, z, mk[k if k < 4 else 0], 14, .3)
            top(a + .04, b - .04, -d + .015, -.1, z, .6, .24)
    # counter
    cz = .92; box(3.5, .62, .045, wood("#80502a", "X", .25, .6), (-.15, -1.02, cz - .045), .012); box(3.4, .52, cz - .05, paint("#6a2420", .4, coat=.3, chips=.3), (-.15, -.99, 0), .01)
    for i in range(8): box(.36, .02, .62, paint("#7d2f29", .4, coat=.3), (-1.64 + i * .425, -1.255, .14), .014)
    def register():
        b = brass(rough=.3); o = [box(.36, .32, .12, wood("#4a2312", "X", .25, .7), bev=.01), box(.34, .26, .16, b, (0, .02, .12), .03, seg=4), box(.32, .1, .2, b, (0, .1, .27), .03, seg=4), box(.24, .005, .07, paint("#0e0b08"), (0, .048, .36), 0)] + [Group(cyl(.0135, .008, ceramic("#efe6d2"), (0, 0, 0)), cyl(.004, .05, silver(), (0, 0, -.05))).place((-.13 + i * .037, -.1 + j * .045, .245 + j * .035)).root for i in range(8) for j in range(3)] + [textobj("12.24", .05, .004, paint("#e8dcc0"), (0, .043, .395), (H, 0, 0))]
        return Group(o, name="register"), .22
    def scales():
        b = brass(); o = [lathe([(0, 0), (.09, 0), (.095, .015), (.03, .03), (.012, .06), (.014, .3), (.02, .33), (0, .35)], b, 40), box(.4, .012, .016, b, (0, 0, .31), .004)]
        for s, dz in ((-1, .015), (1, -.015)):
            for a in (0, 2.1, 4.2): o.append(tube([(s * .19, 0, .31 + dz), (s * .19 + .075 * cos(a), .075 * sin(a), .13 + dz)], .0015, b, smooth=False))
            o.append(lathe([(0, .11), (.05, .115), (.085, .135), (.08, .135), (0, .115)], b, 40, 3, (s * .19, 0, dz)))
        return Group(o, name="scales"), .26
    put(register(), -1.35, -1.0, cz, .15); put(scales(), .42, -.98, cz, -.1); fill(-1.1, 1.5, -1.27, -.8, cz, [lambda: jar("candy", .07, .19), lambda: jar("candy", .06, .16), lambda: papers_("newspaper", 1, .2), lambda: wbasket(.1, .08), tin, deco("handbell"), lambda: gift(.16, .13, .09)], 9, .4)
    put(sack(.17, .36), -1.95, -1.5, 0, .2); put(sack(.15, .3, "#a88d60"), -1.6, -1.68, 0, -.3); put(barrel(.2, .52), 1.85, -1.45, 0); put(barrel(.18, .46), 1.45, -1.72, 0); put(crate(.42, .3, .2), .55, -1.6, 0, .2); put(wbasket(.16, .13), -.4, -1.62, 0); put(crate(.36, .26, .22), -1.05, -1.58, 0, -.15)
    rr = random.Random(4); 
    for i in range(22): ball(.032, paint(rr.choice(("#8f1a14", "#a83a1a", "#7a8a2a")), .25, coat=.6), (1.85 + rr.uniform(-.12, .12), -1.45 + rr.uniform(-.12, .12), .52 + rr.uniform(0, .04)), (1, 1, .9), seg=16)
    lz = wood("#8a5a30", "Z", .5); [box(.03, .045, 2.7, lz, (1.32 + s * .17, -.42, 0), .006, (.07, 0, 0)) for s in (-1, 1)]; [box(.34, .03, .025, wood("#8a5a30", "X", .5), (1.32, -.43 - .07 * (.3 + i * .3), .3 + i * .3), .005) for i in range(8)]
    garland([(-2.1, -.34, 2.52), (-1.6, -.35, 2.42), (-1.05, -.35, 2.5), (-.5, -.35, 2.41), (.05, -.35, 2.5), (.6, -.35, 2.41), (1.15, -.35, 2.5), (1.7, -.35, 2.42), (2.2, -.34, 2.52)], 90, .3, lights=26, berries=30)
    for x in (-.95, .85): lathe([(.03, .1), (.05, .08), (.16, .0), (.15, .0), (.04, .07)], paint("#1f4a3e", .25, coat=.6), 48, 0, (x, -1.1, 2.3)); ball(.035, glow("#ffdca0", 40), (x, -1.1, 2.29)); cyl(.003, .8, paint("#111111"), (x, -1.1, 2.4)); point((x, -1.1, 2.23), 21, "#ffca86", .05)
    top(-1.8, 1.5, -1.3, -.78, cz, 3.4, .35); top(-1.7, 1.7, -1.95, -1.42, 0, 1.7, .4); wall(-1.7, 1.5, .2, .75, -1.27, .5)
    area((-.6, -4.4, 3.2), (0, 0, 1), 3, 42, "#ffe2bc"); area((3.2, -2.4, 2.4), (0, -.5, .8), 1.2, 16, "#8caaf0"); world("#4a5a80", .25); camera((0, -4.9, 2.1), (0, -.2, 1.16), 34.5)
STORE = "teapot salt_shaker spoon corkscrew thread button scissors matchbox candy_cane perfume milk_bottle stamp coin light_bulb jingle_bell kettle fountain_pen spinning_top domino ribbon_spool ornament playing_card walnut thimble mitten padlock teacup snow_globe".split()

def attic():
    pl = wood("#5a4130", "X", .8, worn=.5); floor(5.6, 3.6, wood("#6a4d34", "X", .75, worn=.5), .17)
    for i in range(20): box(5.6, .02, .148, pl, (0, .0, i * .15), .003, seg=1)
    bz = wood("#4a3020", "Z", .75, worn=.4); 
    for s in (-1, 1):
        for i in range(4): Group(box(.11, .13, 3.6, bz, (0, 0, 0), .01)).place((s * 2.35, -.12 - i * .75, .55)).root.rotation_euler = (0, -s * .72, 0)
        q = box(.02, 3.4, 3.6, wood("#54392a", "Y", .8, worn=.5), (0, 0, 0)); q.location = (s * 2.44, -1.6, .55); q.rotation_euler = (0, -s * .72, 0)
        box(.1, .1, 2.6, bz, (s * .78, -.08, 0), .01)
    box(5, .13, .14, wood("#4a3020", "X", .75, worn=.4), (0, -.1, 2.12), .01)
    b = NB("moon"); v = b.coord("UV", scale=(.5, .75, 1), loc=(.25, .22, 0)); im = b.n("TexImage", Vector=v); im.image = bpy.data.images.load(os.path.join(TEXDIR, "vista.png"), check_existing=True); e = b.n("Emission", Color=im.outputs[0], Strength=2.2); b.t.links.new(e.outputs[0], b.out.inputs[0])
    dd = lathe([(0, 0), (.36, 0)], b.m, 64); uv = dd.data.uv_layers[0].data
    for l in dd.data.loops: c = dd.data.vertices[l.vertex_index].co; uv[l.index].uv = (c.x / .72 + .5, c.y / .72 + .5)
    at(dd, (0, -.022, 1.68), (H, 0, 0)); fr = paint("#a9a08c", .6, chips=.4); ring(.38, .045, fr, (0, -.04, 1.68), (H, 0, 0), (1, 1, .8)); box(.72, .03, .025, fr, (0, -.04, 1.668)); box(.025, .03, .72, fr, (0, -.04, 1.32)); see(at(lathe([(0, 0), (.36, 0)], frost(), 48), (0, -.05, 1.68), (H, 0, 0)))
    def trunk(w=.8, d=.45, h=.36, c="#4a2f1c", open_=False):
        m = wood(c, "X", .6, worn=.3); b = brass(tarnish=.9); lm = leather("#2f1c10", 2); arch = [(-d / 2, 0), (d / 2, 0)] + [(d / 2 * cos(a * pi / 14), .02 + d * .36 * sin(a * pi / 14)) for a in range(0, 15)]; lid = Group(extrude([arch], w, m, .004, (-w / 2, 0, 0), (H, 0, H)), [box(.05, d + .012, .06, lm, (x * w, 0, 0), .006) for x in (-.3, .3)]); lid.root.location = (0, 0, h)
        if open_: lid.root.location = (0, d / 2 + .06, h + .0); lid.root.rotation_euler = (-1.75, 0, 0)
        o = [box(w, .03, h, m, (0, s * (d / 2 - .015), 0), .004) for s in (-1, 1)] + [box(.03, d, h, m, (s * (w / 2 - .015), 0, 0), .004) for s in (-1, 1)] + [box(w, d, .04, m)] + ([box(w - .06, d - .06, .02, cloth("#7a2a26", weave=600), (0, 0, h * .6))] if open_ else []) + [box(w + .006, .036, .03, b, (0, s * (d / 2 - .015), z), .003) for z in (0.01, h - .04) for s in (-1, 1)] + [box(.036, d + .006, .03, b, (s * (w / 2 - .015), 0, z), .003) for z in (0.01, h - .04) for s in (-1, 1)] + [box(.05, .036, h, lm, (x * w, s * (d / 2 - .01), 0), .003) for x in (-.3, .3) for s in (-1, 1)] + [box(.07, .015, .08, b, (0, -d / 2 - .006, h - .09), .004), lid.root]
        return Group(o, name="trunk"), w / 2
    put(trunk(.86, .48, .38), -1.25, -.45, 0, .1); put(trunk(.8, .46, .36, "#5a3a26", True), .55, -.75, 0, -.12); S.obst.append((.55, -.65, .25, .0))
    put(suitcase(.5, .2, .34, "#6b3f22"), -1.2, -.42, .56, .15, .1); put(crate(.44, .32, .28), 1.5, -.42, 0, .1); put(crate(.38, .28, .24), 1.48, -.4, .28, -.12); put(crate(.4, .3, .26), -.38, -.35, 0); put(crate(.34, .26, .22), -.4, -.33, .26, .15)
    # dress form
    lathe([(0, 1.44), (.05, 1.44), (.055, 1.38), (.17, 1.3), (.175, 1.2), (.16, 1.1), (.115, .96), (.15, .8), (.17, .7), (.16, .66), (0, .66)], cloth("#a89272", weave=500), 56, 6, (1.02, -.3, .1), s=(1, .72, 1)); lathe([(0, 0), (.16, .0), (.15, .03), (.03, .07), (.018, .15), (.018, .72)], wood("#3a1d10", "Z", .3, .6), 32, 0, (1.02, -.3, 0)); S.obst.append((1.02, -.3, 0, .18))
    # mirror, frames, rugs, chair
    frame(.5, .8, "wall_blue.png", (-.85 + .0, -.12, .0), "#5a3a1a", (-.12, 0, .0)) if False else None
    mm = metal("#dfe3e6", .03, .08); g = Group(box(.46, .008, .86, mm, (0, 0, 0), 0), [box(.05, .035, .96, gold(tarnish=.8), (s * .25, 0, -.05), .012) for s in (-1, 1)], [box(.5, .035, .05, gold(tarnish=.8), (0, 0, z), .012) for z in (-.05, .86)]); g.place((1.75, -.32, .05)); g.root.rotation_euler = (-.16, 0, -.25)
    for (w_, h_, t, x, y, a, c) in ((.6, .4, "vista.png", -1.86, -.5, .35, "#8a6528"), (.42, .55, "poster_skate.png", -1.95, -.72, .4, "#3d1c0f")): q = frame(w_, h_, t, (x, y, .04), c, gilt=c != "#3d1c0f"); q.root.rotation_euler = (-.2, 0, a)
    for i, c in enumerate(("#6a2420", "#2a3f5a", "#5a5030")): cyl(.055, .95, cloth(c, "#b89a5a", weave=400, stripes=9, axis=0), (1.62 + .1 * (i % 2), -1.2 - .12 * i, .055 + .0 * i), (H * 0, H, .25 + .06 * i), .01) if i < 2 else None
    S.obst.append((2.05, -1.35, 0, .4))
    box(1.6, .95, .01, image("rug_blue.png", .95, .5, age=.8), (-.35, -1.45, 0), .003); snowlump(.7, .4, .12, (-1.85, -1.3, 0), seed=5, amp=.9, mat=cloth("#8a7c68", weave=500)); S.obst.append((-1.85, -1.3, 0, .33))
    tb = wood("#5b3620", "X", .5, .2); box(.5, .36, .03, tb, (-.3, -1.02, .44), .006); [box(.03, .03, .44, tb, (-.3 + a * .21, -1.02 + b_ * .14, 0), .004) for a in (-1, 1) for b_ in (-1, 1)]; put(lamp_oil(.34, True, 14), -.42, -.98, .47); put(papers_("letter", 3, .13), -.22, -1.06, .47, .3, 0)
    fill(-1.6, -.85, -.62, -.28, .56, [candle_off, vase, bstack(3)], 2); fill(-.7, -.1, -.5, -.18, .48, [vase, bstack(3), deco("teapot"), tin], 3); fill(1.3, 1.7, -.52, -.28, .52, [bstack(3), vase, deco("nutcracker")], 2); fill(-1.4, 1.4, -1.9, -.9, .01, [bstack(3), jar, lambda: papers_("map", 1, .34), lambda: papers_("music", 2, .2), lambda: wbasket(.13, .11), lambda: papers_("newspaper", 1, .26), lambda: gift(.18, .14, .1, "#8a7a5a", "#5a1a18")], 11)
    shelf(-2.0, -.95, -.22, .0, 1.24, tb); fill(-1.75, -.95, -.2, -.02, 1.24, [bstack(3), vase, jar, tin, candle_off, bottle], 10, .3); fill(.3, .8, -.88, -.6, .235, [bstack(2), lambda: papers_("letter", 3, .14), lambda: gift(.13, .1, .07)], 3); shelf(-.7, .7, -.2, .0, .82, tb); fill(-.68, .68, -.19, -.02, .82, [vase, bstack(3), jar, bottle, tin, candle_off, lambda: mantelclock(.16, .2, "clock3"), deco("teapot")], 11, .3); top(-.65, .65, -.19, -.05, .82, .9, .28); shelf(.9, 1.85, -.22, .0, 1.62, tb); fill(.9, 1.6, -.2, -.02, 1.62, [vase, bstack(3), jar, bottle], 5, .3)
    point((-.42, -1.05, .75), 7, "#ffa552", .04); cyl(.003, .5, paint("#111111"), (.2, -1.2, 2.2)); 
    top(-1.6, -.85, -.62, -.25, .56, .6, .4); top(-.65, -.12, -.48, -.18, .48, .5, .4); top(1.28, 1.7, -.54, -.25, .52, .4, .4); top(-1.55, 1.5, -1.95, -.95, .01, 3.2, .4); top(-1.75, -.98, -.2, -.05, 1.24, .8, .3); top(.93, 1.6, -.2, -.05, 1.62, .6, .3); top(.25, .85, -.85, -.62, .235, .5, .3); top(-.52, -.08, -1.17, -.88, .47, .4, .3); wall(-.74, .74, 1.08, 1.26, -.012, .3); wall(-.7, .7, 2.13, 2.24, -.17, .1); wall(.84, 1.4, 1.0, 1.55, -.012, .5); wall(-1.6, -.84, .85, 1.15, -.012, .4); wall(-1.2, -.84, 1.35, 1.95, -.012, .4)
    area((0, -.2, 1.7), (0, -2, .3), .7, 42, "#9ab8ff"); area((-1.2, -4.3, 2.6), (0, -.3, .8), 2.4, 40, "#ffcf9a"); area((2.2, -3.4, 2.2), (.6, -.4, .6), 1.4, 16, "#8caaf0"); world("#3f5080", .3); camera((0, -4.6, 2.0), (0, -.2, .9), 34)
ATTIC = "violin photograph music_box chess_knight locket thimble spool_ bottle_ship camera hourglass ring perfume feather snowshoe ice_skate skeleton_key spectacles domino spinning_top trumpet metronome toy_train button fountain_pen binoculars playing_card compass shoehorn".replace("spool_ ", "").split()

def chapel():
    box(5.8, .2, 3.6, stone("#8a8378"), (0, .1, 0), 0); 
    for j in range(7):
        for i in range(12): box(.478, .478, .03, stone("#7a746a" if (i + j) % 2 else "#58534c", 1.4, False, (0, 0, 0)), (-2.64 + i * .48, -.24 - j * .48, -.03), .004)
    b = NB("rose"); im = b.n("TexImage", Vector=b.n("TexCoord").outputs["UV"]); im.image = bpy.data.images.load(os.path.join(TEXDIR, "rose.png")); e = b.n("Emission", Color=im.outputs[0], Strength=3.2); b.t.links.new(e.outputs[0], b.out.inputs[0])
    rr = .56; rz = 2.02; dd = lathe([(0, 0), (rr, 0)], b.m, 72); uv = dd.data.uv_layers[0].data
    for l in dd.data.loops: c = dd.data.vertices[l.vertex_index].co; uv[l.index].uv = (c.x / rr / 2.07 + .5, c.y / rr / 2.07 + .5)
    at(dd, (0, -.012, rz), (H, 0, 0)); st = stone("#a59d8f", 1.4, False); lathe([(rr - .01, 0), (rr + .02, .06), (rr + .07, .09), (rr + .13, .07), (rr + .15, 0)], st, 72, 0, (0, .0, rz), (H, 0, 0))
    for s in (-1, 1):   # columns
        for x in (1.08, 2.05): lathe([(0, 0), (.17, 0), (.17, .1), (.12, .16), (.105, .2), (.1, 2.3), (.13, 2.36), (.19, 2.5), (0, 2.5)], st, 48, 0, (s * x, -.14, 0)); S.obst.append((s * x, -.14, 0, .18))
        box(.72, .02, 1.2, paint("#1c1712", .9), (s * 1.57, -.0, .95), 0)
        w2 = wood("#4a2a16", "X", .4, .4); [shelf(s * 1.57 - .36, s * 1.57 + .36, -.16, .0, z, w2) for z in (.95, 1.3, 1.65)]; [box(.03, .16, 1.24, wood("#4a2a16", "Z", .4, .4), (s * 1.57 + k * .37, -.08, .92), .004) for k in (-1, 1)]; box(.8, .18, .04, w2, (s * 1.57, -.08, 2.14), .008)
        for z in (.95, 1.3, 1.65): 
            if R.random() < .75: books(s * 1.57 - .33, s * 1.57 - .33 + .3, -.15, z, .22); S.obst.append((s * 1.57 - .18, -.08, z, .16))
            fill(s * 1.57 - .02, s * 1.57 + .34, -.15, -.01, z, [candle_off, vase, deco("handbell"), bstack(2)], 2, .3); top(s * 1.57 - .33, s * 1.57 + .33, -.15, -.04, z, .5, .28)
        for k in range(2): put(candle(.34 - .08 * k, .03, True, power=1.6), s * (.86 - .14 * k), -.5 + .1 * k, .985, 0, .06)
    al = wood("#5a3018", "X", .3, .5); box(1.95, .5, .06, al, (0, -.42, .92), .012); box(1.8, .42, .9, wood("#4a2614", "Z", .35, .4), (0, -.4, 0), .008); [box(.38, .02, .66, wood("#5f3219", "Z", .3, .5), (-.66 + i * .44, -.615, .12), .016) for i in range(4)]; box(.62, .53, .006, cloth("#e6dcc4", weave=900), (0, -.42, .98), .002); box(.62, .006, .34, cloth("#e6dcc4", weave=900), (0, -.683, .645), .002); extrude([[(-.018, 0), (.018, 0), (.018, .1), (.06, .1), (.06, .136), (.018, .136), (.018, .2), (-.018, .2), (-.018, .136), (-.06, .136), (-.06, .1), (-.018, .1)]], .004, gold(), .001, (0, -.687, .7), (H, 0, 0))
    cr = brass(); Group(box(.03, .02, .34, cr, (0, 0, .06), .005), box(.2, .02, .03, cr, (0, 0, .26), .005), lathe([(0, 0), (.08, 0), (.075, .02), (.02, .05), (.015, .07)], cr, 32)).place((0, -.35, .985)); S.obst.append((0, -.35, .98, .08)); put(papers_("music", 1, .2), .3, -.5, .985, -.2, 0); put(deco("handbell")(), -.3, -.5, .985)
    garland([(-.98, -.67, .97), (-.6, -.69, .84), (-.33, -.69, .93), (0, -.7, .86), (.33, -.69, .93), (.6, -.69, .84), (.98, -.67, .97)], 60, .32, lights=14, berries=24)
    for s in (-1, 1): put(plant(.34), s * .45, -.8, 0); put(plant(.3), s * .8, -.86, 0)
    # the great bell, resting on its timbers
    bx, by = -1.62, -1.15; bz = metal("#7a5a34", .35, .8, dark="#1f2a22"); lathe([(0, .74), (.1, .74), (.17, .7), (.2, .6), (.23, .35), (.3, .14), (.38, .03), (.39, 0), (.36, 0), (.3, .06)], bz, 80, 5, (bx, by, .14)); [ring(r, .009, bz, (bx, by, .14 + z)) for r, z in ((.385, .035), (.29, .18), (.283, .2), (.218, .5), (.213, .52))]; [at(tube([(-.05, 0, 0), (-.06, 0, .08), (.06, 0, .08), (.05, 0, 0)], .018, bz), (bx, by, .87), (0, 0, a)) for a in (0, H)]; [box(1., .13, .14, wood("#5a4028", "X", .8, worn=.4), (bx, by + s * .22, 0), .01) for s in (-1, 1)]; S.obst.append((bx, by, 0, .45)); textobj("1889", .07, .01, bz, (bx, by - .235, .62), (H + .1, 0, 0))
    # pew ends and rope
    pw = wood("#5b3219", "X", .3, .5)
    box(1.5, .04, .5, pw, (1.45, -1.2, .4), .01); box(1.5, .36, .035, pw, (1.45, -1.38, .4), .008); [box(.05, .46, .92 if q else .6, wood("#4a2614", "Z", .3, .5), (x, -1.34, 0), .02) for x, q in ((.7, 1), (2.2, 1))]; S.obst.append((1.45, -1.2, 0, .1)); fill(.8, 2.1, -1.52, -1.24, .435, [bstack(2), bstack(3), lambda: papers_("music", 1, .18), lambda: wbasket(.1, .08)], 3)
    c = rope([(-.95, -1.5, .02), (-.75, -1.7, .025), (-.5, -1.5, .025), (-.75, -1.35, .03), (-.95, -1.55, .04), (-.7, -1.72, .045), (-.45, -1.52, .05), (-.7, -1.3, .05), (-.98, -1.45, .05), (-1.05, -1.2, .3), (-1.02, -1.1, 1.2), (-1.0, -1.05, 3.4)], .013); S.obst.append((-.72, -1.52, 0, .26))
    box(.9, 1.5, .012, image("rug_red.png", .95, .5, age=.4, repeat=(1, 1)), (.0, -1.5, .0), .003); put(gift(.2, .16, .12), .55, -1.72, 0, .3); put(crate(.34, .26, .2), .1, -1.05, 0, .2) if False else None
    top(-.92, .92, -.64, -.2, .985, 1.8, .35); top(-.6, 1.5, -1.95, -.95, .013, 2.4, .35); top(.78, 2.1, -1.54, -1.24, .436, 1., .4); wall(-.98, -.64, 1.3, 2.5, -.01, .4); wall(.64, .98, 1.3, 2.5, -.01, .4); wall(-.5, .5, 1.1, 1.36, -.01, .35); wall(-1.9, -1.2, 2.2, 2.55, -.01, .3); wall(1.2, 1.9, 2.2, 2.55, -.01, .3)
    area((0, -.2, 2.1), (0, -2, .0), 1., 26, "#7fa0ff"); point((-.7, -.6, 1.55), 3, "#ffa550", .08); point((.7, -.6, 1.55), 3, "#ffa550", .08); area((.8, -4.6, 3.3), (0, 0, 1), 3, 60, "#ffd6a6"); area((-3, -3, 2.4), (-.5, -.5, .8), 1.4, 22, "#8caaf0"); world("#46567e", .3); camera((0, -4.8, 2.0), (0, -.1, 1.15), 35.5)
CHAPEL = "handbell skeleton_key locket coin letter horseshoe gear feather star_ornament ring tuning_fork watch violin holly cardinal ribbon_spool photograph spectacles pinecone trumpet lantern jingle_bell matchbox hourglass nutcracker stamp thimble".split()

MORNING = "toy_train snow_globe nutcracker teapot candy_cane bow harmonica violin ornament spinning_top camera chess_knight mitten watch jingle_bell cardinal paintbrush domino metronome bottle_ship star_ornament skeleton_key ring spectacles ticket pinecone".split()
PLACES = {"parlor": (parlor, PARLOR, 11, 1.4), "workshop": (workshop, WORKSHOP, 22, 1.3), "lane": (lane, LANE, 33, 1.5), "depot": (depot, DEPOT, 44, 1.3), "store": (store, STORE, 55, 1.4), "attic": (attic, ATTIC, 66, 1.35), "chapel": (chapel, CHAPEL, 77, 1.1), "morning": (lambda: parlor(True), MORNING, 88, .7)}

# ================================================================ hiding things
def idpass(path, w, statics=True):
    sc = bpy.context.scene; vl = bpy.context.view_layer; keep = [(o, o.hide_render) for o in bpy.data.objects]
    m = bpy.data.materials.get("IDM")
    if not m: b = NB("IDM"); e = b.n("Emission", Color=b.n("ObjectInfo").outputs["Color"], Strength=1.); b.t.links.new(e.outputs[0], b.out.inputs[0]); m = b.m
    ids = {}
    for i, h in enumerate(S.hid):
        for o in h["g"].meshes(): ids[o.name] = i + 1
    for o in bpy.data.objects:
        if o.type == "LIGHT": o.hide_render = True
        if o.type != "MESH": continue
        k = ids.get(o.name, 0); o.color = ((k % 16) / 15, (k // 16) / 15, 1. if k else 0, 1)
        if k == 0 and (not statics or o in SEE): o.hide_render = True
    vl.material_override = m; c = sc.cycles; old = (c.samples, c.use_denoising, c.use_adaptive_sampling, sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure, sc.render.resolution_x, sc.render.resolution_y, c.pixel_filter_type, sc.world.node_tree.nodes["Background"].inputs[1].default_value)
    c.samples = 1; c.use_denoising = False; c.use_adaptive_sampling = False; sc.view_settings.look = "None"; sc.view_settings.view_transform = "Raw"; sc.view_settings.exposure = 0; sc.render.resolution_x = w; sc.render.resolution_y = w * 9 // 16; c.pixel_filter_type = "BOX"; c.filter_width = .01; sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0; sc.render.dither_intensity = 0
    render(path)
    vl.material_override = None; c.samples, c.use_denoising, c.use_adaptive_sampling = old[:3]; sc.view_settings.view_transform = old[3]; sc.view_settings.look = old[4]; sc.view_settings.exposure = old[5]; sc.render.resolution_x, sc.render.resolution_y = old[6:8]; c.pixel_filter_type = "BLACKMAN_HARRIS"; c.filter_width = 1.5; sc.world.node_tree.nodes["Background"].inputs[1].default_value = old[9]
    for o, h in keep: o.hide_render = h
    from PIL import Image
    a = np.asarray(Image.open(path).convert("RGB")).astype(int); ids_ = np.where(a[..., 2] > 200, np.rint(a[..., 0] / 17).astype(int) + 16 * np.rint(a[..., 1] / 17).astype(int), 0); Image.fromarray(ids_.astype(np.uint8)).save(path); return ids_

def hide(h):
    """find h a new spot"""
    nm = h["name"]; info = items.REG[nm]; tot = [s for s in S.surf if s["w"] > 0]
    for t in range(400):
        s = R.choices(tot, [q["w"] for q in tot])[0]; sc = S.scale * u(.88, 1.1)
        if s["k"] == "wall":
            if not info["wall"]: continue
            g = h["up"]; k = g.scale * sc; W, HH = g.size.x * k, g.size.z * k
            if s["x1"] - s["x0"] < W or s["z1"] - s["z0"] < HH * .9: continue
            x, z = u(s["x0"] + W / 2, s["x1"] - W / 2), u(s["z0"], max(s["z0"], s["z1"] - HH)); r = max(W, HH) * .5
            if not all(abs(y - s["y"]) > .3 or math.hypot(x - a, z + HH / 2 - b) > (r + q) * .95 for a, b, y, q in S.wobst): continue
            loc = (x, s["y"] - g.size.y * k / 2 - .004, z); tilt = u(-.25, .25); g2 = g; rot = (0, tilt, 0); ob = ("w", (x, z + HH / 2, s["y"], r))
        else:
            g = h["ly"] if (h["ly"] and R.random() < .6) else h["up"]; k = g.scale * sc; r = max(g.size.x, g.size.y) * k / 2; mn = min(g.size.x, g.size.y) * k / 2
            if g.size.z * k > s["hmax"] or s["y1"] - s["y0"] < mn * 1.6 or s["x1"] - s["x0"] < 2 * r: continue
            x, y = u(s["x0"] + r, s["x1"] - r), u(s["y0"] + mn * .8, max(s["y0"] + mn * .8, s["y1"] - mn * .8)); rr = (r + mn) / 2
            if not free(x, y, s["z"], rr, .92): continue
            z = s["z"] + (S.g(x, y) - s["z"] - .008 if hasattr(S, "g") and s["z"] == .06 else 0); loc = (x, y, z + .001); rot = (0, 0, u(-.7, .7) if s["y1"] - s["y0"] > .25 else u(-.25, .25)); g2 = g; ob = ("t", (x, y, s["z"], rr))
        cam = bpy.context.scene.camera; cc = wcv(bpy.context.scene, cam, Vector(loc) + Vector((0, 0, g2.size.z * k / 2)))
        if not (.035 < cc.x < .965 and .05 < cc.y < .95): continue
        for q in (h["up"], h["ly"]):
            if q: q.root.location = (0, 0, -50)
        g2.root.location = loc; g2.root.rotation_euler = rot; g2.root.scale = (k,) * 3; h["g"] = g2; h["ob"] = ob; (S.wobst if ob[0] == "w" else S.obst).append(ob[1]); return True
    return False
def unhide(h):
    if h.get("ob"): (S.wobst if h["ob"][0] == "w" else S.obst).remove(h["ob"][1]); h["ob"] = None

def main():
    name = sys.argv[1]; W = int(sys.argv[2]); spp = int(sys.argv[3]); out = sys.argv[4]; draft = len(sys.argv) > 5; os.makedirs(out, exist_ok=True)
    reset(); fn, names, seed, ex = PLACES[name]; R.seed(seed); setup(W, W * 9 // 16, spp, exposure=ex); props.AVOID.update(names); fn(); S.wobst = []; t0 = time.time()
    for n in names:
        up = items.build(n); ly = items.build(n, True) if items.REG[n]["lie"] else None; h = dict(name=n, up=up, ly=ly, g=up); S.hid.append(h)
        if not hide(h): print("no room", n)
    for it in range(16):
        a = idpass("/tmp/id_%s.png" % name, 1280); f = idpass("/tmp/idf_%s.png" % name, 1280, False); bad = []
        for i, h in enumerate(S.hid):
            v = (a == i + 1).sum(); w = max(1, (f == i + 1).sum()); need = 175
            h["vis"] = v / w; h["px"] = int(v)
            ys, xs = np.nonzero(a == i + 1)
            edge = len(xs) and (xs.min() < 8 or xs.max() > 1271 or ys.min() < 8 or ys.max() > 711 - 8)
            if v < need or v / w < .5 or edge: bad.append(h)
        print("pass", it, "to move:", [(h["name"], h["px"], round(h["vis"], 2)) for h in bad], flush=True)
        if not bad: break
        for h in bad: unhide(h)
        for h in bad: hide(h)
    good = [h for h in S.hid if h not in bad]
    print("scene ready", round(time.time() - t0), "s; objects", len(bpy.data.objects))
    ids = idpass(out + "/%s_id.png" % name, W); meta = []
    for i, h in enumerate(S.hid):
        ys, xs = np.nonzero(ids == i + 1)
        if h in good and len(xs): meta.append(dict(id=i + 1, name=h["name"], label=items.REG[h["name"]]["label"], box=[int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1], px=int(len(xs)), vis=round(float(h["vis"]), 2)))
    json.dump(meta, open(out + "/%s.json" % name, "w"), indent=1)
    t = time.time(); render(out + "/%s.png" % name); print("full", round(time.time() - t))
    if draft: return
    for h in S.hid:
        for o in h["g"].meshes(): o.hide_render = True
    t = time.time(); render(out + "/%s_clean.png" % name); print("clean", round(time.time() - t))
main()
