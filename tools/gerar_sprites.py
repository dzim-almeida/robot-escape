"""Gera os sprites (GIF/PNG, 32x32) e a previa animada do mapa do Robot Escape (le tools/mapa.json, criado por gerar_mapa.py).
Uso: python3 tools/gerar_sprites.py   (requer Pillow)
Todos os GIFs tem 8 quadros de 90 ms (um ciclo = 720 ms). Pegador e prensa tem PNG parado + GIF de acao."""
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

def muro():
    im, d = new((60, 62, 72, 255))
    d.rectangle([0, 0, S - 1, S - 1], outline=(30, 30, 38, 255), width=4)
    d.line([6, 64, S - 7, 64], fill=(40, 42, 50, 255), width=4)
    d.line([6, 68, S - 7, 68], fill=(84, 86, 98, 255), width=2)
    for x, y in ((20, 20), (S - 21, 20), (20, S - 21), (S - 21, S - 21)):
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(104, 106, 118, 255))
    return fin(im)

def prensa(t):
    """Prensa hidraulica: a cabeca desce, bate na chapa e sobe."""
    im, d = base_machine()
    for x in (20, S - 21):
        d.rectangle([x - 5, 10, x + 5, S - 12], fill=(120, 124, 136, 255), outline=(30, 30, 36, 255), width=2)
    ph = (t % N) / N
    desce = 0.5 - 0.5 * math.cos(2 * math.pi * ph) if ph < 0.5 else 0.5 - 0.5 * math.cos(2 * math.pi * ph)
    y = 14 + 52 * desce
    d.rectangle([56, 8, 72, y], fill=(190, 192, 202, 255), outline=(30, 30, 36, 255), width=3)
    d.rectangle([24, y, S - 25, y + 26], fill=(90, 96, 112, 255), outline=(30, 30, 36, 255), width=4)
    for x in range(30, S - 30, 24):
        d.polygon([(x, y + 26), (x + 12, y + 26), (x + 6, y + 20)], fill=(240, 180, 30, 255))
    d.rectangle([16, 100, S - 17, 118], fill=(70, 74, 86, 255), outline=(30, 30, 36, 255), width=3)
    d.rectangle([34, 94, S - 35, 100], fill=(176, 120, 60, 255))
    if desce > 0.92:
        for dx in (-34, 34):
            d.polygon([(64 + dx, 96), (64 + dx + 8, 84), (64 + dx + 14, 98)], fill=(255, 230, 120, 255))
    return fin(im)

def ventilador(t):
    """Ventilador industrial girando."""
    im, d = base_machine()
    cx = cy = S // 2
    d.ellipse([10, 10, S - 11, S - 11], fill=(24, 24, 30, 255), outline=(120, 124, 136, 255), width=6)
    a0 = t * 22.5
    for k in range(4):
        a = math.radians(a0 + k * 90)
        pts = [(cx, cy)]
        for da in (-4, 14, 28):
            aa = a + math.radians(da)
            pts.append((cx + 46 * math.cos(aa), cy + 46 * math.sin(aa)))
        d.polygon(pts, fill=(150, 200, 230, 255), outline=(30, 40, 60, 255))
    d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=(90, 96, 112, 255), outline=(30, 30, 36, 255), width=3)
    return fin(im)

def painel(t):
    """Painel de controle com luzes piscando e tela com barras."""
    im, d = base_machine()
    d.rounded_rectangle([14, 12, S - 15, S - 13], radius=8, fill=(78, 82, 96, 255), outline=(30, 30, 36, 255), width=4)
    d.rectangle([26, 24, S - 27, 66], fill=(10, 30, 24, 255), outline=(30, 30, 36, 255), width=3)
    for i in range(5):
        h = 8 + int(14 * (0.5 + 0.5 * math.sin(2 * math.pi * (t / N) + i * 1.3)))
        d.rectangle([32 + i * 14, 62 - h, 40 + i * 14, 62], fill=(70, 230, 140, 255))
    cores = [(255, 70, 60, 255), (250, 200, 40, 255), (70, 220, 90, 255)]
    for i, c in enumerate(cores):
        on = (t + i * 3) % 6 < 3
        col = c if on else tuple(int(v * 0.35) for v in c[:3]) + (255,)
        d.ellipse([30 + i * 28, 78, 48 + i * 28, 96], fill=col, outline=(30, 30, 36, 255), width=3)
    d.rectangle([30, 104, S - 31, 110], fill=(40, 42, 50, 255))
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
    muro().save(os.path.join(SPR, "muro.png"))
    anim(conveyor, "esteira"); anim(ventilador, "ventilador"); anim(painel, "painel")
    for fn, nome in ((pegador, "pegador"), (prensa, "prensa")):     # PNG parado + GIF de acao
        fn(0).save(os.path.join(SPR, nome + ".png")); anim(fn, nome)
    anim(station, "estacao"); anim(gate_closed, "portao_fechado"); anim(gate_open, "portao_aberto")
    anim(battery, "bateria", True); anim(drone, "drone", True)
    robot(0, False).save(os.path.join(SPR, "robo_vazio.png")); robot(0, True).save(os.path.join(SPR, "robo_carregando.png"))

    # previa animada do mapa: 24 quadros; pegadores e prensas acionam em momentos sorteados
    import random
    m = json.load(open(os.path.join(os.path.dirname(__file__), "mapa.json")))
    rows, dec = m["rows"], m["decor"]; R, C = len(rows), len(rows[0])
    NF = 24
    rnd = random.Random(5)
    inicio = {}
    for r in range(R):
        for c in range(C):
            if dec[r][c] in "pr" and rnd.random() < 0.7: inicio[(r, c)] = rnd.randrange(NF)
    cont = {"e": conveyor, "v": ventilador, "c": painel}
    ativ = {"p": pegador, "r": prensa}
    fixo = {"B": wall(), "#": muro(), "x": caixa(0), "y": caixa(1)}
    frames = []
    for t in range(NF):
        im = Image.new("RGBA", (C * T, R * T))
        for r in range(R):
            for c in range(C):
                ch = dec[r][c]
                if ch == "G": tile = station(t)
                elif ch == "P": tile = gate_closed(t)
                elif ch in fixo: tile = fixo[ch]
                elif ch in cont: tile = cont[ch](t)
                elif ch in ativ:
                    k = (t - inicio.get((r, c), 99)) % NF
                    tile = ativ[ch](k) if k < N else ativ[ch](0)
                else: tile = floor((r + c) % 2)
                im.paste(tile, (c * T, r * T))
        for (r, c) in m["B"]: im.alpha_composite(battery(t), (c * T, r * T))
        for (r, c) in m["D"]: im.alpha_composite(drone(t), (c * T, r * T))
        gr, gc = m["G"]
        im.alpha_composite(robot(0, False), (gc * T, gr * T))
        frames.append(im)
    os.makedirs(os.path.join(OUT, "mapa"), exist_ok=True)
    frames[0].convert("RGB").save(os.path.join(OUT, "mapa", "mapa-preview.png"))
    # paleta unica para todos os quadros: o GIF guarda so as diferencas e fica bem menor
    colagem = Image.new("RGB", (C * T, R * T * 3))
    for i, k in enumerate((0, 5, 13)): colagem.paste(frames[k].convert("RGB"), (0, i * R * T))
    pal = colagem.quantize(colors=96, dither=Image.Dither.NONE)
    q = [f.convert("RGB").quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    q[0].save(os.path.join(OUT, "mapa", "mapa-preview.gif"), save_all=True, append_images=q[1:],
              duration=MS, loop=0, optimize=False)
    print("ok")
