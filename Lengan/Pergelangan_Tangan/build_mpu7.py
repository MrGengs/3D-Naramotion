# build_mpu7.py — Wadah pergelangan NaraMotion v7: hanya MPU + LED strip 3 pin
# Jalankan:  blender --factory-startup --background --python build_mpu7.py
# Bagian bawah (terowongan strap, rusuk, kaki, lantai z<=5.2) diambil utuh dari v6.
import bpy, bmesh, math, os

DIR = os.environ.get("NARA_DIR", "/home/mrgengs/Downloads/Naramotionv3/Lengan/Pergelangan_Tangan")
SRC_V6 = os.path.join(DIR, "versi_lama_v6_gulungan_kabel", "Wadah_MPU_v6_akrilik.stl")
if not os.path.exists(SRC_V6):
    SRC_V6 = os.path.join(DIR, "Wadah_MPU_v6_akrilik.stl")

# ---------------- PARAMETER (mm) ----------------
# Terowongan strap: v6 = 3,2 mm, rusuk 0,8 -> celah 2,4. STRAP_LIFT menaikkan semua di atas
# z=2,33 (rusuk, lantai, dinding) sehingga celah bersih = 2,4 + STRAP_LIFT.
STRAP_LIFT = 0.6                          # -> terowongan 3,8 mm, celah bersih di bawah rusuk 3,0 mm
L = STRAP_LIFT
STRAP_BAR = 0.0                           # 0 = terowongan U terbuka di bawah: strap bisa dibuka dan diluruskan (tebal strap 2 mm, lebar 36 mm)
OUT_X, OUT_Y, OUT_R = 59.6, 33.6, 2.2     # dinding luar = ukuran akrilik & tutup
WALL   = 2.0
Z_FLOOR, Z_TOP = 5.2 + L, 14.2 + L                # lantai dalam, bibir atas wadah
ACR_T, LID_T = 2.0, 2.0                   # akrilik, tutup
# MPU (GY-521 ~21.2 x 16.4)
MPU_X0, MPU_X1 = 2.2, 24.0                # 21.8
MPU_Y0, MPU_Y1 = -14.8, 2.2               # 17.0
MPU_GUIDE_Z = 9.2 + L                         # tinggi dinding pemandu kiri kantong MPU
PLUG_Z_BOTTOM = 12.7 + L                      # ujung plug penekan MPU (sama dgn v6)
PLUG_CLR = 0.4
# LED strip 3 pin (WS2812B 10 mm, 60 LED/m -> 16,7 mm per LED)
LED_X0, LED_X1 = -24.0, 24.0              # panjang alur 48 mm (maks. 2 LED @60/m + ruang solder,
                                          # atau 3 LED @144/m bila lebar strip <=10,8)
LED_Y0, LED_Y1 = 4.0, 14.8                # lebar alur 10,8
SHELF_Z = 11.2 + L                            # alas strip -> permukaan LED ~1 mm di bawah akrilik
RAIL_Z, RAIL_X0 = 12.6 + L, -16.0             # rel penahan; x<-16 dibiarkan terbuka utk kabel ke pad strip
# Sekrup M2 x 10 di 4 sudut
HOLES = [(sx*26.2, sy*12.6) for sx in (-1, 1) for sy in (-1, 1)]
PILOT_D, PILOT_DEPTH, CLEAR_D = 1.7, 8.0, 2.4
BOSS_R = 2.0
# Lubang kabel masuk dari lengan (dinding kiri)
SLOT_Y0, SLOT_Y1, SLOT_Z0 = -9.5, -2.5, 8.2 + L
# Jendela cahaya di tutup (di atas strip)
WIN_X0, WIN_X1, WIN_Y0, WIN_Y1 = -23.5, 23.5, 4.6, 14.2
SEG = 24

def rrect_pts(x0, x1, y0, y1, r):
    r = max(0.0, min(r, (x1-x0)/2-1e-3, (y1-y0)/2-1e-3))
    if r <= 0:
        return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    pts = []
    for cx, cy, a0 in ((x1-r,y0+r,-90),(x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180)):
        for i in range(SEG+1):
            a = math.radians(a0 + 90*i/SEG)
            pts.append((cx+r*math.cos(a), cy+r*math.sin(a)))
    return pts

def prism(name, pts, z0, z1):
    bm = bmesh.new()
    b = [bm.verts.new((x,y,z0)) for x,y in pts]
    t = [bm.verts.new((x,y,z1)) for x,y in pts]
    n = len(pts)
    bm.faces.new(list(reversed(b))); bm.faces.new(t)
    for i in range(n):
        j = (i+1) % n
        bm.faces.new((b[i], b[j], t[j], t[i]))
    bm.normal_update()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    return ob

def box(name, x0, x1, y0, y1, z0, z1, r=0.0):
    return prism(name, rrect_pts(x0, x1, y0, y1, r), z0, z1)

def cyl(name, cx, cy, rad, z0, z1, n=48):
    return prism(name, [(cx+rad*math.cos(2*math.pi*i/n), cy+rad*math.sin(2*math.pi*i/n)) for i in range(n)], z0, z1)

def boolean(target, tool, op):
    m = target.modifiers.new("b", "BOOLEAN"); m.operation = op; m.solver = "EXACT"; m.object = tool
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(tool, do_unlink=True)
    return target

def merge(target, tools, op):
    for t in tools:
        boolean(target, t, op)
    return target

def export(ob, path):
    bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True, apply_modifiers=True)

