import javax.swing.*;
import javax.swing.border.EmptyBorder;
import javax.swing.border.LineBorder;
import java.awt.*;
import java.awt.datatransfer.StringSelection;
import java.awt.geom.RoundRectangle2D;
import java.io.File;
import java.util.prefs.Preferences;
import javax.imageio.ImageIO;
import java.awt.event.*;
import java.time.LocalDate;
import java.util.*;

public class J_ConstellationGUI extends JFrame {
    private JComboBox<Integer> monthCombo;
    private JComboBox<Integer> dayCombo;
    private JRadioButton maleRadio;
    private JRadioButton femaleRadio;
    private JTextArea resultArea;
    private JButton queryBtn, resetBtn, copyBtn, matchBtn, randomBtn;
    private JLabel iconLabel, statusLabel;
    private JList<String> historyList;
    private DefaultListModel<String> historyModel;
    private javax.swing.Timer loadingTimer;
    private int loadingDotCount = 0;
    private Preferences prefs = Preferences.userNodeForPackage(J_ConstellationGUI.class);
    private java.util.List<String[]> queryHistory = new ArrayList<>();

    private static final String BACKGROUND_IMAGE_PATH = "34694353_164505091103_2.jpg";
    private static final String[][] CONSTELLATIONS = {
        {"白羊座","3","21","4","19"}, {"金牛座","4","20","5","20"},
        {"双子座","5","21","6","21"}, {"巨蟹座","6","22","7","22"},
        {"狮子座","7","23","8","22"}, {"处女座","8","23","9","22"},
        {"天秤座","9","23","10","23"}, {"天蝎座","10","24","11","22"},
        {"射手座","11","23","12","21"}, {"摩羯座","12","22","1","19"},
        {"水瓶座","1","20","2","18"}, {"双鱼座","2","19","3","20"}
    };
    private static final Map<String,String> ICON_MAP = new HashMap<>();
    static {
        ICON_MAP.put("白羊座","♈"); ICON_MAP.put("金牛座","♉"); ICON_MAP.put("双子座","♊");
        ICON_MAP.put("巨蟹座","♋"); ICON_MAP.put("狮子座","♌"); ICON_MAP.put("处女座","♍");
        ICON_MAP.put("天秤座","♎"); ICON_MAP.put("天蝎座","♏"); ICON_MAP.put("射手座","♐");
        ICON_MAP.put("摩羯座","♑"); ICON_MAP.put("水瓶座","♒"); ICON_MAP.put("双鱼座","♓");
    }

    public J_ConstellationGUI() {
        setTitle("星座运势查询系统");
        setSize(1000, 800);
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setLocationRelativeTo(null);
        setUndecorated(true);

        JPanel mainPanel = new BackgroundPanel();
        mainPanel.setLayout(new BorderLayout(15,15));
        mainPanel.setBorder(new EmptyBorder(20,20,20,20));
        mainPanel.add(createTitleBar(), BorderLayout.NORTH);
        mainPanel.add(createContentPanel(), BorderLayout.CENTER);
        add(mainPanel);

        addWindowDragListener((JPanel)((BorderLayout)mainPanel.getLayout()).getLayoutComponent(BorderLayout.NORTH));

        loadPreferences();
        setupDailySaying();
        setVisible(true);
    }

    // ---------- 背景面板 ----------
    class BackgroundPanel extends JPanel {
        private Image bg;
        BackgroundPanel() {
            setOpaque(false);
            try { File f = new File(BACKGROUND_IMAGE_PATH); if(f.exists()) bg = ImageIO.read(f); } catch(Exception e) {}
        }
        @Override protected void paintComponent(Graphics g) {
            super.paintComponent(g);
            Graphics2D g2 = (Graphics2D)g;
            g2.setRenderingHint(RenderingHints.KEY_RENDERING, RenderingHints.VALUE_RENDER_QUALITY);
            int w = getWidth(), h = getHeight();
            if(bg != null) {
                g2.drawImage(bg,0,0,w,h,this);
                g2.setColor(new Color(0,0,0,80));
                g2.fillRect(0,0,w,h);
            } else {
                GradientPaint gp = new GradientPaint(0,0,new Color(25,25,112),0,h,new Color(75,0,130));
                g2.setPaint(gp);
                g2.fillRect(0,0,w,h);
                g2.setColor(Color.WHITE);
                Random r = new Random();
                for(int i=0;i<80;i++) g2.fillOval(r.nextInt(w), r.nextInt(h), r.nextInt(3)+1, r.nextInt(3)+1);
            }
        }
    }

