"""Re-tema dos SVGs do README (header, cards, botões).

Lê sempre a versão original (commit 06118db) e reaplica cor + efeitos, então pode rodar quantas vezes quiser:
    python3 scripts/theme.py violeta assets     # opções: rosso, mp4 (claro), violeta, azul, sunset, mclaren
"""
import re, subprocess, sys, pathlib, json, urllib.request
BASE = "06118db"
THEMES = {
  "violeta": dict(A="#A78BFA", B="#22D3EE", dim="#251E45"),
  "azul":    dict(A="#60A5FA", B="#34D399", dim="#16294A"),
  "sunset":  dict(A="#F472B6", B="#FB923C", dim="#3F1830"),
  # vermelho Marlboro da McLaren MP4/4: vermelho no destaque, branco/prata nas execuções ok
  # (assim a única célula vermelha do painel continua sendo a falha)
  "mclaren": dict(A="#E4002B", B="#FF4B2B", dim="#3A0A12", C1="#FFFFFF", C2="#B9BCC8", fail="#FF2E4D"),
}
NEUTRAL = {"#0A0A0B":"#08080D","#111113":"#0E0E16","#232327":"#22222F","#34343A":"#33334A",
           "#56565C":"#5A5A70","#8C8C93":"#9090A6","#F4F4F2":"#F4F4FA"}
FILES = ["header","card-finsight","card-enduro","card-datapulse","card-olist","btn-linkedin","btn-portfolio","btn-email"]

def src(name):
    return subprocess.check_output(["git","show",f"{BASE}:assets/{name}.svg"], text=True, encoding="utf-8")

def recolor(s, t):
    m = dict(NEUTRAL); m.update({"#D4FF3A": t["A"], "#3B4714": t["dim"]})
    if "fail" in t: m["#FF5C5C"] = t["fail"]
    return re.sub(r"#[0-9A-Fa-f]{6}\b", lambda x: m.get(x.group(0).upper(), x.group(0)), s)

def grad(id_, t, x1, x2, y1=0, y2=0, user=True):
    u = ' gradientUnits="userSpaceOnUse"' if user else ''
    return (f'<linearGradient id="{id_}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"{u}>'
            f'<stop offset="0" stop-color="{t["A"]}"/><stop offset="1" stop-color="{t["B"]}"/></linearGradient>')

