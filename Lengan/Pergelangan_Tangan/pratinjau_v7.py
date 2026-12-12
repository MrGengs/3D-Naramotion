# Membuat pratinjau v7 + akrilik (DXF/PDF) dari STL & parameter build_mpu7.py
import numpy as np, math, sys, os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch

D = sys.argv[1]

def load_stl(p):
    b = open(p, "rb").read()
    n = int.from_bytes(b[80:84], "little")
    a = np.frombuffer(b, dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), count=n, offset=84)
    return a["v"].astype(float)

def section(T, axis, c):
    """segmen potongan bidang (axis = c). return list (p,q) dalam 2 sumbu lain"""
    other = [i for i in range(3) if i != axis]
    d = T[:, :, axis] - c
    segs = []
    for tri, dd in zip(T, d):
        if (dd > 0).all() or (dd < 0).all():
            continue
        pts = []
        for i in range(3):
            j = (i + 1) % 3
            if (dd[i] > 0) != (dd[j] > 0):
                t = dd[i] / (dd[i] - dd[j])
                p = tri[i] + t * (tri[j] - tri[i])
                pts.append(p[other])
        if len(pts) == 2:
            segs.append(pts)
    return np.array(segs)

def draw(ax, segs, **kw):
    from matplotlib.collections import LineCollection
    ax.add_collection(LineCollection(segs, **kw))

W = load_stl(os.path.join(D, "Wadah_MPU_v7_LED.stl"))
L = load_stl(os.path.join(D, "Tutup_MPU_v7_datar.stl"))

fig = plt.figure(figsize=(15, 10))
ax1 = fig.add_axes([0.04, 0.42, 0.55, 0.52])
ax2 = fig.add_axes([0.63, 0.42, 0.35, 0.52])
ax3 = fig.add_axes([0.04, 0.05, 0.42, 0.30])
ax4 = fig.add_axes([0.53, 0.05, 0.42, 0.30])

# ---- tampak atas wadah ----
draw(ax1, section(W, 2, 13.5), colors="k", linewidths=1.2)
draw(ax1, section(W, 2, 8.0), colors="0.6", linewidths=0.8, linestyles=":")
ax1.add_patch(Rectangle((-24.2, 4.0), 48.2, 10.8, fc="#ffd54f", alpha=.45, ec="#e6a700"))
for i in range(3):
    ax1.add_patch(Circle((-24.2 + 2 + 8.35 + 16.7*i, 9.4), 2.5, fc="white", ec="#e6a700"))
ax1.text(0, 9.4, "ALUR LED STRIP 3 PIN  48 x 10,8 mm\n(alas strip z=11,8 -> ~1 mm di bawah akrilik)", ha="center", va="center", fontsize=8.5)
ax1.add_patch(Rectangle((2.2, -14.8), 21.8, 17.0, fc="#64b5f6", alpha=.35, ec="#1565c0"))
ax1.text(13.1, -6.3, "KANTONG MPU\n21,8 x 17 mm\n(GY-521)", ha="center", va="center", fontsize=9)
ax1.text(-13, -6.3, "ruang kabel\n(VCC, GND, SDA, SCL, DIN)", ha="center", va="center", fontsize=8.5, color="0.3")
ax1.annotate("lubang kabel\ndari ESP lengan\n7 x 6 mm", xy=(-29, -6), xytext=(-35, -14), fontsize=8,
             arrowprops=dict(arrowstyle="->", color="r"), color="r", ha="center")
for x, y in [(sx*26.2, sy*12.6) for sx in (-1, 1) for sy in (-1, 1)]:
    ax1.add_patch(Circle((x, y), 0.85, fc="none", ec="g", lw=1.2))
ax1.text(26.2, 16.0, "M2 x 10 (4x)", fontsize=7.5, color="g", ha="center")
ax1.set_title("Wadah v7 tampak atas (garis hitam z=13,5; titik abu z=8). Kiri ke lengan.", fontsize=10)
ax1.set_xlim(-38, 32); ax1.set_ylim(-19, 19); ax1.set_aspect("equal"); ax1.grid(alpha=.25)

# ---- tutup ----
draw(ax2, section(L, 2, 1.0), colors="k", linewidths=1.0)
draw(ax2, section(L, 2, 3.5), colors="#1565c0", linewidths=1.2)
ax2.text(0, 9.4*-1, "jendela cahaya LED", ha="center", fontsize=8)
ax2.text(13.1, 6.3, "plug penekan MPU", ha="center", fontsize=8, color="#1565c0")
ax2.set_title("Tutup v7 (posisi cetak: muka luar di bed, plug ke atas)", fontsize=10)
ax2.set_xlim(-31, 31); ax2.set_ylim(-19, 19); ax2.set_aspect("equal"); ax2.grid(alpha=.25)

