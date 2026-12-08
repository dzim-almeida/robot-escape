package br.ufc.quixada.robotescape.visao;

import java.awt.Color;
import java.awt.Dimension;
import java.awt.Font;
import java.awt.FontMetrics;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.Image;
import java.awt.RenderingHints;
import java.util.Random;

import javax.swing.JPanel;

import br.ufc.quixada.robotescape.modelo.Entidade;
import br.ufc.quixada.robotescape.modelo.EstadoJogo;
import br.ufc.quixada.robotescape.modelo.Jogo;
import br.ufc.quixada.robotescape.modelo.Mapa;

/**
 * Desenha o mapa (decoração) e depois todas as entidades.
 * Polimorfismo: para cada Entidade da lista chama desenhar(), e cada subclasse se desenha do seu jeito.
 */
public class DrawPanel extends JPanel {

    public static final int TAM = 32;
    private static final int CICLO_MS = 720;      // 8 quadros x 90 ms
    private static final int ESPERA_MIN_MS = 2000;
    private static final int ESPERA_MAX_MS = 8000;

    private final Jogo jogo;
    private final Random sorteio = new Random();
    // estado de cada máquina que se mexe de vez em quando (pegador e prensa)
    private final long[] proxima = new long[Mapa.LINHAS * Mapa.COLUNAS];
    private final long[] fim = new long[Mapa.LINHAS * Mapa.COLUNAS];
    private final Image[] animacao = new Image[Mapa.LINHAS * Mapa.COLUNAS];

    public DrawPanel(Jogo jogo) {
        this.jogo = jogo;
        setPreferredSize(new Dimension(Mapa.COLUNAS * TAM, Mapa.LINHAS * TAM));
        setBackground(new Color(30, 32, 38));
        setFocusable(true);
    }

    @Override
    protected void paintComponent(Graphics g0) {
        super.paintComponent(g0);
        Graphics2D g = (Graphics2D) g0;
        g.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
        long agora = System.currentTimeMillis();
        Mapa mapa = jogo.getMapa();

        for (int l = 0; l < Mapa.LINHAS; l++) {
            for (int c = 0; c < Mapa.COLUNAS; c++) {
                desenharCasa(g, mapa, l, c, agora);
            }
        }

        for (Entidade e : jogo.getEntidades()) {
            e.desenhar(g, TAM, this);
        }

        if (jogo.getEstado() != EstadoJogo.JOGANDO) {
            desenharResultado(g);
        }
    }

    private void desenharCasa(Graphics2D g, Mapa mapa, int l, int c, long agora) {
        int x = c * TAM;
        int y = l * TAM;
        // chão em todas as casas (xadrez de dois pisos)
        desenharImagem(g, Sprites.get(((l + c) % 2 == 0) ? "piso_a.png" : "piso_b.png"), x, y, new Color(70, 72, 80));

        char d = mapa.getDecoracao(l, c);
        switch (d) {
            case 'B': desenharImagem(g, Sprites.get("parede.png"), x, y, Color.DARK_GRAY); break;
            case '#': desenharImagem(g, Sprites.get("muro.png"), x, y, Color.GRAY); break;
            case 'x': desenharImagem(g, Sprites.get("caixa_a.png"), x, y, Color.ORANGE); break;
            case 'y': desenharImagem(g, Sprites.get("caixa_b.png"), x, y, Color.ORANGE); break;
            case 'e': desenharImagem(g, Sprites.get("esteira.gif"), x, y, Color.GRAY); break;
            case 'v': desenharImagem(g, Sprites.get("ventilador.gif"), x, y, Color.GRAY); break;
            case 'c': desenharImagem(g, Sprites.get("painel.gif"), x, y, Color.GRAY); break;
            case 'p': desenharMaquina(g, l, c, x, y, agora, "pegador"); break;
            case 'r': desenharMaquina(g, l, c, x, y, agora, "prensa"); break;
            case 'G': desenharImagem(g, Sprites.get("estacao.gif"), x, y, Color.CYAN); break;
            case 'P':
                desenharImagem(g, Sprites.get(mapa.isPortaoAberto() ? "portao_aberto.gif" : "portao_fechado.gif"),
                        x, y, Color.GREEN);
                break;
            default: break;
        }
    }

    /** Fica parada (PNG) e de tempos em tempos troca por um GIF que roda um ciclo só. */
    private void desenharMaquina(Graphics2D g, int l, int c, int x, int y, long agora, String nome) {
        int i = l * Mapa.COLUNAS + c;
        if (proxima[i] == 0) {
            proxima[i] = agora + ESPERA_MIN_MS + sorteio.nextInt(ESPERA_MAX_MS - ESPERA_MIN_MS);
        }
        if (animacao[i] == null && agora >= proxima[i]) {
            animacao[i] = Sprites.novaAnimacao(nome + ".gif");
            fim[i] = agora + CICLO_MS;
        }
        if (animacao[i] != null && agora >= fim[i]) {
            animacao[i] = null;
            proxima[i] = agora + ESPERA_MIN_MS + sorteio.nextInt(ESPERA_MAX_MS - ESPERA_MIN_MS);
        }
        Image img = (animacao[i] != null) ? animacao[i] : Sprites.get(nome + ".png");
        desenharImagem(g, img, x, y, Color.GRAY);
    }

    private void desenharImagem(Graphics2D g, Image img, int x, int y, Color reserva) {
        if (img != null) {
            g.drawImage(img, x, y, TAM, TAM, this);
        } else {
            g.setColor(reserva);
            g.fillRect(x, y, TAM, TAM);
        }
    }

    private void desenharResultado(Graphics2D g) {
        boolean venceu = jogo.getEstado() == EstadoJogo.VITORIA;
        g.setColor(new Color(0, 0, 0, 170));
        g.fillRect(0, 0, getWidth(), getHeight());

        String titulo = venceu ? "VITÓRIA!" : "DERROTA";
        g.setFont(new Font("SansSerif", Font.BOLD, 64));
        g.setColor(venceu ? new Color(80, 220, 120) : new Color(235, 70, 70));
        centralizar(g, titulo, getHeight() / 2 - 10);

        g.setFont(new Font("SansSerif", Font.PLAIN, 22));
        g.setColor(Color.WHITE);
        centralizar(g, "Pressione R para jogar de novo", getHeight() / 2 + 40);
    }

    private void centralizar(Graphics2D g, String texto, int y) {
        FontMetrics fm = g.getFontMetrics();
        g.drawString(texto, (getWidth() - fm.stringWidth(texto)) / 2, y);
    }
}
