"""Gera o labirinto 24x18 do Robot Escape (determinístico, semente fixa) e salva tools/mapa.json.
Uso: python3 tools/gerar_mapa.py"""
import json, os, random
from collections import deque

R, C = 18, 24
SEMENTE = 7
PROB_LACO = 0.14      # chance de abrir uma parede extra (cria voltas no labirinto)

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

def bfs(g, ini):
    dist = {ini: 0}; q = deque([ini])
    while q:
        r, c = q.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (r + dr, c + dc)
            if 0 <= n[0] < R and 0 <= n[1] < C and n not in dist and g[n[0]][n[1]] in '.G':
                dist[n] = dist[(r, c)] + 1; q.append(n)
    return dist

def main():
    g = gerar()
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
    for _ in range(2):
        D.append(max((p for p in cel if p not in B and p not in D and eu(p, est) > 8),
                     key=lambda p: min(eu(p, o) for o in [est] + B + D)))
    rows = [''.join(r) for r in g]
    livres = sum(r.count('.') + r.count('G') for r in rows)
    assert len(d) == livres, (len(d), livres)
    for p in B + D: assert p in d
    print('livres', livres, 'dist estacao->portao', d[(portao[0], portao[1] - 1)] + 1)
    json.dump({'rows': rows, 'B': B, 'D': D, 'G': est, 'P': portao},
              open(os.path.join(os.path.dirname(__file__), 'mapa.json'), 'w'))
    for i, r in enumerate(rows):
        s = list(r)
        for (a, b) in B:
            if a == i: s[b] = 'b'
        for (a, b) in D:
            if a == i: s[b] = 'd'
        print(f'{i:2d} ' + ''.join(s))

if __name__ == '__main__':
    main()
