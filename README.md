# Robot Escape

Trabalho Final de Programação Orientada a Objetos (Java + Swing).
O design visual do jogo (mapa, HUD e personagens) está no board do projeto; este documento cobre o restante: regras, fluxo, arquitetura e checklist.

## 1. Ideia do jogo

Um robô numa fábrica precisa pegar **5 baterias**, entregar cada uma na **estação de recarga** e fugir pelo **portão**, desviando de **2 drones** de patrulha.

| Papel no enunciado | No jogo | Classe |
|---|---|---|
| Herói | Robô (azul, redondo) | `Robo` |
| Inimigo | Drone (vermelho, quadrado) | `Drone` |
| Ouro | Bateria (amarela) | `Bateria` |

## 2. Regras

| Regra | Valor |
|---|---|
| Movimento do robô | 1 casa por passo, 4 direções (setas/WASD) |
| Passo inicial do robô | 270 ms; **−15 ms** a cada entrega |
| Passo inicial dos drones | 420 ms; **−35 ms** a cada coleta |
| Coleta | só com o compartimento vazio; a bateria some do chão e aparece no robô |
| Pontuação | **entrega** na estação (0 a 5), não a coleta |
| Bloqueios | paredes, máquinas, bordas e o portão fechado |
| Derrota | drone na mesma casa do robô |
| Vitória | 5 entregas abrem o portão; chegar nele vence |

Exemplo do HUD: 2 entregas → 270 − 2×15 = 240 ms; 3 coletas → 420 − 3×35 = 315 ms.

### Mapa (15 colunas × 11 linhas)

```
WWWWWWWWWWWWWWW   linha 0
W.....W.......W   linha 1
W.WWW.W.WWW.W.W   linha 2
W.W.......W.W.W   linha 3
W.W.WWWWW.W...W   linha 4
WG....W.....W.P   linha 5
W.W.W...W.WWW.W   linha 6
W...W.W.W.....W   linha 7
W.WWW.W.WWWWW.W   linha 8
W.....W.......W   linha 9
WWWWWWWWWWWWWWW   linha 10
```

`W` = parede/máquina · `.` = chão · `G` = estação de recarga · `P` = portão. A grade tem só esses quatro caracteres; baterias e drones são objetos nas listas.

| Elemento | Posições (linha, coluna) |
|---|---|
| Robô (início) | (5, 1), sobre a estação |
| Baterias | (1, 4), (1, 12), (7, 12), (9, 3), (9, 10) |
| Estação `G` | (5, 1) |
| Portão `P` | (5, 14) |
| Drone 1 | começa em (3, 6); patrulha a linha 3, colunas 3 a 9 |
| Drone 2 | começa em (2, 13); patrulha a coluna 13, linhas 2 a 8 |

*O traçado do drone 2 foi tirado da imagem do PDF (o texto só descreve o drone 1) — confirmar.*

## 3. Fluxo do programa

```mermaid
flowchart TD
    A["Main.main()"] --> B["new MainFramePanel() — JFrame"]
    B --> C["cria Jogo: Mapa, Robo, List&lt;Bateria&gt;, List&lt;Drone&gt;"]
    C --> D["monta HUDPanel (topo) + DrawPanel (centro)"]
    D --> E["liga GameKeyHandler ao DrawPanel"]
    E --> F["inicia Threads: LoopDoJogo + DroneThread x2"]
    F --> G{"jogo em andamento?"}
    G -- tecla --> H["GameKeyHandler muda a direção do Robo"]
    H --> G
    G -- cada passo --> I["LoopDoJogo move o Robo se a casa está livre"]
    G -- cada passo --> J["DroneThread move o Drone na rota"]
    I --> K["Jogo verifica colisões e pontos"]
    J --> K
    K --> L["repaint() no DrawPanel e atualização do HUDPanel"]
    L --> G
    K -- "5 entregas + portão" --> V["VITÓRIA"]
    K -- "drone na casa do robô" --> D2["DERROTA"]
```

Em palavras:

1. `Main` abre a janela `MainFramePanel`.
2. A janela cria o `Jogo` (modelo) e as telas `HUDPanel` e `DrawPanel`.
3. O `GameKeyHandler` só **registra a direção** pedida; quem anda é o `LoopDoJogo`, respeitando o passo em ms.
4. Cada `DroneThread` dorme `passoMs`, anda uma casa na rota e inverte no fim.
5. A cada passo, o `Jogo` testa colisões, atualiza os pontos e pede `repaint()`.
6. Vitória ou derrota param as threads e mostram o status no HUD.

**Cuidado com threads:** o `Jogo` é compartilhado, então os métodos que mexem no estado (`moverRobo`, `coletar`, `entregar`, `verificarColisoes`) são `synchronized`.

## 4. Arquitetura

