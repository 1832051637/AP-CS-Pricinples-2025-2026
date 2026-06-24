import java.awt.*;
import java.awt.event.*;
import java.awt.geom.AffineTransform;
import java.awt.image.BufferedImage;
import java.io.File;
import java.io.IOException;
import java.util.ArrayList;
import java.util.Random;
import javax.imageio.ImageIO;
import javax.sound.sampled.AudioInputStream;
import javax.sound.sampled.AudioSystem;
import javax.sound.sampled.Clip;
import javax.swing.*;

public class FlappyBird extends JPanel implements ActionListener, KeyListener {
    private static final int WIDTH = 1200;
    private static final int HEIGHT = 600;
    private static final int PLANE_WIDTH = 75;
    private static final int PLANE_HEIGHT = 49;
    private static final int GRAVITY = 2;
    private static final int JUMP_STRENGTH = 14;
    
    // 初始难度（较易）
    private static final int INIT_MIN_PIPE_WIDTH = 40;
    private static final int INIT_MAX_PIPE_WIDTH = 60;
    private static final int INIT_MIN_GAP = 220;
    private static final int INIT_MAX_GAP = 260;
    private static final int INIT_PIPE_SPEED = 7;
    private static final int INIT_MIN_SPAWN_DELAY = 55;
    private static final int INIT_MAX_SPAWN_DELAY = 85;
    
    // 当前难度参数
    private int minPipeWidth = INIT_MIN_PIPE_WIDTH;
    private int maxPipeWidth = INIT_MAX_PIPE_WIDTH;
    private int minGap = INIT_MIN_GAP;
    private int maxGap = INIT_MAX_GAP;
    private int pipeSpeed = INIT_PIPE_SPEED;
    private int minSpawnDelay = INIT_MIN_SPAWN_DELAY;
    private int maxSpawnDelay = INIT_MAX_SPAWN_DELAY;

    private int planeY;
    private int planeVelocity;
    private ArrayList<Pipe> pipes;      // 存储管道
    private ArrayList<Spark> sparks;    // 存储火花特效
    
    private Timer timer;
    private Random random;
    private boolean gameOver;
    private boolean gameStarted;
    private int score;
    private int pipeSpawnCounter;
    private int nextSpawnDelay;
    private Clip backgroundClip;
    private Clip crashClip;
    private boolean showCover = true;
    private BufferedImage backgroundImage;
    private BufferedImage playerImage;
    private BufferedImage pipeImage;
    private final String backgroundPath = "Resource/images/background.png";
    private final String playerPath = "Resource/images/plane.png";
    private final String pipePath = "Resource/images/pipe.png";

    private class Pipe {
        Rectangle rect;
        boolean scored;
        
        Pipe(Rectangle rect) {
            this.rect = rect;
            this.scored = false;
        }
    }
    
    // 内部类：火花特效
    private class Spark {
        int x, y;
        int life; // 剩余帧数
        
        Spark(int x, int y) {
            this.x = x;
            this.y = y;
            this.life = 20; // 持续20帧（约0.4秒）
        }
        
        void update() {
            life--;
        }
        
        boolean isAlive() {
            return life > 0;
        }
    }

    public FlappyBird() {
        setPreferredSize(new Dimension(WIDTH, HEIGHT));
        setBackground(Color.CYAN);
        setFocusable(true);
        addKeyListener(this);
        loadBackground();
        loadPlayer();
        loadPipe();
        loadbgm("Resource/sounds/bgm.wav");
        loadCrashSound("Resource/sounds/man.wav");
        
        planeY = HEIGHT / 2;
        planeVelocity = 0;
        pipes = new ArrayList<>();
        sparks = new ArrayList<>();  // 初始化ArrayList
        random = new Random();
        gameOver = false;
        gameStarted = false;
        score = 0;
        pipeSpawnCounter = 0;
        nextSpawnDelay = random.nextInt(maxSpawnDelay - minSpawnDelay) + minSpawnDelay;
        timer = new Timer(20, this);
    }

