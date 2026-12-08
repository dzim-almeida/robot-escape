package br.ufc.quixada.robotescape.modelo;

import java.util.ArrayList;
import java.util.List;

/**
 * O labirinto da fábrica: 24 colunas x 18 linhas.
 *
 * A lógica usa só quatro caracteres: 'W' parede/máquina, '.' chão, 'G' estação de recarga
 * e 'P' portão. Parede é parede: o desenho de cada 'W' não muda a lógica.
 * A grade de decoração (DECORACAO) só diz ao DrawPanel qual sprite usar em cada casa.
 */
public class Mapa {

    public static final int LINHAS = 18;
    public static final int COLUNAS = 24;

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

    /**
     * Visual de cada casa: B borda, # muro, e esteira, p pegador, r prensa, v ventilador,
     * c painel de controle, x/y caixas fechadas; '.', 'G' e 'P' como na grade lógica.
     */
    private static final String[] DECORACAO = {
        "BBBBBBBBBBBBBBBBBBBBBBBB",
        "B.............y........P",
        "B.#.eeeee.###.###.#.#.xB",
        "B.......#.#.#.#.......#B",
        "B.#y##r.#.#.p.#.xeeeeeeB",
        "B.....#.#.#...#.......cB",
        "B.eeeee.#.#.#.###.#v#.#B",
        "B...#...y.#...........#B",
        "B.#.r.###.#y##c.#.###.#B",
        "B.#.#...#...#...#.y...#B",
        "B.#.###.#.#.#.###.#.#v#B",
        "B...y...#.p.......#...#B",
        "Br#.#.###.#.eee.#.p##.#B",
        "B...#.....#...#.#...#.#B",
        "B.###.##v##.p.#.#.#.#.cB",
        "BG..........#.........#B",
        "B#r##y##########p##y###B",
        "BBBBBBBBBBBBBBBBBBBBBBBB"
    };

    /** Posições (linha, coluna) do início do jogo. */
    public static final int[] ESTACAO = {15, 1};
    public static final int[] PORTAO = {1, 23};
    private static final int[][] BATERIAS_INICIAIS = {{1, 7}, {15, 17}, {11, 9}, {5, 15}, {7, 1}};
    private static final int[][] DRONES_INICIAIS = {{1, 21}, {9, 21}, {1, 1}, {1, 13}};

    private boolean portaoAberto = false;

    /** Caractere lógico da casa; fora do mapa conta como parede. */
    public char getCasa(int linha, int coluna) {
        if (linha < 0 || linha >= LINHAS || coluna < 0 || coluna >= COLUNAS) {
            return 'W';
        }
        return GRADE[linha].charAt(coluna);
    }

    /** Letra do visual da casa (usada só pelo DrawPanel). */
    public char getDecoracao(int linha, int coluna) {
        if (linha < 0 || linha >= LINHAS || coluna < 0 || coluna >= COLUNAS) {
            return 'B';
        }
        return DECORACAO[linha].charAt(coluna);
    }

    /** Parede, máquina, borda ou portão ainda fechado: o robô não passa. */
    public boolean ehParede(int linha, int coluna) {
        char casa = getCasa(linha, coluna);
        return casa == 'W' || (casa == 'P' && !portaoAberto);
    }

    /** Sobrecarga: pergunta pela casa onde a entidade está. */
    public boolean ehParede(Entidade e) {
        return ehParede(e.getLinha(), e.getColuna());
    }

    public boolean ehPortao(int linha, int coluna) {
        return getCasa(linha, coluna) == 'P';
    }

    public boolean ehEstacao(int linha, int coluna) {
        return getCasa(linha, coluna) == 'G';
    }

    public boolean ehPortao(Entidade e) {
        return ehPortao(e.getLinha(), e.getColuna());
    }

    public boolean ehEstacao(Entidade e) {
        return ehEstacao(e.getLinha(), e.getColuna());
    }

    /** Aberto depois da 5ª entrega. */
    public void abrirPortao() {
        portaoAberto = true;
    }

    public boolean isPortaoAberto() {
        return portaoAberto;
    }

    /** Cria as 5 baterias nas posições fixas do mapa. */
    public List<Bateria> criarBaterias() {
        List<Bateria> baterias = new ArrayList<>();
        for (int[] pos : BATERIAS_INICIAIS) {
            baterias.add(new Bateria(pos[0], pos[1]));
        }
        return baterias;
    }

    /** Casas de partida dos drones (o Drone é criado na frente 3). */
    public List<int[]> getPosicoesDrones() {
        List<int[]> posicoes = new ArrayList<>();
        for (int[] pos : DRONES_INICIAIS) {
            posicoes.add(pos.clone());
        }
        return posicoes;
    }
}
