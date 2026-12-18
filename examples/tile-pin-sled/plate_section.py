"""A cross-section of the one-tile sled (one.py's plate) as it prints,
cutting face down on the bed: the pin channel in the top, the tip groove
in the underside, the 3 mm between them, with the pin, the bit and the
blank drawn in as they stand on the second pass. Cut square to the
island's leftmost point, so the widths read true.

    python3 examples/tile-pin-sled/plate_section.py   (writes out/plate_section.png)
"""
import sys, os, math, tempfile
E=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,E); sys.path.insert(0,os.path.dirname(E))
import build as b
from okmcp import Mcp
b.COLS,b.ROWS=1,1; b.PLATE=(130.0,110.0); b.KNOB_AT=(55.0,45.0)
p=os.path.join(tempfile.mkdtemp(),"t.okpart")
if os.path.exists(p): os.remove(p)
m=Mcp(p); m.call("create_document",{"name":"t"})
g=b.geometry(m)
S=b.SCALE; c=g["centres"][0]
out={k:b.moved(g[k],(0,0),S,c) for k in ("tile","wall","under","pad","kerf")}
out["pin_ways"]=[b.moved(w,(0,0),S) for w in g["pin_ways"]]
out["tip_ways"]=[b.moved(w,(0,0),S) for w in g["tip_ways"]]
out["lines"]=g["lines"]; out["blank"]=g["blank"]
g=out
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
Y=3.1317
W,H=130.0,110.0; T=b.PLATE_T; PG=b.PIN_GROOVE; TG=b.TIP_GROOVE
ins=b.inside
def runs(pred,x0,x1,dx=0.01):
    out=[];s=None;n=int((x1-x0)/dx)
    for i in range(n+1):
        x=x0+i*dx; v=pred(x)
        if v and s is None: s=x
        if not v and s is not None: out.append((s,x));s=None
    if s is not None: out.append((s,x1))
    return out
top_cut=lambda x: (ins((x,Y),g["wall"]) or any(ins((x,Y),w) for w in g["pin_ways"])) and not ins((x,Y),g["tile"])
bot_cut=lambda x: (ins((x,Y),g["under"]) or any(ins((x,Y),w) for w in g["tip_ways"])) and not ins((x,Y),g["pad"])
tc=runs(top_cut,-W/2,W/2); bc=runs(bot_cut,-W/2,W/2)
PL="#c9a77c"; WOOD="#e8d3a8"
def plate(ax,x0,x1,bed=True):
    ax.add_patch(Rectangle((-W/2,0),W,T,fc=PL,ec="k",lw=0.8,hatch="////",zorder=2))
    for a,e in tc: ax.add_patch(Rectangle((a,T-PG),e-a,PG+0.01,fc="white",ec="k",lw=0.8,zorder=3))
    for a,e in bc: ax.add_patch(Rectangle((a,-0.01),e-a,TG+0.01,fc="white",ec="k",lw=0.8,zorder=3))
    bed and ax.add_patch(Rectangle((-W/2-5,-0.6),W+10,0.6,fc="#bbbbbb",ec="none",zorder=1))
