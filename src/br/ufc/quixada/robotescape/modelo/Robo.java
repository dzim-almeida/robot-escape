package br.ufc.quixada.robotescape.modelo;

import java.awt.Color;
import java.awt.Graphics2D;
import java.awt.Image;
import java.awt.image.ImageObserver;

import br.ufc.quixada.robotescape.visao.Sprites;

/**
 * O herói: anda uma casa por passo, coleta uma bateria por vez, entrega na estação,
 * perde vida ao tocar num drone e vence ao chegar no portão aberto.
 *
 * O GameKeyHandler (thread de eventos) só escolhe a direção; quem anda é o LoopDoJogo,
 * chamando mover() a cada passoMs. Por isso a direção é volatile.
 */
public class Robo extends Entidade implements Movel {

    public static final int PASSO_INICIAL_MS = 270;
    public static final int GANHO_POR_ENTREGA_MS = 15;
    public static final int VIDAS_INICIAIS = 3;
    public static final int ENTREGAS_PARA_VENCER = 5;
    public static final int INVENCIVEL_MS = 2000;

    private final Mapa mapa;
    private volatile Direcao direcao = Direcao.PARADO;
    private volatile Direcao ultimaPedida = Direcao.PARADO;
    private volatile boolean toquePendente = false;   // um toque rápido na tecla ainda vale 1 passo
    private int passoMs;
    private int vidas = VIDAS_INICIAIS;
    private int entregas = 0;
    private Bateria bateriaCarregada = null;
    private volatile long invencivelAte = 0;

    /** Começa na estação de recarga, com o passo inicial. */
    public Robo(Mapa mapa) {
        this(mapa, PASSO_INICIAL_MS);
    }

    /** Sobrecarga de construtor: escolhe o passo inicial (útil para testar). */
    public Robo(Mapa mapa, int passoMs) {
        super(Mapa.ESTACAO[0], Mapa.ESTACAO[1]);
        this.mapa = mapa;
        this.passoMs = passoMs;
    }

    // ---------- movimento ----------

    public void setDirecao(Direcao direcao) {
        this.direcao = direcao;
        if (direcao != Direcao.PARADO) {
            ultimaPedida = direcao;
            toquePendente = true;
        }
    }

    public Direcao getDirecao() {
        return direcao;
    }

    /** Anda uma casa na direção pedida, se não houver parede (nem portão fechado). */
    @Override
    public void mover() {
        Direcao d = direcao;
        if (d == Direcao.PARADO && toquePendente) {
            d = ultimaPedida;   // a tecla foi solta antes do passo: anda mesmo assim
        }
        toquePendente = false;
        int novaLinha = linha + d.getDLinha();
        int novaColuna = coluna + d.getDColuna();
        if (d != Direcao.PARADO && !mapa.ehParede(novaLinha, novaColuna)) {
            setPosicao(novaLinha, novaColuna);
        }
    }

    // ---------- baterias e pontos ----------

    /**
     * Pega a bateria se o compartimento estiver vazio e o robô estiver na casa dela.
     * @return true se pegou (o Jogo acelera os drones nesse caso)
     */
    public boolean coletar(Bateria bateria) {
        if (bateriaCarregada != null || bateria.isColetada() || !mesmaCasa(bateria)) {
            return false;
        }
        bateria.setColetada(true);
        bateriaCarregada = bateria;
        return true;
    }

    /**
     * Entrega a bateria se estiver carregando e na estação: soma 1 ponto, acelera o robô
     * e abre o portão na 5ª entrega.
     * @return true se entregou
     */
    public boolean entregar() {
        if (bateriaCarregada == null || !mapa.ehEstacao(this)) {
            return false;
        }
        bateriaCarregada = null;
        entregas++;
        passoMs = PASSO_INICIAL_MS - GANHO_POR_ENTREGA_MS * entregas;
        if (entregas >= ENTREGAS_PARA_VENCER) {
            mapa.abrirPortao();
        }
        return true;
    }

    public boolean isCarregando() {
        return bateriaCarregada != null;
    }

    public int getEntregas() {
        return entregas;
    }

    public int getPassoMs() {
        return passoMs;
    }

    // ---------- vidas ----------

    /**
     * Um drone tocou no robô: perde 1 vida, solta a bateria (que volta ao lugar de origem),
     * volta à estação e fica invencível por 2 s. Ignorado enquanto invencível.
     * @return true se a vida foi perdida
     */
    public boolean perderVida() {
        if (isInvencivel()) {
            return false;
        }
        vidas--;
        if (bateriaCarregada != null) {
            bateriaCarregada.setColetada(false);
            bateriaCarregada = null;
        }
        setPosicao(Mapa.ESTACAO[0], Mapa.ESTACAO[1]);
        direcao = Direcao.PARADO;
        toquePendente = false;
        invencivelAte = System.currentTimeMillis() + INVENCIVEL_MS;
        return true;
    }

    public int getVidas() {
        return vidas;
    }

    public boolean isInvencivel() {
        return System.currentTimeMillis() < invencivelAte;
    }

    public boolean estaMorto() {
        return vidas <= 0;
    }

    /** Chegou ao portão depois da 5ª entrega. */
    public boolean venceu() {
        return mapa.isPortaoAberto() && mapa.ehPortao(this);
    }

    // ---------- desenho ----------

    /** Sobrescrita: imagem estática (vazio ou carregando); pisca enquanto está invencível. */
    @Override
    public void desenhar(Graphics2D g, int tam, ImageObserver obs) {
        if (isInvencivel() && (System.currentTimeMillis() / 150) % 2 == 0) {
            return;
        }
        Image img = Sprites.get(isCarregando() ? "robo_carregando.png" : "robo_vazio.png");
        if (img == null) {
            g.setColor(Color.BLUE);
            g.fillOval(coluna * tam + 2, linha * tam + 2, tam - 4, tam - 4);
            return;
        }
        g.drawImage(img, coluna * tam, linha * tam, tam, tam, obs);
    }
}
