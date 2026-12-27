"""Scene state, surfaces and shared furniture."""
import sys, json, time; sys.path.insert(0, ".")
from props import *
import props, items
import numpy as np
from math import sin, cos
H = pi / 2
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

