package br.ufc.quixada.robotescape.visao;

import java.awt.Image;
import java.io.File;
import java.util.HashMap;
import java.util.Map;

import javax.swing.ImageIcon;

/**
 * Carrega cada imagem de assets/sprites uma única vez.
 * Os GIFs animados ficam guardados aqui e todas as casas usam a mesma instância,
 * então as animações ficam sincronizadas. Rode o jogo com a pasta do projeto como diretório de trabalho.
 */
public final class Sprites {

    private static final String PASTA = "assets/sprites/";
    private static final Map<String, Image> CACHE = new HashMap<>();

    private Sprites() {
    }

    /** Devolve a imagem, ou null se o arquivo não existir. */
    public static synchronized Image get(String nome) {
        if (!CACHE.containsKey(nome)) {
            File arquivo = new File(PASTA + nome);
            CACHE.put(nome, arquivo.exists() ? new ImageIcon(arquivo.getPath()).getImage() : null);
        }
        return CACHE.get(nome);
    }
}
