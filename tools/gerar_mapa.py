"""Gera o labirinto 24x18 do Robot Escape (determinístico, semente fixa) e salva tools/mapa.json.
Uso: python3 tools/gerar_mapa.py"""
import json, os, random
from collections import deque

R, C = 18, 24
SEMENTE = 7
N_DRONES = 4
N_ESTEIRAS = 4                                   # trechos de esteira
N_CAIXAS = 12
MAQUINAS = {'p': 5, 'r': 4, 'v': 3, 'c': 3}       # pegador, prensa, ventilador, painel
PROB_LACO = 0.14
PROB_ABRIR_BECO = 0.7   # chance de cada beco sem saida ganhar uma segunda saida      # chance de abrir uma parede extra (cria voltas no labirinto)

def gerar(seed=SEMENTE):
    rnd = random.Random(seed)
    g = [['W'] * C for _ in range(R)]
    nl, nc = 8, 11                      # celulas do labirinto
    vis = set(); pilha = [(0, 0)]; vis.add((0, 0))
    def abre(i, j): g[2 * i + 1][2 * j + 1] = '.'
    abre(0, 0)
    while pilha:
        i, j = pilha[-1]
        viz = [(i + di, j + dj) for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1))
               if 0 <= i + di < nl and 0 <= j + dj < nc and (i + di, j + dj) not in vis]
        if not viz: pilha.pop(); continue
        ni, nj = rnd.choice(viz); vis.add((ni, nj)); abre(ni, nj)
        g[i + ni + 1][j + nj + 1] = '.'
        pilha.append((ni, nj))
    # lacos
    for i in range(nl):
        for j in range(nc):
            for di, dj in ((1, 0), (0, 1)):
                ni, nj = i + di, j + dj
                if ni < nl and nj < nc and g[i + ni + 1][j + nj + 1] == 'W' and rnd.random() < PROB_LACO:
                    g[i + ni + 1][j + nj + 1] = '.'
    return g

def becos(g):
    """Casas livres com uma unica vizinha livre (becos sem saida)."""
    out = []
    for r in range(1, R - 1):
        for c in range(1, C - 1):
            if g[r][c] in '.G':
                n = sum(g[r + dr][c + dc] in '.GP' for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                if n == 1: out.append((r, c))
    return out

def abrir_becos(g, rnd):
    """Derruba uma parede ao lado de cada beco escolhido, ligando-o a outro corredor."""
    for (r, c) in becos(g):
        if rnd.random() > PROB_ABRIR_BECO: continue
        opcoes = [(r + dr, c + dc) for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))
                  if g[r + dr][c + dc] == 'W' and 1 <= r + 2 * dr <= 15 and 1 <= c + 2 * dc <= 21
                  and g[r + 2 * dr][c + 2 * dc] == '.']
        if opcoes:
            pr, pc = rnd.choice(opcoes); g[pr][pc] = '.'

def bfs(g, ini):
    dist = {ini: 0}; q = deque([ini])
    while q:
        r, c = q.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (r + dr, c + dc)
            if 0 <= n[0] < R and 0 <= n[1] < C and n not in dist and g[n[0]][n[1]] in '.G':
                dist[n] = dist[(r, c)] + 1; q.append(n)
    return dist

def decorar(g):
    """Escolhe o visual de cada W: poucas maquinas espalhadas, algumas caixas e o resto muro liso.
    Letras: B borda, # muro, e esteira, p pegador, r prensa, v ventilador, c painel, x/y caixas."""
    rnd = random.Random(11)
    dec = [[('#' if ch == 'W' else ch) for ch in row] for row in g]
    for r in range(R):
        for c in range(C):
            if g[r][c] == 'W' and (r in (0, R - 1) or c in (0, C - 1)): dec[r][c] = 'B'
    def interior(r, c): return g[r][c] == 'W' and dec[r][c] == '#'
    # esteiras: trechos de ate 6 casas em paredes horizontais, em linhas diferentes
    runs = []
    for r in range(1, R - 1):
        c = 1
        while c < C - 1:
            if g[r][c] == 'W':
                e = c
                while e < C - 1 and g[r][e] == 'W': e += 1
                if e - c >= 3: runs.append((r, c, e - 1))
                c = e
            else: c += 1
    rnd.shuffle(runs); usadas = set(); n = 0
    for (r, c0, c1) in runs:
        if r in usadas or n == N_ESTEIRAS: continue
        ini = rnd.randint(c0, max(c0, c1 - 5)); fim = min(c1, ini + 5)
        for c in range(ini, fim + 1): dec[r][c] = 'e'
        usadas.add(r); n += 1
    def livre_vizinho(r, c):
        return any(g[r + dr][c + dc] in '.G' for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    cand = [(r, c) for r in range(1, R - 1) for c in range(1, C - 1) if interior(r, c) and livre_vizinho(r, c)]
    rnd.shuffle(cand)
    pos = []
    for (r, c) in cand:
        if len(pos) == sum(MAQUINAS.values()) + N_CAIXAS: break
        if all(((r - a) ** 2 + (c - b) ** 2) ** 0.5 >= 3 for a, b in pos): pos.append((r, c))
    tipos = [t for t, k in MAQUINAS.items() for _ in range(k)]
    rnd.shuffle(tipos)
    for i, (r, c) in enumerate(pos):
        dec[r][c] = tipos[i] if i < len(tipos) else ('x' if (r + c) % 2 == 0 else 'y')
    return [''.join(row) for row in dec]

def main():
    g = gerar()
    antes = len(becos(g))
    abrir_becos(g, random.Random(SEMENTE + 100))
    print('becos sem saida:', antes, '->', len(becos(g)))
    est = (15, 1); portao = (1, 23)
    g[est[0]][est[1]] = 'G'
    g[portao[0]][portao[1] - 1] = '.'      # casa colada ao portao
    g[portao[0]][portao[1]] = 'P'
    d = bfs(g, est)
    assert (portao[0], portao[1] - 1) in d
    cel = [(r, c) for r in range(1, 16, 2) for c in range(1, 22, 2) if (r, c) != est]
    # baterias: pontos mais espalhados possivel no mapa (distancia euclidiana)
    def eu(p, q): return ((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) ** 0.5
    esc = [est, (portao[0], portao[1] - 1)]
    B = []
    for _ in range(5):
        B.append(max((p for p in cel if p not in B and p not in esc),
                     key=lambda p: min(eu(p, o) for o in esc + B)))
    # drones: longe da estacao, das baterias e entre si
    D = []
    for _ in range(N_DRONES):
        D.append(max((p for p in cel if p not in B and p not in D and eu(p, est) > 8),
                     key=lambda p: min(eu(p, o) for o in [est] + B + D)))
    rows = [''.join(r) for r in g]
    decor = decorar(g)
    livres = sum(r.count('.') + r.count('G') for r in rows)
    assert len(d) == livres, (len(d), livres)
    for p in B + D: assert p in d
    print('livres', livres, 'dist estacao->portao', d[(portao[0], portao[1] - 1)] + 1)
    json.dump({'rows': rows, 'decor': decor, 'B': B, 'D': D, 'G': est, 'P': portao},
              open(os.path.join(os.path.dirname(__file__), 'mapa.json'), 'w'))
    print('\n'.join(decor))
    for i, r in enumerate(rows):
        s = list(r)
        for (a, b) in B:
            if a == i: s[b] = 'b'
        for (a, b) in D:
            if a == i: s[b] = 'd'
        print(f'{i:2d} ' + ''.join(s))

if __name__ == '__main__':
    main()
