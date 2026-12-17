# Generates the Abu Simbel overview cutaway (SVG). Units: metres -> px.
S = 9.5
X0, GY = 360, 560 # facade plane x, ground y
DX, DY = 70, -42  # oblique offset for the depth (far wall / top surface)
H = 33            # mountain height
DEPTH = 52

def px(xm): return X0 + xm * S
def py(ym): return GY - ym * S
def fy(xm): return 0.6 + xm * 0.045

rooms = [
    (0, 5, 7.5), (5, 23, 9.5), (23, 25, 4.5), (25, 32.6, 7), (32.6, 34, 4), (34, 37.5, 5), (37.5, 38.8, 3.6), (38.8, 46, 4.5),
]

out = []
A = out.append
A('<svg viewBox="0 0 1000 690" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="阿布辛貝神殿總覽剖面圖" font-family="-apple-system,PingFang TC,Noto Sans TC,sans-serif">')
A('''<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d1230"/><stop offset="1" stop-color="#1b2150"/></linearGradient>
<linearGradient id="rock" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#c69a68"/><stop offset="1" stop-color="#9c7246"/></linearGradient>
<linearGradient id="rockTop" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d9b27f"/><stop offset="1" stop-color="#c29563"/></linearGradient>
<linearGradient id="cutFace" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b8895a"/><stop offset="1" stop-color="#8f6740"/></linearGradient>
<linearGradient id="room" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3a2a1b"/><stop offset="1" stop-color="#1a120b"/></linearGradient>
<linearGradient id="lake" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2b6f8f"/><stop offset="1" stop-color="#174a63"/></linearGradient>
<linearGradient id="beam" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffd36b" stop-opacity=".05"/><stop offset="1" stop-color="#ffd36b" stop-opacity=".75"/></linearGradient>
<radialGradient id="glow"><stop offset="0" stop-color="#ffd36b" stop-opacity=".9"/><stop offset="1" stop-color="#ffd36b" stop-opacity="0"/></radialGradient>
<pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><line x1="0" y1="0" x2="0" y2="8" stroke="#7a5534" stroke-width="1" opacity=".35"/></pattern>
</defs>''')
A('<rect width="1000" height="690" fill="url(#sky)"/>')
# stars
import random
random.seed(4)
for _ in range(60):
    A(f'<circle cx="{random.randint(0,1000)}" cy="{random.randint(0,200)}" r="{random.choice([.6,.8,1.1])}" fill="#f3ead7" opacity="{random.choice([.3,.5,.8])}"/>')

# --- small temple (behind, to the north-east => upper left, smaller scale)
sx, sy, sc = 70, 268, 0.55
def sp(xm, ym): return (sx + xm * S * sc, sy - ym * S * sc)
# small temple mountain block
A(f'<polygon points="{sx-60},{sy} {sx-60+DX*.6},{sy+DY*.6-110} {sx+260},{sy+DY*.6-120} {sx+300},{sy}" fill="url(#rockTop)" opacity=".9"/>')
A(f'<rect x="{sx-60}" y="{sy-112}" width="360" height="112" fill="url(#rock)"/>')
A(f'<rect x="{sx+20}" y="{sy-104}" width="200" height="104" fill="#a57b4f"/>')
for i in range(6):
    x = sx + 34 + i * 33
    nef = i in (1, 4)
    col = '#ecd3a8' if nef else '#d9b685'
    # standing figure ~10 m
    A(f'<rect x="{x-8}" y="{sy-96}" width="16" height="92" rx="5" fill="{col}" stroke="#8a6440" stroke-width="1"/>')
    A(f'<circle cx="{x}" cy="{sy-100}" r="7" fill="{col}" stroke="#8a6440"/>')
    if nef:
        A(f'<path d="M{x-6},{sy-106} q6,-12 12,0" fill="none" stroke="#8a6440" stroke-width="2"/>')
