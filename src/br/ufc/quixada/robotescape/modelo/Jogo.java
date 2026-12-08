package br.ufc.quixada.robotescape.modelo;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

import br.ufc.quixada.robotescape.controle.DroneThread;
import br.ufc.quixada.robotescape.controle.LoopDoJogo;

/**
 * As regras do jogo: junta o mapa, o robô, as baterias e os drones, testa as colisões
 * e decide vitória ou derrota.
 *
 * É compartilhado por várias Threads (LoopDoJogo e uma DroneThread por drone), por isso
 * os métodos que testam regras e mudam o estado são synchronized.
 */
public class Jogo {

    private Mapa mapa;
    private Robo robo;
    private List<Bateria> baterias;
    private List<Drone> drones;
    private List<Entidade> entidades;   // para desenhar tudo por polimorfismo

    private volatile EstadoJogo estado = EstadoJogo.JOGANDO;
    private LoopDoJogo loop;
    private final List<DroneThread> threadsDrones = new ArrayList<>();
    private volatile Runnable aoAtualizar;

    public Jogo() {
        mapa = new Mapa();
        robo = new Robo(mapa);
        baterias = mapa.criarBaterias();
        drones = new ArrayList<>();
        for (int[] pos : mapa.getPosicoesDrones()) {
            drones.add(new Drone(mapa, pos[0], pos[1]));
        }
        entidades = new ArrayList<>();
        entidades.addAll(baterias);
        entidades.addAll(drones);
        entidades.add(robo);   // o robô por cima de tudo
    }

    // ---------- threads ----------

    /** Liga o loop do jogo (robô, colisões, repaint) e uma thread de patrulha por drone. */
    public void iniciar() {
        loop = new LoopDoJogo(this);
        loop.start();
        for (Drone drone : drones) {
            DroneThread t = new DroneThread(drone, this::verificarColisoes);
            threadsDrones.add(t);
            t.start();
        }
    }

    public void parar() {
        if (loop != null) {
            loop.parar();
        }
        for (DroneThread t : threadsDrones) {
            t.parar();
        }
    }

    // ---------- regras ----------

    /** Chamado pelo LoopDoJogo a cada passo do robô. */
    public synchronized void passoDoRobo() {
        if (estado != EstadoJogo.JOGANDO) {
            return;
        }
        robo.mover();
        verificarRegras();
    }

    /** Chamado depois de cada passo de um drone. */
    public synchronized void verificarColisoes() {
        verificarRegras();
    }

    private void verificarRegras() {
        if (estado != EstadoJogo.JOGANDO) {
            return;
        }
        for (Bateria b : baterias) {
            if (robo.coletar(b)) {
                for (Drone d : drones) {
                    d.acelerar();   // cada coleta deixa os drones mais rápidos
                }
            }
        }
        robo.entregar();
        for (Drone d : drones) {
            if (robo.mesmaCasa(d) && robo.perderVida()) {
                if (robo.estaMorto()) {
                    terminar(EstadoJogo.DERROTA);
                    return;
                }
                break;
            }
        }
        if (robo.venceu()) {
            terminar(EstadoJogo.VITORIA);
        }
    }

    private void terminar(EstadoJogo fim) {
        estado = fim;
        parar();
        notificarTela();
    }

    // ---------- tela ----------

    /** A tela se registra aqui para ser repintada. */
    public void setAoAtualizar(Runnable aoAtualizar) {
        this.aoAtualizar = aoAtualizar;
    }

    public void notificarTela() {
        Runnable r = aoAtualizar;
        if (r != null) {
            r.run();
        }
    }

    public Mapa getMapa() {
        return mapa;
    }

    public Robo getRobo() {
        return robo;
    }

    public List<Bateria> getBaterias() {
        return Collections.unmodifiableList(baterias);
    }

    public List<Drone> getDrones() {
        return Collections.unmodifiableList(drones);
    }

    public List<Entidade> getEntidades() {
        return Collections.unmodifiableList(entidades);
    }

    public EstadoJogo getEstado() {
        return estado;
    }
}