    private JPanel createTitleBar() {
        JPanel bar = new JPanel(new BorderLayout());
        bar.setOpaque(false);
        bar.setPreferredSize(new Dimension(getWidth(),40));
        JLabel title = new JLabel("星座运势查询系统");
        title.setFont(new Font("微软雅黑",Font.BOLD,18));
        title.setForeground(new Color(255,215,0));
        title.setBorder(new EmptyBorder(5,15,5,5));
        bar.add(title, BorderLayout.WEST);
        JButton close = new JButton("✕");
        close.setFont(new Font("Arial",Font.BOLD,18));
        close.setForeground(Color.WHITE);
        close.setBackground(new Color(200,60,60));
        close.setBorderPainted(false);
        close.setFocusPainted(false);
        close.setPreferredSize(new Dimension(35,35));
        close.addActionListener(e -> System.exit(0));
        JPanel right = new JPanel(new FlowLayout(FlowLayout.RIGHT,0,0));
        right.setOpaque(false);
        right.add(close);
        bar.add(right, BorderLayout.EAST);
        return bar;
    }

    private JPanel createContentPanel() {
        JPanel cp = new JPanel(new GridBagLayout());
        cp.setOpaque(false);
        GridBagConstraints gbc = new GridBagConstraints();
        gbc.insets = new Insets(10,10,10,10);
        gbc.fill = GridBagConstraints.BOTH;

        gbc.gridx=0; gbc.gridy=0; gbc.weightx=0.4; gbc.weighty=1.0;
        cp.add(createInputCard(), gbc);
        gbc.gridx=1; gbc.weightx=0.6;
        JPanel right = new JPanel(new BorderLayout(10,10));
        right.setOpaque(false);
        right.add(createResultCard(), BorderLayout.CENTER);
        right.add(createHistoryPanel(), BorderLayout.SOUTH);
        cp.add(right, gbc);
        return cp;
    }