def header(s, t):
    A, B = t["A"], t["B"]
    ct = dict(A=t.get("C1", A), B=t.get("C2", B))
    defs = (grad("gname", t, 44, 470) + grad("gcells", ct, 744, 920) +
            f'<linearGradient id="gborder" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{A}" stop-opacity=".7"/>'
            f'<stop offset=".35" stop-color="{A}" stop-opacity="0"/><stop offset=".7" stop-color="{B}" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="{B}" stop-opacity=".6"/></linearGradient>'
            f'<radialGradient id="au1"><stop offset="0" stop-color="{A}" stop-opacity=".38"/><stop offset="1" stop-color="{A}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="au2"><stop offset="0" stop-color="{B}" stop-opacity=".22"/><stop offset="1" stop-color="{B}" stop-opacity="0"/></radialGradient>'
            '<clipPath id="clip"><rect width="1000" height="460" rx="20"/></clipPath>'
            '<linearGradient id="scan" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            '<clipPath id="pclip"><rect x="616" y="96" width="336" height="300" rx="14"/></clipPath>')
    s = s.replace("<defs>", "<defs>" + defs, 1)
    css = ('.d1{animation:d1 14s ease-in-out infinite alternate}@keyframes d1{to{transform:translate(-120px,60px)}}'
           '.d2{animation:d2 18s ease-in-out infinite alternate}@keyframes d2{to{transform:translate(140px,-50px)}}'
           '.sc{animation:sc 4.5s ease-in-out infinite}@keyframes sc{0%{transform:translateX(-200px)}60%,100%{transform:translateX(560px)}}')
    s = s.replace("</style>", css + "</style>", 1)
    # aurora no lugar do brilho chapado
    s = re.sub(r'<circle cx="790" cy="230" r="260" fill="url\(#glow\)"/>',
               '<g clip-path="url(#clip)"><ellipse class="d1" cx="820" cy="120" rx="380" ry="260" fill="url(#au1)"/>'
               '<ellipse class="d2" cx="420" cy="470" rx="420" ry="240" fill="url(#au2)"/></g>', s)
    # borda em gradiente por cima do contorno
    s = s.replace('<text x="48" y="58"', '<rect x=".5" y=".5" width="999" height="459" rx="20" fill="none" stroke="url(#gborder)"/><text x="48" y="58"', 1)
    # nome com gradiente
    s = re.sub(r'(<text x="44" y="288"[^>]*fill=")[^"]+(")', r'\1url(#gname)\2', s)
    s = re.sub(r'Cavalchi<tspan class="g6" fill="[^"]+">\.</tspan>', 'Cavalchi.', s)
    # células ok com gradiente horizontal; painel com vidro + varredura
    s = s.replace(f'fill="{A}" opacity=".92"', 'fill="url(#gcells)"')
    s = re.sub(r'(@keyframes k\d\{[^@]*?)(15|26|37|48|59)%,90%\{fill:' + A, lambda m: m.group(1)+m.group(2)+'%,90%{fill:url(#gcells)', s)
    s = s.replace('<text x="636" y="128"', '<rect class="sc" x="616" y="96" width="200" height="300" fill="url(#scan)" clip-path="url(#pclip)"/><text x="636" y="128"', 1)
    s = s.replace('<rect x="636" y="360" width="10" height="10" rx="2" fill="'+A+'"/>', '<rect x="636" y="360" width="10" height="10" rx="2" fill="url(#gcells)"/>')
    return s

def card(s, t, name):
    A, B = t["A"], t["B"]
    defs = (f'<defs><radialGradient id="cg" cx="1" cy="0" r="1"><stop offset="0" stop-color="{A}" stop-opacity=".16"/>'
            f'<stop offset=".6" stop-color="{B}" stop-opacity=".04"/><stop offset="1" stop-color="{B}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="ce" x1="0" x2="1"><stop offset="0" stop-color="{A}" stop-opacity="0"/><stop offset=".5" stop-color="{A}"/>'
            f'<stop offset="1" stop-color="{B}" stop-opacity="0"/></linearGradient>' + grad("ca", t, 28, 452) + '</defs>')
    bg = re.search(r'<rect x="\.5" y="\.5" width="479" height="319" rx="18"[^>]*/>', s).group(0)
    s = s.replace(bg, defs + bg + '<rect x=".5" y=".5" width="479" height="319" rx="18" fill="url(#cg)"/>'
                  '<line x1="60" y1=".75" x2="420" y2=".75" stroke="url(#ce)" stroke-width="1.5" opacity=".8"/>', 1)
    s = s.replace(f'stroke="{A}" stroke-width="2"', 'stroke="url(#ca)" stroke-width="2.5"')  # linha do enduro
    s = s.replace(f'<circle cx="38" cy="176" r="9" fill="{A}"', '<circle cx="38" cy="176" r="9" fill="url(#ca)"')
    for x in (160, 262, 392):
        s = s.replace(f'<circle cx="{x}" cy="176" r="9" fill="{A}"', f'<circle cx="{x}" cy="176" r="9" fill="url(#ca)"')
    return s

def btn(s, t):
    A, B = t["A"], t["B"]
    g = grad("bg", t, 0, 188)
    return s.replace(f'fill="{A}" stroke="{A}"', 'fill="url(#bg)" stroke="none"').replace("</style>", "</style><defs>"+g+"</defs>", 1)

def build(theme, outdir):
    t = THEMES[theme]; out = pathlib.Path(outdir); out.mkdir(parents=True, exist_ok=True)
    for n in FILES:
        s = recolor(src(n), t)
        if n == "header": s = header(s, t)
        elif n.startswith("card"): s = card(s, t, n)
        elif n == "btn-linkedin": s = btn(s, t)
        (out / f"{n}.svg").write_text(s)



# ---------------------------------------------------------------------------
# Tema claro "mp4": branco, tinta preta e o vermelho Marlboro só nos detalhes.
# Precisão = régua milimetrada, células em grafite; velocidade = marcador que
# varre a régua. Uso: python3 scripts/theme.py mp4 assets
RED, INK, TINT = "#E4002B", "#111114", "#FDE8EC"
LIGHT = {"#0A0A0B": "#FFFFFF", "#111113": "#FAFAF8", "#232327": "#E8E8E4", "#34343A": "#D4D4CF",
         "#56565C": "#9C9CA3", "#8C8C93": "#6A6A72", "#F4F4F2": INK, "#D4FF3A": RED,
         "#3B4714": TINT, "#FF5C5C": RED, "#FFB547": "#F2A900",
         "#241A08": "#FFF7E6", "#5A4214": "#F1D9A6"}

def light_recolor(s):
    return re.sub(r"#[0-9A-Fa-f]{6}\b", lambda x: LIGHT.get(x.group(0).upper(), x.group(0)), s)

def light_header(s):
    # antes do recolor: células ok viram grafite, ponto do grid mais suave
    s = s.replace('fill="#D4FF3A" opacity=".92"', f'fill="{INK}" opacity=".9"')
    s = re.sub(r'(\d\d%,90%\{fill:)#D4FF3A', rf'\g<1>{INK}', s)
    s = s.replace('<rect x="636" y="360" width="10" height="10" rx="2" fill="#D4FF3A"/>', f'<rect x="636" y="360" width="10" height="10" rx="2" fill="{INK}"/>')
    s = s.replace('<circle cx="1" cy="1" r="1" fill="#34343A"/>', '<circle cx="1" cy="1" r="1" fill="#E3E3DE"/>')
    s = re.sub(r'<circle cx="790" cy="230" r="260" fill="url\(#glow\)"/>', '', s)
    s = light_recolor(s)
    defs = ('<filter id="sh" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="10" stdDeviation="14" flood-color="#111114" flood-opacity=".08"/></filter>'
            f'<linearGradient id="trail" x1="0" x2="1"><stop offset="0" stop-color="{RED}" stop-opacity="0"/><stop offset="1" stop-color="{RED}" stop-opacity=".45"/></linearGradient>')
    s = s.replace("<defs>", "<defs>" + defs, 1)
    s = s.replace("</style>", ".sw{animation:sw 7s cubic-bezier(.7,0,.2,1) infinite}@keyframes sw{0%{transform:translateX(0)}55%,100%{transform:translateX(904px)}}</style>", 1)
    s = s.replace('<rect x="616" y="96" width="336" height="300" rx="14"', '<rect x="616" y="96" width="336" height="300" rx="14" filter="url(#sh)"', 1)
    ticks = "".join(f'<line x1="{x}" y1="{452 - (8 if (x-48) % 80 == 0 else 4)}" x2="{x}" y2="452" stroke="{"#BDBDB7" if (x-48) % 80 == 0 else "#DEDED9"}"/>' for x in range(48, 953, 8))
    ruler = (f'<g>{ticks}<g class="sw"><rect x="-72" y="446" width="72" height="2" fill="url(#trail)"/>'
             f'<rect x="-1" y="440" width="2" height="12" fill="{RED}"/></g></g>')
    return s.replace("</svg>", ruler + "</svg>")

def light_card(s, name):
    if name == "card-olist":
        s = re.sub(r'(r="9" fill=")#D4FF3A(")', rf'\g<1>{INK}\2', s)
        s = s.replace('fill="#0A0A0B" text-anchor="middle">', 'fill="#FFFFFF" text-anchor="middle">')
    if name == "card-enduro":
        s = s.replace('stroke="#D4FF3A" stroke-width="2"', f'stroke="{INK}" stroke-width="2"')
    s = light_recolor(s)
    s = s.replace('fill="#FAFAF8" stroke="#E8E8E4"/>', 'fill="#FFFFFF" stroke="#E8E8E4"/>', 1)
    # número do card em vermelho, com um traço fino antes (marcação de cronometragem)
    s = re.sub(r'<text x="28" y="42" class="m4" font-size="12" fill="#6A6A72">(\d\d)</text>',
               rf'<rect x="28" y="33" width="2" height="11" fill="{RED}"/><text x="36" y="42" class="m5" font-size="12" fill="{RED}">\1</text>', s)
    return s

def build_light(outdir):
    out = pathlib.Path(outdir)
    for n in FILES:
        s = src(n)
        if n == "header": s = light_header(s)
        elif n.startswith("card"): s = light_card(s, n)
        elif n == "btn-linkedin":
            s = light_recolor(s.replace('fill="#0A0A0B"', 'fill="#FFFFFF"'))
        else:
            s = light_recolor(s).replace('fill="#FAFAF8" stroke="#D4D4CF"', 'fill="#FFFFFF" stroke="#D4D4CF"')
        (out / f"{n}.svg").write_text(s)


# ---------------------------------------------------------------------------
# Tema "rosso": header grafite com uma faixa diagonal em vermelho Marlboro e painel
# branco por cima (as duas cores da MP4/4, sem gritar), cards em grafite neutro com detalhes vermelhos.
# Uso: python3 scripts/theme.py rosso assets
MRED, DRED = "#E4002B", "#B5001F"
DARK_RED = "#FF2D4F"   # vermelho um pouco mais claro para texto pequeno sobre grafite
W = lambda o: f'#FFFFFF" fill-opacity="{o}'

def rosso_header(s):
    s = s.replace('<rect x=".5" y=".5" width="999" height="459" rx="20" fill="#0A0A0B" stroke="#232327"/>',
                  f'<rect x=".5" y=".5" width="999" height="459" rx="20" fill="#121214" stroke="#26262A"/>'
                  '<g clip-path="url(#clip)"><polygon points="720,0 1000,0 1000,460 590,460" fill="url(#slab)"/>'
                  '<line x1="720" y1="0" x2="590" y2="460" stroke="#E4002B" stroke-opacity=".7"/></g>')
    s = s.replace('<circle cx="1" cy="1" r="1" fill="#34343A"/>', '<circle cx="1" cy="1" r="1" fill="#FFFFFF" fill-opacity=".14"/>')
    s = s.replace('fill="#8C8C93">cavalchi', f'fill="{W(.72)}">cavalchi')
    s = s.replace('<circle class="pulse" cx="751" cy="54" r="4" fill="#D4FF3A"/>', f'<circle class="pulse" cx="751" cy="54" r="4" fill="{MRED}"/>')
    s = s.replace('fill="#F4F4F2" text-anchor="end">aberto', 'fill="#FFFFFE" text-anchor="end">aberto')
    s = re.sub(r'(<text x="44" y="(186|288)"[^>]*fill=")#F4F4F2', r'\1#FFFFFE', s)
    s = re.sub(r'Cavalchi<tspan class="g6" fill="#D4FF3A">', f'Cavalchi<tspan class="g6" fill="{MRED}">', s)
    s = s.replace('<text x="48" y="352" class="g4" font-size="22" fill="#F4F4F2">', '<text x="48" y="352" class="g4" font-size="22" fill="#FFFFFE">')
    s = s.replace('<text x="48" y="382" class="g4" font-size="22" fill="#8C8C93">', f'<text x="48" y="382" class="g4" font-size="22" fill="{W(.78)}">')
    s = s.replace('<text x="48" y="424" class="m4" font-size="13" fill="#56565C">', f'<text x="48" y="424" class="m4" font-size="13" fill="{W(.62)}">')
    s = re.sub(r'<circle cx="790" cy="230" r="260" fill="url\(#glow\)"/>', '', s)
    # painel branco: células ok em grafite
    s = s.replace('fill="#D4FF3A" opacity=".92"', f'fill="{INK}" opacity=".9"')
    s = re.sub(r'(\d\d%,90%\{fill:)#D4FF3A', rf'\g<1>{INK}', s)
    s = s.replace('<rect x="636" y="360" width="10" height="10" rx="2" fill="#D4FF3A"/>', f'<rect x="636" y="360" width="10" height="10" rx="2" fill="{INK}"/>')
    s = light_recolor(s)
    s = s.replace('<rect x="616" y="96" width="336" height="300" rx="14" fill="#FAFAF8" stroke="#E8E8E4"/>',
                  '<rect x="616" y="96" width="336" height="300" rx="14" fill="#FFFFFF" filter="url(#sh)"/>')
    defs = ('<clipPath id="clip"><rect width="1000" height="460" rx="20"/></clipPath>'
            f'<linearGradient id="slab" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{MRED}" stop-opacity=".22"/><stop offset=".5" stop-color="{MRED}" stop-opacity=".08"/><stop offset="1" stop-color="{MRED}" stop-opacity=".0"/></linearGradient>'
            '<filter id="sh" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="18" stdDeviation="18" flood-color="#000000" flood-opacity=".55"/></filter>'
            f'<linearGradient id="trail" x1="0" x2="1"><stop offset="0" stop-color="{MRED}" stop-opacity="0"/><stop offset="1" stop-color="{MRED}" stop-opacity=".8"/></linearGradient>')
    s = s.replace("<defs>", "<defs>" + defs, 1)
    s = s.replace("</style>", ".sw{animation:sw 7s cubic-bezier(.7,0,.2,1) infinite}@keyframes sw{0%{transform:translateX(0)}55%,100%{transform:translateX(904px)}}</style>", 1)
    ticks = "".join(f'<line x1="{x}" y1="{452 - (8 if (x-48) % 80 == 0 else 4)}" x2="{x}" y2="452" stroke="#FFFFFF" stroke-opacity="{.35 if (x-48) % 80 == 0 else .14}"/>' for x in range(48, 953, 8))
    return s.replace("</svg>", f'<g>{ticks}<g class="sw"><rect x="-72" y="446" width="72" height="2" fill="url(#trail)"/><rect x="-1" y="440" width="2" height="12" fill="{MRED}"/></g></g></svg>')

DARK = {"#0A0A0B": "#0B0B0D", "#111113": "#131315", "#232327": "#26262A", "#34343A": "#36363C",
        "#56565C": "#5C5C63", "#8C8C93": "#8F8F96", "#F4F4F2": "#F4F4F2", "#D4FF3A": DARK_RED,
        "#3B4714": "#3A0B15", "#FF5C5C": DARK_RED}

def rosso_card(s, name):
    if name == "card-olist":
        s = re.sub(r'(r="9" fill=")#D4FF3A(")', rf'\g<1>{MRED}\2', s)
        s = s.replace('fill="#0A0A0B" text-anchor="middle">', 'fill="#FFFFFF" text-anchor="middle">')
    if name == "card-enduro":
        s = s.replace('stroke="#D4FF3A" stroke-width="2"', 'stroke="#F4F4F2" stroke-width="2"')
    s = re.sub(r"#[0-9A-Fa-f]{6}\b", lambda x: DARK.get(x.group(0).upper(), x.group(0)), s)
    s = re.sub(r'<text x="28" y="42" class="m4" font-size="12" fill="#8F8F96">(\d\d)</text>',
               rf'<rect x="28" y="33" width="2" height="11" fill="{DARK_RED}"/><text x="36" y="42" class="m5" font-size="12" fill="{DARK_RED}">\1</text>', s)
    # vermelho sólido escorrendo pela borda de cima, bem fino
    s = s.replace('stroke="#26262A"/>', 'stroke="#26262A"/><path d="M18 .75 H140" stroke="url(#edge)" stroke-width="1.5"/>'
                  f'<defs><linearGradient id="edge" x1="18" x2="140" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{MRED}"/><stop offset="1" stop-color="{MRED}" stop-opacity="0"/></linearGradient></defs>', 1)
    return s

def build_rosso(outdir):
    out = pathlib.Path(outdir)
    for n in FILES:
        s = src(n)
        if n == "header": s = rosso_header(s)
        elif n.startswith("card"): s = rosso_card(s, n)
        elif n == "btn-linkedin":
            s = s.replace('fill="#D4FF3A" stroke="#D4FF3A"', f'fill="{MRED}" stroke="{MRED}"').replace('fill="#0A0A0B"', 'fill="#FFFFFF"')
        else:
            s = re.sub(r"#[0-9A-Fa-f]{6}\b", lambda x: DARK.get(x.group(0).upper(), x.group(0)), s)
        (out / f"{n}.svg").write_text(s)

# ---------------------------------------------------------------------------
# Tema "pipeline": azul-grafite sóbrio, um único acento (verde de "success") e o
# header vira um DAG de lineage. Uso: python scripts/theme.py pipeline assets
BG, PANEL, LN, LN2, MUT, SEC, TXT, ACC, ACCD = ("#0B0F14", "#10161D", "#1C2530", "#2A3542",
    "#5D6B7B", "#8D9AAA", "#E6EDF3", "#3DDC97", "#0E2A20")
PIPE = {"#0A0A0B": BG, "#111113": PANEL, "#232327": LN, "#34343A": LN2, "#56565C": MUT,
        "#8C8C93": SEC, "#F4F4F2": TXT, "#D4FF3A": ACC, "#3B4714": ACCD, "#FF5C5C": "#F0616D"}

def pipe_recolor(s):
    return re.sub(r"#[0-9A-Fa-f]{6}\b", lambda x: PIPE.get(x.group(0).upper(), x.group(0)), s)

def pipe_header():
    style = re.search(r"<style>.*?</style>", src("header"), re.S).group(0)  # fontes Geist embutidas
    style = style.replace("</style>", ".flow{animation:f 1.2s linear infinite}@keyframes f{to{stroke-dashoffset:-14}}</style>")
    node = lambda x, y, w, label, on=False: (
        f'<rect x="{x}" y="{y}" width="{w}" height="30" rx="7" fill="{ACCD if on else BG}" stroke="{ACC if on else LN2}"/>'
        f'<text x="{x + w / 2}" y="{y + 19}" class="m4" font-size="11" fill="{ACC if on else TXT}" text-anchor="middle">{label}</text>')
    edge = lambda d: f'<path class="flow" d="{d}" fill="none" stroke="{LN2}" stroke-width="1.5" stroke-dasharray="3 4"/>'
    spine = "C{a} 202 784 198 784 214 L784 272 C784 318 {b} 314 {b} 330"
    packet = lambda a, b, delay: (f'<circle r="3" fill="{ACC}"><animateMotion dur="3.2s" begin="{delay}s" repeatCount="indefinite" '
                                  f'path="M{a} 186 {spine.format(a=a, b=b)}"/></circle>')
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 440" width="1000" height="440" role="img" '
        f'aria-label="João Pedro Cavalchi, engenheiro de dados">{style}'
        '<defs><pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="#FFFFFF" stroke-opacity=".035"/></pattern>'
        '<clipPath id="clip"><rect width="1000" height="440" rx="20"/></clipPath></defs>'
        f'<rect x=".5" y=".5" width="999" height="439" rx="20" fill="{BG}" stroke="{LN}"/>'
        '<rect width="1000" height="440" fill="url(#grid)" clip-path="url(#clip)"/>'
        f'<text x="48" y="58" class="m4" font-size="13" fill="{SEC}">cavalchi / data engineering</text>'
        f'<circle class="pulse" cx="782" cy="54" r="4" fill="{ACC}"/>'
        f'<text x="952" y="58" class="m4" font-size="13" fill="{TXT}" text-anchor="end">status: open_to_work</text>'
        f'<text x="44" y="178" class="g6" font-size="92" fill="{TXT}" letter-spacing="-4">João Pedro</text>'
        f'<text x="44" y="268" class="g6" font-size="92" fill="{TXT}" letter-spacing="-4">Cavalchi<tspan fill="{ACC}">.</tspan></text>'
        f'<text x="48" y="330" class="g4" font-size="21" fill="{TXT}">Engenheiro de dados. Faço dado bagunçado chegar</text>'
        f'<text x="48" y="359" class="g4" font-size="21" fill="{SEC}">limpo, testado e no horário.</text>'
        f'<text x="48" y="404" class="m4" font-size="13" fill="{MUT}">python  ·  sql  ·  dbt  ·  airflow  ·  postgresql  ·  docker</text>'
        # painel de lineage: fontes → ingestão → modelos testados → consumo
        f'<rect x="616" y="88" width="336" height="316" rx="14" fill="{PANEL}" stroke="{LN}"/>'
        f'<text x="636" y="118" class="m5" font-size="13" fill="{TXT}">lineage</text>'
        f'<text x="932" y="118" class="m4" font-size="11" fill="{MUT}" text-anchor="end">dag · daily</text>'
        f'<line x1="616" y1="134" x2="952" y2="134" stroke="{LN}"/>'
        + "".join(edge(f"M{a} 186 C{a} 202 784 198 784 214") for a in (684, 784, 884))
        + edge("M784 244 L784 272")
        + "".join(edge(f"M784 302 C784 318 {b} 314 {b} 330") for b in (714, 854))
        + node(642, 156, 84, "api") + node(742, 156, 84, "pdf") + node(842, 156, 84, "csv")
        + node(704, 214, 160, "ingest · python") + node(704, 272, 160, "dbt · tested")
        + node(650, 330, 128, "dashboards", True) + node(790, 330, 128, "rag analyst", True)
        + packet(684, 714, 0) + packet(884, 854, 1.1) + packet(784, 854, 2.2)
        + f'<circle cx="640" cy="382" r="3.5" fill="{ACC}"/>'
        f'<text x="650" y="386" class="m4" font-size="11" fill="{ACC}">last_run: success</text>'
        f'<text x="932" y="386" class="m4" font-size="11" fill="{MUT}" text-anchor="end">0 testes falhando</text>'
        '</svg>')

