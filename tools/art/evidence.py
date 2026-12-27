"""Close-up portraits of objects for story pages, achievements and buttons. usage: python3 evidence.py <out folder>"""
import sys; sys.path.insert(0, ".")
from items import *
OUTD = sys.argv[1]; os.makedirs(OUTD, exist_ok=True); names = sys.argv[2:] or "letter skeleton_key watch ticket padlock photograph handbell music_box jingle_bell whistle coin locket gear magnifier teacup ring violin ice_skate star_ornament".split()
for n in names:
    reset(); setup(512, 512, 40, exposure=1.); sc = bpy.context.scene; sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"
    if n == "watch": disc.__globals__["disc"] = (lambda f: lambda t, r, **k: f("clock3" if t == "clock1" else t, r, **k))(disc)   # stopped at 9:47
    g = build(n); k = 1 / max(g.size); g.root.scale = (k,) * 3; g.root.rotation_euler = (0, 0, {"letter": .15, "watch": .2, "ticket": .12, "photograph": -.12, "music_box": .5, "ice_skate": .3, "teacup": .2}.get(n, .25)); h = g.size.z * k
    area((-1.6, -2, 2.4), (0, 0, h / 2), 1.1, 110, "#ffe0b8"); area((2, -1, 1.2), (0, 0, h / 2), 1., 34, "#a9c4ff"); area((0, 1.6, 2.4), (0, 0, h / 2), .8, 50, "#fff0dc"); world("#8c94a4", .6)
    camera((0, -5, h / 2 + 1.1), (0, 0, h / 2), 140 if h > .62 or True else 160); bpy.context.scene.camera.data.lens = 36 * 5.1 / 1.18; render(OUTD + "/ev_%s.png" % n)
