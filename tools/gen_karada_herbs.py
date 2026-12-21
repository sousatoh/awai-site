# からだの声のハーブの線画（karada/img/*.svg）をつくるスクリプト。使い方: python3 tools/gen_karada_herbs.py karada/img
import math,sys,os
out=sys.argv[1]
S='#5C5550'; A='#C99272'; G='#7E9A86'
def svg(body):
    # 水彩：色の層（にじみ・ゆらぎ）と、うすい線の層を重ねる
    defs=('<defs><filter id="wc" x="-10%" y="-10%" width="120%" height="120%">'
          '<feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="3" seed="7"/>'
          '<feDisplacementMap in="SourceGraphic" scale="9"/><feGaussianBlur stdDeviation="1.1"/></filter>'
          '<filter id="ln"><feTurbulence type="fractalNoise" baseFrequency="0.08" numOctaves="2" seed="3"/>'
          '<feDisplacementMap in="SourceGraphic" scale="1.6"/></filter>'
          '<style>.w *{stroke-width:2.6;stroke-opacity:.22;stroke:#7E9A86}.l *{fill:none!important}</style></defs>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 160" fill="none" stroke="{S}" stroke-width=".9" stroke-linecap="round" stroke-linejoin="round">'
            f'{defs}<g class="w" filter="url(#wc)">{body}</g><g class="w" filter="url(#wc)" transform="translate(1.2 .8)" opacity=".5">{body}</g>'
            f'<g class="l" filter="url(#ln)" opacity=".38">{body}</g></svg>')
def leaf(x,y,ang,L,W,vein=True,tooth=0):
    # leaf from (x,y) along angle ang
    a=math.radians(ang);ca,sa=math.cos(a),math.sin(a)
    def P(u,v):return (x+u*ca-v*sa, y+u*sa+v*ca)
    pts=[]
    n=12
    for i in range(n+1):
        t=i/n;w=W*math.sin(math.pi*t)**0.9
        if tooth and 0<i<n and i%2: w*=1.12
        pts.append(P(L*t,w))
    for i in range(n,-1,-1):
        t=i/n;w=W*math.sin(math.pi*t)**0.9
        if tooth and 0<i<n and i%2: w*=1.12
        pts.append(P(L*t,-w))
    d='M'+' L'.join(f'{px:.1f} {py:.1f}' for px,py in pts)+'Z'
    s=f'<path d="{d}" fill="{G}" fill-opacity=".38"/>'
    if vein:
        e=P(L*.85,0);s+=f'<path d="M{x:.1f} {y:.1f} L{e[0]:.1f} {e[1]:.1f}" stroke-width=".7"/>'
    return s
def daisy(cx,cy,r):
    s=''
    for k in range(12):
        a=math.radians(k*30)
        ex,ey=cx+math.cos(a)*r,cy+math.sin(a)*r*.75
        s+=f'<ellipse cx="{(cx+ex)/2:.1f}" cy="{(cy+ey)/2:.1f}" rx="{r*.48:.1f}" ry="{r*.17:.1f}" fill="#FFFFFF" fill-opacity=".9" transform="rotate({k*30*1:.0f} {(cx+ex)/2:.1f} {(cy+ey)/2:.1f})"/>'
    s+=f'<circle cx="{cx}" cy="{cy}" r="{r*.3:.1f}" fill="{A}" fill-opacity=".8"/>'
    return s
H={}
# カモミール
b='<path d="M60 156 C58 120 50 95 40 62"/><path d="M58 120 C66 100 76 84 82 54"/><path d="M55 100 C62 92 66 86 66 78"/>'
for (x,y,a) in [(52,135,-150),(60,128,-30),(48,108,-155),(68,96,-20)]:
    b+=f'<path d="M{x} {y} l{8*math.cos(math.radians(a)):.1f} {8*math.sin(math.radians(a)):.1f}"/>'
    for t in (3,6):
        px,py=x+t*math.cos(math.radians(a)),y+t*math.sin(math.radians(a))
        b+=f'<path d="M{px:.1f} {py:.1f} l{3*math.cos(math.radians(a-40)):.1f} {3*math.sin(math.radians(a-40)):.1f}M{px:.1f} {py:.1f} l{3*math.cos(math.radians(a+40)):.1f} {3*math.sin(math.radians(a+40)):.1f}" stroke-width=".8"/>'