# --- cards de projeto (1000x320): texto + 3 números reais à esquerda, painel próprio à direita
RED, AMB = "#F0616D", "#E3B341"
T = lambda x, y, txt, cls="m4", size=11, fill=SEC, extra="": f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" fill="{fill}"{extra}>{txt}</text>'
R = lambda x, y, w, h, fill=BG, stroke=LN2, rx=7, extra="": f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}"{extra}/>'

def fonts(css=""):
    st = re.search(r"<style>.*?</style>", src("header"), re.S).group(0)  # Geist embutida
    st = re.sub(r"@keyframes k\d\{.*?\}\}\.r\d\{[^}]*\}", "", st)
    return st.replace("</style>", ".flow{animation:f 1.2s linear infinite}@keyframes f{to{stroke-dashoffset:-14}}"
                      ".caret{animation:c 1s steps(1) infinite}@keyframes c{50%{opacity:0}}" + css + "</style>")

def pipe_card(num, name, tags, desc, metrics, link, cta, title, meta, panel, css=""):
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 320" width="1000" height="320" role="img" aria-label="{name}">',
           fonts(css),
           '<defs><pattern id="g" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="#FFFFFF" stroke-opacity=".03"/></pattern></defs>',
           R(.5, .5, 999, 319, BG, LN, 18),
           f'<path d="M18 .75 H180" stroke="{ACC}" stroke-opacity=".7" stroke-width="1.5"/>',
           f'<rect x="44" y="40" width="2" height="12" fill="{ACC}"/>', T(52, 50, num, "m5", 12, ACC),
           T(80, 50, tags, size=11, fill=MUT, extra=' letter-spacing="0.6"'),
           T(42, 104, name, "g6", 40, TXT, ' letter-spacing="-1.5"'),
           T(44, 140, desc[0], "g4", 16), T(44, 162, desc[1], "g4", 16)]
    for i, (v, lab) in enumerate(metrics):
        x = 44 + i * 142
        out += [f'<line x1="{x}" y1="194" x2="{x}" y2="252" stroke="{LN2}"/>',
                T(x + 12, 224, v, "g6", 24, TXT, ' letter-spacing="-0.5"'), T(x + 12, 246, lab, size=11, fill=MUT)]
    out += [f'<line x1="44" y1="274" x2="460" y2="274" stroke="{LN}"/>', T(44, 298, link, fill=MUT),
            T(460, 298, cta, "m5", 12, ACC, ' text-anchor="end"'),
            R(500, 28, 456, 264, PANEL, LN, 12), '<rect x="500" y="68" width="456" height="224" fill="url(#g)"/>',
            T(520, 54, title, "m5", 12, TXT), T(936, 54, meta, fill=MUT, extra=' text-anchor="end"'),
            f'<line x1="500" y1="68" x2="956" y2="68" stroke="{LN}"/>', panel, '</svg>']
    return "".join(out)

