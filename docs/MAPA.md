# Mapa da fábrica (labirinto)

![Prévia animada do mapa](../assets/mapa/mapa-preview.gif)

Labirinto de fábrica de **24 colunas × 18 linhas**, tile de **32 px** → área de jogo de 768 × 576 px.
Os corredores têm 1 casa de largura. Há várias voltas e quase todos os becos sem saída têm uma segunda saída (restam só 3), para o robô sempre conseguir fugir dos drones.
A prévia acima é gerada por `tools/gerar_sprites.py` e mostra o mapa em movimento. O chão e as paredes são estáticos; só as máquinas e os itens se mexem.

## Grade lógica

A lógica do jogo usa só quatro caracteres: `W` parede/máquina, `.` chão, `G` estação de recarga e `P` portão. "Parede é parede": o desenho de cada `W` não muda a lógica.

```
   012345678901234567890123
 0 WWWWWWWWWWWWWWWWWWWWWWWW
 1 W.............W........P
 2 W.W.WWWWW.WWW.WWW.W.W.WW
 3 W.......W.W.W.W.......WW
 4 W.WWWWW.W.W.W.W.WWWWWWWW
 5 W.....W.W.W...W.......WW
 6 W.WWWWW.W.W.W.WWW.WWW.WW
 7 W...W...W.W...........WW
 8 W.W.W.WWW.WWWWW.W.WWW.WW
 9 W.W.W...W...W...W.W...WW
10 W.W.WWW.W.W.W.WWW.W.WWWW
11 W...W...W.W.......W...WW
12 WWW.W.WWW.W.WWW.W.WWW.WW
13 W...W.....W...W.W...W.WW
14 W.WWW.WWWWW.W.W.W.W.W.WW
15 WG..........W.........WW
16 WWWWWWWWWWWWWWWWWWWWWWWW
17 WWWWWWWWWWWWWWWWWWWWWWWW
```

(linhas 0 a 17, colunas 0 a 23; os números no topo são o último dígito da coluna)

Para colar em `Mapa.java`:

```java
private static final String[] GRADE = {
    "WWWWWWWWWWWWWWWWWWWWWWWW",
    "W.............W........P",
    "W.W.WWWWW.WWW.WWW.W.W.WW",
    "W.......W.W.W.W.......WW",
    "W.WWWWW.W.W.W.W.WWWWWWWW",
    "W.....W.W.W...W.......WW",
    "W.WWWWW.W.W.W.WWW.WWW.WW",
    "W...W...W.W...........WW",
    "W.W.W.WWW.WWWWW.W.WWW.WW",
    "W.W.W...W...W...W.W...WW",
    "W.W.WWW.W.W.W.WWW.W.WWWW",
    "W...W...W.W.......W...WW",
    "WWW.W.WWW.W.WWW.W.WWW.WW",
    "W...W.....W...W.W...W.WW",
    "W.WWW.WWWWW.W.W.W.W.W.WW",
    "WG..........W.........WW",
    "WWWWWWWWWWWWWWWWWWWWWWWW",
    "WWWWWWWWWWWWWWWWWWWWWWWW"
};
```

## Grade visual (decoração)

Segunda grade, só para o `DrawPanel` escolher o desenho de cada casa. Ela não afeta colisões.

```
   012345678901234567890123
 0 BBBBBBBBBBBBBBBBBBBBBBBB
 1 B.............y........P
 2 B.#.eeeee.###.###.#.#.xB
 3 B.......#.#.#.#.......#B
 4 B.#y##r.#.#.p.#.xeeeeeeB
 5 B.....#.#.#...#.......cB
 6 B.eeeee.#.#.#.###.#v#.#B
 7 B...#...y.#...........#B
 8 B.#.r.###.#y##c.#.###.#B
 9 B.#.#...#...#...#.y...#B
10 B.#.###.#.#.#.###.#.#v#B
11 B...y...#.p.......#...#B
12 Br#.#.###.#.eee.#.p##.#B
13 B...#.....#...#.#...#.#B
14 B.###.##v##.p.#.#.#.#.cB
15 BG..........#.........#B
16 B#r##y##########p##y###B
17 BBBBBBBBBBBBBBBBBBBBBBBB
```

