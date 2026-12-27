"""A snowy valley at dusk: used outside windows, in frames and on photographs."""
import sys; sys.path.insert(0, '.')
from props import *
from mathutils import noise
W = int(sys.argv[1]) if len(sys.argv) > 1 else 1600
reset(); setup(W, W * 9 // 16, 40, exposure=.35)
def hgt(x, y):
    v = Vector((x * .035, y * .035, 1.3)); m = max(0, (y - 45) / 60)
    return noise.fractal(v, 1., 2., 5) * 2.2 + max(0, abs(x) - 8 - y * .12) * .16 + m ** 1.3 * (26 + 24 * noise.fractal(Vector((x * .022, y * .02, 4)), .9, 2.1, 6)) - 1.2 * math.exp(-((x + sin(y * .12) * 5) / 4) ** 2)
terrain(260, 200, hgt, 260, snow(.3), (0, 95, 0))
src = [fir(6 + i, (0, 0, -300), True, i + 1, .8, .24 + .03 * (i % 3))[0] for i in range(4)]
colls = []
for i, r0 in enumerate(src):
    c = bpy.data.collections.new("t%d" % i)
    for o in [r0] + list(r0.children):
        bpy.context.scene.collection.objects.unlink(o); c.objects.link(o)
    r0.location = (0, 0, 0); colls.append(c)
r = random.Random(4); n = 0
while n < 620:
    y = r.uniform(12, 120); x = r.uniform(-.75, .75) * (y + 14); road = abs(x + sin(y * .12) * 5)
    if road < 4 + r.random() * 4 or (y < 34 and abs(x) < 7): continue
    if noise.noise(Vector((x * .06, y * .06, 9))) < -.12 + (.15 if y < 50 else 0): continue
    e = bpy.data.objects.new("i", None); e.instance_type = "COLLECTION"; e.instance_collection = r.choice(colls); link(e); e.location = (x, y, hgt(x, y) - .3); s = r.uniform(.55, 1.25); e.scale = (s, s, s * r.uniform(.9, 1.25)); e.rotation_euler = (0, 0, r.uniform(0, 6)); n += 1
def cabin(x, y, s, rot):
    z = hgt(x, y) - .2; w = wood("#4a2c1a", "X", .8, f=.4); g = [box(5, 4, 2.6, w), extrude([[(-3., 0), (3., 0), (0, 2.1)]], 4.2, w, 0, (0, 2.1, 2.6), (H, 0, 0)), box(.8, .8, 2.6, brick(f=.6), (1.3, .6, 3))]
    for k in (-1, 1): q = snowlump(3.9, 5., .4, (k * 1.6, 0, 3.72), (0, k * .62, 0), 3 + k, .3, snow(.5)); g.append(q)
    for wx in (-1.4, 1.4): g += [box(.8, .1, .9, glow("#ffb050", 9), (wx, -2., 1.), 0), box(.95, .06, .06, w, (wx, -2.06, 1.42)), box(.06, .06, .9, w, (wx, -2.06, 1.))]
    g += [box(.9, .1, 1.9, wood("#2a1810", "Z", .7), (0, -2., 0))]; gg = Group(g); gg.place((x, y, z), rot, s); l = point((x, y - 3.4 * s, z + 1.3), 60, "#ffa040", .5)
cabin(5.5, 27, 1., -.35); cabin(-9, 48, 1.1, .3); cabin(13, 62, 1.2, -.2); cabin(2, 74, 1.1, 0)
ch = [box(4, 7, 4, paint("#cfc8ba", .7), (0, 0, 0)), box(2.2, 2.2, 7, paint("#cfc8ba", .7), (0, -3.6, 0)), lathe([(0, 11.5), (1.75, 7)], paint("#3a3f4a", .7), 4, loc=(0, -3.6, 0), rot=(0, 0, pi / 4)), box(.7, .1, 1.3, glow("#ffc46a", 8), (0, -4.75, 4.6), 0), box(.12, .12, 1, gold(), (0, -3.6, 11.4)), box(.55, .12, .12, gold(), (0, -3.6, 11.95))]
Group(ch).place((-3.2, 60, hgt(-3.2, 60) - 1.6), .25, 1.05)
b = NB("sky"); g = b.n("TexCoord").outputs["UV"]; sp = b.n("SeparateXYZ", Vector=g); cl = b.noise(b.coord("UV", (3, 9, 1)), 2.2, 8, .6)
col = b.mix(b.ramp(cl, [(.45, (0,)), (.75, (.55,))]), b.ramp(sp.outputs[1], [(.28, hx("#e8a888")), (.4, hx("#b58aa0")), (.6, hx("#51658f")), (.95, hx("#1c2c52"))]), hx("#d9a9a0")); e = b.n("Emission", Color=col, Strength=1.1); b.t.links.new(e.outputs[0], b.out.inputs[0])
box(520, 1, 200, b.m, (0, 210, -20), 0)
w = bpy.data.lights.new("sun", "SUN"); w.energy = 1.1; w.angle = .1; w.color = hx("#ffb08a"); o = link(bpy.data.objects.new("sun", w)); o.rotation_euler = (1.2, 0, 1.25); world("#5f7fc0", .55)
camera((0, -9, 5.2), (0, 40, 5.4), 32); render("/tmp/vista.png")