    public void loadBackground() {
        try {
            backgroundImage = ImageIO.read(new File(backgroundPath));
        } catch (IOException e) {
            e.printStackTrace();
        }
    }

    public void loadCrashSound(String filename) {
        try {
            File audioFile = new File(filename);
            AudioInputStream audioStream = AudioSystem.getAudioInputStream(audioFile);
            crashClip = AudioSystem.getClip();
            crashClip.open(audioStream);
        } catch (Exception e) {
            System.out.println("Crash sound not working");
        }
    }

    public void loadPlayer() {
        try {
            playerImage = ImageIO.read(new File(playerPath));
        } catch (IOException e) {
            e.printStackTrace();
        }
    }

    public void loadPipe() {
        try {
            pipeImage = ImageIO.read(new File(pipePath));
        } catch (IOException e) {
            e.printStackTrace();
        }
    }

    private double getPlanePitch() {
        return Math.max(-0.6, Math.min(0.6, planeVelocity * 0.04));
    }

    private void drawPlane(Graphics2D g2, int x, int y) {
        int centerX = x + PLANE_WIDTH / 2;
        int centerY = y + PLANE_HEIGHT / 2;
        AffineTransform saved = g2.getTransform();
        g2.rotate(getPlanePitch(), centerX, centerY);
        if (playerImage != null) {
            g2.drawImage(playerImage, x, y, PLANE_WIDTH, PLANE_HEIGHT, null);
        } else {
            g2.setColor(Color.YELLOW);
            g2.fillRect(x, y, PLANE_WIDTH, PLANE_HEIGHT);
        }
        g2.setTransform(saved);
    }

    private void drawPipe(Graphics2D g2, Rectangle rect, boolean flipVertical) {
        if (pipeImage != null) {
            AffineTransform saved = g2.getTransform();
            if (flipVertical) {
                g2.translate(rect.x, rect.y + rect.height);
                g2.scale(1, -1);
                g2.drawImage(pipeImage, 0, 0, rect.width, rect.height, null);
            } else {
                g2.drawImage(pipeImage, rect.x, rect.y, rect.width, rect.height, null);
            }
            g2.setTransform(saved);
        } else {
            g2.setColor(new Color(34, 139, 34));
            g2.fillRect(rect.x, rect.y, rect.width, rect.height);
            g2.setColor(Color.BLACK);
            g2.drawRect(rect.x, rect.y, rect.width, rect.height);
        }
    }

    private void updateDifficulty() {
        int level = score;
        
        minPipeWidth = Math.min(INIT_MIN_PIPE_WIDTH + level / 2, 70);
        maxPipeWidth = Math.min(INIT_MAX_PIPE_WIDTH + level / 2 + 5, 90);
        minGap = Math.max(INIT_MIN_GAP - level * 2, 50);
        maxGap = Math.max(INIT_MAX_GAP - level * 2, 150);
        pipeSpeed = INIT_PIPE_SPEED + level / 3;
        minSpawnDelay = Math.max(INIT_MIN_SPAWN_DELAY - level / 2, 10);
        maxSpawnDelay = Math.max(INIT_MAX_SPAWN_DELAY - level / 2, 30);
    }

    private void generatePipe() {
        int pipeWidth = random.nextInt(maxPipeWidth - minPipeWidth) + minPipeWidth;
        int gap = random.nextInt(maxGap - minGap) + minGap;
        int topHeight = random.nextInt(HEIGHT - gap - 100) + 50;

        pipes.add(new Pipe(new Rectangle(WIDTH, 0, pipeWidth, topHeight)));      // 上管道
        pipes.add(new Pipe(new Rectangle(WIDTH, topHeight + gap, pipeWidth, HEIGHT - topHeight - gap))); // 下管道

        nextSpawnDelay = random.nextInt(maxSpawnDelay - minSpawnDelay) + minSpawnDelay;
    }
    private void movePipes(ArrayList<Pipe> pipeList, int speed) {
        for (Pipe pipe : pipeList) {
            pipe.rect.x -= speed;
        }
        
        pipeList.removeIf(pipe -> pipe.rect.x + pipe.rect.width < 0);
        
        int planeLeft = WIDTH / 2 - PLANE_WIDTH / 2;
        for (int i = 0; i < pipeList.size(); i += 2) {
            if (i + 1 >= pipeList.size()) break;
            Pipe lower = pipeList.get(i + 1);
            if (!lower.scored && lower.rect.x + lower.rect.width < planeLeft) {
                lower.scored = true;
                pipeList.get(i).scored = true;
                score++;
                updateDifficulty();
                
                for (int j = 0; j < 8; j++) {
                    int offsetX = (int)((random.nextDouble() - 0.5) * 30);
                    int offsetY = (int)((random.nextDouble() - 0.5) * 30);
                    sparks.add(new Spark(WIDTH/2 + offsetX, planeY + PLANE_HEIGHT/2 + offsetY));
                }
            }
        }
    }