fig=plt.figure(figsize=(12,10.5))
ax1=fig.add_axes([0.04,0.74,0.92,0.2])
plate(ax1,-W/2,W/2)
ax1.set_xlim(-W/2-3,W/2+3); ax1.set_ylim(-3,T+3); ax1.set_aspect("equal"); ax1.axis("off")
ax1.set_title("The one-tile sled, cut through square to the island's left side (y = %.1f), as it prints: cutting face down on the bed"%Y,fontsize=12,loc="left")
ax1.text(-W/2,-2.2,"printer bed",fontsize=9,color="#555")
zx0,zx1=-30,1
ax1.add_patch(Rectangle((zx0,-1.5),zx1-zx0,T+3,fill=False,ec="#d33",lw=1,ls="--",zorder=5))
ax1.text(zx0,T+1.6,"enlarged below",color="#d33",fontsize=9)
ax1.annotate("",xy=(W/2,T+1),xytext=(-W/2,T+1),arrowprops=dict(arrowstyle="<->",lw=0.7))
ax1.text(0,T+1.3,"130 mm",ha="center",fontsize=9,bbox=dict(fc="white",ec="none",pad=1))
ax=fig.add_axes([0.04,0.03,0.92,0.68])
plate(ax,zx0,zx1,bed=False)
ax.set_xlim(zx0-12,zx1-2); ax.set_ylim(-9.5,T+8); ax.set_aspect("equal"); ax.axis("off")
# ghosts in use: blank, table, pin, bit at the island's left edge
L=tc[0]; Lb=bc[0]
r=b.BIT/2
xt=L[1]                                 # island's left face
px=xt - r
ax.add_patch(Rectangle((-23,-b.THICK),23+zx1,b.THICK,fc=WOOD,ec="#a0804a",lw=0.8,alpha=0.8,zorder=1))
ax.add_patch(Rectangle((zx0-12,-b.THICK-0.6),zx1-zx0+12,0.6,fc="#bbbbbb",ec="none",zorder=0))
ax.add_patch(Rectangle((px-r,T-b.PIN_IN),2*r,b.PIN_IN+4.5,fc="#999",ec="k",lw=0.8,zorder=6,alpha=0.9))
ax.add_patch(Rectangle((px-r,-b.THICK-8),2*r,8+b.THICK+b.INTO,fc="#6b8fb5",ec="k",lw=0.8,zorder=6,alpha=0.9))
def dim(x0,y0,x1,y1,t,off=(0,0),ha="center",**k):
    ax.annotate("",xy=(x1,y1),xytext=(x0,y0),arrowprops=dict(arrowstyle="<->",lw=0.7,shrinkA=0,shrinkB=0))
    ax.text((x0+x1)/2+off[0],(y0+y1)/2+off[1],t,ha=ha,va="center",fontsize=9,bbox=dict(fc="white",ec="none",pad=0.5))
R=zx0-1
dim(R-5,0,R-5,T,"13.0\nplate",off=(-0.5,0),ha="right")
dim(R+3,T-PG,R+3,T,"8.5\nchannel",off=(0.4,0),ha="left")
dim(R+3,0,R+3,TG,"1.5 tip\ngroove",off=(0.4,0),ha="left")
dim(R+3,TG,R+3,T-PG,"3.0",off=(0.4,0),ha="left")
for z in (T-PG,TG): ax.plot([R-5,zx0],[z,z],lw=0.4,color="#888",ls=":")
# widths on left side
dim(L[0],T+0.7,L[1],T+0.7,"channel %.2f"%(L[1]-L[0]),off=(-4.5,0),ha="right")
dim(Lb[0],-0.7,Lb[1],-0.7,"groove %.2f"%(Lb[1]-Lb[0]),off=(-4.5,0),ha="right")
ax.annotate("island: the tile's outline ×1.004\nthe pin presses on its face",xy=(xt+5,T-2),xytext=(xt+3,T+5.5),fontsize=9,arrowprops=dict(arrowstyle="-",lw=0.6))
ax.annotate("pad: what the tile is taped to\n(the bed face, flat and smooth)",xy=(xt+6,0.3),xytext=(xt+3,-8.2),fontsize=9,arrowprops=dict(arrowstyle="-",lw=0.6))
ax.annotate("pin, 3/32, against the island",xy=(px,T+3),xytext=(px-14,T+5.5),fontsize=9,arrowprops=dict(arrowstyle="-",lw=0.6))
ax.annotate("bit, 3/32: tip 0.8 into the groove,\n0.7 of air above it",xy=(px,-b.THICK-5),xytext=(px-20,-8.2),fontsize=9,arrowprops=dict(arrowstyle="-",lw=0.6))
ax.text(-15,-b.THICK/2,"blank, 5/32, taped on (in use)",fontsize=8,va="center",color="#7a5a20")
ax.text(zx0-11.5,-b.THICK-1.0+0.1,"router table",fontsize=8,color="#555",va="top")
fig.savefig(os.path.join(E,"out","plate_section.png"),dpi=110)