A(f'<rect x="{sx+112}" y="{sy-40}" width="16" height="36" fill="#2a1d12"/>')
A(f'<text x="{sx+120}" y="{sy+22}" fill="#e9d6a8" font-size="15" font-weight="700" text-anchor="middle">小神殿（哈托爾與奈菲爾塔利）</text>')
A(f'<text x="{sx+120}" y="{sy+40}" fill="#a9a28f" font-size="12" text-anchor="middle">在大神殿北邊約 100 公尺</text>')

# --- lake and ground
A(f'<rect x="0" y="{GY}" width="1000" height="130" fill="url(#lake)"/>')
A(f'<path d="M{px(-16)},{GY} L1000,{GY} L1000,{GY+48} L{px(-20)},{GY+48} Z" fill="#d9bb8a"/>')
A(f'<text x="40" y="{GY+60}" fill="#bfe3f0" font-size="15" font-weight="700">納瑟湖</text>')
A(f'<text x="40" y="{GY+79}" fill="#8fc1d6" font-size="12">（原址在湖底）</text>')

# --- great temple mountain: top surface (oblique) + far half outline + section face
top = py(H)
mx0, mx1 = px(-1.4), px(DEPTH)
A(f'<polygon points="{mx0},{top} {mx0+DX},{top+DY} {mx1+DX},{top+DY} {mx1},{top}" fill="url(#rockTop)"/>')
A(f'<polygon points="{mx1},{top} {mx1+DX},{top+DY} {mx1+DX},{GY+DY} {mx1},{GY}" fill="#8a643d"/>')
# section face (solid rock cut along the axis)
A(f'<rect x="{px(0)}" y="{top}" width="{mx1-px(0)}" height="{GY-top}" fill="url(#cutFace)"/>')
A(f'<rect x="{px(0)}" y="{top}" width="{mx1-px(0)}" height="{GY-top}" fill="url(#hatch)"/>')
# facade cornice block in front of the facade plane (section)
A(f'<rect x="{px(-2.6)}" y="{top}" width="{2.6*S}" height="{3.2*S}" fill="#b08355"/>')
# baboon frieze
for i in range(2):
    bx = px(-2.4) + i * 11
    A(f'<path d="M{bx},{py(H-3.2)+2} q5,-16 10,0 Z" fill="#e2c194" stroke="#7a5534" stroke-width=".8"/>')
A(f'<rect x="{px(-1.4)}" y="{top}" width="{1.4*S}" height="{GY-top}" fill="#a77b4e"/>')

# rooms (voids) along the axis with rising floor
for x0, x1, h in rooms:
    f0, f1 = fy(x0), fy(x1)
    A(f'<polygon points="{px(x0)},{py(f0)} {px(x1)},{py(f1)} {px(x1)},{py(f1+h)} {px(x0)},{py(f0+h)}" fill="url(#room)" stroke="#e0b874" stroke-width="1.2"/>')
# far (north) wall reliefs inside the hypostyle: faint battle scene strokes
for i in range(9):
    x = px(6.2) + i * 18
    A(f'<path d="M{x},{py(fy(6)+5.2)} l6,-6 l6,6 m-12,4 h12" stroke="#c9a46a" stroke-width="1" opacity=".45" fill="none"/>')
A(f'<text x="{px(14)}" y="{py(fy(14)+9.5)-6}" fill="#e9c98a" font-size="11" text-anchor="middle">北牆：卡迭石戰役浮雕</text>')
# Osiride pillars (cut row shows 4 statues in profile)
for i in range(4):
    x = px(7.5 + i * 4.3)
    f = fy(7.5 + i * 4.3)
    A(f'<rect x="{x-6}" y="{py(f+9.5)}" width="12" height="{9.5*S}" fill="#8e6842"/>')
    A(f'<rect x="{x-11}" y="{py(f+8.4)}" width="9" height="{8.2*S}" rx="4" fill="#dcb987" stroke="#7a5534" stroke-width=".8"/>')
    A(f'<circle cx="{x-6.5}" cy="{py(f+8.9)}" r="5" fill="#dcb987" stroke="#7a5534" stroke-width=".8"/>')
# second hall pillars
for i in range(2):
    x = px(27.2 + i * 3.3); f = fy(27.2 + i * 3.3)
    A(f'<rect x="{x-6}" y="{py(f+7)}" width="12" height="{7*S}" fill="#8e6842"/>')
