"""Menu pictures, the stained-glass puzzle, icon, installer pictures and store covers, all made from the renders.
usage: python3 ui_art.py <renders> <logo_raw.png> <assets> <installer/assets> <store>"""
import sys, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
SRC, LOGO, A, INST, STORE = sys.argv[1:6]; rng = np.random.default_rng(5); [os.makedirs(d, exist_ok=True) for d in (A + "/art", INST, STORE)]
def noise(w, h, s, o=5):
    out = np.zeros((h, w), np.float32); a = 1
    for i in range(o): k = max(2, int(s / 2 ** i)); out += a * cv2.resize(rng.random((h // k + 3, w // k + 3), np.float32), (w, h), interpolation=cv2.INTER_CUBIC); a *= .55
    out -= out.min(); return out / out.max()
vista = Image.open(SRC + "/vista.png").convert("RGB"); vista.save(A + "/art/vista.jpg", quality=92)
# --- frost over the glass
w, h = 1600, 900; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); e = np.maximum(abs(xx / w - .5), abs(yy / h - .5)) * 2; n = noise(w, h, 160, 7); fine = noise(w, h, 9, 3); feather = np.abs(np.sin(xx * .05 + n * 26) * np.cos(yy * .045 - n * 22)); a = np.clip(.55 + .5 * e + .5 * (n - .5) + .16 * feather, 0, .985); v = 205 + 45 * fine * feather
Image.fromarray(np.dstack([v * .93, v * .97, np.clip(v * 1.03, 0, 255), a * 255]).astype(np.uint8)).save(A + "/art/frost.png")
# --- the frame around the picture: dark wood from the desk render
d = Image.open(SRC + "/desk.png").convert("RGB"); d.save(A + "/art/desk.jpg", quality=91); c = d.crop((560, 300, 1360, 750)).resize((1920, 1080), 3); c = ImageEnhance.Brightness(c).enhance(.5); c.save(A + "/art/wood.jpg", quality=90)
s = np.zeros((270, 480, 4), np.uint8); y, x = np.mgrid[0:270, 0:480] / np.array([270, 480]).reshape(2, 1, 1); s[..., 0], s[..., 1], s[..., 2] = 5, 8, 18; s[..., 3] = np.clip(70 + 150 * np.clip((y - .45) * 1.6, 0, 1) ** 1.2 + 90 * (abs(x - .5) * 2) ** 2.4, 0, 215); Image.fromarray(s).save(A + "/art/shade.png")
# --- logo with snow resting on the letters
L = np.asarray(Image.open(LOGO)).astype(np.float32); al = L[..., 3] / 255; hh, ww = al.shape; solid = (al > .5).astype(np.uint8); topedge = np.zeros_like(solid); topedge[4:] = solid[4:] & (1 - solid[:-4]); run = cv2.erode(topedge, np.ones((1, 7), np.uint8)); run[int(hh * .56):] = 0
thick = 3 + 11 * noise(ww, hh, 46, 3)[0:1].repeat(hh, 0); snow = np.zeros((hh, ww), np.float32)
for k in range(1, 14): sh = np.zeros_like(run); sh[:-k] = run[k:]; snow = np.maximum(snow, sh * (thick > k))
snow = np.maximum(snow, cv2.dilate(run, np.ones((4, 5), np.uint8))); snow = np.clip((cv2.GaussianBlur(snow.astype(np.float32), (0, 0), 2.6) - .3) * 3, 0, 1); lit = cv2.GaussianBlur(snow, (0, 0), 3); sy = np.gradient(lit, axis=0); col = np.dstack([np.clip(232 + sy * 260, 150, 255), np.clip(239 + sy * 200, 170, 255), np.clip(250 + sy * 110, 200, 255)])
k = snow[..., None]; rgb = L[..., :3] * (1 - k) + col * k; out_a = np.maximum(al, snow); shd = cv2.GaussianBlur(out_a, (0, 0), 14) * .75; fa = out_a + shd * (1 - out_a); rgb = (rgb * out_a[..., None] + np.array([6, 9, 20]) * (shd * (1 - out_a))[..., None]) / np.maximum(fa, 1e-4)[..., None]; logo = Image.fromarray(np.dstack([rgb, fa * 255]).clip(0, 255).astype(np.uint8)); logo = logo.crop(logo.getbbox()); logo.save(A + "/art/logo.png")
# --- the rose window: the valley in colored glass, a star above
N = 1100; q = vista.crop((int(vista.width * .27), 0, int(vista.width * .27) + vista.height, vista.height)).resize((N, N), 3); q = np.asarray(ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(q).enhance(1.65)).enhance(1.15)).enhance(1.9)).astype(np.float32)
pts = []; sub = cv2.Subdiv2D((0, 0, N, N)); 
for i in range(26):
    for j in range(26): sub.insert((float(np.clip((j + .5 + rng.uniform(-.42, .42)) * N / 26, 1, N - 2)), float(np.clip((i + .5 + rng.uniform(-.42, .42)) * N / 26, 1, N - 2))))
fac, _ = sub.getVoronoiFacetList([]); g = np.zeros_like(q); lead = np.zeros((N, N), np.uint8)
for f in fac:
    p = f.astype(np.int32); m = np.zeros((N, N), np.uint8); cv2.fillConvexPoly(m, p, 1); b = m > 0
    if b.any(): c = q[b].mean(0) * rng.uniform(.88, 1.16); g[b] = c
    cv2.polylines(lead, [p], True, 255, 5, cv2.LINE_AA)