    private JPanel createInputCard() {
        JPanel card = new JPanel(new GridBagLayout()) {
            @Override protected void paintComponent(Graphics g) {
                Graphics2D g2 = (Graphics2D)g;
                g2.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
                g2.setColor(new Color(255,255,255,230));
                g2.fill(new RoundRectangle2D.Double(0,0,getWidth(),getHeight(),25,25));
            }
        };
        card.setOpaque(false);
        card.setBorder(new EmptyBorder(20,20,20,20));
        GridBagConstraints gbc = new GridBagConstraints();
        gbc.insets = new Insets(10,10,10,10);
        gbc.fill = GridBagConstraints.HORIZONTAL;

        gbc.gridx=0; gbc.gridy=0; gbc.weightx=0.3;
        card.add(createLabel("月份："), gbc);
        gbc.gridx=1; gbc.weightx=0.7;
        monthCombo = new JComboBox<>(new Integer[]{1,2,3,4,5,6,7,8,9,10,11,12});
        monthCombo.setFont(new Font("微软雅黑",Font.PLAIN,14));
        monthCombo.addActionListener(e -> updateDays());
        card.add(monthCombo, gbc);

        gbc.gridx=0; gbc.gridy=1;
        card.add(createLabel("日期："), gbc);
        gbc.gridx=1;
        dayCombo = new JComboBox<>();
        dayCombo.setFont(new Font("微软雅黑",Font.PLAIN,14));
        updateDays();
        card.add(dayCombo, gbc);

        gbc.gridx=0; gbc.gridy=2;
        card.add(createLabel("性别："), gbc);
        gbc.gridx=1;
        JPanel genderPanel = new JPanel(new FlowLayout(FlowLayout.LEFT,15,0));
        genderPanel.setOpaque(false);
        maleRadio = new JRadioButton("男生", true);
        femaleRadio = new JRadioButton("女生");
        Font rf = new Font("微软雅黑",Font.PLAIN,14);
        maleRadio.setFont(rf); femaleRadio.setFont(rf);
        maleRadio.setOpaque(false); femaleRadio.setOpaque(false);
        maleRadio.setForeground(new Color(51,51,102));
        femaleRadio.setForeground(new Color(51,51,102));
        ButtonGroup bg = new ButtonGroup();
        bg.add(maleRadio); bg.add(femaleRadio);
        genderPanel.add(maleRadio); genderPanel.add(femaleRadio);
        card.add(genderPanel, gbc);

        gbc.gridx=0; gbc.gridy=3; gbc.gridwidth=2;
        JPanel btnRow = new JPanel(new FlowLayout(FlowLayout.CENTER,12,5));
        btnRow.setOpaque(false);
        queryBtn = createBtn("运势查询", new Color(138,43,226));
        randomBtn = createBtn("随机星座", new Color(46,139,87));
        resetBtn = createBtn("重置", new Color(100,100,100));
        matchBtn = createBtn("星座配对", new Color(255,105,180));
        queryBtn.addActionListener(e -> query());
        randomBtn.addActionListener(e -> randomConstellation());
        resetBtn.addActionListener(e -> reset());
        matchBtn.addActionListener(e -> match());
        btnRow.add(queryBtn); btnRow.add(randomBtn); btnRow.add(resetBtn); btnRow.add(matchBtn);
        card.add(btnRow, gbc);
        return card;
    }

    private JPanel createResultCard() {
        JPanel card = new JPanel(new BorderLayout(10,10)) {
            @Override protected void paintComponent(Graphics g) {
                Graphics2D g2 = (Graphics2D)g;
                g2.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
                g2.setColor(new Color(255,255,255,210));
                g2.fill(new RoundRectangle2D.Double(0,0,getWidth(),getHeight(),25,25));
            }
        };
        card.setOpaque(false);
        card.setBorder(new EmptyBorder(15,15,15,15));

        JPanel titlePanel = new JPanel(new FlowLayout(FlowLayout.CENTER,10,0));
        titlePanel.setOpaque(false);
        iconLabel = new JLabel("");
        iconLabel.setFont(new Font("Dialog",Font.PLAIN,48));
        iconLabel.setForeground(new Color(255,140,0));
        JLabel resultTitle = new JLabel("运势详情");
        resultTitle.setFont(new Font("微软雅黑",Font.BOLD,20));
        resultTitle.setForeground(new Color(255,140,0));
        titlePanel.add(iconLabel); titlePanel.add(resultTitle);
        card.add(titlePanel, BorderLayout.NORTH);

        resultArea = new JTextArea();
        resultArea.setEditable(false);
        resultArea.setFont(new Font("宋体",Font.PLAIN,14));
        resultArea.setBackground(new Color(255,255,255,200));
        resultArea.setBorder(BorderFactory.createCompoundBorder(new LineBorder(new Color(200,200,200),1), new EmptyBorder(12,12,12,12)));
        resultArea.setOpaque(false);
        JScrollPane sp = new JScrollPane(resultArea);
        sp.setOpaque(false); sp.getViewport().setOpaque(false); sp.setBorder(null);
        card.add(sp, BorderLayout.CENTER);

        JPanel bottom = new JPanel(new BorderLayout());
        bottom.setOpaque(false);
        copyBtn = new JButton("复制运势");
        copyBtn.setFont(new Font("微软雅黑",Font.PLAIN,12));
        copyBtn.setBackground(new Color(70,130,200));
        copyBtn.setForeground(Color.WHITE);
        copyBtn.setFocusPainted(false);
        copyBtn.addActionListener(e -> copy());
        bottom.add(copyBtn, BorderLayout.WEST);
        statusLabel = new JLabel("等待查询");
        statusLabel.setFont(new Font("微软雅黑",Font.ITALIC,12));
        statusLabel.setForeground(new Color(100,100,100));
        bottom.add(statusLabel, BorderLayout.EAST);
        card.add(bottom, BorderLayout.SOUTH);
        return card;
    }

