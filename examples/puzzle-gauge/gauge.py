"""Go/no-go gauge for sorting jigsaw pieces by orientation: a flat plate
with a 20 mm notch on its long side and a 19 mm notch on its short side.
Writes out/puzzle-gauge.stl directly (no kernel): python3 examples/puzzle-gauge/gauge.py
"""
W,H,T=80.0,45.0,3.0
D=15.0           # slot depth
SX=20.0          # bottom (long side) slot width
SY=19.0          # right (short side) slot width
x0=15.0; y0=(H-SY)/2
P=[(0,0),(x0,0),(x0,D),(x0+SX,D),(x0+SX,0),(W,0),(W,y0),(W-D,y0),(W-D,y0+SY),(W,y0+SY),(W,H),(0,H)]
def cross(o,a,b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
def inside(p,a,b,c): return cross(a,b,p)>1e-9 and cross(b,c,p)>1e-9 and cross(c,a,p)>1e-9
idx=list(range(len(P))); tris=[]
while len(idx)>3:
    for k in range(len(idx)):
        i,j,l=idx[k-1],idx[k],idx[(k+1)%len(idx)]
        if cross(P[i],P[j],P[l])<=1e-9: continue
        if any(inside(P[m],P[i],P[j],P[l]) for m in idx if m not in(i,j,l)): continue
        tris.append((i,j,l)); idx.pop(k); break
    else: raise SystemExit("ear clip failed")
tris.append(tuple(idx))
F=[]
for a,b,c in tris:
    F.append([(*P[a],T),(*P[b],T),(*P[c],T)])
    F.append([(*P[c],0),(*P[b],0),(*P[a],0)])
n=len(P)
for i in range(n):
    a,b=P[i],P[(i+1)%n]
    F.append([(*a,0),(*b,0),(*b,T)]); F.append([(*a,0),(*b,T),(*a,T)])
def nrm(t):
    (ax,ay,az),(bx,by,bz),(cx,cy,cz)=t
    u=(bx-ax,by-ay,bz-az); v=(cx-ax,cy-ay,cz-az)
    n=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
    m=sum(q*q for q in n)**.5; return tuple(q/m for q in n)
vol=sum((a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6 for a,b,c in F)
from collections import Counter
E=Counter()
for t in F:
    for i in range(3): E[(t[i],t[(i+1)%3])]+=1
closed=all(E[(b,a)]==1 and v==1 for (a,b),v in E.items())
with open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"out","puzzle-gauge.stl"),"w") as f:
    f.write("solid gauge\n")
    for t in F:
        f.write("facet normal %g %g %g\n outer loop\n"%nrm(t))
        for v in t: f.write("  vertex %g %g %g\n"%v)
        f.write(" endloop\nendfacet\n")
    f.write("endsolid gauge\n")
print(len(F),"tris volume",vol,"closed",closed)
