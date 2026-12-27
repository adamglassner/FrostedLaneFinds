"""3D pieces for the puzzles and menus, rendered straight down onto transparency."""
import sys; sys.path.insert(0, ".")
from scenes_util import *
OUTD = sys.argv[1]; os.makedirs(OUTD, exist_ok=True); only = sys.argv[2:] 

def shot(name, w, h, unit=1., film=True, spp=48, ex=.3, lights=True, z=0, warm="#ffe2bc"):
    """orthographic, looking down -Z; 1 unit = the picture's height"""
    sc = bpy.context.scene; setup(w, h, spp, exposure=ex + .85); sc.render.film_transparent = film; sc.render.image_settings.color_mode = "RGBA" if film else "RGB"
    c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = unit * max(w, h) / h; o = link(bpy.data.objects.new("c", c)); o.location = (0, 0, 20); sc.camera = o
    if lights: area((-1.6, 1.6, 2.6), (0, 0, 0), 1.2, 75, warm); area((2.2, -.6, 2.2), (0, 0, 0), 1.2, 22, "#a9c0f0"); world("#8890a0", .45)
    if not only or name in only: render(OUTD + "/" + name + ".png")

def lay(o): return o
# gears: same tooth size for every wheel so they really mesh. 1 unit = picture height = (teeth+4)*module
for n in (10, 14, 18, 22, 28):
    if only and "gear%d" % n not in only: continue
    reset(); m = 1 / (n + 4); R0 = n * m / 2 + m * .8; br = metal(*{10: ("#c9964a", .22), 14: ("#b9b4aa", .2), 18: ("#c57a48", .24), 22: ("#caa04a", .24), 28: ("#a8803a", .3)}[n], .35, 3)
    holes = [circ(m * 1.0, 24)]; k = {10: 0, 14: 4, 18: 5, 22: 5, 28: 6}[n]; r1, r2 = m * 2.6, R0 - m * 3.3
    for i in range(k):
        a0 = 2 * pi * i / k; w = pi / k; holes.append([(r * math.cos(a0 + t), r * math.sin(a0 + t)) for r, t in [(r1, -w * .45)] + [(r2, -w * .78 + w * 1.56 * j / 12) for j in range(13)] + [(r1, w * .45)]])
    extrude([gearpoly(R0, n, m * 1.7)] + holes, .035, br, .004); lathe([(m * 1.0, 0), (m * 2.2, 0), (m * 2.2, .055), (m * 1.0, .055)], brass(), 48); ring(R0 - m * 2.6, m * .16, br, (0, 0, .035)); shot("gear%d" % n, 40 * (n + 4) // 4 * 2 // 1 // 2 * 1 if False else (n + 4) * 14, (n + 4) * 14)
# axle peg and board screw
if not only or "peg" in only:
    reset(); cyl(.3, .06, iron(c="#4a4a4c"), bev=.02); cyl(.17, .3, silver(), bev=.04); shot("peg", 96, 96)
# copper pipes: arms towards N,E,S,W
for bits in ((1,), (0, 2), (0, 1), (0, 1, 2), (0, 1, 2, 3)):
    nm = "pipe_" + "".join("nesw"[b] for b in bits)
    if only and nm not in only: continue
    reset(); cp = metal("#c4713f", .2, .45, 4, "#3a4a3a"); bs = brass(); d = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    box(1, 1, .02, iron(c="#23282b", rough=.7, tarnish=.3), (0, 0, -.2), .0) if False else None
    if bits == (0, 1): tube([(0, .5, 0), (0, .22, 0), (.0, .04, 0), (.04, 0, 0), (.22, 0, 0), (.5, 0, 0)], .105, cp, bres=10, res=20)
    else:
        for b in bits: x, y = d[b]; tube([(0, 0, 0), (x * .5, y * .5, 0)], .105, cp, smooth=False, bres=10)
        if len(bits) != 2: ball(.17 if len(bits) > 1 else .2, cp if len(bits) > 1 else bs, (0, 0, 0))
        if len(bits) == 1: ball(.11, glass("#fff3df", .05), (0, 0, .13), (1, 1, .5)); ring(.12, .022, bs, (0, 0, .15))
    for b in bits:
        x, y = d[b]; [cyl(.14, .06, bs, (x * q, y * q, 0), (H, 0, H if x else 0), .015) for q in ((.46,) if y >= 0 and x >= 0 else (.52,))] if False else None
        q = .40; cyl(.142, .075, bs, (x * q, y * q, 0), (0 if False else H * (-1 if y > 0 else 1) if y else 0, H * x if x else 0, 0), .015)
    shot(nm, 256, 256)
# bronze bell seen from the front
if not only or "bell" in only:
    reset(); bz = metal("#a87a3c", .24, .6, 2, dark="#2a2a1a"); Group(lathe([(0, .80), (.1, .8), (.17, .76), (.2, .66), (.23, .4), (.3, .17), (.4, .04), (.41, 0), (.38, 0), (.3, .07)], bz, 96, 5), [ring(r, .008, bz, (0, 0, z)) for r, z in ((.40, .045), (.295, .2), (.287, .22), (.215, .56), (.21, .58))], tube([(-.07, 0, .78), (-.08, 0, .92), (.08, 0, .92), (.07, 0, .78)], .028, bz), ball(.07, iron(), (0, 0, -.01))).root.rotation_euler = (-H, 0, 0)
    bpy.context.view_layer.update(); [setattr(o, "location", o.location + Vector((0, -.45, 0))) for o in bpy.data.objects if o.type == "EMPTY"]; shot("bell", 320, 340, 1.1)
# magnifier hint icon, wax seal, brass dial, buttons
if not only or "dial" in only:
    reset(); lathe([(0, .02), (.36, .02), (.38, .05), (.44, .06), (.47, .03), (.48, 0)], brass(rough=.3), 96); lathe([(0, .021), (.35, .021)], paint("#efe4c8", .5), 64); [cyl(.014, .02, iron(), (.415 * math.cos(a), .415 * math.sin(a), .05)) for a in (.78, 2.35, 3.92, 5.5)]; shot("dial", 300, 300)
if not only or "seal" in only:
    reset(); blob([(.0, 0, 0, .36, .36, .05)] + [(.3 * math.cos(a), .3 * math.sin(a), 0, .13, .11, .05) for a in (0, .8, 1.5, 2.4, 3.1, 3.9, 4.8, 5.6)], paint("#7d1015", .22, .1, coat=.7), .02); lathe([(0, .03), (.24, .03), (.27, .06), (.3, .05)], paint("#7d1015", .22, .1, coat=.7), 64); extrude([star(6, .19, .06)], .06, paint("#7d1015", .22, .1, coat=.7), .012); shot("seal", 300, 300)
# surfaces
def desk(extra=True):
    for i in range(9): box(2.2, .148, .03, wood("#5a3319", "X", .35, .35), (0, -.6 + i * .15, -.03), .004)
if not only or "desk" in only:
    reset(); desk(); r = R
    import items
    def it(n, x, y, a, s=1.): g = items.build(n, True); g.root.location = (x, y, 0); g.root.rotation_euler = (0, 0, a); g.root.scale = (g.scale * s,) * 3
    p = papers_("map", 1, .62)[0]; p.root.location = (-.72, .3, 0); p.root.rotation_euler = (0, 0, .25); p = papers_("letter", 2, .3)[0]; p.root.location = (.8, -.3, 0); p.root.rotation_euler = (0, 0, -.3); p = papers_("newspaper", 1, .34)[0]; p.root.location = (-.82, -.38, 0); p.root.rotation_euler = (0, 0, -.12)
    it("magnifier", -.7, .1, .7, 1.2); it("fountain_pen", .74, -.12, 1.0, 1.1); it("watch", .8, .25, .3, 1.2); it("skeleton_key", .7, .42, 1.9, 1.1); it("pinecone", -.84, .43, 0, 1.1); it("spectacles", -.8, -.2, .4); it("holly", .86, .44, .5, 1.1); it("teacup", -.45, .44, .2, 1.1); it("candy_cane", .45, .45, 1.3); it("photograph", .84, .06, -.2, 1.2)
    area((-.5, .9, 1.6), (0, 0, 0), .4, 26, "#ffd19a"); area((1.5, -1, 1.6), (0, 0, 0), 1, 6, "#8caaf0"); world("#4a5570", .3); shot("desk", 1920, 1080, 1., False, 40, .55, False)
if not only or "paper" in only:
    reset(); g = terrain(1.36, .96, lambda x, y: .004 * math.sin(x * 5 + y * 3) + .003 * math.sin(y * 11) + .012 * max(0, abs(x) - .6) ** 2 * 30, 100, paint("#e3d2a8", .85, .25, 2, .55), (0, 0, 0)); shot("paper", 1120, 790, 1., True, 40, .35)
if not only or "board" in only:
    reset(); [box(1.5, .108, .03, wood("#4a2a16", "X", .4, .35), (0, -.43 + .111 * i, 0), .006) for i in range(9)]; bb = brass(tarnish=.7)
    for s in (-1, 1): box(1.56, .035, .05, bb, (0, s * .475, 0), .008); box(.035, .95, .05, bb, (s * .765, 0, 0), .008)
    for x in (-.765, .765):
        for y in (-.475, .475): cyl(.028, .06, bb, (x, y, 0), bev=.008)
    shot("board", 1600, 1000, 1., True, 40, .2)
if not only or "slate" in only:
    reset(); box(1.6, 1, .03, iron(c="#2b3236", rough=.55, tarnish=.35), (0, 0, 0), .02); bb = brass(tarnish=.7)
    for x in (-.75, .75):
        for y in (-.45, .45): cyl(.022, .05, bb, (x, y, 0), bev=.008)
    shot("slate", 1600, 1000, 1., True, 32, .3)
if not only or "plate" in only:   # brass name plate used for buttons
    reset(); box(1, .2, .03, metal("#8a6a38", .32, .75, 3), (0, 0, 0), .02, seg=4); box(.95, .15, .036, paint("#1f2a2e", .4, .2, 3, coat=.4), (0, 0, 0), .012, seg=3); [cyl(.008, .045, brass(), (s * .485, 0, 0), bev=.003) for s in (-1, 1)]; shot("plate", 520, 108, .2077, True, 40, .35)