def fade(n, period, start=8, step=6):
    """CSS que faz a linha i aparecer em sequência e sumir no fim do ciclo."""
    css = ""
    for i in range(n):
        a = start + i * step
        css += (f".l{i}{{animation:l{i} {period}s linear infinite}}"
                f"@keyframes l{i}{{0%,{a}%{{opacity:0}}{a + 1}%,94%{{opacity:1}}100%{{opacity:0}}}}")
    return css

def finsight():
    rows = [("retrieve", "daily_metrics → pgvector · k=5", SEC), ("context", "PETR4.SA · VALE3.SA · ITUB4.SA", SEC),
            ("generate", "llama-3.3-70b via groq", SEC), ("answer", "só com o que o pipeline carregou ✓", ACC)]
    p = [R(520, 84, 416, 34, BG, LN2, 8), T(534, 106, "›", "m5", 13, ACC),
         T(550, 106, "qual ativo teve a maior volatilidade na semana?", size=12, fill=TXT),
         f'<rect class="caret" x="904" y="96" width="7" height="14" fill="{ACC}"/>']
    for i, (k, v, c) in enumerate(rows):
        y = 146 + i * 24
        p += [f'<g class="l{i}">', T(534, y, k, size=11, fill=MUT), T(624, y, v, size=11, fill=c), '</g>']
    chips, x = ["yahoo/finnhub", "airflow", "dbt", "pgvector", "react"], 520
    for i, c in enumerate(chips):
        w = len(c) * 7 + 20
        p.append(R(x, 248, w, 26, BG, ACC if c == "pgvector" else LN2) + T(x + w / 2, 265, c, size=10, fill=TXT, extra=' text-anchor="middle"'))
        if i < len(chips) - 1:
            p.append(f'<line class="flow" x1="{x + w + 3}" y1="261" x2="{x + w + 13}" y2="261" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="3 4"/>')
        x += w + 16
    return pipe_card("01", "FinSight", "AIRFLOW · DBT · PGVECTOR · LLAMA 3.3",
                     ("Pipeline diário de ações da B3 com um analista RAG", "que só responde com o que o pipeline carregou."),
                     [("seg–sex", "roda 19:30 BRT"), ("3", "tickers monitorados"), ("RAG", "sobre pgvector")],
                     "github.com/Cavalchi/FinSight", "ver projeto ↗", "rag_analyst", "resposta ancorada", "".join(p), fade(4, 9, 10, 12))

