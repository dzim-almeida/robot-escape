# Robot Escape

Trabalho Final de Programação Orientada a Objetos (Java + Swing, desenvolvido no IntelliJ IDEA).
O design visual do jogo (mapa, HUD e personagens) está no board do projeto; este documento cobre o restante: regras, fluxo, arquitetura e checklist.

## 1. Ideia do jogo

Um robô numa fábrica precisa pegar **5 baterias**, entregar cada uma na **estação de recarga** e fugir pelo **portão**, desviando de **4 drones** que andam pelo mapa todo.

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
| Movimento dos drones | andam pelo mapa todo, cada um na sua própria Thread (ver abaixo) |
| Vidas | 3; drone na mesma casa do robô tira 1 vida, o robô volta à estação, solta a bateria que levava e fica 2 s invencível |
| Derrota | 0 vidas |
| Vitória | 5 entregas abrem o portão; chegar nele vence |

Exemplo do HUD: 2 entregas → 270 − 2×15 = 240 ms; 3 coletas → 420 − 3×35 = 315 ms.

### Mapa

Labirinto de fábrica de **24 colunas × 18 linhas** (tile de 32 px, 768 × 576 px) com elementos animados em GIF. Grade, posições iniciais, regras de desenho e sprites: [`docs/MAPA.md`](docs/MAPA.md).

![Prévia animada do mapa](assets/mapa/mapa-preview.gif)

### Como o drone anda

Cada drone tem a sua `DroneThread`. A cada passo (`passoMs`):

1. tenta seguir na direção atual;
2. se a casa à frente é parede, ou com pequena chance a cada passo, sorteia uma nova direção entre as casas livres vizinhas;
3. evita voltar por onde veio, a menos que seja o único caminho (beco sem saída);
4. nunca entra no portão `P`.

O sorteio usa `java.util.Random`, então o robô precisa observar o drone e escolher a hora de passar.

## 3. Fluxo do programa