```mermaid
classDiagram
    class Desenhavel {
        <<interface>>
        +desenhar(Graphics2D g, int tam)
    }
    class Movel {
        <<interface>>
        +mover()
    }
    class Entidade {
        #int linha
        #int coluna
        +Entidade(int linha, int coluna)
        +desenhar(Graphics2D g, int tam)
        +mesmaCasa(Entidade outra) boolean
    }
    class Robo {
        -boolean carregando
        -int entregas
        -int passoMs
        +Robo(int l, int c)
        +Robo(int l, int c, int passoMs)
        +desenhar(Graphics2D g, int tam)
        +mover()
    }
    class Drone {
        -int passoMs
        -int sentido
        +desenhar(Graphics2D g, int tam)
        +mover()
    }
    class Bateria {
        -boolean coletada
        +desenhar(Graphics2D g, int tam)
    }
    class Mapa {
        +ehParede(int l, int c) boolean
        +ehParede(Entidade e) boolean
    }
    class Jogo {
        -Mapa mapa
        -Robo robo
        -List~Bateria~ baterias
        -List~Drone~ drones
        -List~Entidade~ entidades
    }
    Desenhavel <|.. Entidade
    Entidade <|-- Robo
    Entidade <|-- Drone
    Entidade <|-- Bateria
    Movel <|.. Robo
    Movel <|.. Drone
    Jogo o-- Mapa
    Jogo o-- Entidade
```

Camadas:

| Pacote | Papel | Classes |
|---|---|---|
| `modelo` | regras e dados do jogo | `Entidade`, `Desenhavel`, `Movel`, `Robo`, `Drone`, `Bateria`, `Mapa`, `Jogo` |
| `controle` | entrada e threads | `GameKeyHandler`, `LoopDoJogo`, `DroneThread` |
| `visao` | telas Swing | `MainFramePanel`, `DrawPanel`, `HUDPanel` |

## 5. Estrutura de pastas

Projeto Eclipse, no mesmo padrão do repositório de exemplo da disciplina.

```
robot-escape/
├── README.md
├── TRABALHO_FINAL.md          (requisitos do professor)
└── src/br/ufc/quixada/robotescape/
    ├── Main.java
    ├── modelo/
    │   ├── Desenhavel.java
    │   ├── Movel.java
    │   ├── Entidade.java
    │   ├── Robo.java
    │   ├── Drone.java
    │   ├── Bateria.java
    │   ├── Mapa.java
    │   └── Jogo.java
    ├── controle/
    │   ├── GameKeyHandler.java
    │   ├── LoopDoJogo.java
    │   └── DroneThread.java
    └── visao/
        ├── MainFramePanel.java
        ├── DrawPanel.java
        └── HUDPanel.java
```

## 6. Divisão em frentes (do PDF)

| Frente | Entrega | Classes |
|---|---|---|
| 1 | Mapa e baterias | `Mapa`, `Bateria`, `List<Bateria>` |
| 2 | Robô e teclado | `Robo`, `GameKeyHandler` |
| 3 | Drones e rotas | `Drone`, `DroneThread` |
| 4 | Desenho e HUD | `DrawPanel`, `HUDPanel` |
| Em grupo | Base e integração | `Entidade`, `Desenhavel`, `Movel`, `Jogo`, `MainFramePanel`, `Main` |

## 7. Checklist do `TRABALHO_FINAL.md`

### Telas e eventos

- [ ] `MainFramePanel extends JFrame` — `visao/MainFramePanel`
- [ ] `DrawPanel extends JPanel` — `visao/DrawPanel` (`paintComponent`)
- [ ] `GameKeyHandler extends KeyAdapter` — `controle/GameKeyHandler`
- [ ] `HUDPanel extends JPanel` — `visao/HUDPanel`

### Jogo

- [ ] Pelo menos 3 entidades (Herói, Inimigo, Ouro) — `Robo`, `Drone`, `Bateria`
- [ ] Desenhar (paint) as 3 entidades — `desenhar()` com Java2D
- [ ] Pelo menos 2 entidades se movem — `Robo` e `Drone`
- [ ] Contagem de pontos — entregas de 0 a 5 no HUD

### Conceitos de POO

- [ ] **Threads** — `LoopDoJogo` e `DroneThread` (×2)
- [ ] **List** (`ArrayList`/`Vector`) — `ArrayList<Bateria>`, `ArrayList<Drone>`, `ArrayList<Entidade>`
- [ ] **Herança** (`extends`) — `Robo`, `Drone`, `Bateria` estendem `Entidade`
- [ ] **Interface** (`implements`) — `Desenhavel` e `Movel`
- [ ] **Polimorfismo** — o `DrawPanel` percorre `List<Entidade>` e chama `desenhar()`
- [ ] **Colisão** — `mesmaCasa()`: robô × drone, robô × bateria; robô × parede em `Mapa`
- [ ] **Sobrecarga** — construtores `Robo(l, c)` e `Robo(l, c, passoMs)`; `Mapa.ehParede(int, int)` e `ehParede(Entidade)`
- [ ] **Sobrescrita** — `desenhar()` e `mover()` redefinidos nas subclasses

## 8. Como rodar

Requer JDK 17 ou superior.

```bash
cd robot-escape
mkdir -p bin
javac -d bin $(find src -name "*.java")
java -cp bin br.ufc.quixada.robotescape.Main
```

Ou importe a pasta como projeto Java no Eclipse e execute `Main`.
