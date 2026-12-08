package br.ufc.quixada.robotescape;

import javax.swing.SwingUtilities;

import br.ufc.quixada.robotescape.visao.MainFramePanel;

public class Main {
    public static void main(String[] args) {
        SwingUtilities.invokeLater(MainFramePanel::new);
    }
}