b+=daisy(40,54,14)+daisy(83,46,12)+daisy(66,72,8)
H['chamomile']=svg(b)
# レモンバーム
b='<path d="M60 156 L60 20"/>'
for i,y in enumerate([140,118,96,74,52,32]):
    L=30-i*3;W=8.5-i*.9
    b+=leaf(60,y,-38,L,W)+leaf(60,y,-142,L,W)
H['lemonbalm']=svg(b)
# ペパーミント
b='<path d="M60 156 L60 34"/>'
for i,y in enumerate([142,120,98,76,56]):
    L=32-i*3.5;W=6.5-i*.7
    b+=leaf(60,y,-42,L,W)+leaf(60,y,-138,L,W)
for k in range(5):
    y=34-k*5;w=6-k*.6
    b+=f'<ellipse cx="60" cy="{y}" rx="{w:.1f}" ry="2.6" fill="#B9A2CC" fill-opacity=".7" stroke-width=".8"/>'
H['peppermint']=svg(b)
# ラベンダー
b=''
for x0,x1,top in [(60,60,30),(57,40,44),(63,82,40)]:
    b+=f'<path d="M{x0} 156 Q{(x0+x1)/2} 100 {x1} {top+30}"/>'
    for k in range(7):
        t=k/6;yy=top+t*30;
        b+=f'<ellipse cx="{x1-3}" cy="{yy:.1f}" rx="2.4" ry="3.4" fill="#9C93C6" fill-opacity=".7" stroke-width=".8"/><ellipse cx="{x1+3}" cy="{yy+2:.1f}" rx="2.4" ry="3.4" fill="#9C93C6" fill-opacity=".7" stroke-width=".8"/>'
for a in (-120,-60,-135,-45):
    b+=leaf(60,150,a,26,2.4,vein=False)
H['lavender']=svg(b)
# レモングラス
b=''
for k,(cx,cy,ex,ey) in enumerate([(50,60,20,30),(55,40,40,10),(62,40,80,8),(70,60,104,36),(48,90,10,70),(74,92,112,80)]):
    b+=f'<path d="M58 156 Q{cx} {cy} {ex} {ey}"/><path d="M62 156 Q{cx+4} {cy+4} {ex} {ey}"/>'
b+='<path d="M54 156 h12" />'
H['lemongrass']=svg(b)
# しょうが
b=('<path d="M22 128 C20 116 32 110 40 116 C44 106 58 104 62 114 C68 104 84 104 86 116 C96 112 104 122 98 132 C94 142 80 140 74 136 C66 144 52 144 46 136 C38 142 24 140 22 128Z" fill="#D9B98E" fill-opacity=".6"/>'
   '<path d="M34 124 q4 2 8 0M58 128 q4 2 8 0M80 126 q4 2 8 0" stroke-width=".7"/>')
for x,top in [(52,36),(72,52)]:
    b+=f'<path d="M{x} 112 L{x} {top}"/>'
    for i,y in enumerate(range(top+6,108,14)):
        b+=leaf(x,y,-40 if i%2 else -140,22,4,vein=False)
H['ginger']=svg(b)
# よもぎ
def lobed(x,y,ang,L,W):
    a=math.radians(ang);ca,sa=math.cos(a),math.sin(a)
    def P(u,v):return (x+u*ca-v*sa, y+u*sa+v*ca)
    pts=[]
    for side in (1,-1):
        seq=range(0,21) if side==1 else range(20,-1,-1)
        for i in seq:
            t=i/20;w=W*math.sin(math.pi*t)*(0.55+0.45*abs(math.sin(t*math.pi*3.5)))
            pts.append(P(L*t,side*w))
    d='M'+' L'.join(f'{px:.1f} {py:.1f}' for px,py in pts)+'Z'
    e=P(L*.85,0)
    return f'<path d="{d}" fill="{G}" fill-opacity=".38"/><path d="M{x:.1f} {y:.1f} L{e[0]:.1f} {e[1]:.1f}" stroke-width=".7"/>'