# ---- potongan ----
draw(ax3, section(W, 0, 12.0), colors="k", linewidths=1.0)
ax3.set_title("Potongan melintang x = 12 (kiri: kantong MPU, kanan: alur LED)", fontsize=10)
ax3.axhline(14.8, color="c", lw=.6); ax3.axhline(16.8, color="c", lw=.6); ax3.text(-17.5, 15.2, "akrilik 2 mm", fontsize=7, color="c")
ax3.set_xlim(-18.5, 18.5); ax3.set_ylim(-0.5, 17); ax3.set_aspect("equal"); ax3.grid(alpha=.25)
draw(ax4, section(W, 1, 9.0), colors="k", linewidths=1.0)
ax4.set_title("Potongan memanjang y = 9 (alur LED)", fontsize=10)
ax4.set_xlim(-31, 31); ax4.set_ylim(-0.5, 15.5); ax4.set_aspect("equal"); ax4.grid(alpha=.25)
fig.savefig(os.path.join(D, "v7_pratinjau.png"), dpi=90)

# ---- akrilik: PDF skala 1:1 + DXF R12 ----
OX, OY, R = 59.6, 33.6, 2.2
holes = [(sx*26.2, sy*12.6) for sx in (-1, 1) for sy in (-1, 1)]
win = (2.2, 24.0, -14.8, 2.2, 0.5)
inch = 25.4
f2 = plt.figure(figsize=((OX+20)/inch, (OY+20)/inch))
a = f2.add_axes([0, 0, 1, 1]); a.set_xlim(-OX/2-10, OX/2+10); a.set_ylim(-OY/2-10, OY/2+10); a.axis("off")
a.add_patch(FancyBboxPatch((-OX/2+R, -OY/2+R), OX-2*R, OY-2*R, boxstyle=f"round,pad={R}", fc="none", ec="k", lw=.3))
x0, x1, y0, y1, r = win
a.add_patch(FancyBboxPatch((x0+r, y0+r), x1-x0-2*r, y1-y0-2*r, boxstyle=f"round,pad={r}", fc="none", ec="k", lw=.3))
for x, y in holes: a.add_patch(Circle((x, y), 1.2, fc="none", ec="k", lw=.3))
a.text(-OX/2, -OY/2-6, f"Akrilik pergelangan v7 {OX:g} x {OY:g} x 2 mm, skala 1:1 (cetak 100%)", fontsize=5)
f2.savefig(os.path.join(D, "pergelangan.pdf"))

def rr_dxf(x0, x1, y0, y1, r):
    e = []
    e += [("LINE", (x0+r, y0, x1-r, y0)), ("LINE", (x1, y0+r, x1, y1-r)),
          ("LINE", (x1-r, y1, x0+r, y1)), ("LINE", (x0, y1-r, x0, y0+r))]
    e += [("ARC", (x1-r, y0+r, r, 270, 360)), ("ARC", (x1-r, y1-r, r, 0, 90)),
          ("ARC", (x0+r, y1-r, r, 90, 180)), ("ARC", (x0+r, y0+r, r, 180, 270))]
    return e
ents = rr_dxf(0, OX, 0, OY, R)
ents += rr_dxf(x0+OX/2, x1+OX/2, y0+OY/2, y1+OY/2, r)
ents += [("CIRCLE", (x+OX/2, y+OY/2, 1.2)) for x, y in holes]
out = ["0", "SECTION", "2", "HEADER", "9", "$INSUNITS", "70", "4", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
for t, v in ents:
    out += ["0", t, "8", "POTONG"]
    if t == "LINE":
        out += ["10", f"{v[0]:.4f}", "20", f"{v[1]:.4f}", "30", "0", "11", f"{v[2]:.4f}", "21", f"{v[3]:.4f}", "31", "0"]
    elif t == "ARC":
        out += ["10", f"{v[0]:.4f}", "20", f"{v[1]:.4f}", "30", "0", "40", f"{v[2]:.4f}", "50", f"{v[3]}", "51", f"{v[4]}"]
    else:
        out += ["10", f"{v[0]:.4f}", "20", f"{v[1]:.4f}", "30", "0", "40", f"{v[2]:.4f}"]
out += ["0", "ENDSEC", "0", "EOF"]
open(os.path.join(D, "pergelangan.dxf"), "w").write("\n".join(out) + "\n")
print("ok", len(W), len(L))
