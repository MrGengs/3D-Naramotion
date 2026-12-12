# Versi GESPER JEPIT: casing diklik ke muka gesper, 4 tab berkait menangkap sudut belakang pelat (tanpa lem) (lihat bagian DUDUKAN GESPER di bawah)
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

# ===== DUDUKAN GESPER (12 Des): dasar melengkung R154 + ceruk pola + bibir pengarah, direkat VHB =====
R=154.0                       # jari-jari muka gesper (A=71, h rata2 4,15)
GB=40.5/2                     # setengah tinggi gesper (B=40,5)
LIP_GAP,LIP_T=0.05,1.2                # celah 0,05: di cetakan FDM jadi rapat, tab ikut menjepit tepi pelat
T_PLAT=5.2                            # tebal pelat muka di tepi
HOOK_Z=T_PLAT+0.1                     # kait mulai di bawah sudut belakang pelat
HOOK_IN=0.2                           # jorokan pelat cuma 0,2-0,3 mm -> kait 0,2 mm (jangan melebihi jorokan)
TABS=[(-25.0,-9.0),(9.0,25.0)]       # 2 tab jepit per sisi, lebar 16 mm (sisanya celah supaya tab lentur)
FL_TOP=1.2                    # tebal sayap minimum di puncak lengkung
SAD_Y=GB+LIP_GAP+LIP_T
POLA_Y0=27.8/2-0.5            # pola mulai di |y|=13,9 (C=27,8), margin 0,5
POLA_X=49.0/2+1.0             # panjang pola D=49
CERUK=0.5
def cylY(r,n=720): return Manifold.cylinder(80,r,r,n).translate((0,0,-40)).rotate((90,0,0)).translate((0,0,-R))
gesper=cylY(R)
sad=box(-hx,hx,-SAD_Y,SAD_Y,-3.6,FL_TOP)-gesper
def warp(M):                          # bangun di bingkai datar (muka gesper = z0) lalu lengkungkan R
    return M.refine_to_length(1.0).warp(lambda v:(v[0],v[1],v[2]+np.sqrt(R*R-v[0]**2)-R))
def tab_side(sg,x0,x1):
    yi=GB+LIP_GAP
    lipf=box(x0,x1,yi,yi+LIP_T,-(HOOK_Z+0.9),0.5)
    tri=CrossSection([[(yi+0.01,-HOOK_Z),(GB-HOOK_IN,-HOOK_Z),(GB-HOOK_IN,-HOOK_Z-0.3),(yi+0.01,-HOOK_Z-0.9)]])
    hook=tri.extrude(x1-x0).transform([[0,0,1,x0],[1,0,0,0],[0,1,0,0]])
    m=lipf+hook
    return m if sg>0 else m.mirror((0,1,0))
lips=[warp(tab_side(sg,x0,x1)) for sg in(1,-1) for x0,x1 in TABS]
lip=lips[0]
for l in lips[1:]: lip=lip+l
pola=(box(-POLA_X,POLA_X,POLA_Y0,GB+0.5,-8,1)+box(-POLA_X,POLA_X,-GB-0.5,-POLA_Y0,-8,1))^cylY(R+CERUK)
body=body+sad+lip-pola
t=body.to_mesh(); m=trimesh.Trimesh(t.vert_properties[:,:3],t.tri_verts,process=True)
m.export(os.path.join(HERE,'Casing_Pinggul_Gesper_Jepit.stl')); print(m.bounds.round(2).tolist(),m.is_watertight,round(m.volume,1))
