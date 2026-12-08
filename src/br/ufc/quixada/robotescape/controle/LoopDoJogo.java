package br.ufc.quixada.robotescape.controle;

import br.ufc.quixada.robotescape.modelo.Jogo;

/**
 * A Thread principal do jogo: a cada ~16 ms (60 quadros por segundo) pede o repaint,
 * e a cada passoMs do robô manda o jogo andar o robô e testar as regras.
 */
public class LoopDoJogo extends Thread {

    private static final int TICK_MS = 16;

    private final Jogo jogo;
    private volatile boolean ativa = true;

    public LoopDoJogo(Jogo jogo) {
        super("LoopDoJogo");
        this.jogo = jogo;
        setDaemon(true);
    }

    @Override
    public void run() {
        long ultimoPasso = System.nanoTime();
        while (ativa) {
            try {
                Thread.sleep(TICK_MS);
            } catch (InterruptedException e) {
                return;
            }
            long agora = System.nanoTime();
            if ((agora - ultimoPasso) / 1_000_000 >= jogo.getRobo().getPassoMs()) {
                jogo.passoDoRobo();
                ultimoPasso = agora;
            }
            jogo.notificarTela();
        }
    }

    public void parar() {
        ativa = false;
        interrupt();
    }
}
