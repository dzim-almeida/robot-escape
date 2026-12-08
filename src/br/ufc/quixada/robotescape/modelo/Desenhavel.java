package br.ufc.quixada.robotescape.modelo;

import java.awt.Graphics2D;
import java.awt.image.ImageObserver;

/**
 * Tudo que aparece na tela sabe se desenhar.
 * O ImageObserver (o DrawPanel) é necessário para os GIFs animados continuarem animando.
 */
public interface Desenhavel {

    /**
     * @param g   contexto gráfico do DrawPanel
     * @param tam tamanho do tile em pixels (32)
     * @param obs observador das imagens animadas
     */
    void desenhar(Graphics2D g, int tam, ImageObserver obs);
}
