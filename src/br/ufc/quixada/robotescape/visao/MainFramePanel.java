package br.ufc.quixada.robotescape.visao;

import java.awt.BorderLayout;

import javax.swing.JFrame;

import br.ufc.quixada.robotescape.controle.GameKeyHandler;
import br.ufc.quixada.robotescape.modelo.Jogo;

/** Janela do jogo: DrawPanel no centro (mapa) e HUDPanel embaixo. */
public class MainFramePanel extends JFrame {

    private Jogo jogo;
    private DrawPanel drawPanel;
    private HUDPanel hudPanel;
    private GameKeyHandler teclado;

    public MainFramePanel() {
        super("Robot Escape");
        setDefaultCloseOperation(EXIT_ON_CLOSE);
        setResizable(false);
        setLayout(new BorderLayout());
        novoJogo();
        pack();
        setLocationRelativeTo(null);
        setVisible(true);
        drawPanel.requestFocusInWindow();
    }

    /** Cria o Jogo e as telas; chamado na abertura e quando o jogador aperta R. */
    private void novoJogo() {
        if (jogo != null) {
            jogo.parar();
            remove(drawPanel);
            remove(hudPanel);
            drawPanel.removeKeyListener(teclado);
        }
        jogo = new Jogo();
        drawPanel = new DrawPanel(jogo);
        hudPanel = new HUDPanel(jogo);
        teclado = new GameKeyHandler(jogo.getRobo(), this::reiniciar);
        drawPanel.addKeyListener(teclado);
        add(drawPanel, BorderLayout.CENTER);
        add(hudPanel, BorderLayout.SOUTH);

        jogo.setAoAtualizar(() -> {
            drawPanel.repaint();
            hudPanel.repaint();
        });
        jogo.iniciar();
    }

    private void reiniciar() {
        javax.swing.SwingUtilities.invokeLater(() -> {
            novoJogo();
            revalidate();
            repaint();
            drawPanel.requestFocusInWindow();
        });
    }
}
