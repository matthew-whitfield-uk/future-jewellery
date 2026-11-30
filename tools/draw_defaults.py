#!/usr/bin/env python3
"""Draw spec/defaults-section.svg from spec/params.yaml.

    python tools/draw_defaults.py spec/params.yaml spec/defaults-section.svg
"""
import yaml,sys
p=yaml.safe_load(open(sys.argv[1]))
s=p['style']; f=p['fixed']
bw=s['bar_width']['value']; bd=s['bar_depth']['value']; ch=s['chamfer']['value']; r=s['edge_radius']['value']
W,T=12.0,5.0  # Core section
S=30 # px per mm
ox,oy=170,110
def X(x):return ox+x*S
def Y(y):return oy+y*S  # y down from top face
# outline with chamfers, channel centered on top face
c0=(W-bw)/2; c1=(W+bw)/2
# top face carries the bar: primary edges chamfered; bottom edges use the default radius
d=(f"M{X(ch)},{Y(0)} L{X(c0)},{Y(0)} L{X(c0)},{Y(bd)} L{X(c1)},{Y(bd)} L{X(c1)},{Y(0)} L{X(W-ch)},{Y(0)} "
   f"L{X(W)},{Y(ch)} L{X(W)},{Y(T-r)} A{r*S},{r*S} 0 0 1 {X(W-r)},{Y(T)} L{X(r)},{Y(T)} "
   f"A{r*S},{r*S} 0 0 1 {X(0)},{Y(T-r)} L{X(0)},{Y(ch)} Z")
out=[]
A=out.append
Wd=1020;Hd=440
A(f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wd}" height="{Hd}" viewBox="0 0 {Wd} {Hd}" font-family="Helvetica, Arial, sans-serif" font-size="13">')
A(f'<rect width="{Wd}" height="{Hd}" fill="#ffffff"/>')
A(f'<text x="20" y="30" font-size="16" font-weight="bold" fill="#222">Defaults at design language {p["language_version"]}, drawn to scale</text>')
A('<text x="20" y="50" fill="#666">Left: section across the Core pendant (12 x 5 mm). Right: its back face (30 x 12 mm). Grid lines every 0.5 mm.</text>')
# grid
for i in range(int(W/0.5)+1):
    A(f'<line x1="{X(i*0.5):.1f}" y1="{Y(0)-6}" x2="{X(i*0.5):.1f}" y2="{Y(T)+6}" stroke="#eee"/>')
for j in range(int(T/0.5)+1):
    A(f'<line x1="{X(0)-6}" y1="{Y(j*0.5):.1f}" x2="{X(W)+6}" y2="{Y(j*0.5):.1f}" stroke="#eee"/>')
A(f'<path d="{d}" fill="#b9bcc0" stroke="#333" stroke-width="1.2"/>')
# mirror surfaces: channel and chamfers
mir='stroke="#1a73e8" stroke-width="4" fill="none" stroke-linecap="round"'
A(f'<polyline points="{X(c0)},{Y(0)} {X(c0)},{Y(bd)} {X(c1)},{Y(bd)} {X(c1)},{Y(0)}" {mir}/>')
for a,b,c,e in [(ch,0,0,ch),(W-ch,0,W,ch)]:
    A(f'<line x1="{X(a)}" y1="{Y(b)}" x2="{X(c)}" y2="{Y(e)}" {mir}/>')
A(f'<text x="{X(0)-10}" y="{Y(T)}" fill="#333" text-anchor="end">radius {r} mm</text>')
# dims
def dim(x1,y1,x2,y2,label,lx,ly,anchor="middle"):
    A(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#c0392b" stroke-width="1"/>')
    A(f'<text x="{lx}" y="{ly}" fill="#c0392b" text-anchor="{anchor}">{label}</text>')
dim(X(c0),Y(0)-22,X(c1),Y(0)-22,f"bar {bw} mm wide",X(W/2),Y(0)-28)
dim(X(c1)+30,Y(0),X(c1)+30,Y(bd),f"bar depth {bd} mm",X(c1)+36,Y(bd/2)+5,"start")
dim(X(W)+22,Y(0),X(W)+22,Y(T),f"slab edge {T} mm",X(W)+28,Y(T/2)+5,"start")
A(f'<text x="{X(W)+28}" y="{Y(T/2)+22}" fill="#888">(min {s["min_slab_edge"]["value"]} mm)</text>')
dim(X(0),Y(T)+24,X(W),Y(T)+24,"12 mm",X(W/2),Y(T)+42)
A(f'<text x="{X(0)-10}" y="{Y(0)+4}" fill="#1a73e8" text-anchor="end">primary chamfer {ch} mm</text>')
wall=T-bd
A(f'<text x="{X(W/2)}" y="{Y(bd+wall/2)+5}" fill="#333" text-anchor="middle">wall under bar {wall:.1f} mm (min {f["min_wall"]["value"]})</text>')
# legend
ly=Y(T)+80
A(f'<rect x="{X(0)}" y="{ly-11}" width="16" height="12" fill="#b9bcc0" stroke="#333"/><text x="{X(0)+22}" y="{ly}" fill="#333">brushed body</text>')
A(f'<line x1="{X(0)+130}" y1="{ly-5}" x2="{X(0)+148}" y2="{ly-5}" {mir}/><text x="{X(0)+154}" y="{ly}" fill="#333">mirror: bar and chamfers</text>')
# back face
S2=9; bx,by=710,130; L,Wb=30,12
A(f'<rect x="{bx}" y="{by}" width="{L*S2}" height="{Wb*S2}" rx="{r*S2}" fill="#b9bcc0" stroke="#333" stroke-width="1.2"/>')
hz=f['hallmark_zone']['value']; hl,hw=hz['length'],hz['width']
hx=bx+(L-hl)/2*S2; hy=by+(Wb-hw)/2*S2+30
A(f'<rect x="{hx}" y="{hy}" width="{hl*S2}" height="{hw*S2}" fill="#fff3c4" stroke="#b8860b" stroke-dasharray="4 3"/>')
A(f'<text x="{bx+L*S2/2}" y="{hy-8}" fill="#8a6d00" text-anchor="middle">hallmark zone {hl} x {hw} mm, flat and hidden</text>')
A(f'<text x="{bx+L*S2/2}" y="{by+Wb*S2+22}" fill="#666" text-anchor="middle">back face 30 x 12 mm (brushed)</text>')
A(f'<text x="20" y="{Hd-16}" fill="#888">Generated from spec/params.yaml. Assumed thresholds (wall, hallmark zone) wait for A1 and C2.</text>')
A('</svg>')
open(sys.argv[2],'w').write("\n".join(out))
