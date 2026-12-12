# Tutup pergelangan DATAR penuh: 59.6 x 33.6 x 2 mm, R2.2, 4 lubang sekrup d2.4, TANPA jendela.
import trimesh, numpy as np
from manifold3d import CrossSection
W,H,R,T=59.6,33.6,2.2,2.0
rr=CrossSection.square((W-2*R,H-2*R)).translate((-W/2+R,-H/2+R)).offset(R,circular_segments=48)
for sx in (-1,1):
    for sy in (-1,1):
        rr=rr-CrossSection.circle(1.2,48).translate((sx*26.2,sy*12.6))
mm=rr.extrude(T).to_mesh()
m=trimesh.Trimesh(mm.vert_properties[:,:3],mm.tri_verts)
m.export('Tutup_MPU_v8_datar.stl'); print(m.bounds,m.is_watertight,m.volume)
