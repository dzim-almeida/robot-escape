# Mapa da fábrica (labirinto)

![Prévia animada do mapa](../assets/mapa/mapa-preview.gif)

Labirinto de fábrica de **24 colunas × 18 linhas**, tile de **32 px** → área de jogo de 768 × 576 px.
Os corredores têm 1 casa de largura e há algumas voltas (caminhos alternativos), para o robô e os drones poderem contornar uns aos outros.
A prévia acima é gerada por `tools/gerar_sprites.py` e mostra o mapa em movimento: esteiras rolando, pegadores trabalhando, hélices dos drones e luzes da estação e do portão.

## Grade lógica

A lógica do jogo usa só quatro caracteres: `W` parede/máquina, `.` chão, `G` estação de recarga e `P` portão. "Parede é parede": o desenho de cada `W` não muda a lógica.

```
   012345678901234567890123
 0 WWWWWWWWWWWWWWWWWWWWWWWW
 1 W...W.........W.....W..P
 2 WWW.WWWWW.WWW.WWW.W.W.WW
 3 W.W.....W.W.W.W.......WW
 4 W.WWWWW.W.W.W.W.WWWWWWWW
 5 W.....W.W.W...W.......WW
 6 W.WWWWW.W.W.W.WWW.WWW.WW
 7 W...W...W.W...........WW
 8 W.W.W.WWW.WWWWW.W.WWW.WW
 9 W.W.W...W...W...W.W...WW
10 W.W.WWW.W.W.W.WWW.W.WWWW
11 W.W.W...W.W.......W...WW
12 WWW.W.WWW.W.WWW.W.WWW.WW
13 W...W.....W.W.W.W...W.WW
14 W.WWW.WWWWW.W.W.W.W.W.WW
15 WG..........W.......W.WW
16 WWWWWWWWWWWWWWWWWWWWWWWW
17 WWWWWWWWWWWWWWWWWWWWWWWW
```

(linhas 0 a 17, colunas 0 a 23; os números no topo são o último dígito da coluna)

Para colar em `Mapa.java`:

```java
private static final String[] GRADE = {
    "WWWWWWWWWWWWWWWWWWWWWWWW",
    "W...W.........W.....W..P",
    "WWW.WWWWW.WWW.WWW.W.W.WW",
    "W.W.....W.W.W.W.......WW",
    "W.WWWWW.W.W.W.W.WWWWWWWW",
    "W.....W.W.W...W.......WW",
    "W.WWWWW.W.W.W.WWW.WWW.WW",
    "W...W...W.W...........WW",
    "W.W.W.WWW.WWWWW.W.WWW.WW",
    "W.W.W...W...W...W.W...WW",
    "W.W.WWW.W.W.W.WWW.W.WWWW",
    "W.W.W...W.W.......W...WW",
    "WWW.W.WWW.W.WWW.W.WWW.WW",
    "W...W.....W.W.W.W...W.WW",
    "W.WWW.WWWWW.W.W.W.W.W.WW",
    "WG..........W.......W.WW",
    "WWWWWWWWWWWWWWWWWWWWWWWW",
    "WWWWWWWWWWWWWWWWWWWWWWWW"
};
```

## Posições iniciais (linha, coluna)

| Elemento | Posição |
|---|---|
| Robô (começa sobre a estação `G`) | (15, 1) |
| Portão `P` (canto superior direito) | (1, 23) |
| Baterias (5) | (1, 7), (15, 17), (11, 9), (5, 15), (7, 1) |
| Drones (2) | (1, 21), (9, 21) |

Validação feita na geração: as 184 casas livres são todas alcançáveis a partir da estação; baterias, drones e a casa em frente ao portão ficam em casas alcançáveis. O menor caminho da estação até o portão tem 40 passos.

## Qual desenho cada `W` recebe

O `DrawPanel` decide o visual pela vizinhança, sem mudar a lógica:

| Regra (nesta ordem) | Desenho |
|---|---|
| `W` na borda do mapa | `parede.png` |
| 3 ou mais `W` seguidos na horizontal | `esteira.gif` (esteira rolando) |
| `W` no meio de uma coluna de `W` (a cada 3ª casa) | `pegador.gif` (máquina pegadora com garra) |
| qualquer outro `W` | caixa fechada: `caixa_a.png` (papelão com fita) ou `caixa_b.png` (container de aço), alternando por `(linha + coluna) % 2` |
| `.` | `piso_a.png` ou `piso_b.png` (xadrez por `(linha + coluna) % 2`) |
| `G` | `estacao.gif` |
| `P` | `portao_fechado.gif`; vira `portao_aberto.gif` após 5 entregas |

## Sprites (`assets/sprites/`, 32 × 32 px)

| Arquivo | Tipo | Animação |
|---|---|---|
| `piso_a.png`, `piso_b.png` | PNG | estático |
| `parede.png` | PNG | estático |
| `caixa_a.png`, `caixa_b.png` | PNG | estático (caixas fechadas) |
| `esteira.gif` | GIF | esteira rolando |
| `pegador.gif` | GIF | garra desce, fecha, pega a caixa, sobe e abre |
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

## Regenerar mapa e sprites

```bash
pip install pillow
python3 tools/gerar_mapa.py      # labirinto (semente fixa) -> tools/mapa.json
python3 tools/gerar_sprites.py   # sprites e prévia
```
