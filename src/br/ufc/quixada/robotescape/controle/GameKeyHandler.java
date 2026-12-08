package br.ufc.quixada.robotescape.controle;

import java.awt.event.KeyAdapter;
import java.awt.event.KeyEvent;

import br.ufc.quixada.robotescape.modelo.Direcao;
import br.ufc.quixada.robotescape.modelo.Robo;

/**
 * Teclado do jogo: setas ou WASD escolhem a direção do robô.
 * Ele só registra a direção; o robô anda no ritmo do passo (LoopDoJogo), então
 * segurar a tecla não faz o robô correr mais rápido.
 */
public class GameKeyHandler extends KeyAdapter {

    private final Robo robo;
    private final Runnable aoReiniciar;

    public GameKeyHandler(Robo robo) {
        this(robo, null);
    }

    /** Sobrecarga de construtor: a tecla R chama aoReiniciar (novo jogo depois de vitória ou derrota). */
    public GameKeyHandler(Robo robo, Runnable aoReiniciar) {
        this.robo = robo;
        this.aoReiniciar = aoReiniciar;
    }

    @Override
    public void keyPressed(KeyEvent e) {
        if (e.getKeyCode() == KeyEvent.VK_R && aoReiniciar != null) {
            aoReiniciar.run();
            return;
        }
        Direcao d = paraDirecao(e.getKeyCode());
        if (d != null) {
            robo.setDirecao(d);
        }
    }

    /** Soltou a tecla da direção atual: o robô para. Outra tecla ainda segurada não é afetada. */
    @Override
    public void keyReleased(KeyEvent e) {
        Direcao d = paraDirecao(e.getKeyCode());
        if (d != null && d == robo.getDirecao()) {
            robo.setDirecao(Direcao.PARADO);
        }
    }

    /** Traduz a tecla; null para teclas que o jogo não usa. */
    static Direcao paraDirecao(int tecla) {
        switch (tecla) {
            case KeyEvent.VK_UP:
            case KeyEvent.VK_W:
                return Direcao.CIMA;
            case KeyEvent.VK_DOWN:
            case KeyEvent.VK_S:
                return Direcao.BAIXO;
            case KeyEvent.VK_LEFT:
            case KeyEvent.VK_A:
                return Direcao.ESQUERDA;
            case KeyEvent.VK_RIGHT:
            case KeyEvent.VK_D:
                return Direcao.DIREITA;
            default:
                return null;
        }
    }
}
