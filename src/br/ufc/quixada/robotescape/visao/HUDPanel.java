package br.ufc.quixada.robotescape.visao;

import java.awt.BasicStroke;
import java.awt.Color;
import java.awt.Dimension;
import java.awt.Font;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.RenderingHints;
import java.awt.geom.Path2D;

import javax.swing.JPanel;

import br.ufc.quixada.robotescape.modelo.Jogo;
import br.ufc.quixada.robotescape.modelo.Mapa;
import br.ufc.quixada.robotescape.modelo.Robo;

/** Faixa abaixo do mapa: entregas (pontos), bateria no compartimento e vidas. */
public class HUDPanel extends JPanel {

    private static final Color FUNDO = new Color(24, 26, 32);
    private static final Color TEXTO = new Color(190, 195, 205);
    private static final Color VERDE = new Color(70, 210, 110);
    private static final Color AMARELO = new Color(250, 200, 40);
    private static final Color VERMELHO = new Color(230, 60, 70);

    private final Jogo jogo;

    public HUDPanel(Jogo jogo) {
        this.jogo = jogo;
        setPreferredSize(new Dimension(Mapa.COLUNAS * DrawPanel.TAM, 80));
        setBackground(FUNDO);
    }

    @Override
    protected void paintComponent(Graphics g0) {
        super.paintComponent(g0);
        Graphics2D g = (Graphics2D) g0;
        g.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
        Robo robo = jogo.getRobo();

        g.setColor(new Color(60, 64, 74));
        g.drawLine(0, 0, getWidth(), 0);

        // ENTREGAS
        rotulo(g, "ENTREGAS", 30, 24);
        for (int i = 0; i < Robo.ENTREGAS_PARA_VENCER; i++) {
            boolean feita = i < robo.getEntregas();
            g.setColor(feita ? VERDE : new Color(50, 54, 62));
            g.fillRoundRect(30 + i * 34, 34, 28, 28, 8, 8);
            g.setColor(feita ? VERDE.brighter() : new Color(90, 95, 108));
            g.setStroke(new BasicStroke(2));
            g.drawRoundRect(30 + i * 34, 34, 28, 28, 8, 8);
        }

        // BATERIA
        int bx = 300;
        rotulo(g, "BATERIA", bx, 24);
        boolean carregando = robo.isCarregando();
        g.setColor(carregando ? AMARELO : new Color(50, 54, 62));
        g.fillRoundRect(bx, 38, 34, 20, 5, 5);
        g.fillRect(bx + 34, 44, 4, 8);
        g.setColor(carregando ? AMARELO.brighter() : new Color(90, 95, 108));
        g.drawRoundRect(bx, 38, 34, 20, 5, 5);
        g.setFont(new Font("SansSerif", Font.BOLD, 14));
        g.setColor(carregando ? AMARELO : TEXTO);
        g.drawString(carregando ? "Carregando" : "Vazio", bx + 50, 54);

        // VIDAS
        int vx = 560;
        rotulo(g, "VIDAS", vx, 24);
        for (int i = 0; i < Robo.VIDAS_INICIAIS; i++) {
            coracao(g, vx + i * 40, 34, i < robo.getVidas());
        }
    }

    private void rotulo(Graphics2D g, String texto, int x, int y) {
        g.setFont(new Font("SansSerif", Font.BOLD, 12));
        g.setColor(TEXTO);
        g.drawString(texto, x, y);
    }

    private void coracao(Graphics2D g, int x, int y, boolean cheio) {
        Path2D.Float h = new Path2D.Float();
        h.moveTo(x + 15, y + 28);
        h.curveTo(x - 6, y + 12, x + 4, y - 4, x + 15, y + 8);
        h.curveTo(x + 26, y - 4, x + 36, y + 12, x + 15, y + 28);
        h.closePath();
        if (cheio) {
            g.setColor(VERMELHO);
            g.fill(h);
        }
        g.setColor(cheio ? VERMELHO.brighter() : new Color(120, 70, 78));
        g.setStroke(new BasicStroke(2));
        g.draw(h);
    }
}
