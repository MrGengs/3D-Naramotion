# build_klem_paha.py — PAHA: casing = Casing_Lengan_tinggi_24.stl (ESP + baterai, klem strap sudah ada: 4 tiang r2,5 di (+-22, +-12,6), terowongan 3,8 mm).
# Yang baru hanya PELAT KLEM untuk belt kulit 17,5 x 3,3 mm (gesper jarum):
# - pad dihapus, 9 garis segitiga (tinggi 0,7) langsung di muka pelat -> celah ke langit-langit 3,1 mm (belt 3,3 sedikit terjepit)
# - garis sepanjang lebar belt + REL SAMPING supaya belt sempit tidak geser di antara tiang (bebas 39 mm)
# Baut sama dgn lengan: Lengan/Baut_M2x10_lengan_cetak_x5.stl (potong ke 5,5 mm).
import trimesh, os
from manifold3d import CrossSection, Manifold
HERE=os.path.dirname(os.path.abspath(__file__))
CX,CY=-23.5,-6.0                      # pusat klem di koordinat casing lengan
TUN=3.8; PLATE_T=2.0
BELT_W,BELT_T=17.5,3.3
RIB_H=0.7; RIB_B=1.6; RIB_N=9; RIB_P=3.0
RAIL_GAP=0.5                          # kelonggaran tiap sisi belt
RAIL_W=1.5; RAIL_TOP=1.0              # rel berhenti 1 mm di bawah langit-langit
SX,SYP=22.0,12.6                      # lubang pelat = lubang pilot casing (44 x 25,2); sebelumnya 10.0 -> tidak pas (13 Des)
def box(x0,x1,y0,y1,z0,z1): return Manifold.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
def cyl(x,y,r,z0,z1,n=48): return Manifold.cylinder(z1-z0,r,r,n).translate((x,y,z0))
rr=CrossSection.square((52-4.4,32-4.4),center=True).offset(2.2,circular_segments=48)
pl=rr.extrude(PLATE_T).translate((0,0,-TUN-PLATE_T))
xi=BELT_W/2+RAIL_GAP
for s in(-1,1):                       # rel samping sepanjang arah belt (Y)
    pl=pl+box(s*xi if s>0 else -xi-RAIL_W, xi+RAIL_W if s>0 else -xi, -16,16, -TUN-0.05, -RAIL_TOP)
rib=CrossSection([[(-RIB_B/2,0),(RIB_B/2,0),(0,RIB_H)]]).extrude(2*xi).rotate((90,0,90)).translate((-xi,0,-TUN-0.02))
for k in range(-(RIB_N//2),RIB_N//2+1): pl=pl+rib.translate((0,k*RIB_P,0))
for sx in(-1,1):
    for sy in(-1,1):
        pl=pl-cyl(sx*SX,sy*SYP,1.35,-TUN-PLATE_T-0.1,-TUN+0.2,32)
        pl=pl-cyl(sx*SX,sy*SYP,2.25,-TUN-PLATE_T-0.1,-TUN-PLATE_T+1.3,32)
t=pl.to_mesh(); p=trimesh.Trimesh(t.vert_properties[:,:3],t.tri_verts,process=True)
p.apply_translation((CX,CY,0)); p.export(os.path.join(HERE,'Penjepit_Strap_Paha.stl'))
print('pelat paha',p.bounds.round(2).tolist(),p.is_watertight,'celah jepit',round(TUN-RIB_H,2),'mm, bebas antar rel',2*xi,'mm')
