# build_klem.py — pergelangan v8: strap 36 x 2 mm DIJEPIT RATA antara wadah dan pelat bawah, 4 sekrup M2 dari bawah.
# Bahan: Wadah_MPU_v7_LED.stl (terowongan U terbuka). Hasil: Wadah_MPU_v8_klem.stl + Penjepit_Strap_v8.stl
# Jalankan: python3 build_klem.py   (butuh numpy, trimesh, manifold3d)
import os, numpy as np, trimesh, manifold3d as m3
D = os.path.dirname(os.path.abspath(__file__))
STRAP_T, STRAP_W = 2.0, 36.0
RIB_Z = 3.0                       # sisi bawah rusuk di langit-langit terowongan (v7)
PAD_TOP = RIB_Z - STRAP_T + 0.1   # 1.1 -> celah antara pad dan rusuk 1.9 mm (strap 2 mm sedikit terjepit)
PLATE_T = 2.0                     # pelat di bawah z=0
SCREWS = [(sx*22.0, sy*12.6) for sx in (-1, 1) for sy in (-1, 1)]   # di luar lebar strap (|x|>18)
POST_R, PILOT_R, PILOT_TOP, CB_R, CB_DEPTH, CLR_R = 2.5, 0.85, 5.2, 2.1, 1.3, 1.2
OUT_X, OUT_Y, OUT_R = 59.6, 33.6, 2.2
PAD_X, PAD_Y = 23.5, 16.0
def man(tm): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(tm.vertices, np.float32), tri_verts=np.asarray(tm.faces, np.uint32)))
def tri(mf):
    ms = mf.to_mesh(); return trimesh.Trimesh(np.asarray(ms.vert_properties)[:, :3], np.asarray(ms.tri_verts), process=True)
def cyl(x, y, r, z0, z1, n=48): return m3.Manifold.cylinder(z1-z0, r, r, n).translate([x, y, z0])
def rrect(x, y, r, z0, z1):
    cs = [cyl(sx*(x/2-r), sy*(y/2-r), r, z0, z1) for sx in (-1, 1) for sy in (-1, 1)]
    return m3.Manifold.batch_hull(cs)
# ---- wadah ----
SRC = os.path.join(D, "Wadah_MPU_v7_LED.stl")
if not os.path.exists(SRC): SRC = os.path.join(D, "_to_delete", "Wadah_MPU_v7_LED.stl")   # atau buat ulang lewat build_mpu7.py
w = trimesh.load(SRC, process=True)
W = man(w)
posts = [cyl(x, y, POST_R, 0.0, 3.95) for x, y in SCREWS]   # tiang mulai dari bed (z=0): tercetak tanpa penyangga
for p in posts: W = W + p
for x, y in SCREWS: W = W - cyl(x, y, PILOT_R, -0.1, PILOT_TOP, 32)
tw = tri(W); tw.export(os.path.join(D, "Wadah_MPU_v8_klem.stl"))
# ---- pelat penjepit (z -2..+PAD_TOP, lalu digeser ke bed z=0) ----
P = rrect(OUT_X, OUT_Y, OUT_R, -PLATE_T, 0.0)
P = P + m3.Manifold.cube([2*PAD_X, 2*PAD_Y, PAD_TOP+0.2]).translate([-PAD_X, -PAD_Y, -0.2])
for x, y in SCREWS:
    P = P - cyl(x, y, POST_R+0.4, 0.0, PAD_TOP+0.3, 40)   # pad longgar di sekitar tiang
    P = P - cyl(x, y, CLR_R, -PLATE_T-0.1, PAD_TOP+0.3, 32) - cyl(x, y, CB_R, -PLATE_T-0.1, -PLATE_T+CB_DEPTH, 32)
tp = tri(P); tp.apply_translation([0, 0, PLATE_T]); tp.export(os.path.join(D, "Penjepit_Strap_v8.stl"))
for n, t in (("wadah", tw), ("pelat", tp)):
    print(n, "watertight", t.is_watertight, "vol", round(t.volume, 1), "bounds", t.bounds.round(2).tolist())