    // 修改后的历史面板：不使用 TitledBorder
    private JPanel createHistoryPanel() {
        JPanel panel = new JPanel(new BorderLayout());
        panel.setOpaque(false);
        panel.setBorder(BorderFactory.createCompoundBorder(
            BorderFactory.createLineBorder(new Color(200,200,200), 1),
            new EmptyBorder(5,5,5,5)
        ));
        JLabel titleLabel = new JLabel("最近查询历史");
        titleLabel.setFont(new Font("微软雅黑", Font.BOLD, 12));
        titleLabel.setForeground(new Color(80,80,120));
        titleLabel.setBorder(new EmptyBorder(0,5,5,5));
        panel.add(titleLabel, BorderLayout.NORTH);
        
        historyModel = new DefaultListModel<>();
        historyList = new JList<>(historyModel);
        historyList.setFont(new Font("微软雅黑", Font.PLAIN, 12));
        historyList.setBackground(new Color(255,255,255,200));
        historyList.setFixedCellHeight(28);
        historyList.addMouseListener(new MouseAdapter() {
            public void mouseClicked(MouseEvent e) {
                if(e.getClickCount()==2){
                    int idx = historyList.getSelectedIndex();
                    if(idx>=0 && idx<queryHistory.size()){
                        String[] data = queryHistory.get(idx);
                        if(data!=null && data.length>=2) simulateQuery(data[0], data[1]);
                    }
                }
            }
        });
        JScrollPane sp = new JScrollPane(historyList);
        sp.setPreferredSize(new Dimension(200,120));
        sp.setOpaque(false);
        sp.getViewport().setOpaque(false);
        panel.add(sp, BorderLayout.CENTER);
        return panel;
    }

    private JLabel createLabel(String t) {
        JLabel l = new JLabel(t);
        l.setFont(new Font("微软雅黑",Font.BOLD,14));
        l.setForeground(new Color(51,51,102));
        return l;
    }

    private JButton createBtn(String t, Color c) {
        JButton b = new JButton(t);
        b.setFont(new Font("微软雅黑",Font.BOLD,14));
        b.setForeground(Color.WHITE);
        b.setBackground(c);
        b.setBorderPainted(false);
        b.setFocusPainted(false);
        b.setOpaque(true);
        b.setCursor(new Cursor(Cursor.HAND_CURSOR));
        b.addMouseListener(new MouseAdapter() {
            public void mouseEntered(MouseEvent e) { b.setBackground(c.darker()); }
            public void mouseExited(MouseEvent e) { b.setBackground(c); }
        });
        return b;
    }

    private void addWindowDragListener(JPanel bar) {
        final Point[] offset = {null};
        bar.addMouseListener(new MouseAdapter() {
            public void mousePressed(MouseEvent e) { offset[0] = e.getPoint(); }
        });
        bar.addMouseMotionListener(new MouseMotionAdapter() {
            public void mouseDragged(MouseEvent e) {
                Point p = getLocation();
                setLocation(p.x + e.getX() - offset[0].x, p.y + e.getY() - offset[0].y);
            }
        });
    }

    private void updateDays() {
        int month = (int)monthCombo.getSelectedItem();
        int max = LocalDate.of(2024, month, 1).lengthOfMonth();
        dayCombo.removeAllItems();
        for(int i=1;i<=max;i++) dayCombo.addItem(i);
    }