def build():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    hx, hy = OUT_X/2, OUT_Y/2
    ix, iy = hx-WALL, hy-WALL

    # ---- bagian bawah dari v6 (z <= 5.2) ----
    bpy.ops.wm.stl_import(filepath=SRC_V6)
    low = bpy.context.selected_objects[0]; low.name = "Wadah_MPU_v7"
    if L:
        for v in low.data.vertices:          # geser monoton: hanya dinding kaki yang memanjang
            if v.co.z > 2.33:
                v.co.z += L
    boolean(low, box("cut", -40, 40, -30, 30, -1, Z_FLOOR), "INTERSECT")

    # ---- bagian atas baru ----
    up = box("upper", -hx, hx, -hy, hy, Z_FLOOR-0.2, Z_TOP, OUT_R)
    boolean(up, box("cav", -ix, ix, -iy, iy, Z_FLOOR, Z_TOP+1, OUT_R-WALL+0.5), "DIFFERENCE")
    adds = [
        box("shelf", LED_X0-0.4, LED_X1, MPU_Y1, iy+0.1, Z_FLOOR-0.1, SHELF_Z),
        box("rail",  RAIL_X0, LED_X1, MPU_Y1, LED_Y0, SHELF_Z-0.1, RAIL_Z),
        box("blokKanan", LED_X1, ix+0.1, -iy-0.1, iy+0.1, Z_FLOOR-0.1, Z_TOP),
        box("pemanduMPU", MPU_X0-1.5, MPU_X0, -iy-0.1, MPU_Y1+0.1, Z_FLOOR-0.1, MPU_GUIDE_Z),
    ] + [cyl(f"boss{i}", x, y, BOSS_R, Z_FLOOR-0.1, Z_TOP) for i,(x,y) in enumerate(HOLES) if x < 0]
    merge(up, adds, "UNION")
    cuts = [cyl(f"pilot{i}", x, y, PILOT_D/2, Z_TOP-PILOT_DEPTH, Z_TOP+1, 32) for i,(x,y) in enumerate(HOLES)]
    cuts.append(box("slotKabel", -hx-1, -ix+0.3, SLOT_Y0, SLOT_Y1, SLOT_Z0, Z_TOP+1, 0.8))
    merge(up, cuts, "DIFFERENCE")
    boolean(low, up, "UNION")
    if STRAP_BAR > 0:                        # tutup sisi bawah terowongan: kaki kiri-kanan disambung batang
        boolean(low, box("batang", -29.0, 29.0, -17.0, 17.0, -STRAP_BAR, 0.0, OUT_R), "UNION")
        low.data.transform(__import__("mathutils").Matrix.Translation((0, 0, STRAP_BAR)))

    # ---- tutup (dibuat posisi rakit, lalu dibalik utk dicetak) ----
    zl = Z_TOP + ACR_T
    lid = box("Tutup_MPU_v7", -hx, hx, -hy, hy, zl, zl+LID_T, OUT_R)
    merge(lid, [box("plug", MPU_X0+PLUG_CLR, MPU_X1-PLUG_CLR, MPU_Y0+PLUG_CLR, MPU_Y1-PLUG_CLR,
                    PLUG_Z_BOTTOM, zl+0.1, 0.5)], "UNION")
    merge(lid, [cyl(f"c{i}", x, y, CLEAR_D/2, zl-1, zl+LID_T+1, 32) for i,(x,y) in enumerate(HOLES)] +
               [box("jendela", WIN_X0, WIN_X1, WIN_Y0, WIN_Y1, zl-1, zl+LID_T+1, 1.0)], "DIFFERENCE")
    # rotasi 180 deg pada sumbu X (BUKAN cermin): muka luar ke bed, plug ke atas
    lid.data.transform(__import__("mathutils").Matrix.Rotation(math.pi, 4, "X"))
    zmin = min(v.co.z for v in lid.data.vertices)
    lid.data.transform(__import__("mathutils").Matrix.Translation((0, 0, -zmin)))

    return low, lid

def check(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    nm = sum(1 for e in bm.edges if not e.is_manifold)
    vol = bm.calc_volume(); bm.free()
    co = [v.co for v in ob.data.vertices]
    return {"tris": len(ob.data.polygons), "non_manifold_edges": nm, "vol_mm3": round(vol, 1),
            "min": [round(min(c[i] for c in co), 2) for i in range(3)],
            "max": [round(max(c[i] for c in co), 2) for i in range(3)]}

def acrylic_svg(path):
    W, H = OUT_X, OUT_Y
    def X(x): return x + W/2
    def Y(y): return H/2 - y                       # tampak atas, sumbu y SVG ke bawah
    def rr(x0, x1, y0, y1, r):
        return (f'<rect x="{X(x0):.3f}" y="{Y(y1):.3f}" width="{x1-x0:.3f}" height="{y1-y0:.3f}" '
                f'rx="{r}" ry="{r}"/>')
    s = [f'<?xml version="1.0" encoding="UTF-8"?>',
         f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">',
         f'<title>Akrilik pergelangan NaraMotion v7 {W} x {H} x 2 mm (tampak atas)</title>',
         '<g id="POTONG" fill="none" stroke="#000000" stroke-width="0.01">',
         rr(-W/2, W/2, -H/2, H/2, OUT_R)]   # tanpa jendela MPU (akrilik polos seperti lengan)
    s += [f'<circle cx="{X(x):.3f}" cy="{Y(y):.3f}" r="{CLEAR_D/2}"/>' for x, y in HOLES]
    s += ['</g>', '</svg>']
    open(path, "w").write("\n".join(s))

if __name__ == "__main__" or True:
    w, t = build()
    res = {"wadah": check(w), "tutup": check(t)}
    if os.environ.get("NARA_EXPORT", "1") == "1":
        export(w, os.path.join(DIR, "Wadah_MPU_v7_LED.stl"))
        export(t, os.path.join(DIR, "Tutup_MPU_v7_datar.stl"))
        acrylic_svg(os.path.join(DIR, "pergelangan.svg"))
    print("NARA_RESULT", res)
