"""Background of the web edition: a Lichtenberg figure, the trace that an electric discharge leaves in an insulator.
The tree comes from dla.c (diffusion-limited aggregation, which shares its fractal geometry with the
dielectric breakdown model of Niemeyer, Pietronero and Wiesmann, 1984). Branch width grows with the number
of particles that hang below a branch, so the main channels read thick and the tips fade out.
Usage: python3 -I background.py tree.txt out.jpg"""
import sys
import numpy as np
import cairocffi as cairo
import cv2

tree = np.loadtxt(sys.argv[1], dtype=np.int64)
x, y, par = tree[:, 0].astype(float), tree[:, 1].astype(float), tree[:, 2]
n = len(x)
size = np.ones(n)
for i in range(n - 1, -1, -1):          # children are always added after their parent
    if par[i] >= 0:
        size[par[i]] += size[i]

W, H = 2400, 1500
k = 2.6                                   # grid cell -> pixels; the figure is larger than the canvas
CX, CY = 0.74 * W, 0.18 * H               # strike point
x = (x - x[0]) * k + CX
y = (y - y[0]) * k + CY
rng = np.random.default_rng(3)
# low-frequency storm air: periodic fBm through FFT, cool mist with a darker band where the discharge starts
f = np.fft.fftfreq(H)[:, None] ** 2 + np.fft.fftfreq(W)[None, :] ** 2
f[0, 0] = 1
noise = np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((H, W))) / f ** 1.1))
noise = (noise - noise.mean()) / noise.std()
gy = np.linspace(0, 1, H)[:, None]
base = np.array([236, 239, 242], float)           # mist  (RGB)
storm = np.array([196, 204, 219], float)          # cloud
t = np.clip(0.30 * np.exp(-gy * 2.2) + 0.12 * noise, 0, 1)[..., None]
img = base * (1 - t) + storm * t

surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
c = cairo.Context(surf)
c.set_line_cap(cairo.LINE_CAP_ROUND)
order = np.argsort(size)
for i in order:
    p = par[i]
    if p < 0:
        continue
    s = size[i]
    wdt = 0.5 + 0.30 * np.log1p(s) ** 1.55
    a = min(0.92, 0.06 + 0.11 * np.log1p(s))
    dist = np.hypot(x[i] - CX, y[i] - CY)
    m = min(1.0, (dist / 520) ** 1.4)       # vermilion at the strike point, indigo further out
    c.set_source_rgba((200 * (1 - m) + 0x1B * m) / 255, (64 * (1 - m) + 0x2A * m) / 255, (44 * (1 - m) + 0x52 * m) / 255, a)
    c.set_line_width(wdt)
    c.move_to(x[i], y[i]); c.line_to(x[p], y[p]); c.stroke()
buf = np.frombuffer(surf.get_data(), np.uint8).reshape(H, W, 4).astype(float) / 255
alpha = buf[..., 3:4]
ink = buf[..., 2::-1] / np.maximum(alpha, 1e-6) * 255   # unpremultiplied colour of the strokes (cairo stores BGRA)
# glow: blurred alpha at quarter size, tinted indigo-violet
small = cv2.resize(buf[..., 3], (W // 4, H // 4), interpolation=cv2.INTER_AREA)
glow = cv2.resize(cv2.GaussianBlur(small, (0, 0), 6), (W, H))[..., None]
img = img * (1 - 0.35 * glow) + np.array([90, 96, 170], float) * 0.35 * glow
img = img * (1 - 0.70 * alpha) + ink * 0.70 * alpha
# hot cores of the three strikes at the top edge: vermilion
yy, xx = np.ogrid[:H, :W]
d = np.exp(-(((xx - CX) / 46) ** 2 + ((yy - CY) / 46) ** 2))[..., None]
img = img * (1 - 0.8 * d) + np.array([200, 64, 44], float) * 0.8 * d
img += rng.normal(0, 2.2, img.shape)       # grain
cv2.imwrite(sys.argv[2], cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 82])
print("written", sys.argv[2])
