package br.ufc.quixada.robotescape.modelo;

/** Para onde o robô quer andar: uma casa por passo nas quatro direções, ou parado. */
public enum Direcao {
    CIMA(-1, 0),
    BAIXO(1, 0),
    ESQUERDA(0, -1),
    DIREITA(0, 1),
    PARADO(0, 0);

    private final int dLinha;
    private final int dColuna;

    Direcao(int dLinha, int dColuna) {
        this.dLinha = dLinha;
        this.dColuna = dColuna;
    }

    public int getDLinha() {
        return dLinha;
    }

    public int getDColuna() {
        return dColuna;
    }
}
