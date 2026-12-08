package br.ufc.quixada.robotescape.modelo;

import java.awt.Color;
import java.awt.Graphics2D;
import java.awt.Image;
import java.awt.image.ImageObserver;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;

import br.ufc.quixada.robotescape.visao.Sprites;

/**
 * O inimigo: anda pelo mapa todo, uma casa por passo, sem nunca entrar no portão.
 * Cada drone tem a sua DroneThread, que chama mover() a cada passoMs.
 *
 * Como anda: segue em frente; se há parede à frente, ou com 15% de chance a cada passo,
 * sorteia outra direção livre. Evita voltar por onde veio, a menos que seja um beco sem saída.
 */
public class Drone extends Entidade implements Movel {

    public static final int PASSO_INICIAL_MS = 420;
    public static final int ACELERACAO_MS = 35;
    private static final int PASSO_MINIMO_MS = 120;
    private static final int CHANCE_MUDAR_PERCENTUAL = 15;

    private static final Direcao[] DIRECOES = {
        Direcao.CIMA, Direcao.BAIXO, Direcao.ESQUERDA, Direcao.DIREITA
    };

    private final Mapa mapa;
    private final Random sorteio = new Random();
    private Direcao direcao;
    private volatile int passoMs;

    public Drone(Mapa mapa, int linha, int coluna) {
        this(mapa, linha, coluna, PASSO_INICIAL_MS);
    }

    /** Sobrecarga de construtor: escolhe o passo inicial. */
    public Drone(Mapa mapa, int linha, int coluna, int passoMs) {
        super(linha, coluna);
        this.mapa = mapa;
        this.passoMs = passoMs;
        this.direcao = DIRECOES[sorteio.nextInt(DIRECOES.length)];
    }

    public int getPassoMs() {
        return passoMs;
    }

    /** Cada bateria coletada deixa o drone mais rápido (passo menor). */
    public void acelerar() {
        passoMs = Math.max(PASSO_MINIMO_MS, passoMs - ACELERACAO_MS);
    }

    /** Casa livre para o drone: não é parede e não é o portão. */
    private boolean livre(Direcao d) {
        int l = linha + d.getDLinha();
        int c = coluna + d.getDColuna();
        return !mapa.ehParede(l, c) && !mapa.ehPortao(l, c);
    }

    private static Direcao oposta(Direcao d) {
        switch (d) {
            case CIMA: return Direcao.BAIXO;
            case BAIXO: return Direcao.CIMA;
            case ESQUERDA: return Direcao.DIREITA;
            default: return Direcao.ESQUERDA;
        }
    }

    /** Escolhe a direção do próximo passo e anda uma casa. */
    @Override
    public void mover() {
        boolean continuar = livre(direcao) && sorteio.nextInt(100) >= CHANCE_MUDAR_PERCENTUAL;
        if (!continuar) {
            List<Direcao> opcoes = new ArrayList<>();
            for (Direcao d : DIRECOES) {
                if (livre(d) && d != oposta(direcao)) {
                    opcoes.add(d);
                }
            }
            if (!opcoes.isEmpty()) {
                direcao = opcoes.get(sorteio.nextInt(opcoes.size()));
            } else if (livre(oposta(direcao))) {
                direcao = oposta(direcao);   // beco sem saída: volta
            } else if (!livre(direcao)) {
                return;                       // preso (não acontece neste mapa)
            }
        }
        setPosicao(linha + direcao.getDLinha(), coluna + direcao.getDColuna());
    }

    /** Sobrescrita: desenha o GIF animado do drone (hélices girando). */
    @Override
    public void desenhar(Graphics2D g, int tam, ImageObserver obs) {
        Image img = Sprites.get("drone.gif");
        if (img == null) {
            g.setColor(Color.RED);
            g.fillRect(coluna * tam + 4, linha * tam + 4, tam - 8, tam - 8);
            return;
        }
        g.drawImage(img, coluna * tam, linha * tam, tam, tam, obs);
    }
}