RACE_URL = "https://wecsp.netlify.app/data/race.json"  # fonte única: os números que o próprio site do EnduroMetrics publica

def race():
    return json.load(urllib.request.urlopen(RACE_URL, timeout=20))

def enduro():
    d = race(); f = d["facts"]
    steps = [("ritmo", f["gap_pace"]), (f"pits {f['stops_alpine']}×{f['stops_bmw']}", f["gap_pits"]),
             ("FCY", f["gap_fcy"]), ("volta 1", f["gap_rest"]), ("final", round(f["final_gap"], 1))]
    assert abs(sum(v for _, v in steps[:-1]) - steps[-1][1]) < 0.15, "decomposição não fecha no gap oficial"
    base, k, y0, acc, p = 0.0, 1.9, 250, 0.0, []
    for i, (lab, v) in enumerate(steps):
        x = 540 + i * 82
        lo, hi = (0, v) if lab == "final" else (min(acc, acc + v), max(acc, acc + v))
        color = TXT if lab == "final" else (ACC if v < 0 else RED)
        h = max((hi - lo) * k, 2)
        p.append(f'<rect class="bar" style="animation-delay:{i * .25}s" x="{x}" y="{y0 - hi * k:.1f}" width="56" height="{h:.1f}" rx="3" fill="{color}" fill-opacity="{1 if lab == "final" else .8}"/>')
        p.append(T(x + 28, f"{y0 - hi * k - 8:.1f}", f"{v:+.1f}", "m5", 11, color, ' text-anchor="middle"'))
        p.append(T(x + 28, 274, lab, size=10, fill=MUT, extra=' text-anchor="middle"'))
        if lab != "final":
            acc += v
            p.append(f'<line x1="{x + 56}" y1="{y0 - acc * k:.1f}" x2="{x + 82}" y2="{y0 - acc * k:.1f}" stroke="{MUT}" stroke-dasharray="2 3"/>')
    p.append(f'<line x1="524" y1="{y0}" x2="932" y2="{y0}" stroke="{LN2}"/>')
    css = ".bar{transform-box:fill-box;transform-origin:bottom;animation:gr .9s cubic-bezier(.2,.8,.2,1) both}@keyframes gr{from{transform:scaleY(0)}}"
    return pipe_card("02", "EnduroMetrics", "PYTHON · PDFPLUMBER · POSTGRESQL · DBT",
                     ("Cronometragem oficial da FIA WEC (PDF + CSV) vira", "warehouse em dbt e um site com a corrida volta a volta."),
                     [(str(f["laps_led"]), "voltas na liderança"), (f"+{f['final_gap']:.1f}s", f"do vencedor, em P{f['final_position']}"),
                      (str(d["meta"]["pit_stops"]), "pit stops parseados")],
                     "wecsp.netlify.app", "ver site ao vivo ↗", "gap_decomposition", "Alpine #35 − BMW #15 · s", "".join(p), css)