| Letra | Desenho | Quantidade | Comportamento |
|---|---|---|---|
| `B` | `parede.png` (borda) | — | estático |
| `#` | `muro.png` (parede lisa) | resto | estático |
| `.` | `piso_a.png` / `piso_b.png` (xadrez por `(linha + coluna) % 2`) | — | estático |
| `x`, `y` | `caixa_a.png` (papelão com fita), `caixa_b.png` (container de aço) | 12 | estático |
| `e` | `esteira.gif` | 19 casas em 4 trechos | rolando sempre |
| `v` | `ventilador.gif` | 3 | girando sempre |
| `c` | `painel.gif` (painel de controle) | 3 | luzes e tela sempre piscando |
| `p` | `pegador.png` + `pegador.gif` | 5 | **aleatório** (abaixo) |
| `r` | `prensa.png` + `prensa.gif` | 4 | **aleatório** (abaixo) |
| `G` | `estacao.gif` | 1 | brilho pulsando |
| `P` | `portao_fechado.gif`; vira `portao_aberto.gif` após 5 entregas | 1 | luz piscando |

Poucas máquinas: são 34 casas de máquina, e as demais paredes são muros lisos ou caixas fechadas.

### Pegador e prensa: movimento aleatório

Cada pegador e cada prensa fica **parado** (PNG) e, de tempos em tempos, troca momentaneamente a imagem pelo GIF de ação (8 quadros × 90 ms = 720 ms), depois volta ao PNG. O PNG é igual ao primeiro quadro do GIF, então a troca é imperceptível.

Cada máquina sorteia o próximo acionamento entre 2 e 8 segundos. Em Java, a cada acionamento crie uma nova instância do GIF, para ele começar do primeiro quadro:

```java
byte[] bytesGif = Files.readAllBytes(Path.of("assets/sprites/pegador.gif")); // lido 1 vez
Image acao = Toolkit.getDefaultToolkit().createImage(bytesGif);               // nova animacao
```

## Posições iniciais (linha, coluna)

| Elemento | Posição |
|---|---|
| Robô (começa sobre a estação `G`, imagem estática) | (15, 1) |
| Portão `P` (canto superior direito) | (1, 23) |
| Baterias (5) | (1, 7), (15, 17), (11, 9), (5, 15), (7, 1) |
| Drones (4) | (1, 21), (9, 21), (1, 1), (1, 13) |

Validação feita na geração: as 191 casas livres são todas alcançáveis a partir da estação; baterias, drones e a casa em frente ao portão ficam em casas alcançáveis. O menor caminho da estação até o portão tem 40 passos.

## Sprites (`assets/sprites/`, 32 × 32 px)

| Arquivo | Tipo |
|---|---|
| `piso_a.png`, `piso_b.png`, `parede.png`, `muro.png`, `caixa_a.png`, `caixa_b.png` | PNG estático |
| `robo_vazio.png`, `robo_carregando.png` | PNG estático (transparente) |
| `pegador.png`, `prensa.png` | PNG parado (primeiro quadro do GIF) |
| `pegador.gif`, `prensa.gif` | GIF de ação, 8 quadros de 90 ms |
| `esteira.gif`, `ventilador.gif`, `painel.gif` | GIF contínuo |
| `estacao.gif`, `portao_fechado.gif`, `portao_aberto.gif` | GIF contínuo |
| `bateria.gif`, `drone.gif` | GIF contínuo (transparente) |

## Como desenhar GIFs animados em Java Swing

Carregue cada GIF contínuo **uma vez** com `ImageIcon` e use o próprio `DrawPanel` como observador:

```java
Image esteira = new ImageIcon("assets/sprites/esteira.gif").getImage();
// dentro de paintComponent(Graphics g):
g.drawImage(esteira, coluna * TILE, linha * TILE, this);
```

O `Toolkit` avança os quadros sozinho e avisa o painel (`this`) a cada quadro novo, que se repinta. Como a mesma instância é usada em todas as casas, todas as esteiras ficam sincronizadas. Execute o jogo com a pasta do projeto como diretório de trabalho (padrão do IntelliJ).

## Regenerar mapa e sprites

```bash
pip install pillow
python3 tools/gerar_mapa.py      # labirinto, drones e decoração (semente fixa) -> tools/mapa.json
python3 tools/gerar_sprites.py   # sprites e prévia
```
