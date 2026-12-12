# build_switch_paha.py — ganti dudukan switch di Casing_Paha_tinggi_24.stl (salinan casing lengan) untuk slide switch 12,7 x 6,7 x 6,4, knop 3,9 x 3,9 x 4,6.
# Posisi sama dgn switch lengan: dinding y- (luar y=-23,96), pusat x=-32,1, z=15,8. Badan switch menempel dari DALAM ke muka boss (y=-21,9).
# 1) celah knop 9 x 3,2 -> 9 x 4,4  2) rel + sandaran bawah utk badan switch  3) bingkai pelindung di luar, rata dgn ujung knop.
# Jalankan pada salinan ORIGINAL casing lengan (Lengan/Casing_Lengan_tinggi_24.stl) -> menulis Casing_Paha_tinggi_24.stl.
import os, sys, numpy as np, trimesh, manifold3d as m3
from manifold3d import Manifold, CrossSection
HERE=os.path.dirname(os.path.abspath(__file__))
SRC=sys.argv[1] if len(sys.argv)>1 else os.path.join(HERE,'..','Lengan','Casing_Lengan_tinggi_24.stl')
CX,CZ=-32.1,15.81                 # pusat celah knop lama
Y_OUT,Y_BOSS=-23.96,-21.9         # muka luar dinding, muka dalam boss (tempat badan switch menempel)
BODY_W,BODY_H,BODY_D=12.7,6.7,6.4
KNOB,KNOB_H=3.9,4.6
TRAVEL=6.1                        # jarak geser knop (ukur user)
SLOT_L,SLOT_H=KNOB+TRAVEL+0.5,KNOB+0.5   # celah knop = 10,5 x 4,4
USE_HOUSING=False                 # rel + sandaran badan switch (dimatikan atas permintaan)
USE_GUARD=False                   # bingkai pelindung luar (dimatikan atas permintaan)
FIT=0.15                          # kelonggaran badan di rel
RAIL_T,RAIL_D=1.2,3.0
REC_W,REC_H=13.0,6.8              # ceruk luar lama (tidak diubah)
GUARD_T=1.2
Y_TIP=Y_BOSS-KNOB_H               # ujung knop
def box(x0,x1,y0,y1,z0,z1): return Manifold.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
t=trimesh.load(SRC)
body=Manifold(m3.Mesh(vert_properties=np.asarray(t.vertices,np.float32),tri_verts=np.asarray(t.faces,np.uint32)))
# 1) celah knop
body=body-box(CX-SLOT_L/2,CX+SLOT_L/2,Y_OUT-0.5,Y_BOSS+0.3,CZ-SLOT_H/2,CZ+SLOT_H/2)
# 2) rel kiri-kanan + sandaran bawah (badan switch didorong dari dalam lalu dilem)
hw,hh=BODY_W/2+FIT,BODY_H/2+FIT
y0,y1=Y_BOSS-0.05,Y_BOSS+RAIL_D
if USE_HOUSING:
  for s in(-1,1):
    x_in=CX+s*hw; x_out=CX+s*(hw+RAIL_T)
    body=body+box(min(x_in,x_out),max(x_in,x_out),y0,y1,CZ-hh-RAIL_T,CZ+hh)
  body=body+box(CX-hw-RAIL_T,CX+hw+RAIL_T,y0,y1,CZ-hh-RAIL_T,CZ-hh)
# 3) bingkai pelindung di luar ceruk, menonjol sampai rata ujung knop (+0,1)
def rr(w,h,r): return CrossSection.square((w-2*r,h-2*r),center=True).offset(r,join_type=m3.JoinType.Round)
GH=(Y_OUT-Y_TIP)+0.1
ring=rr(REC_W+2*GUARD_T,REC_H+2*GUARD_T,1.0+GUARD_T)-rr(REC_W,REC_H,1.0)
g=ring.extrude(GH+0.3).rotate((90,0,0)).translate((CX,Y_OUT+0.3,CZ))   # extrude ke arah -y
if USE_GUARD: body=body+g
o=body.to_mesh(); m=trimesh.Trimesh(o.vert_properties[:,:3],o.tri_verts,process=True)
m.export(os.path.join(HERE,'Casing_Paha_tinggi_24.stl'))
print('casing paha',m.bounds.round(2).tolist(),m.is_watertight,'ujung knop y',round(Y_TIP,2),'pelindung sampai y',round(Y_OUT-GH,2))
