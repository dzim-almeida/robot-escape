"""Gera os sprites (GIF/PNG, 32x32) e a previa animada do mapa do Robot Escape (le tools/mapa.json, criado por gerar_mapa.py).
Uso: python3 tools/gerar_sprites.py   (requer Pillow)
Todos os GIFs tem 8 quadros de 90 ms; a mesma linha do tempo vale para a previa."""
import json, math, os
from PIL import Image, ImageDraw

T = 32           # tamanho do tile em pixels
K = 4            # super-amostragem
S = T * K
N = 8            # quadros por animacao
MS = 90
OUT = os.path.join(os.path.dirname(__file__), "..", "assets")
SPR = os.path.join(OUT, "sprites")

def new(bg=None):
    im = Image.new("RGBA", (S, S), bg or (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)

def fin(im):
    return im.resize((T, T), Image.LANCZOS)

# ---------- pisos e paredes (opacos) ----------
def floor(v):
    base = (152, 152, 158) if v == 0 else (144, 144, 150)
    im, d = new(base + (255,))
    d.rectangle([0, 0, S - 1, S - 1], outline=(118, 118, 126, 255), width=3)
    for i in (28, 60, 92):
        d.line([i, 10, i + 30, 40], fill=(172, 172, 178, 255), width=3)
    for x, y in ((10, 10), (S - 11, 10), (10, S - 11), (S - 11, S - 11)):
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(110, 110, 118, 255))
    return fin(im)

def wall():
    im, d = new((52, 52, 60, 255))
    d.rectangle([0, 0, S - 1, 26], fill=(74, 74, 84, 255))
    d.rectangle([0, 0, S - 1, S - 1], outline=(30, 30, 36, 255), width=4)
    for x, y in ((16, 40), (S - 17, 40), (16, S - 17), (S - 17, S - 17)):
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(110, 110, 120, 255))
    return fin(im)

def base_machine():
    im, d = new((58, 58, 68, 255))
    d.rectangle([0, 0, S - 1, S - 1], outline=(32, 32, 40, 255), width=4)
    return im, d

# ---------- maquinas (opacas, animadas) ----------
def conveyor(t):
    im, d = base_machine()
    d.rectangle([0, 30, S - 1, 38], fill=(240, 140, 30, 255))
    d.rectangle([0, S - 39, S - 1, S - 31], fill=(240, 140, 30, 255))
    d.rectangle([0, 38, S - 1, S - 39], fill=(24, 24, 28, 255))
    off = (t * 4) % 32
    for x in range(-32 + off, S + 32, 32):
        d.polygon([(x, 50), (x + 14, 64), (x, 78), (x + 8, 78), (x + 22, 64), (x + 8, 50)],
                  fill=(120, 120, 130, 255))
    return fin(im)

def pegador(t):
    """Maquina pegadora (portico com garra): a garra desce, fecha, sobe e abre."""
    im, d = base_machine()
    d.rectangle([6, 8, S - 7, 26], fill=(240, 180, 30, 255), outline=(30, 30, 36, 255), width=3)
    for x in range(10, S - 10, 24):
        d.polygon([(x, 8), (x + 12, 8), (x + 4, 26), (x - 8, 26)], fill=(30, 30, 36, 255))
    ph = (t % N) / N
    desce = 0.5 - 0.5 * math.cos(2 * math.pi * ph)        # 0 em cima, 1 embaixo
    y = 34 + 40 * desce
    abre = 18 if ph < 0.25 or ph > 0.75 else 7              # garra aberta em cima e fechada embaixo
    cx = 64
    d.line([cx, 26, cx, y], fill=(190, 190, 200, 255), width=6)
    d.rectangle([cx - 16, y, cx + 16, y + 12], fill=(232, 100, 40, 255), outline=(30, 30, 36, 255), width=3)
    for sg in (-1, 1):
        d.line([cx + sg * 12, y + 12, cx + sg * (abre + 6), y + 40], fill=(30, 30, 36, 255), width=12)
        d.line([cx + sg * 12, y + 12, cx + sg * (abre + 6), y + 40], fill=(210, 210, 220, 255), width=6)
    if 0.35 <= ph <= 0.65:                                   # segurando uma caixa
        d.rectangle([cx - 11, y + 32, cx + 11, y + 52], fill=(176, 108, 40, 255), outline=(80, 44, 14, 255), width=3)
    d.rectangle([20, 108, S - 21, 120], fill=(90, 90, 100, 255), outline=(30, 30, 36, 255), width=3)
    return fin(im)