# sanctuary gods (4 seated)
for i in range(4):
    x = px(41.2 + i * 1.3); f = fy(44)
    dark = i == 0
    A(f'<rect x="{x-4}" y="{py(f+2.4)}" width="8" height="{2.4*S}" rx="3" fill="{"#6b4e30" if dark else "#e8c88f"}"/>')
    A(f'<circle cx="{x}" cy="{py(f+2.8)}" r="3.6" fill="{"#6b4e30" if dark else "#e8c88f"}"/>')

# sun beam 22 Feb / 22 Oct
bx0, by0 = 30, py(1.8)
bx1, by1 = px(43.5), py(fy(43.5) + 2)
A(f'<polygon points="{bx0},{by0-14} {bx1},{by1-6} {bx1},{by1+6} {bx0},{by0+14}" fill="url(#beam)"/>')
A(f'<circle cx="{bx1}" cy="{by1}" r="28" fill="url(#glow)"/>')
A(f'<circle cx="{bx0+6}" cy="{by0}" r="13" fill="#ffc04d"/>')
A(f'<text x="{bx0+2}" y="{by0-22}" fill="#ffd98a" font-size="11.5">2/22、10/22 日出的陽光</text>')

# --- colossi (side silhouettes) on the terrace in front of the facade
A(f'<rect x="{px(-16)}" y="{py(1)}" width="{16*S}" height="{1*S}" fill="#9c7246"/>')
def colossus(xm, front=True, fallen=False):
    b = py(1); x = px(xm)
    col = '#dcb987' if front else '#c4a06d'
    st = 'stroke="#7a5534" stroke-width="1.1" stroke-linejoin="round"'
    o = []
    o.append(f'<path d="M{x-64},{b} V{b-72} H{x} V{b} Z" fill="{col}" {st}/>')                    # throne
    o.append(f'<path d="M{x-104},{b} V{b-6} Q{x-106},{b-40} {x-102},{b-64} L{x-78},{b-66} Q{x-80},{b-36} {x-74},{b-6} V{b} Z" fill="{col}" {st}/>')  # shins + feet
    o.append(f'<path d="M{x-108},{b-62} Q{x-104},{b-84} {x-86},{b-86} L{x-58},{b-84} L{x-58},{b-66} L{x-102},{b-62} Z" fill="{col}" {st}/>')  # thighs
    if fallen:
        o.append(f'<path d="M{x-150},{b} q4,-30 40,-30 h18 l6,30 Z" fill="{col}" {st}/>')
        o.append(f'<circle cx="{x-166}" cy="{b-13}" r="13" fill="{col}" {st}/>')
        return ''.join(o)
    o.append(f'<path d="M{x-70},{b-84} Q{x-74},{b-120} {x-66},{b-142} L{x-30},{b-144} Q{x-26},{b-118} {x-30},{b-84} Z" fill="{col}" {st}/>')  # torso
    o.append(f'<path d="M{x-66},{b-128} L{x-96},{b-90} L{x-88},{b-84} L{x-58},{b-116} Z" fill="{col}" {st}/>')  # arm to knee
    o.append(f'<path d="M{x-72},{b-140} Q{x-76},{b-160} {x-62},{b-172} L{x-30},{b-172} Q{x-24},{b-156} {x-28},{b-138} Z" fill="{col}" {st}/>')  # nemes
    o.append(f'<path d="M{x-74},{b-150} Q{x-84},{b-160} {x-72},{b-168} L{x-62},{b-166} Z" fill="{col}" {st}/>')  # face
    o.append(f'<path d="M{x-64},{b-172} L{x-60},{b-198} Q{x-48},{b-206} {x-40},{b-196} L{x-36},{b-172} Z" fill="{col}" {st}/>')  # double crown
    return ''.join(o)