    private void loadPreferences() {
        maleRadio.setSelected(prefs.getBoolean("genderMale", true));
        femaleRadio.setSelected(!maleRadio.isSelected());
        int x = prefs.getInt("windowX", -1), y = prefs.getInt("windowY", -1);
        if(x!=-1 && y!=-1) setLocation(x,y);
    }
    private void savePreferences() {
        prefs.putBoolean("genderMale", maleRadio.isSelected());
        prefs.putInt("windowX", getX()); prefs.putInt("windowY", getY());
    }

    private void setupDailySaying() {
        String[] sayings = {"星星会指引你前行的方向","月光之下，皆有希望","保持热爱，奔赴山海","你的星座正在为你加油","今天也是幸运的一天"};
        statusLabel.setText("💬 " + sayings[new Random().nextInt(sayings.length)]);
    }

    private void startLoading() {
        loadingDotCount = 0;
        if(loadingTimer!=null) loadingTimer.stop();
        loadingTimer = new javax.swing.Timer(300, e->{
            loadingDotCount = (loadingDotCount%3)+1;
            String dots = "";
            for(int i=0;i<loadingDotCount;i++) dots += ".";
            statusLabel.setText("占星中" + dots);
        });
        loadingTimer.start();
        queryBtn.setEnabled(false); randomBtn.setEnabled(false); copyBtn.setEnabled(false); matchBtn.setEnabled(false);
        resultArea.setText("劳达正在连接星辰之力，请稍候...");
    }
    private void stopLoading() {
        if(loadingTimer!=null) loadingTimer.stop();
        queryBtn.setEnabled(true); randomBtn.setEnabled(true); copyBtn.setEnabled(true); matchBtn.setEnabled(true);
        setupDailySaying();
    }

    private void randomConstellation() {
        Random r = new Random();
        String[] c = CONSTELLATIONS[r.nextInt(CONSTELLATIONS.length)];
        int month = Integer.parseInt(c[1]), day = Integer.parseInt(c[2]);
        monthCombo.setSelectedItem(month);
        updateDays();
        dayCombo.setSelectedItem(day);
        query();
    }

    private void query() {
        int month = (int)monthCombo.getSelectedItem();
        int day = (int)dayCombo.getSelectedItem();
        String name = findConstellation(month, day);
        if(name == null) {
            resultArea.setText("未找到对应星座");
            return;
        }
        String gender = maleRadio.isSelected() ? "男" : "女";
        startLoading();
        new SwingWorker<String,Void>(){
            @Override protected String doInBackground() throws Exception {
                Thread.sleep(1200);
                return generateFortune(name, gender);
            }
            @Override protected void done() {
                try {
                    String fortune = get();
                    resultArea.setText(fortune);
                    iconLabel.setText(ICON_MAP.getOrDefault(name,"♈"));
                    String brief = name + " · " + gender + " · " + (fortune.length()>30?fortune.substring(0,30)+"...":fortune);
                    queryHistory.add(0, new String[]{name, gender, brief});
                    historyModel.insertElementAt(brief, 0);
                    while(queryHistory.size()>10) queryHistory.remove(queryHistory.size()-1);
                    while(historyModel.getSize()>10) historyModel.removeElementAt(historyModel.getSize()-1);
                } catch(Exception e) { resultArea.setText("获取失败："+e.getMessage()); }
                finally { stopLoading(); savePreferences(); }
            }
        }.execute();
    }

    private void simulateQuery(String name, String gender) {
        startLoading();
        new SwingWorker<String,Void>(){
            @Override protected String doInBackground() throws Exception {
                Thread.sleep(800);
                return generateFortune(name, gender);
            }
            @Override protected void done() {
                try { resultArea.setText(get()); iconLabel.setText(ICON_MAP.getOrDefault(name,"♈")); }
                catch(Exception e) { resultArea.setText("重查失败"); }
                finally { stopLoading(); }
            }
        }.execute();
    }