def caixa(v):
    """Caixas fechadas e lacradas. v=0: papelao com fita; v=1: container de aco com trava."""
    im, d = base_machine()
    if v == 0:
        d.rectangle([12, 14, S - 13, S - 13], fill=(190, 130, 60, 255), outline=(80, 44, 14, 255), width=5)
        d.rectangle([12, 14, S - 13, 38], fill=(206, 148, 76, 255), outline=(80, 44, 14, 255), width=4)
        d.rectangle([54, 14, 74, S - 13], fill=(226, 196, 120, 255))
        d.rectangle([22, 74, 48, 96], fill=(250, 250, 245, 255), outline=(80, 44, 14, 255), width=2)
        d.line([26, 82, 44, 82], fill=(80, 44, 14, 255), width=3); d.line([26, 89, 40, 89], fill=(80, 44, 14, 255), width=3)
    else:
        d.rectangle([10, 14, S - 11, S - 13], fill=(70, 100, 130, 255), outline=(24, 36, 52, 255), width=5)
        for x in range(26, S - 14, 22):
            d.line([x, 18, x, S - 17], fill=(50, 76, 102, 255), width=5)
        d.rectangle([52, 54, 76, 80], fill=(240, 180, 30, 255), outline=(24, 36, 52, 255), width=4)
        d.ellipse([60, 62, 68, 70], fill=(24, 36, 52, 255))
    return fin(im)

# ---------- estacao e portao ----------
def station(t):
    im, d = new((140, 140, 148, 255))
    d.rectangle([0, 0, S - 1, S - 1], outline=(118, 118, 126, 255), width=3)
    glow = 0.5 + 0.5 * math.sin(2 * math.pi * t / N)
    g = int(70 + 80 * glow)
    d.rounded_rectangle([10, 10, S - 11, S - 11], radius=12, fill=(20, 60, 50, 255), outline=(60, 60, 68, 255), width=5)
    d.rectangle([22, 22, S - 23, S - 23], outline=(40, g + 90, 100, 255), width=4)
    bolt = [(72, 26), (44, 70), (62, 70), (54, 102), (88, 54), (68, 54)]
    d.polygon(bolt, fill=(60, 230, 170, 255), outline=(10, 40, 30, 255))
    return fin(im)

def gate_closed(t):
    im, d = new((70, 76, 90, 255))
    d.rectangle([0, 0, S - 1, S - 1], outline=(30, 30, 36, 255), width=4)
    for y in range(18, 88, 14):
        d.line([8, y, S - 9, y], fill=(110, 118, 135, 255), width=7)
    for i in range(4):
        d.rectangle([14 + i * 28, 100, 30 + i * 28, 118], fill=(240, 180, 30, 255) if i % 2 == 0 else (30, 30, 36, 255))
    c = (255, 70, 60, 255) if t % 4 < 2 else (120, 30, 30, 255)
    d.ellipse([92, 8, 116, 32], fill=c, outline=(30, 30, 36, 255), width=3)
    return fin(im)

def gate_open(t):
    im, d = new((198, 240, 170, 255))
    d.rectangle([0, 0, S - 1, S - 1], outline=(30, 90, 40, 255), width=4)
    d.rectangle([0, 0, S - 1, 22], fill=(110, 130, 150, 255))
    sh = 6 * math.sin(2 * math.pi * t / N)
    d.line([26 + sh, 64, 92 + sh, 64], fill=(24, 100, 40, 255), width=14)
    d.polygon([(80 + sh, 40), (108 + sh, 64), (80 + sh, 88)], fill=(24, 100, 40, 255))
    c = (70, 220, 90, 255) if t % 4 < 2 else (30, 120, 50, 255)
    d.ellipse([100, 4, 120, 20], fill=c)
    return fin(im)

# ---------- personagens e itens (transparentes) ----------
def battery(t):
    im, d = new()
    d.rounded_rectangle([40, 34, 88, 112], radius=8, fill=(245, 158, 11, 255), outline=(110, 54, 10, 255), width=5)
    d.rectangle([54, 22, 74, 34], fill=(110, 54, 10, 255))
    d.line([64, 56, 64, 90], fill=(110, 54, 10, 255), width=8)
    d.line([48, 73, 80, 73], fill=(110, 54, 10, 255), width=8)
    s = (t % N) / N
    r = int(6 + 6 * math.sin(math.pi * s))
    d.ellipse([88 - r, 38 - r, 88 + r, 38 + r], fill=(255, 245, 190, 255))
    return fin(im)

def robot(t, carrying):
    im, d = new()
    ink = (22, 40, 100, 255)
    d.line([64, 26, 64, 14], fill=ink, width=7)
    c = (130, 200, 255, 255) if t % 4 < 2 else (60, 110, 200, 255)
    d.ellipse([54, 4, 74, 24], fill=c, outline=ink, width=3)
    d.ellipse([16, 22, 112, 118], fill=(37, 99, 235, 255), outline=ink, width=6)
    for x in (46, 82):
        d.ellipse([x - 13, 50, x + 13, 76], fill=(255, 255, 255, 255), outline=ink, width=3)
        d.ellipse([x - 5, 58, x + 5, 70], fill=ink)
    if carrying:
        d.rounded_rectangle([46, 84, 82, 108], radius=4, fill=(245, 158, 11, 255), outline=(110, 54, 10, 255), width=4)
    else:
        d.rounded_rectangle([46, 84, 82, 108], radius=4, outline=(190, 219, 254, 255), width=4)
    return fin(im)

