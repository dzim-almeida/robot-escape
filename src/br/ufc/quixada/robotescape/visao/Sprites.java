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

    private static final String PASTA = pastaDosSprites();
    private static final Map<String, Image> CACHE = new HashMap<>();

    private Sprites() {
    }

    /** Aceita rodar da pasta do projeto ou de uma subpasta (ex.: out/). */
    private static String pastaDosSprites() {
        for (String base : new String[] {"", "../", "../../"}) {
            if (new File(base + "assets/sprites").isDirectory()) {
                return base + "assets/sprites/";
            }
        }
        return "assets/sprites/";
    }

    /** Nova instância do GIF: a animação recomeça do primeiro quadro (usado por pegador e prensa). */
    public static Image novaAnimacao(String nome) {
        File arquivo = new File(PASTA + nome);
        return arquivo.exists() ? new ImageIcon(arquivo.getPath()).getImage() : null;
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
