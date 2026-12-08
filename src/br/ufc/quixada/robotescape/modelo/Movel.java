package br.ufc.quixada.robotescape.modelo;

/** Entidades que se movem pelo mapa (Robo e Drone). */
public interface Movel {

    /** Anda uma casa, respeitando paredes e o portão. */
    void mover();
}