def drone(t):
    im, d = new()
    ink = (110, 20, 20, 255)
    for (x, y) in ((24, 24), (104, 24), (24, 104), (104, 104)):
        d.ellipse([x - 17, y - 17, x + 17, y + 17], fill=(252, 165, 165, 255), outline=ink, width=4)
        a = math.radians(t * 45)
        for k in (0, math.pi / 2):
            dx, dy = 14 * math.cos(a + k), 14 * math.sin(a + k)
            d.line([x - dx, y - dy, x + dx, y + dy], fill=ink, width=4)
    d.line([24, 24, 104, 104], fill=ink, width=6)
    d.line([104, 24, 24, 104], fill=ink, width=6)
    d.rounded_rectangle([36, 36, 92, 92], radius=10, fill=(220, 38, 38, 255), outline=ink, width=5)
    r = 11 + int(3 * math.sin(2 * math.pi * t / N))
    d.ellipse([64 - r, 64 - r, 64 + r, 64 + r], fill=(17, 24, 39, 255))
    d.ellipse([60, 58, 68, 66], fill=(255, 255, 255, 255))
    return fin(im)

# ---------- exportacao ----------
def save_gif(frames, path, transparent):
    if transparent:
        pal = []
        for f in frames:
            bg = Image.new("RGBA", f.size, (255, 0, 255, 255))
            a = f.split()[3].point(lambda v: 255 if v > 110 else 0)
            f2 = f.copy(); f2.putalpha(a)
            bg.alpha_composite(f2)
            q = bg.convert("RGB").quantize(colors=255, method=Image.MEDIANCUT)
            # indice 255 = transparente
            px = q.load(); ap = a.load()
            for y in range(f.size[1]):
                for x in range(f.size[0]):
                    if ap[x, y] == 0: px[x, y] = 255
            pal.append(q)
        pal[0].save(path, save_all=True, append_images=pal[1:], duration=MS, loop=0,
                    transparency=255, disposal=2, optimize=False)
    else:
        q = [f.convert("RGB").quantize(colors=48, dither=Image.Dither.NONE) for f in frames]
        q[0].save(path, save_all=True, append_images=q[1:], duration=MS, loop=0, optimize=False)

def anim(fn, name, transparent=False):
    save_gif([fn(t) for t in range(N)], os.path.join(SPR, name + ".gif"), transparent)

if __name__ == "__main__":
    os.makedirs(SPR, exist_ok=True)
    floor(0).save(os.path.join(SPR, "piso_a.png")); floor(1).save(os.path.join(SPR, "piso_b.png"))
    wall().save(os.path.join(SPR, "parede.png"))
    caixa(0).save(os.path.join(SPR, "caixa_a.png")); caixa(1).save(os.path.join(SPR, "caixa_b.png"))
    anim(conveyor, "esteira"); anim(pegador, "pegador")
    anim(station, "estacao"); anim(gate_closed, "portao_fechado"); anim(gate_open, "portao_aberto")
    anim(battery, "bateria", True); anim(drone, "drone", True)
    anim(lambda t: robot(t, False), "robo_vazio", True); anim(lambda t: robot(t, True), "robo_carregando", True)

    # previa animada do mapa
    m = json.load(open(os.path.join(os.path.dirname(__file__), "mapa.json")))
    rows = m["rows"]; R, C = len(rows), len(rows[0])
    def eh(r, c): return 0 <= r < R and 0 <= c < C and rows[r][c] == "W"
    def tipo(r, c):
        if rows[r][c] != "W": return None
        if r in (0, R - 1) or c in (0, C - 1): return "parede"
        h = 1; k = c - 1
        while eh(r, k): h += 1; k -= 1
        k = c + 1
        while eh(r, k): h += 1; k += 1
        if h >= 3: return "esteira"
        top = r
        while eh(top - 1, c) and 0 < top - 1: top -= 1
        if (r - top) % 3 == 1: return "pegador"
        return "caixa_a" if (r + c) % 2 == 0 else "caixa_b"
    fns = {"esteira": conveyor, "pegador": pegador}
    frames = []
    for t in range(N):
        im = Image.new("RGBA", (C * T, R * T))
        for r in range(R):
            for c in range(C):
                ch = rows[r][c]; ty = tipo(r, c)
                if ch == "G": tile = station(t)
                elif ch == "P": tile = gate_closed(t)
                elif ty == "parede": tile = wall()
                elif ty in ("caixa_a", "caixa_b"): tile = caixa(0 if ty == "caixa_a" else 1)
                elif ty: tile = fns[ty](t)
                else: tile = floor((r + c) % 2)
                im.paste(tile, (c * T, r * T))
        for (r, c) in m["B"]: im.alpha_composite(battery(t), (c * T, r * T))
        for (r, c) in m["D"]: im.alpha_composite(drone(t), (c * T, r * T))
        gr, gc = m["G"]
        im.alpha_composite(robot(t, False), (gc * T, gr * T))
        frames.append(im)
    os.makedirs(os.path.join(OUT, "mapa"), exist_ok=True)
    frames[0].convert("RGB").save(os.path.join(OUT, "mapa", "mapa-preview.png"))
    save_gif(frames, os.path.join(OUT, "mapa", "mapa-preview.gif"), False)
    print("ok")
