package br.ufc.quixada.robotescape.controle;

import br.ufc.quixada.robotescape.modelo.Drone;

/**
 * Uma Thread por drone: dorme passoMs, anda uma casa e avisa o jogo para testar colisões.
 * O passo é lido a cada volta, então o drone acelera assim que o robô coleta uma bateria.
 */
public class DroneThread extends Thread {

    private final Drone drone;
    private final Runnable aposMover;
    private volatile boolean ativa = true;

    /**
     * @param drone     o drone que esta thread move
     * @param aposMover chamado depois de cada passo (o Jogo verifica colisões)
     */
    public DroneThread(Drone drone, Runnable aposMover) {
        super("DroneThread");
        this.drone = drone;
        this.aposMover = aposMover;
        setDaemon(true);
    }

    @Override
    public void run() {
        while (ativa) {
            try {
                Thread.sleep(drone.getPassoMs());
            } catch (InterruptedException e) {
                return;
            }
            if (!ativa) {
                return;
            }
            drone.mover();
            aposMover.run();
        }
    }

    public void parar() {
        ativa = false;
        interrupt();
    }
}
