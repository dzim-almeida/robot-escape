package br.ufc.quixada.robotescape.modelo;

import java.awt.Color;
import java.awt.Graphics2D;
import java.awt.Image;
import java.awt.image.ImageObserver;

import br.ufc.quixada.robotescape.visao.Sprites;

/**
 * O "ouro" do jogo: uma bateria fixa no mapa.
 * Quando o robô a coleta ela some do chão (coletada = true) e vai para o compartimento dele.
 */
public class Bateria extends Entidade {

    private volatile boolean coletada = false;

    public Bateria(int linha, int coluna) {
        super(linha, coluna);
    }

    public boolean isColetada() {
        return coletada;
    }

    public void setColetada(boolean coletada) {
        this.coletada = coletada;
    }

    /** Sobrescrita: desenha o GIF animado da bateria, ou nada se já foi coletada. */
    @Override
    public void desenhar(Graphics2D g, int tam, ImageObserver obs) {
        if (coletada) {
            return;
        }
        Image img = Sprites.get("bateria.gif");
        if (img == null) {
            g.setColor(Color.ORANGE);
            g.fillRect(coluna * tam + tam / 4, linha * tam + tam / 6, tam / 2, tam * 2 / 3);
            return;
        }
        g.drawImage(img, coluna * tam, linha * tam, tam, tam, obs);
    }
}
