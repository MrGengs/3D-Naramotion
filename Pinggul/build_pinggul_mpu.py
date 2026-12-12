# Pinggul = hanya MPU6050 + LED strip (seperti pergelangan), dasar RATA untuk ikat pinggang yang DILEM.
# Ukuran luar = akrilik/tutup pergelangan (59.6 x 33.6, R2.2) -> akrilik & tutup pergelangan dipakai langsung.
import trimesh, numpy as np, os
from manifold3d import CrossSection, Manifold
HERE=os.path.dirname(os.path.abspath(__file__))
OUT_X,OUT_Y,OUT_R=59.6,33.6,2.2; WALL=2.0
Z_FLOOR,Z_TOP=1.6,10.6                 # lantai 1.6 mm (dasar lem), rongga 9 mm (sama dgn pergelangan)
D=5.8-Z_FLOOR                           # geseran dari desain pergelangan (lantai 5.8)
CH=0.8                                  # chamfer tepi bawah
MPU_X0,MPU_X1,MPU_Y0,MPU_Y1=2.2,24.0,-14.8,2.2
LED_X0,LED_X1,LED_Y0,LED_Y1=-24.0,24.0,4.0,14.8
SHELF_Z=11.8-D; RAIL_Z=13.2-D; RAIL_X0=-16.0; GUIDE_Z=9.8-D
HOLES=[(sx*26.2,sy*12.6) for sx in(-1,1) for sy in(-1,1)]
PILOT_R,PILOT_DEPTH,BOSS_R=0.85,8.0,2.0
# Lubang kabel HORIZONTAL, tembus dinding PANJANG (sisi y negatif, sisi kantong MPU), kabel masuk lurus dari samping
SLOT_X0,SLOT_X1,SLOT_Z0,SLOT_Z1=-16.0,-9.0,Z_FLOOR+1.0,Z_FLOOR+5.0   # 7 mm lebar x 4 mm tinggi, tepi bawah 1 mm di atas lantai
hx,hy=OUT_X/2,OUT_Y/2; ix,iy=hx-WALL,hy-WALL
def rr(w,h,r): return CrossSection.square((w-2*r,h-2*r),center=True).offset(r,circular_segments=48)
def box(x0,x1,y0,y1,z0,z1): return Manifold.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
def cyl(x,y,r,z0,z1,n=48): return Manifold.cylinder(z1-z0,r,r,n).translate((x,y,z0))
# badan luar: chamfer bawah 0.8 + dinding sampai Z_TOP
base=Manifold.batch_hull([rr(OUT_X-2*CH,OUT_Y-2*CH,max(OUT_R-CH,0.3)).extrude(0.01),
                          rr(OUT_X,OUT_Y,OUT_R).extrude(0.01).translate((0,0,CH))])
body=base+rr(OUT_X,OUT_Y,OUT_R).extrude(Z_TOP-CH).translate((0,0,CH))
body=body-rr(2*ix,2*iy,OUT_R-WALL+0.5).extrude(Z_TOP+1-Z_FLOOR).translate((0,0,Z_FLOOR))
adds=[box(LED_X0-0.4,LED_X1,MPU_Y1,iy+0.1,Z_FLOOR-0.1,SHELF_Z),
      box(RAIL_X0,LED_X1,MPU_Y1,LED_Y0,SHELF_Z-0.1,RAIL_Z),
      box(LED_X1,ix+0.1,-iy-0.1,iy+0.1,Z_FLOOR-0.1,Z_TOP),
      box(MPU_X0-1.5,MPU_X0,-iy-0.1,MPU_Y1+0.1,Z_FLOOR-0.1,GUIDE_Z)]+\
     [cyl(x,y,BOSS_R,Z_FLOOR-0.1,Z_TOP) for x,y in HOLES if x<0]
for a in adds: body=body+a
for x,y in HOLES: body=body-cyl(x,y,PILOT_R,Z_TOP-PILOT_DEPTH,Z_TOP+1,32)
body=body-box(SLOT_X0,SLOT_X1,-hy-1,-iy+0.3,SLOT_Z0,SLOT_Z1)
t=body.to_mesh(); m=trimesh.Trimesh(t.vert_properties[:,:3],t.tri_verts,process=True)
m.export(os.path.join(HERE,'Casing_Pinggul_MPU.stl')); print(m.bounds.round(2).tolist(),m.is_watertight,round(m.volume,1))