    private void playCrashSound() {
        if (crashClip != null) {
            crashClip.setFramePosition(0);
            crashClip.start();
        }
    }

    private void checkCollisions() {
        Rectangle planeRect = new Rectangle(WIDTH / 2, planeY + PLANE_HEIGHT/4, PLANE_WIDTH/2, PLANE_HEIGHT/2);
        for (Pipe pipe : pipes) {
            if (planeRect.intersects(pipe.rect)) {
                gameOver = true;
                timer.stop();
                stopbgm();
                playCrashSound();
                break;
            }
        }
        if (planeY + PLANE_HEIGHT > HEIGHT || planeY < 0) {
            gameOver = true;
            timer.stop();
            stopbgm();
            playCrashSound();
        }
    }

    private void resetGame() {
        planeY = HEIGHT / 2;
        planeVelocity = 0;
        pipes.clear();
        sparks.clear();  // 清空火花
        gameOver = false;
        score = 0; 
        pipeSpawnCounter = 0;
        
        minPipeWidth = INIT_MIN_PIPE_WIDTH;
        maxPipeWidth = INIT_MAX_PIPE_WIDTH;
        minGap = INIT_MIN_GAP;
        maxGap = INIT_MAX_GAP;
        pipeSpeed = INIT_PIPE_SPEED;
        minSpawnDelay = INIT_MIN_SPAWN_DELAY;
        maxSpawnDelay = INIT_MAX_SPAWN_DELAY;
        
        nextSpawnDelay = random.nextInt(maxSpawnDelay - minSpawnDelay) + minSpawnDelay;
        timer.stop();
        gameStarted = true;
        timer.start();
        loopbgm();
        showCover = false;
        if (crashClip != null) {
            crashClip.stop();
            crashClip.setFramePosition(0);
        }
    }

    @Override
    public void paintComponent(Graphics g) {
        super.paintComponent(g);
        Graphics2D g2 = (Graphics2D) g.create();
        g2.setRenderingHint(RenderingHints.KEY_INTERPOLATION, RenderingHints.VALUE_INTERPOLATION_BILINEAR);

        if (showCover) {
            drawCover(g2);
            g2.dispose();
            return;
        }

        if (backgroundImage != null) {
            g2.drawImage(backgroundImage, 0, 0, null);
        }

        for (int i = 0; i < pipes.size(); i++) {
            drawPipe(g2, pipes.get(i).rect, i % 2 == 0);
        }

        drawPlane(g2, WIDTH / 2 - PLANE_WIDTH / 2, planeY);

        g2.setColor(Color.YELLOW);
        for (Spark s : sparks) {
            int size = s.life / 5 + 2;
            g2.fillOval(s.x - size/2, s.y - size/2, size, size);
        }

        g2.setColor(Color.WHITE);
        g2.setFont(new Font("Arial", Font.BOLD, 24));
        g2.drawString("Score: " + score, 20, 30);
        g2.setFont(new Font("Arial", Font.PLAIN, 16));
        g2.drawString("Speed: " + pipeSpeed + "  Gap: " + minGap + "-" + maxGap, 20, 60);

        if (!gameStarted && !showCover) {
            g2.setFont(new Font("Arial", Font.BOLD, 48));
            g2.drawString("Press SPACE to Start", WIDTH / 2 - 220, HEIGHT / 2);
        }

        if (gameOver) {
            g2.setColor(new Color(0, 0, 0, 150));
            g2.fillRect(0, 0, WIDTH, HEIGHT);
            g2.setColor(Color.WHITE);
            g2.setFont(new Font("Arial", Font.BOLD, 48));
            g2.drawString("Game Over!", WIDTH / 2 - 120, HEIGHT / 2 - 30);
            g2.drawString("Score: " + score, WIDTH / 2 - 60, HEIGHT / 2 + 10);
            g2.drawString("Press SPACE to Restart", WIDTH / 2 - 220, HEIGHT / 2 + 60);
        }
        g2.dispose();
    }

