# build_baut_lengan.py — baut cetak M2 x 10 (dipotong ke 5,5) untuk Penjepit_Strap_Lengan.stl (5 buah: 4 dipakai + 1 cadangan). Sama dgn baut pergelangan.
# Kepala (d3.9 x 1.3) muat di dudukan terbenam pelat (d4.2 x 1.3); badan akar d1.6 + ulir kasar, puncak ulir d2.2.
# Pilot di wadah d1.7 -> ulir "memotong" sendiri 0.25 mm. Dicetak: sisi slot menempel ke bed, badan menghadap ke atas.
import os, math, numpy as np, trimesh, manifold3d as m3
D = os.path.dirname(os.path.abspath(__file__))
HEAD_R, HEAD_H = 2.1, 1.3
ROOT_R, LOBE_R, PITCH = 0.95, 0.30, 0.8     # puncak ulir r = 1.25 (d2.5); celah pelat d2.7
SHANK = 10.0                                  # sengaja panjang: dipotong sendiri ke 5,5 mm (maks. aman, ujung z 0,99 vs lantai rongga 1,72)
SLOT_W, SLOT_D = 0.8, 0.6
CS = m3.CrossSection
def bolt():
    prof = CS.circle(ROOT_R, 48) + CS.circle(LOBE_R, 24).translate([ROOT_R, 0])
    turns = SHANK / PITCH
    th = m3.Manifold.extrude(prof, SHANK, int(turns*16), 360.0*turns)           # ulir heliks 1 jalur
    env = m3.Manifold.cylinder(SHANK-0.8, 1.45, 1.45, 48) + m3.Manifold.cylinder(0.8, 1.45, 0.7, 48).translate([0, 0, SHANK-0.8])
    th = th ^ env                                                                  # ujung mengerucut
    head = m3.Manifold.cylinder(HEAD_H, HEAD_R, HEAD_R, 64)
    b = head + th.translate([0, 0, HEAD_H-0.01])
    slot = m3.Manifold.cube([2*HEAD_R+1, SLOT_W, SLOT_D]).translate([-HEAD_R-0.5, -SLOT_W/2, -0.01])
    return b - slot
B = bolt()
parts = [B.translate([i*7.0, 0, 0]) for i in range(5)]
allb = parts[0]
for p in parts[1:]: allb = allb + p
ms = allb.to_mesh(); t = trimesh.Trimesh(np.asarray(ms.vert_properties)[:, :3], np.asarray(ms.tri_verts), process=True)
t.export(os.path.join(D, "Baut_M2x10_lengan_cetak_x5.stl"))
one = B.to_mesh(); t1 = trimesh.Trimesh(np.asarray(one.vert_properties)[:, :3], np.asarray(one.tri_verts), process=True)
print("5 baut watertight", t.is_watertight, "bounds", t.bounds.round(2).tolist(), "| 1 baut vol", round(t1.volume, 2), "mm3, watertight", t1.is_watertight, "tri", len(t1.faces))
