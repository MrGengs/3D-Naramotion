# Dada: 2 balok/ledge di dasar kantong strap diset ke ukuran hasil ukur cetakan yang benar:
# tinggi 4.5 mm (z -11..-6.5), lebar 3.5 mm, panjang x -39.07..-10.5. Idempotent (potong zona ledge lalu pasang balok baru).
import trimesh, os
HERE=os.path.dirname(os.path.abspath(__file__)); F=os.path.join(HERE,'Casing_Tinggi_plus_Holder_Dada.stl')
H,W=4.5,3.5; XA,XB=-39.07,-10.3          # XB sedikit masuk ke dinding ujung agar menyatu
# ledge C menempel di blok y<4.5 (lebar W ke arah +y); ledge A menempel di blok y>-16.5 (lebar W ke arah -y). Balok masuk 0.05 ke blok agar menyatu.
BARS=[(4.45,4.5+W),(-16.5-W,-16.45)]
m=trimesh.load(F)
for (y0,y1),(zy0,zy1) in zip(BARS,((4.50,9.80),(-21.70,-16.50))):
    zone=trimesh.creation.box(bounds=[[-39.6,zy0,-11.3],[-10.5,zy1,-6.3]])
    m=trimesh.boolean.difference([m,zone],engine='manifold')
    bar=trimesh.creation.box(bounds=[[XA,y0,-11.0],[XB,y1,-11.0+H]])
    m=trimesh.boolean.union([m,bar],engine='manifold')
m.export(F); print(m.bounds.tolist(),m.is_watertight,abs(m.volume))
