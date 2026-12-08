# Mapa da fábrica

![Prévia animada do mapa](../assets/mapa/mapa-preview.gif)

Mapa de **32 colunas × 28 linhas**, tile de **32 px** → área de jogo de 1024 × 896 px.
A prévia acima é gerada por `tools/gerar_sprites.py` e mostra o mapa em movimento: esteiras rodando, engrenagens girando, braços robóticos, hélices dos drones e luzes da estação e do portão.

## Grade lógica

A lógica do jogo usa só quatro caracteres: `W` parede/máquina, `.` chão, `G` estação de recarga e `P` portão. "Parede é parede": o desenho de cada `W` não muda a lógica.

```
   01234567890123456789012345678901
 0 WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW
 1 W..............................W
 2 W..............................W
 3 W..WWWWWW.WW........WW.WWWWWW..W
 4 W.........WW........WW.........W
 5 W..............................W
 6 W..WW.WWWWWW......WWWWWW.WW....W
 7 W..WW....................WW....W
 8 W..............................W
 9 W..WWWW..WWW.......WWWW.WWWWW..W
10 W........WWW.......WWWW........W
11 W..............................W
12 W..............................W
13 W.............WWWW.............W
14 WG............WWWW.............P
15 W..............................W
16 W..............................W
17 W..WWWWW.WW........WW.WWWWWW...W
18 W........WW........WW..........W
19 W..............................W
20 W..WW.WWWWWW......WWWWWW.WW....W
21 W..WW....................WW....W
22 W..............................W
23 W..WWWW.WWWW.......WWWW.WWWWW..W
24 W.......WWWW.......WWWW........W
25 W..............................W
26 W..............................W
27 WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW
```

(linhas 0 a 27, colunas 0 a 31; os números no topo são o último dígito da coluna)

Para colar em `Mapa.java`:

```java
private static final String[] GRADE = {
    "WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW",
    "W..............................W",
    "W..............................W",
    "W..WWWWWW.WW........WW.WWWWWW..W",
    "W.........WW........WW.........W",
    "W..............................W",
    "W..WW.WWWWWW......WWWWWW.WW....W",
    "W..WW....................WW....W",
    "W..............................W",
    "W..WWWW..WWW.......WWWW.WWWWW..W",
    "W........WWW.......WWWW........W",
    "W..............................W",
    "W..............................W",
    "W.............WWWW.............W",
    "WG............WWWW.............P",
    "W..............................W",
    "W..............................W",
    "W..WWWWW.WW........WW.WWWWWW...W",
    "W........WW........WW..........W",
    "W..............................W",
    "W..WW.WWWWWW......WWWWWW.WW....W",
    "W..WW....................WW....W",
    "W..............................W",
    "W..WWWW.WWWW.......WWWW.WWWWW..W",
    "W.......WWWW.......WWWW........W",
    "W..............................W",
    "W..............................W",
    "WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW"
};
```

## Posições iniciais (linha, coluna)

| Elemento | Posição |
|---|---|
| Robô (começa sobre a estação `G`) | (14, 1) |
| Portão `P` (parede direita) | (14, 31) |
| Baterias (5) | (2, 14), (10, 28), (16, 2), (25, 16), (21, 29) |
| Drones (2) | (12, 8), (15, 24) |

Validação feita na geração: as 645 casas livres são todas alcançáveis a partir da estação, e todas as baterias, os drones e o portão ficam em casas alcançáveis.

## Qual desenho cada `W` recebe

O `DrawPanel` decide o visual pela vizinhança, sem mudar a lógica:

| Regra (nesta ordem) | Desenho |
|---|---|
| `W` na borda do mapa | `parede.png` |
| 3 ou mais `W` seguidos na horizontal | `esteira.gif` |
| qualquer outro `W` | alterna entre `braco.gif`, `engrenagem.gif`, `cabeca.gif` e `caixa.png` por `(linha*5 + coluna*3) % 4` |
| `.` | `piso_a.png` ou `piso_b.png` (xadrez por `(linha + coluna) % 2`) |
| `G` | `estacao.gif` |
| `P` | `portao_fechado.gif`; vira `portao_aberto.gif` após 5 entregas |

## Sprites (`assets/sprites/`, 32 × 32 px)

| Arquivo | Tipo | Animação |
|---|---|---|
| `piso_a.png`, `piso_b.png` | PNG | estático |
| `parede.png` | PNG | estático |
| `caixa.png` | PNG | estático |
| `esteira.gif` | GIF | esteira rolando |
| `engrenagem.gif` | GIF | engrenagem girando |
| `braco.gif` | GIF | braço robótico balançando |
| `cabeca.gif` | GIF | cabeça de robô piscando |
| `estacao.gif` | GIF | brilho pulsando |
| `portao_fechado.gif` | GIF | luz vermelha piscando |
| `portao_aberto.gif` | GIF | seta verde pulsando |
| `bateria.gif` | GIF (transparente) | brilho |
| `drone.gif` | GIF (transparente) | hélices girando |
| `robo_vazio.gif`, `robo_carregando.gif` | GIF (transparente) | luz da antena piscando |

Todos os GIFs têm 8 quadros de 90 ms em loop infinito.

## Como desenhar GIFs animados em Java Swing

Carregue cada imagem **uma vez** com `ImageIcon` e use o próprio `DrawPanel` como observador:

```java
Image esteira = new ImageIcon("assets/sprites/esteira.gif").getImage();
// dentro de paintComponent(Graphics g):
g.drawImage(esteira, coluna * TILE, linha * TILE, this);
```

O `Toolkit` avança os quadros sozinho e avisa o painel (`this`) a cada quadro novo, que se repinta. Como a mesma instância é usada em todas as casas, todas as esteiras ficam sincronizadas. Execute o jogo com a pasta do projeto como diretório de trabalho (padrão do IntelliJ).

## Regenerar os sprites

```bash
pip install pillow
python3 tools/gerar_sprites.py
```