A(colossus(-0.2, front=False))
A(colossus(-1.4, front=True))
# small Nefertari statue by the legs
A(f'<rect x="{px(-13.6)}" y="{py(1)-46}" width="9" height="46" rx="4" fill="#ecd3a8" stroke="#7a5534"/>')
A(f'<circle cx="{px(-13.6)+4.5}" cy="{py(1)-50}" r="5" fill="#ecd3a8" stroke="#7a5534"/>')
# Ra-Horakhty niche above the door
nx, ny = px(-0.7), py(12.5)
A(f'<rect x="{nx-7}" y="{ny-30}" width="14" height="44" fill="#6d4c2e"/>')
A(f'<rect x="{nx-4}" y="{ny-24}" width="8" height="34" rx="3" fill="#e8c88f"/>')
A(f'<circle cx="{nx}" cy="{ny-30}" r="5" fill="#ffc04d"/>')
# door
A(f'<rect x="{px(-1.4)}" y="{py(fy(0)+7.5)}" width="{1.4*S}" height="{7.5*S}" fill="#2a1d12"/>')

# --- artificial dome (dashed) and hill
dcx, dcy = px(26), top
A(f'<path d="M{px(-1)},{top} A{27.5*S},{19*S} 0 0 1 {px(54)},{top}" fill="none" stroke="#c9c9c4" stroke-width="2" stroke-dasharray="7 6"/>')
A(f'<text x="{px(26)}" y="{top-19*S-10}" fill="#d8d8d2" font-size="13" text-anchor="middle">人造混凝土圓頂（跨距 55 m、高 19 m）</text>')

# --- dimension notes
A(f'<line x1="{px(-16.5)}" y1="{py(1)}" x2="{px(-16.5)}" y2="{py(21)}" stroke="#e9d6a8" stroke-width="1"/>')
A(f'<text x="{px(-17)}" y="{py(11)}" fill="#e9d6a8" font-size="11" text-anchor="end">坐像 20 m</text>')
A(f'<line x1="{px(0)}" y1="{GY+24}" x2="{px(46)}" y2="{GY+24}" stroke="#e9d6a8" stroke-width="1"/>')
A(f'<text x="{px(23)}" y="{GY+40}" fill="#3b2a18" font-size="12" text-anchor="middle" font-weight="700">往山裡約 60 公尺</text>')
A(f'<text x="{px(19.5)}" y="{py(fy(14))+18}" fill="#f1d27a" font-size="12.5" text-anchor="middle" font-weight="700">大柱廳</text>')
A(f'<text x="{px(29)}" y="{py(fy(29))+18}" fill="#f1d27a" font-size="11.5" text-anchor="middle">第二柱廳</text>')
A(f'<text x="{px(42.4)}" y="{py(fy(42))+18}" fill="#f1d27a" font-size="11.5" text-anchor="middle">聖殿</text>')
A(f'<text x="{px(-7)}" y="{py(0)+34}" fill="#3b2a18" font-size="12" text-anchor="middle" font-weight="700">大神殿正面（東）</text>')

# --- numbered markers
M = [
    (1, px(-10.5), py(18.5)),
    (2, px(-13.6) - 4, py(1) - 74),
    (3, nx + 20, ny - 34),
    (4, px(-4.2), py(H - 2)),
    (5, px(-3.4), py(4.2)),
    (6, px(-9.5), py(1.4)),
    (7, px(-11.8), py(3.6)),
    (8, px(9), py(fy(9) + 3.5)),
    (9, px(21), py(fy(21) + 9.5) - 22),
    (10, px(13.5), py(fy(13) + 1.2)),
    (11, px(44.5), py(fy(44) + 3.8)),
    (12, sx + 232, sy - 128),
    (13, px(42), top - 120),
]
circ = '①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬'
for n, x, y in M:
    A(f'<a href="#as{n}" class="mk"><g transform="translate({x:.0f},{y:.0f})">'
      f'<circle r="18" fill="#d4af37" stroke="#fff3d6" stroke-width="2.5"/>'
      f'<text y="6.5" text-anchor="middle" font-size="18" font-weight="800" fill="#1a1405">{n}</text></g></a>')
A('</svg>')
svg = '\n'.join(out)
open('/home/claude/site_src/asmap.svg', 'w', encoding='utf-8').write(svg)
print(len(svg))
