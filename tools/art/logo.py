"""The title in brass letters. usage: python3 logo.py <font.ttf> <out.png>"""
import sys; sys.path.insert(0, ".")
from scenes_util import *
reset(); setup(1600, 600, 64, exposure=1.05); sc = bpy.context.scene; sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"
def word(t, size, y, m, d=.05):
    cu = bpy.data.curves.new("x", "FONT"); cu.body = t; cu.size = size; cu.extrude = d; cu.bevel_depth = size * .018; cu.bevel_resolution = 4; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.space_character = 1.03; cu.font = bpy.data.fonts.load(os.path.abspath(sys.argv[1]), check_existing=True); cu.resolution_u = 24
    from lib import _tomesh
    return at(_tomesh(bpy.data.objects.new("x", cu), m, 30), (0, y, 0))
word("Frosted Lane", .5, .13, gold(rough=.22, tarnish=.55)); word("FINDS", .235, -.3, silver(rough=.2, tarnish=.3))
for s in (-1, 1): box(.75, .012, .02, brass(), (s * .95, -.3, 0), .004)
c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = 3.9; o = link(bpy.data.objects.new("c", c)); o.location = (0, -.6, 10); o.rotation_euler = (Vector((0, -.03, 0)) - Vector((0, -.6, 10))).to_track_quat("-Z", "Y").to_euler(); sc.camera = o
area((-1.5, 2., 3), (0, 0, 0), 1.4, 170, "#ffe6c0"); area((2.5, -1.5, 2.5), (0, 0, 0), 1.2, 60, "#a4c0ff"); area((0, 1.2, 4), (0, 0, 0), .5, 40, "#ffffff"); world("#7c88a0", .5); render(os.path.abspath(sys.argv[2]))