    private String generateFortune(String name, String gender) {
        String[] loves = {"桃花运旺盛","注意沟通","适合表白","感情升温"};
        String[] careers = {"事业上升期","平稳发展","重大机遇","合作顺利"};
        String[] healths = {"精力充沛","注意饮食","保证睡眠","心态平和"};
        String[] wealths = {"偏财不错","保守理财","投资机遇","理性消费"};
        String[] nums = {"7","3","9","5","1","8"}, colors = {"金色","蓝色","红色","绿色","紫色","橙色"};
        Random r = new Random(name.hashCode()+gender.hashCode()+System.currentTimeMillis());
        String love = loves[r.nextInt(loves.length)];
        String career = careers[r.nextInt(careers.length)];
        String health = healths[r.nextInt(healths.length)];
        String wealth = wealths[r.nextInt(wealths.length)];
        String num = nums[r.nextInt(nums.length)], color = colors[r.nextInt(colors.length)];
        String advice = gender.equals("男")?"展现你的担当与魅力":"发挥你的细腻与智慧";
        return String.format(
            " %s · %s \n\n【爱情运势】%s\n【事业学业】%s\n【健康运势】%s\n【财富运势】%s\n【幸运数字】%s\n【幸运颜色】%s\n\n星语：%s，今天会是充满希望的一天",
            name, gender.equals("男")?"男生":"女生", love, career, health, wealth, num, color, advice
        );
    }

    private String findConstellation(int month, int day) {
        for(String[] c : CONSTELLATIONS) {
            int sm = Integer.parseInt(c[1]), sd = Integer.parseInt(c[2]);
            int em = Integer.parseInt(c[3]), ed = Integer.parseInt(c[4]);
            if(sm == em) { if(month==sm && day>=sd && day<=ed) return c[0]; }
            else { if(month==sm && day>=sd) return c[0]; if(month==em && day<=ed) return c[0]; }
        }
        return null;
    }

    private void reset() {
        monthCombo.setSelectedIndex(0);
        updateDays();
        dayCombo.setSelectedIndex(0);
        maleRadio.setSelected(true);
        resultArea.setText("");
        iconLabel.setText("");
        statusLabel.setText("已重置");
    }

    private void copy() {
        String txt = resultArea.getText();
        if(txt.isEmpty()) { JOptionPane.showMessageDialog(this, "没有可复制的内容"); return; }
        Toolkit.getDefaultToolkit().getSystemClipboard().setContents(new StringSelection(txt), null);
        statusLabel.setText("已复制到剪贴板");
        javax.swing.Timer t = new javax.swing.Timer(2000, e->setupDailySaying());
        t.setRepeats(false); t.start();
    }

    private void match() {
        String[] names = new String[CONSTELLATIONS.length];
        for(int i=0;i<CONSTELLATIONS.length;i++) names[i] = CONSTELLATIONS[i][0];
        String selected = (String)JOptionPane.showInputDialog(this,"选择您的星座：","星座配对测试",JOptionPane.PLAIN_MESSAGE,null,names,names[0]);
        if(selected != null) {
            String current = findConstellation((int)monthCombo.getSelectedItem(), (int)dayCombo.getSelectedItem());
            if(current == null) { JOptionPane.showMessageDialog(this,"请先输入您的出生日期。"); return; }
            int percent = new Random(current.hashCode()+selected.hashCode()).nextInt(41)+60;
            String msg = String.format("%s 与 %s 的配对指数：%d%% \n%s", current, selected, percent,
                percent>80?"天作之合，非常默契！":(percent>70?"相互吸引，还需磨合。":"有缘无分，做朋友更好。"));
            JOptionPane.showMessageDialog(this, msg, "星座配对结果", JOptionPane.INFORMATION_MESSAGE);
        }
    }

    public static void main(String[] args) {
        SwingUtilities.invokeLater(()->{
            try { UIManager.setLookAndFeel(UIManager.getSystemLookAndFeelClassName()); } catch(Exception e) {}
            new J_ConstellationGUI();
        });
    }
}