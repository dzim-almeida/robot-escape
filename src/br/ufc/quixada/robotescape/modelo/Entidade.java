package br.ufc.quixada.robotescape.modelo;

import java.awt.Color;
import java.awt.Graphics2D;
import java.awt.image.ImageObserver;

/**
 * Base de tudo que fica numa casa do mapa: Robo, Drone e Bateria.
 * Guarda a posição (linha, coluna) e sabe se desenhar.
 */
public class Entidade implements Desenhavel {

    protected volatile int linha;
    protected volatile int coluna;

    public Entidade(int linha, int coluna) {
        this.linha = linha;
        this.coluna = coluna;
    }

    /** Sobrecarga de construtor: entidade na casa (0, 0). */
    public Entidade() {
        this(0, 0);
    }

    public int getLinha() {
        return linha;
    }

    public int getColuna() {
        return coluna;
    }

    public void setPosicao(int linha, int coluna) {
        this.linha = linha;
        this.coluna = coluna;
    }

    /** Colisão do jogo: duas entidades colidem quando ocupam a mesma casa. */
    public boolean mesmaCasa(Entidade outra) {
        return outra != null && linha == outra.linha && coluna == outra.coluna;
    }

    /** Desenho padrão (quadrado rosa). As subclasses sobrescrevem com o seu sprite. */
    @Override
    public void desenhar(Graphics2D g, int tam, ImageObserver obs) {
        g.setColor(Color.MAGENTA);
        g.fillRect(coluna * tam, linha * tam, tam, tam);
    }

    @Override
    public String toString() {
        return getClass().getSimpleName() + "(" + linha + ", " + coluna + ")";
    }
}