def datapulse():
    layers, p = [("bronze", "#C08457", ACC), ("silver", "#AEB8C4", AMB), ("gold", "#E3B341", ACC)], []
    for i, (n, c, st) in enumerate(layers):
        x = 528 + i * 140
        p += [R(x, 82, 116, 30, BG, LN2), f'<circle cx="{x + 16}" cy="97" r="4" fill="{c}"/>', T(x + 28, 101, n, size=11, fill=TXT),
              f'<circle class="pulse" cx="{x + 102}" cy="97" r="3.5" fill="{st}"/>']
        if i < 2:
            p.append(f'<line class="flow" x1="{x + 120}" y1="97" x2="{x + 136}" y2="97" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="3 4"/>')
    for i, (n, v) in enumerate([("completeness", 98), ("accuracy", 96), ("consistency", 91), ("freshness", 84), ("uniqueness", 99)]):
        y = 132 + i * 19
        p += [T(528, y + 9, n, size=10, fill=MUT), f'<rect x="640" y="{y}" width="240" height="8" rx="4" fill="{LN}"/>',
              f'<rect class="bar" style="animation-delay:{i * .15}s" x="640" y="{y}" width="{240 * v / 100:.0f}" height="8" rx="4" fill="{AMB if v < 90 else ACC}"/>',
              T(928, y + 9, v, "m5", 10, TXT, ' text-anchor="end"')]
    p += [R(520, 236, 416, 34, "#2A2210", "#5A4A1E", 8), f'<circle class="pulse" cx="538" cy="253" r="4" fill="{AMB}"/>',
          T(552, 257, "schema drift em silver.orders: coluna nova detectada", size=11, fill=AMB)]
    css = ".bar{transform-box:fill-box;transform-origin:left;animation:gw 1s cubic-bezier(.2,.8,.2,1) both}@keyframes gw{from{transform:scaleX(0)}}"
    return pipe_card("03", "DataPulse", "PYTHON · FLASK · SQLALCHEMY · PANDAS",
                     ("Observabilidade de pipelines Bronze → Silver → Gold:", "frescor, qualidade, schema drift e alertas."),
                     [("3", "camadas medallion"), ("5", "checks de qualidade"), ("4", "tipos de alerta")],
                     "github.com/Cavalchi/DataPulse", "ver projeto ↗", "medallion_monitor", "dados de demo", "".join(p), css)