    // ========== 修改后的 drawCover 方法（已删除白色文字）==========
    private void drawCover(Graphics2D g2) {
        if (backgroundImage != null) {
            g2.drawImage(backgroundImage, 0, 0, null);
        }
        g2.setColor(new Color(0, 0, 0, 100));
        g2.fillRect(0, 0, WIDTH, HEIGHT);

        drawPlane(g2, WIDTH / 2 - PLANE_WIDTH / 2, HEIGHT / 2 - PLANE_HEIGHT / 2);

        g2.setColor(Color.ORANGE);
        g2.setFont(new Font("Arial", Font.BOLD, 72));
        g2.drawString("FLAPPY PLANE", WIDTH / 2 - 280, HEIGHT / 3);

        g2.setColor(Color.YELLOW);
        g2.setFont(new Font("Arial", Font.BOLD, 40));
        g2.drawString("Press SPACE to Start", WIDTH / 2 - 220, HEIGHT - 100);
    }

    @Override
    public void actionPerformed(ActionEvent e) {
        if (gameStarted && !gameOver) {
            planeVelocity += GRAVITY;
            if (planeVelocity > 15) planeVelocity = 15;
            planeY += planeVelocity;

            pipeSpawnCounter++;
            if (pipeSpawnCounter >= nextSpawnDelay) {
                generatePipe();
                pipeSpawnCounter = 0;
            }
            
            movePipes(pipes, pipeSpeed);
            
            checkCollisions();
            // ===== 更新火花特效 =====
            for (int i = sparks.size() - 1; i >= 0; i--) {
                sparks.get(i).update();
                if (!sparks.get(i).isAlive()) {
                    sparks.remove(i);
                }
            }
        }
        repaint();
    }

    @Override
    public void keyPressed(KeyEvent e) {
        int key = e.getKeyCode();

        if (key == KeyEvent.VK_SPACE) {
            if (showCover) {
                showCover = false;
                gameStarted = true;
                timer.start();
                loopbgm();
            } else if (gameStarted && !gameOver) {
                planeVelocity = -JUMP_STRENGTH;
            } else if (gameOver) {
                resetGame();
            } else if (!gameStarted) {
                gameStarted = true;
                timer.start();
                loopbgm();
            }
        }
    }

    @Override
    public void keyReleased(KeyEvent e) {}

    @Override
    public void keyTyped(KeyEvent e) {}

    public void loadbgm(String filename) {
        try {
            File audioFile = new File(filename);
            AudioInputStream audioStream = AudioSystem.getAudioInputStream(audioFile);
            backgroundClip = AudioSystem.getClip();
            backgroundClip.open(audioStream);
        } catch (Exception e) {
            System.out.println("BGM not working");
        }
    }

    public void loopbgm() {
        if (backgroundClip != null) {
            backgroundClip.loop(Clip.LOOP_CONTINUOUSLY);
        }
    }

    public void stopbgm() {
        if (backgroundClip != null) {
            backgroundClip.stop();
        }
    }

    public static void main(String[] args) {
        JFrame frame = new JFrame("Flappy Bird");
        FlappyBird game = new FlappyBird();
        frame.add(game);
        frame.pack();
        frame.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        frame.setVisible(true);
        frame.setResizable(false);
    }
}