g = g * .62 + q * .38; tex = noise(N, N, 60, 6)[..., None]; g = g * (.78 + .44 * tex); star = []; sx, sy = N * .5, N * .165
for i in range(16): r = (150 if i % 4 == 0 else 72 if i % 2 == 0 else 24); t = i * np.pi / 8 - np.pi / 2; star.append((sx + r * np.cos(t), sy + r * np.sin(t)))
yy, xx = np.mgrid[0:N, 0:N]; dist = np.hypot(xx - sx, yy - sy); g += np.dstack([255 * np.exp(-dist / 105)] * 3) * np.array([1, .86, .5]); sm = np.zeros((N, N), np.uint8); cv2.fillPoly(sm, [np.array(star, np.int32)], 255, cv2.LINE_AA); g[sm > 0] = np.array([255, 243, 200]) * (.9 + .1 * tex[sm > 0]); lead[cv2.erode(sm, np.ones((5, 5))) > 0] = 0; cv2.polylines(lead, [np.array(star, np.int32)], True, 255, 7, cv2.LINE_AA)
k = (lead / 255.)[..., None]; g = g * (1 - k) + np.array([16, 14, 18]) * k; Image.fromarray(g.clip(0, 255).astype(np.uint8)).save(A + "/art/window.jpg", quality=92)
# --- icon: the magnifier over the snowy cabins
def icon(n=1024):
    b = vista.crop((int(vista.width * .53), int(vista.height * .5), int(vista.width * .53) + int(vista.height * .42), int(vista.height * .92))).resize((n, n), 3); b = ImageEnhance.Brightness(b).enhance(1.25); m = Image.new("L", (n * 2, n * 2), 0); ImageDraw.Draw(m).rounded_rectangle((8, 8, 2 * n - 8, 2 * n - 8), 400, fill=255); m = m.resize((n, n), 3); im = Image.new("RGBA", (n, n)); im.paste(b, (0, 0), m)
    g = Image.open(A + "/art/ev_magnifier.png"); g = g.crop(g.getbbox()); r = int(n * 1.06); g = g.resize((int(g.width * r / g.height), r), 3).rotate(38, 3, True); lens = (int(n * .43), int(n * .41)); zoom = vista.crop((int(vista.width * .585), int(vista.height * .63), int(vista.width * .705), int(vista.height * .63) + int(vista.width * .12))).resize((int(n * .56),) * 2, 3); zoom = ImageEnhance.Brightness(zoom).enhance(1.5)
    a = np.asarray(g)[..., 3]; ys, xs = np.nonzero(a > 128); k = xs < g.width * .75; top = ys < g.height * .55; gx, gy = int(xs[top].mean()), int(ys[top].mean()); mz = Image.new("L", zoom.size, 0); ImageDraw.Draw(mz).ellipse((0, 0, zoom.width - 1, zoom.height - 1), fill=255)
    sh = Image.new("RGBA", (n, n)); sh.paste(Image.new("RGBA", g.size, (0, 0, 0, 150)), (lens[0] - gx + 18, lens[1] - gy + 26), Image.fromarray((np.asarray(g)[..., 3] * .6).astype(np.uint8))); sh = sh.filter(ImageFilter.GaussianBlur(16)); im = Image.alpha_composite(im, sh); im.paste(zoom, (lens[0] - zoom.width // 2, lens[1] - zoom.height // 2), mz); lay = Image.new("RGBA", (n, n)); lay.paste(g, (lens[0] - gx, lens[1] - gy)); arr = np.asarray(lay).copy(); yy, xx = np.mgrid[0:n, 0:n]; inside = np.hypot(xx - lens[0], yy - lens[1]) < zoom.width * .47; arr[inside, 3] = (arr[inside, 3] * .12).astype(np.uint8); im = Image.alpha_composite(im, Image.fromarray(arr)); a = np.asarray(im).copy(); a[..., 3] = np.minimum(a[..., 3], np.asarray(m)); return Image.fromarray(a)
ic = icon(); ic.save("icon-1024.png"); [ic.resize((s, s), 1).save(A + f"/art/icon_{s}.png") for s in (16, 32, 48, 256)]; ic.resize((256, 256), 1).save(INST + "/frostedlane.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
# --- covers for the launcher, and the installer's pictures
def cover(base, w, h, cx, lw, ly, dark=.5):
    b = Image.open(base).convert("RGB"); k = max(w / b.width, h / b.height); b = b.resize((int(b.width * k + 1), int(b.height * k + 1)), 3); x = int(np.clip(b.width * cx - w / 2, 0, b.width - w)); y = (b.height - h) // 2; b = b.crop((x, y, x + w, y + h)); g = np.asarray(b).astype(np.float32); t = np.linspace(0, 1, h)[:, None, None]; g *= 1 - dark * np.clip((t - .45) * 2, 0, 1); b = Image.fromarray(g.astype(np.uint8)); l = logo.resize((lw, int(logo.height * lw / logo.width)), 3); b.paste(l, (int(ly[0] * w - lw / 2), int(ly[1] * h - l.height / 2)), l); return b
P = A + "/art/still_morning.jpg"; P = P if os.path.exists(P) else SRC + "/vista.png"
cover(SRC + "/vista.png", 480, 600, .62, 440, (.5, .84), .85).save(STORE + "/cover.jpg", quality=92); hero = cover(P, 1600, 540, .5, 10, (.0, .0), .0); hero.save(STORE + "/hero.jpg", quality=92); ic.resize((256, 256), 1).save(STORE + "/icon.png")
for s, (a, b) in {100: (164, 314), 150: (246, 459), 200: (328, 604)}.items(): cover(SRC + "/vista.png", a, b, .62, int(a * .93), (.5, .82), .8).save(INST + f"/wizard-frostedlane-{s}.bmp"); ic2 = ic.resize((55 * s // 100,) * 2, 1); bg = Image.new("RGB", ic2.size, "white"); bg.paste(ic2, (0, 0), ic2); bg.save(INST + f"/small-frostedlane-{s}.bmp")
