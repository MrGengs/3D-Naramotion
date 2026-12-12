# Lengan: ganti balok dasar (52x32x4.5 + 9 rusuk segitiga) dengan KLEM STRAP seperti pergelangan v8,
# tetapi permukaan kontak strap BERGARIS seperti dasar lengan lama: 9 rusuk segitiga (alas 1.6, tinggi 0.7, jarak 3 mm, panjang 36 = lebar strap) di pad pelat.
# Strap 36 x 2 mm dijepit RATA antara langit-langit (rusuk) dan pelat bawah + 4 sekrup M2 x 5. Jalankan pada file ORIGINAL (balok dasar masih ada).
import trimesh, numpy as np, os
from manifold3d import CrossSection, Manifold
HERE=os.path.dirname(os.path.abspath(__file__)); F=os.path.join(HERE,'Casing_Lengan_tinggi_24.stl')
CX,CY=-23.5,-6.0                       # pusat balok dasar / casing
m=trimesh.load(F); m.merge_vertices()
par=np.arange(len(m.vertices))
def find(a):
    while par[a]!=a: par[a]=par[par[a]]; a=par[a]
    return a
for a,b,c in m.faces:
    par[find(b)]=find(a); par[find(c)]=find(a)
lab=np.array([find(i) for i in range(len(m.vertices))])
fl=lab[m.faces[:,0]]
cas_lab=[l for l in np.unique(lab) if m.vertices[lab==l][:,2].max()>20][0]
cas=trimesh.Trimesh(m.vertices,m.faces[fl==cas_lab],process=True)
print('casing murni',cas.bounds.round(2).tolist(),cas.is_watertight)
def box(x0,x1,y0,y1,z0,z1): return Manifold.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
def cyl(x,y,r,z0,z1,n=48): return Manifold.cylinder(z1-z0,r,r,n).translate((x,y,z0))
STRAP_T=2.0; TUN=3.8; RIB_H=0.8; PAD_TOP=1.1; PLATE_T=2.0
SX,SY=22.0,12.6   # casing (tidak diubah)
SYP=10.0          # lubang PELAT: jarak sisi lebar (pendek) 20 mm sesuai ukuran user
body=Manifold(trimesh_to:=None) if False else None
def tm2man(t): return Manifold(__import__('manifold3d').Mesh(vert_properties=np.asarray(t.vertices,dtype=np.float32),tri_verts=np.asarray(t.faces,dtype=np.uint32)))
body=tm2man(cas)
body=body+box(CX-26,CX+26,CY-16,CY+16,0.0,1.05)           # langit-langit: sisa balok lama (z 0..1)
# langit-langit rata (garis-garis ada di pad pelat)
for sx in (-1,1):
    for sy in (-1,1):
        body=body+cyl(CX+sx*SX,CY+sy*SY,2.5,-TUN,0.05)         # tiang sekrup
for sx in (-1,1):
    for sy in (-1,1):
        body=body-cyl(CX+sx*SX,CY+sy*SY,1.0,-TUN-0.1,1.2,32)  # pilot d2.0 (baut +0.3 mm)
t=body.to_mesh(); out=trimesh.Trimesh(t.vert_properties[:,:3],t.tri_verts,process=True)
out.export(F); print('casing+klem',out.bounds.round(2).tolist(),out.is_watertight,round(out.volume,1))
# pelat klem bawah
rr=CrossSection.square((52-4.4,32-4.4),center=True).offset(2.2,circular_segments=48)
pl=rr.extrude(PLATE_T).translate((0,0,-TUN-PLATE_T))
pl=Manifold.compose([]) if False else pl
PAD_BASE=0.8      # kotak pad ditipiskan (12 Des); garis segitiga tetap tinggi 0.7
pl=pl+box(-18.8,18.8,-15,15,-TUN-0.05,-TUN+PAD_BASE)
rib=CrossSection([[(-0.8,0),(0.8,0),(0,0.7)]]).extrude(36.0).rotate((90,0,90)).translate((-18.0,0,-TUN+PAD_BASE-0.02))
for k in range(-4,5): pl=pl+rib.translate((0,k*3.0,0))
for sx in (-1,1):
    for sy in (-1,1):
        pl=pl-cyl(sx*SX,sy*SYP,1.35,-TUN-PLATE_T-0.1,-TUN+0.2,32)
        pl=pl-cyl(sx*SX,sy*SYP,2.25,-TUN-PLATE_T-0.1,-TUN-PLATE_T+1.3,32)
t=pl.to_mesh(); p=trimesh.Trimesh(t.vert_properties[:,:3],t.tri_verts,process=True)
p.apply_translation((CX,CY,0)); p.export(os.path.join(HERE,'Penjepit_Strap_Lengan.stl')); print('pelat',p.bounds.round(2).tolist(),p.is_watertight)