```mermaid
flowchart TD
    A["Main.main()"] --> B["new MainFramePanel() — JFrame"]
    B --> C["cria Jogo: Mapa, Robo, List&lt;Bateria&gt;, List&lt;Drone&gt;"]
    C --> D["monta DrawPanel (centro) + HUDPanel (embaixo)"]
    D --> E["liga GameKeyHandler ao DrawPanel (R reinicia)"]
    E --> F["inicia Threads: LoopDoJogo + DroneThread x4"]
    F --> G{"jogo em andamento?"}
    G -- tecla --> H["GameKeyHandler muda a direção do Robo"]
    H --> G
    G -- cada passo --> I["LoopDoJogo move o Robo se a casa está livre"]
    G -- cada passo --> J["DroneThread move o Drone (direção atual ou sorteada)"]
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
4. Cada `DroneThread` dorme `passoMs`, anda uma casa (direção atual ou sorteada, ver "Como o drone anda").
5. A cada passo, o `Jogo` testa colisões, atualiza os pontos e pede `repaint()`.
6. Vitória ou derrota param as threads e mostram a mensagem sobre o mapa (R reinicia).

**Cuidado com threads:** o `Jogo` é compartilhado, então os métodos que mexem no estado (`passoDoRobo`, `verificarColisoes`) são `synchronized`.

## 4. Arquitetura

```mermaid
classDiagram
    class Desenhavel {
        <<interface>>
        +desenhar(Graphics2D g, int tam, ImageObserver obs)
    }
    class Movel {
        <<interface>>
        +mover()
    }
    class Entidade {
        #int linha
        #int coluna
        +Entidade(int linha, int coluna)
        +desenhar(Graphics2D g, int tam, ImageObserver obs)
        +mesmaCasa(Entidade outra) boolean
    }
    class Robo {
        -boolean carregando
        -int entregas
        -int passoMs
        +Robo(Mapa mapa)
        +Robo(Mapa mapa, int passoMs)
        +desenhar(Graphics2D g, int tam, ImageObserver obs)
        +mover()
    }
    class Drone {
        -int passoMs
        -int direcao
        -Random sorteio
        +desenhar(Graphics2D g, int tam, ImageObserver obs)
        +mover()
    }
    class Bateria {
        -boolean coletada
        +desenhar(Graphics2D g, int tam, ImageObserver obs)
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
| `modelo` | regras e dados do jogo | `Entidade`, `Desenhavel`, `Movel`, `Direcao`, `Robo`, `Drone`, `Bateria`, `Mapa`, `Jogo` |
| `controle` | entrada e threads | `GameKeyHandler`, `LoopDoJogo`, `DroneThread` |
| `visao` | telas Swing | `MainFramePanel`, `DrawPanel`, `HUDPanel` |

## 5. Estrutura de pastas

Mesmo padrão de pacotes do repositório de exemplo da disciplina (`br.ufc.quixada`), em projeto IntelliJ.

```
robot-escape/
├── README.md
├── TRABALHO_FINAL.md          (requisitos do professor)
├── docs/MAPA.md               (grade, sprites e regras de desenho)
├── assets/                    (sprites GIF/PNG e prévia do mapa)
├── tools/                     (geradores do mapa e dos sprites)
└── src/br/ufc/quixada/robotescape/
    ├── Main.java
    ├── modelo/
    │   ├── Desenhavel.java
    │   ├── Direcao.java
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
| 1 | Mapa e baterias | `Mapa`, `Bateria`, `List<Bateria>` (grade em `docs/MAPA.md`) |
| 2 | Robô e teclado | `Robo`, `GameKeyHandler` |
| 3 | Drones e movimento aleatório | `Drone`, `DroneThread` |
| 4 | Desenho e HUD | `DrawPanel`, `HUDPanel` |
| Em grupo | Base e integração | `Entidade`, `Desenhavel`, `Movel`, `Jogo`, `MainFramePanel`, `Main` |

## 7. Checklist do `TRABALHO_FINAL.md`

### Telas e eventos

- [x] `MainFramePanel extends JFrame` — `visao/MainFramePanel`
- [x] `DrawPanel extends JPanel` — `visao/DrawPanel` (`paintComponent`)
- [x] `GameKeyHandler extends KeyAdapter` — `controle/GameKeyHandler`
- [x] `HUDPanel extends JPanel` — `visao/HUDPanel`

### Jogo

- [x] Pelo menos 3 entidades (Herói, Inimigo, Ouro) — `Robo`, `Drone`, `Bateria`
- [x] Desenhar (paint) as 3 entidades — `desenhar()` com imagens GIF animadas (`drawImage`)
- [x] Pelo menos 2 entidades se movem — `Robo` e `Drone`
- [x] Contagem de pontos — entregas de 0 a 5 no HUD

### Conceitos de POO

- [x] **Threads** — `LoopDoJogo` e `DroneThread` (×4, uma por drone)
- [x] **List** (`ArrayList`/`Vector`) — `ArrayList<Bateria>`, `ArrayList<Drone>`, `ArrayList<Entidade>`
- [x] **Herança** (`extends`) — `Robo`, `Drone`, `Bateria` estendem `Entidade`
- [x] **Interface** (`implements`) — `Desenhavel` e `Movel`
- [x] **Polimorfismo** — o `DrawPanel` percorre `List<Entidade>` e chama `desenhar()`
- [x] **Colisão** — `mesmaCasa()`: robô × drone, robô × bateria; robô × parede em `Mapa`
- [x] **Sobrecarga** — construtores `Robo(mapa)` e `Robo(mapa, passoMs)`; `Mapa.ehParede(int, int)` e `ehParede(Entidade)`
- [x] **Sobrescrita** — `desenhar()` e `mover()` redefinidos nas subclasses

## 8. Como executar

Repositório: https://github.com/dzim-almeida/robot-escape

### Requisitos

- JDK 17 ou superior (`java -version` para conferir)
- Git (ou baixe o ZIP pelo botão *Code* do GitHub)

### Passo 1 — baixar o projeto

```bash
git clone https://github.com/dzim-almeida/robot-escape.git
cd robot-escape
```

### Passo 2a — pelo IntelliJ IDEA

1. `File > Open` e escolha a pasta `robot-escape`.
2. Clique com o botão direito em `src` > *Mark Directory as* > *Sources Root*.
3. Em `File > Project Structure > Project`, escolha um SDK 17 ou superior.
4. Abra `src/br/ufc/quixada/robotescape/Main.java` e clique no ▶ ao lado de `main`.
5. Se os sprites não aparecerem: *Run > Edit Configurations* e confira se **Working directory** é a pasta `robot-escape`.

### Passo 2b — pelo terminal (na pasta do projeto)

```bash
mkdir -p out
javac -d out $(find src -name "*.java")
java -cp out br.ufc.quixada.robotescape.Main
```

No Windows (PowerShell):

```powershell
mkdir out -Force
javac -d out (Get-ChildItem -Recurse src -Filter *.java).FullName
java -cp out br.ufc.quixada.robotescape.Main
```

> Execute sempre a partir da pasta do projeto: os sprites são lidos de `assets/sprites/`.

### Controles

| Tecla | Ação |
|---|---|
| Setas ou W A S D | mover o robô |
| R | reiniciar (após vitória ou derrota) |

## 9. Fluxo de trabalho no Git

Desenvolvimento orientado a features: cada branch entrega **uma** funcionalidade do jogo e nasce da `main`.

| Prefixo | Uso | Exemplo |
|---|---|---|
| `feature/` | funcionalidade nova | `feature/mapa-e-baterias` |
| `docs/` | documentação | `docs/readme-regras-e-arquitetura` |
| `fix/` | correção de bug | `fix/colisao-robo-drone` |

Branches planejados (um por frente):

| Branch | Entrega |
|---|---|
| `feature/base-entidade-e-interfaces` | `Entidade`, `Desenhavel`, `Movel` |
| `feature/mapa-e-baterias` | `Mapa`, `Bateria`, `List<Bateria>` |
| `feature/mapa-fabrica-e-sprites` | labirinto 24×18 e sprites animados (GIF) |
| `feature/robo-e-teclado` | `Robo`, `GameKeyHandler` |
| `feature/drones-com-threads` | `Drone`, `DroneThread` |
| `feature/tela-e-hud` | `MainFramePanel`, `DrawPanel`, `HUDPanel` |
| `feature/regras-do-jogo` | `Jogo`, `LoopDoJogo`, colisões, pontos, vitória e derrota |

Regras: commits pequenos com mensagem no imperativo ("Adiciona colisão entre robô e drone"), integração na `main` por Pull Request, e a `main` sempre compila.