def olist():
    # perfil de memória ilustrativo: leitura inteira estoura, chunksize fica plano
    full = "M524 236 C600 232 640 200 690 150 S760 96 790 92"
    saw = "M524 222 " + " ".join(f"L{524 + i * 26 + 20} 210 L{524 + i * 26 + 26} 222" for i in range(15))
    p = [f'<line x1="524" y1="90" x2="932" y2="90" stroke="{RED}" stroke-dasharray="4 4" stroke-opacity=".7"/>',
         T(932, 84, "limite de RAM", size=10, fill=RED, extra=' text-anchor="end"'),
         f'<path class="draw" d="{full}" fill="none" stroke="{RED}" stroke-width="2"/>',
         f'<g class="l0">{T(798, 96, "OOM ✕", "m5", 11, RED)}</g>',
         T(540, 186, "read_csv() inteiro", size=10, fill=RED),
         f'<path class="draw2" d="{saw}" fill="none" stroke="{ACC}" stroke-width="2"/>',
         T(820, 204, "chunksize", "m5", 11, ACC)]
    x = 520
    for i, (n, o) in enumerate([("customers", 1), ("orders", 2), ("order_items", 3), ("products", 1)]):
        w = len(n) * 7 + 34
        p += [R(x, 246, w, 28, BG, LN2), f'<circle cx="{x + 13}" cy="260" r="7" fill="{ACC}"/>',
              T(x + 13, 263.5, o, "m5", 9, BG, ' text-anchor="middle"'), T(x + 25, 264, n, size=10, fill=TXT)]
        x += w + 10
    css = (".draw{stroke-dasharray:420;animation:dr 6s ease-out infinite}@keyframes dr{0%{stroke-dashoffset:420}40%,100%{stroke-dashoffset:0}}"
           ".draw2{stroke-dasharray:820;animation:dr2 6s linear infinite}@keyframes dr2{0%{stroke-dashoffset:820}70%,100%{stroke-dashoffset:0}}"
           ".l0{animation:o 6s linear infinite}@keyframes o{0%,38%{opacity:0}40%,100%{opacity:1}}")
    return pipe_card("04", "Pipeline Olist", "PYTHON · PANDAS · SQLALCHEMY · POSTGRESQL",
                     ("Carga em lotes de milhões de linhas da Olist no", "PostgreSQL, com schema em DDL e FKs respeitadas."),
                     [("chunks", "memória constante"), ("FK-first", "ordem de inserção"), ("+48 dias", "atraso no Norte/NE")],
                     "Cavalchi/Pipeline-de-Vendas-E-commerce", "ver projeto ↗", "memory_profile", "etl_olist.py", "".join(p), css)

