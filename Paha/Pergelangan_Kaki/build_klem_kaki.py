# build_klem_kaki.py — PERGELANGAN KAKI: sama dgn pergelangan tangan v8 (MPU + LED strip), strap 38 x 1 mm (tangan: 36 x 2).
# Wadah_MPU_Kaki.stl = salinan Lengan/Pergelangan_Tangan/Wadah_MPU_v8_klem.stl (tidak diubah).
# Yang baru: Penjepit_Strap_Kaki.stl -> pad dinaikkan supaya celah jepit 0,9 mm (strap 1 mm sedikit terjepit).
# Lebar 38 muat di antara tiang sekrup (tiang r2,5 di |x|=22 -> bebas 39 mm, 0,5 mm/sisi; tiang jadi pengarah strap).
import os, numpy as np, trimesh, manifold3d as m3
D = os.path.dirname(os.path.abspath(__file__))
STRAP_T, STRAP_W = 1.0, 38.0
RIB_Z = 3.0                       # sisi bawah rusuk langit-langit terowongan (wadah v7/v8)
PAD_TOP = RIB_Z - STRAP_T + 0.1   # 2.1 -> celah 0,9 mm
PLATE_T = 2.0
SCREWS = [(sx*22.0, sy*12.6) for sx in (-1, 1) for sy in (-1, 1)]
POST_R, CB_R, CB_DEPTH, CLR_R = 2.5, 2.1, 1.3, 1.2
OUT_X, OUT_Y, OUT_R = 59.6, 33.6, 2.2
PAD_X, PAD_Y = 23.5, 16.0
def tri(mf):
    ms = mf.to_mesh(); return trimesh.Trimesh(np.asarray(ms.vert_properties)[:, :3], np.asarray(ms.tri_verts), process=True)
def cyl(x, y, r, z0, z1, n=48): return m3.Manifold.cylinder(z1-z0, r, r, n).translate([x, y, z0])
def rrect(x, y, r, z0, z1):
    return m3.Manifold.batch_hull([cyl(sx*(x/2-r), sy*(y/2-r), r, z0, z1) for sx in (-1, 1) for sy in (-1, 1)])
P = rrect(OUT_X, OUT_Y, OUT_R, -PLATE_T, 0.0)
P = P + m3.Manifold.cube([2*PAD_X, 2*PAD_Y, PAD_TOP+0.2]).translate([-PAD_X, -PAD_Y, -0.2])
for x, y in SCREWS:
    P = P - cyl(x, y, POST_R+0.4, 0.0, PAD_TOP+0.3, 40)
    P = P - cyl(x, y, CLR_R, -PLATE_T-0.1, PAD_TOP+0.3, 32) - cyl(x, y, CB_R, -PLATE_T-0.1, -PLATE_T+CB_DEPTH, 32)
tp = tri(P); tp.apply_translation([0, 0, PLATE_T]); tp.export(os.path.join(D, "Penjepit_Strap_Kaki.stl"))
print("pelat kaki watertight", tp.is_watertight, "bounds", tp.bounds.round(2).tolist(), "celah jepit", round(RIB_Z-PAD_TOP, 2))