b='<path d="M60 156 L60 18"/>'
for i,y in enumerate([138,112,88,64,42]):
    L=34-i*4;W=13-i*1.6
    b+=lobed(60,y,-20 if i%2 else -160,L,W)
b+=lobed(60,24,-90,14,5)
H['yomogi']=svg(b)
# どくだみ
def heart(x,y,s):
    return f'<path d="M{x} {y+s} C{x-s*1.3} {y+s*.2} {x-s*1.1} {y-s*.9} {x} {y-s*.4} C{x+s*1.1} {y-s*.9} {x+s*1.3} {y+s*.2} {x} {y+s}Z" fill="{G}" fill-opacity=".38"/><path d="M{x} {y-s*.4} L{x} {y+s*.9}" stroke-width=".7"/>'
b='<path d="M60 156 Q58 110 60 56"/><path d="M60 120 Q44 112 38 104"/><path d="M60 96 Q78 90 84 80"/>'
b+=heart(32,96,14)+heart(90,72,12)+heart(60,140,8)
for k in range(4):
    b+=f'<ellipse cx="60" cy="36" rx="5.5" ry="11" transform="rotate({k*90} 60 46)"/>'
b+=f'<rect x="58" y="30" width="4" height="16" rx="2.4" fill="#E2C15F" fill-opacity=".9"/>'
H['dokudami']=svg(b)
# くろもじ
b='<path d="M20 140 C46 120 70 92 100 30"/><path d="M58 104 C74 100 88 104 102 98"/><path d="M80 66 C70 58 64 46 64 34"/>'
for (x,y,a,L,W) in [(34,130,-110,30,8),(46,120,10,32,9),(70,86,-120,30,8),(86,58,0,26,7),(96,100,-40,24,7),(64,40,-150,22,6)]:
    b+=leaf(x,y,a,L,W)
for (x,y) in [(100,30),(102,98),(64,34)]:
    b+=f'<circle cx="{x}" cy="{y}" r="2.6" fill="#B5764F" fill-opacity=".7"/>'
H['kuromoji']=svg(b)
# 月桃
b=leaf(56,156,-100,120,14)+leaf(64,156,-70,100,12)+'<path d="M60 156 Q76 90 88 60"/>'
for k in range(6):
    x=88+k*3;y=60+k*12
    b+=f'<path d="M{x-5} {y} C{x-5} {y+7} {x+5} {y+7} {x+5} {y} C{x+5} {y-5} {x-5} {y-5} {x-5} {y}Z" fill="#EBC2B6" fill-opacity=".85"/><path d="M{x} {y+6} q2 3 0 5" stroke="{A}" stroke-width=".8"/>'
H['gettou']=svg(b)
# ゆず
pts=[]
for i in range(73):
    a=2*math.pi*i/72;r=34+0.5*math.sin(a*14)
    pts.append((60+r*math.cos(a),104+r*0.92*math.sin(a)))
d='M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in pts)+'Z'
b=f'<path d="{d}" fill="#E5B941" fill-opacity=".6"/>'
for (x,y) in [(48,96),(66,90),(72,112),(54,116),(60,104)]:
    b+=f'<circle cx="{x}" cy="{y}" r=".9" stroke-width=".6"/>'
b+='<path d="M60 72 Q62 58 58 44"/>'+leaf(58,52,-30,34,10)+leaf(58,44,-150,12,5,vein=False)
H['yuzu']=svg(b)
for k,v in H.items(): open(os.path.join(out,k+'.svg'),'w').write(v)