def dbt_run():
    """Terminal com o dbt build real do EnduroMetrics (modelos e linhas do README do projeto)."""
    d = race(); laps = f"{d['meta']['laps_total']:,}"
    # linhas de cada modelo = tamanho das seções do race.json; fct_pit_strategy não é exportado, vem do README do projeto
    models = [("staging.stg_laps", laps), ("staging.stg_pit_stops", f"{len(d['pits'])}"), ("staging.stg_classification", f"{len(d['hourly'])}"),
              ("marts.dim_cars", f"{len(d['classification'])}"), ("marts.fct_stints", f"{len(d['stints'])}"), ("marts.fct_gap_evolution", laps), ("marts.fct_pit_strategy", "17")]
    lines = [[("$ ", ACC), ("dbt build", TXT), ("   # endurometrics", MUT)],
             [("Running with dbt · postgres · 7 models", MUT)]]
    for i, (m, r) in enumerate(models, 1):
        lines.append([(f"{i} of 7  ", MUT), ("OK  ", ACC), (f"{m} ".ljust(34, "."), TXT), (f" {r.rjust(5)} rows", SEC)])
    lines += [[("assert ", MUT), ("gap_alpine_bmw == official_gap", TXT), (f"   +{d['facts']['final_gap']:.1f}s ✓", ACC)],
              [("Completed successfully.", ACC)]]
    body = []
    for i, ln in enumerate(lines):
        y = 92 + i * 22
        spans = "".join(f'<tspan fill="{c}">{t.replace("&", "&amp;")}</tspan>' for t, c in ln)
        body.append(f'<text class="l{i} m4" x="44" y="{y}" font-size="13" xml:space="preserve">{spans}</text>')
    y_end = 92 + (len(lines) - 1) * 22
    body.append(f'<g class="l{len(lines) - 1}"><rect class="caret" x="{44 + 24 * 7.8:.0f}" y="{y_end - 12}" width="8" height="15" fill="{ACC}"/></g>')
    css = fade(len(lines), 12, 4, 6)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 344" width="1000" height="344" role="img" '
            f'aria-label="Terminal rodando dbt build do EnduroMetrics: 7 modelos OK">{fonts(css)}'
            + R(.5, .5, 999, 343, PANEL, LN, 18)
            + f'<path d="M.5 48 H999.5" stroke="{LN}"/>'
            + "".join(f'<circle cx="{28 + i * 18}" cy="24" r="5.5" fill="{LN2}"/>' for i in range(3))
            + T(500, 29, "~/endurometrics — dbt build", size=12, fill=MUT, extra=' text-anchor="middle"')
            + T(972, 29, "● prod", size=11, fill=ACC, extra=' text-anchor="end"')
            + "".join(body) + "</svg>")

def build_pipeline(outdir):
    out = pathlib.Path(outdir)
    gen = {"header": pipe_header, "card-finsight": finsight, "card-enduro": enduro,
           "card-datapulse": datapulse, "card-olist": olist}
    for n in FILES:
        s = gen[n]() if n in gen else pipe_recolor(src(n))
        if n == "btn-portfolio":
            s = s.replace("Portfólio  ↗", "Site  ↗").replace('aria-label="Portfólio"', 'aria-label="Site"')
        (out / f"{n}.svg").write_text(s, encoding="utf-8")
    (out / "dbt-run.svg").write_text(dbt_run(), encoding="utf-8")

if __name__ == "__main__":
    {"mp4": build_light, "rosso": build_rosso, "pipeline": build_pipeline}.get(sys.argv[1], lambda o: build(sys.argv[1], o))(sys.argv[2])
