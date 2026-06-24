import java.awt.*;
import java.util.ArrayList;
import javax.swing.*;
import javax.swing.border.EmptyBorder;

class Task {
    private String name;
    private String deadline;
    private int priority;
    private String status;

    public Task(String name, String deadline, int priority) {
        this.name = name;
        this.deadline = deadline;
        this.priority = priority;
        this.status = "Incomplete";
    }

    public String getName() { return name; }
    public void setName(String name) { this.name = name; }
    public String getDeadline() { return deadline; }
    public void setDeadline(String deadline) { this.deadline = deadline; }
    public int getPriority() { return priority; }
    public void setPriority(int priority) { this.priority = priority; }
    public String getStatus() { return status; }
    public void setStatus(String status) { this.status = status; }
}

public class TaskManagerGUI extends JFrame {
    private static ArrayList<Task> tasks = new ArrayList<>();
    private JTextArea taskDisplayArea;
    private ArrayList<Task> sortedTasks;

    // 主题配色
    private Color mainBg = new Color(245, 248, 255);
    private Color panelBg = new Color(200, 220, 255);
    private Color textColor = new Color(30, 30, 50);
    private Color buttonTextColor = Color.WHITE;

    private int completedCount = 0;
    private int totalCompletedEver = 0;

    public TaskManagerGUI() {
        setTitle("📚 Smart Study Task Manager");
        setSize(780, 550);
        // 最小窗口限制
        setMinimumSize(new Dimension(500, 380));
        setDefaultCloseOperation(EXIT_ON_CLOSE);
        setLocationRelativeTo(null);
        setLayout(new BorderLayout(5, 5));
        getContentPane().setBackground(mainBg);

        // ========== 顶部按钮区域：使用滚动面板，缩小窗口也能完整滑动显示所有按钮 ==========
        JPanel buttonPanel = new JPanel();
        buttonPanel.setLayout(new FlowLayout(FlowLayout.LEFT, 8, 10));
        buttonPanel.setBackground(panelBg);
        buttonPanel.setBorder(new EmptyBorder(8, 8, 8, 8));

        JButton addBtn = createStyledButton("Add Task", new Color(76, 175, 80));
        JButton modifyBtn = createStyledButton("Modify Task", new Color(33, 150, 243));
        JButton deleteBtn = createStyledButton("Delete Task", new Color(244, 67, 54));
        JButton finishBtn = createStyledButton("Switch Status", new Color(255, 152, 0));
        JButton statBtn = createStyledButton("Data Stats", new Color(156, 39, 176));
        JButton pomoBtn = createStyledButton("Start Pomodoro", new Color(233, 30, 99));
        JButton themeBtn = createStyledButton("Switch Theme", new Color(100, 100, 180));
        JButton clearBtn = createStyledButton("Clear All", new Color(80, 80, 80));
        JButton exitBtn = createStyledButton("Exit", new Color(60, 60, 60));

        buttonPanel.add(addBtn);
        buttonPanel.add(modifyBtn);
        buttonPanel.add(deleteBtn);
        buttonPanel.add(finishBtn);
        buttonPanel.add(statBtn);
        buttonPanel.add(pomoBtn);
        buttonPanel.add(themeBtn);
        buttonPanel.add(clearBtn);
        buttonPanel.add(exitBtn);

        // 给顶部按钮面板套滚动层，窗口变小时可左右滑动查看全部按钮
        JScrollPane topScroll = new JScrollPane(buttonPanel);
        topScroll.setHorizontalScrollBarPolicy(JScrollPane.HORIZONTAL_SCROLLBAR_AS_NEEDED);
        topScroll.setVerticalScrollBarPolicy(JScrollPane.VERTICAL_SCROLLBAR_NEVER);
        topScroll.setBorder(null);

        // 中间任务展示区域
        taskDisplayArea = new JTextArea();
        taskDisplayArea.setEditable(false);
        taskDisplayArea.setFont(new Font("Consolas", Font.PLAIN, 14));
        taskDisplayArea.setBackground(Color.WHITE);
        taskDisplayArea.setForeground(textColor);
        taskDisplayArea.setBorder(new EmptyBorder(15, 15, 15, 15));
        taskDisplayArea.setLineWrap(true);
        taskDisplayArea.setWrapStyleWord(true);
        JScrollPane scrollPane = new JScrollPane(taskDisplayArea);
        scrollPane.setBorder(BorderFactory.createLineBorder(new Color(180, 190, 220), 3));
        scrollPane.setBackground(mainBg);

        // 布局：只保留 顶部滚动按钮栏 + 中间内容区，删除底部面板
        add(topScroll, BorderLayout.NORTH);
        add(scrollPane, BorderLayout.CENTER);

        // 绑定原有事件
        addBtn.addActionListener(e -> addTask());
        modifyBtn.addActionListener(e -> modifyTask());
        deleteBtn.addActionListener(e -> deleteTask());
        finishBtn.addActionListener(e -> switchTaskStatus());
        statBtn.addActionListener(e -> showTaskStatistics());
        pomoBtn.addActionListener(e -> startPomodoro());
        themeBtn.addActionListener(e -> switchTheme());
        clearBtn.addActionListener(e -> clearAllTasks());
        exitBtn.addActionListener(e -> {
            int confirm = JOptionPane.showConfirmDialog(
                    this,
                    "Confirm exit? Unsaved data will be lost!",
                    "Exit Reminder",
                    JOptionPane.YES_NO_OPTION
            );
            if (confirm == JOptionPane.YES_OPTION) {
                System.exit(0);
            }
        });

        viewTasks();
    }

    // 按钮样式 + 悬浮高亮
    private JButton createStyledButton(String text, Color bgColor) {
        JButton btn = new JButton(text);
        btn.setPreferredSize(new Dimension(105, 34));
        btn.setFont(new Font("Segoe UI", Font.BOLD, 11));
        btn.setBackground(bgColor);
        btn.setForeground(buttonTextColor);
        btn.setBorder(BorderFactory.createLineBorder(Color.WHITE, 2));
        btn.setFocusPainted(false);
        btn.addMouseListener(new java.awt.event.MouseAdapter() {
            @Override
            public void mouseEntered(java.awt.event.MouseEvent e) {
                btn.setBackground(bgColor.brighter());
            }

            @Override
            public void mouseExited(java.awt.event.MouseEvent e) {
                btn.setBackground(bgColor);
            }
        });
        return btn;
    }

    // 截止日期排序
    private ArrayList<Task> sortTasks(ArrayList<Task> taskList) {
        ArrayList<Task> sortedList = new ArrayList<>(taskList);
        for (int i = 0; i < sortedList.size(); i++) {
            for (int j = i + 1; j < sortedList.size(); j++) {
                if (sortedList.get(i).getDeadline().compareTo(sortedList.get(j).getDeadline()) > 0) {
                    Task temp = sortedList.get(i);
                    sortedList.set(i, sortedList.get(j));
                    sortedList.set(j, temp);
                }
            }
        }
        return sortedList;
    }

    // 刷新任务列表
    private void viewTasks() {
        if (tasks.isEmpty()) {
            taskDisplayArea.setText("===== 📋 Smart Task Manager =====\n\n" +
                    "No tasks have been created yet!\n" +
                    "Click [Add Task] to start your plan ✨");
            sortedTasks = new ArrayList<>();
            return;
        }
        sortedTasks = sortTasks(tasks);
        completedCount = 0;
        StringBuilder sb = new StringBuilder("===== 📋 Smart Task Manager =====\n\n");
        int index = 1;
        for (Task task : sortedTasks) {
            String prioText = switch (task.getPriority()) {
                case 1 -> "🔴 Highest Priority";
                case 2 -> "🟡 Medium Priority";
                default -> "🟢 Normal Priority";
            };
            String statusTip = task.getStatus().equals("Completed") ? "✅ Completed" : "⏳ In Progress";
            if (task.getStatus().equals("Completed")) completedCount++;
            sb.append(index).append(". ").append(statusTip).append(" | ").append(task.getName()).append("\n")
                    .append("   Deadline: ").append(task.getDeadline()).append(" | ").append(prioText).append("\n\n");
            index++;
        }
        taskDisplayArea.setText(sb.toString());
    }

    private DefaultListModel<String> getYearModel() {
        DefaultListModel<String> model = new DefaultListModel<>();
        for (int y = 2025; y <= 2035; y++) model.addElement(y + "");
        return model;
    }

    private DefaultListModel<String> getMonthModel() {
        DefaultListModel<String> model = new DefaultListModel<>();
        for (int m = 1; m <= 12; m++) model.addElement(String.format("%02d", m));
        return model;
    }

    private DefaultListModel<String> getDayModel() {
        DefaultListModel<String> model = new DefaultListModel<>();
        for (int d = 1; d <= 31; d++) model.addElement(String.format("%02d", d));
        return model;
    }

    // 新增任务
    private void addTask() {
        JPanel inputPanel = new JPanel();
        inputPanel.setLayout(new GridLayout(3, 2, 10, 10));
        inputPanel.setBorder(new EmptyBorder(10, 10, 10, 10));
        inputPanel.setBackground(mainBg);

        JTextField nameField = new JTextField();
        JList<String> yearList = new JList<>(getYearModel());
        JList<String> monthList = new JList<>(getMonthModel());
        JList<String> dayList = new JList<>(getDayModel());

        yearList.setSelectedValue("2026", true);
        monthList.setSelectedValue("05", true);
        dayList.setSelectedValue("21", true);
        yearList.setVisibleRowCount(5);
        monthList.setVisibleRowCount(5);
        dayList.setVisibleRowCount(5);

        JScrollPane yearScroll = new JScrollPane(yearList);
        JScrollPane monthScroll = new JScrollPane(monthList);
        JScrollPane dayScroll = new JScrollPane(dayList);
        yearScroll.setPreferredSize(new Dimension(60, 100));
        monthScroll.setPreferredSize(new Dimension(40, 100));
        dayScroll.setPreferredSize(new Dimension(40, 100));

        JPanel datePanel = new JPanel();
        datePanel.add(yearScroll);
        datePanel.add(new JLabel("-"));
        datePanel.add(monthScroll);
        datePanel.add(new JLabel("-"));
        datePanel.add(dayScroll);
        datePanel.setBackground(mainBg);

        JComboBox<String> priorityCombo = new JComboBox<>(new String[]{"1 (Highest)", "2 (Medium)", "3 (Regular)"});

        inputPanel.add(new JLabel("📝 Task Name:"));
        inputPanel.add(nameField);
        inputPanel.add(new JLabel("📅 Deadline:"));
        inputPanel.add(datePanel);
        inputPanel.add(new JLabel("⭐ Priority Level:"));
        inputPanel.add(priorityCombo);

        int result = JOptionPane.showConfirmDialog(
                this, inputPanel, "➕ Create New Task",
                JOptionPane.OK_CANCEL_OPTION, JOptionPane.PLAIN_MESSAGE
        );

        if (result == JOptionPane.OK_OPTION) {
            String name = nameField.getText().trim();
            if (name.isEmpty()) {
                JOptionPane.showMessageDialog(this, "Task name cannot be empty!", "Input Error", JOptionPane.ERROR_MESSAGE);
                return;
            }
            String deadline = yearList.getSelectedValue() + "-" + monthList.getSelectedValue() + "-" + dayList.getSelectedValue();
            int priority = priorityCombo.getSelectedIndex() + 1;
            tasks.add(new Task(name, deadline, priority));
            JOptionPane.showMessageDialog(this, "Task created successfully!", "Success", JOptionPane.INFORMATION_MESSAGE);
            viewTasks();
        }
    }

    // 修改任务
    private void modifyTask() {
        if (tasks.isEmpty()) {
            JOptionPane.showMessageDialog(this, "No available tasks!", "Tip", JOptionPane.INFORMATION_MESSAGE);
            return;
        }
        if (sortedTasks == null) sortedTasks = sortTasks(tasks);
        String[] taskOptions = new String[sortedTasks.size()];
        for (int i = 0; i < sortedTasks.size(); i++) {
            Task t = sortedTasks.get(i);
            taskOptions[i] = (i + 1) + ". " + t.getName() + " | " + t.getDeadline();
        }

        String selected = (String) JOptionPane.showInputDialog(
                this, "Choose task to edit:", "Edit Task",
                JOptionPane.QUESTION_MESSAGE, null, taskOptions, taskOptions[0]
        );
        if (selected == null) return;

        int displayIndex = Integer.parseInt(selected.substring(0, selected.indexOf("."))) - 1;
        Task oldTask = sortedTasks.get(displayIndex);

        JPanel panel = new JPanel(new GridLayout(3, 2, 10, 10));
        panel.setBorder(new EmptyBorder(10, 10, 10, 10));
        panel.setBackground(mainBg);

        JTextField nameField = new JTextField(oldTask.getName());
        String[] dateParts = oldTask.getDeadline().split("-");
        String origYear = dateParts[0], origMonth = dateParts[1], origDay = dateParts[2];

        JList<String> yearList = new JList<>(getYearModel());
        JList<String> monthList = new JList<>(getMonthModel());
        JList<String> dayList = new JList<>(getDayModel());
        yearList.setSelectedValue(origYear, true);
        monthList.setSelectedValue(origMonth, true);
        dayList.setSelectedValue(origDay, true);
        yearList.setVisibleRowCount(5);
        monthList.setVisibleRowCount(5);
        dayList.setVisibleRowCount(5);

        JScrollPane yearScroll = new JScrollPane(yearList);
        JScrollPane monthScroll = new JScrollPane(monthList);
        JScrollPane dayScroll = new JScrollPane(dayList);
        yearScroll.setPreferredSize(new Dimension(60, 100));
        monthScroll.setPreferredSize(new Dimension(40, 100));
        dayScroll.setPreferredSize(new Dimension(40, 100));

        JPanel datePanel = new JPanel();
        datePanel.add(yearScroll);
        datePanel.add(new JLabel("-"));
        datePanel.add(monthScroll);
        datePanel.add(new JLabel("-"));
        datePanel.add(dayScroll);
        datePanel.setBackground(mainBg);

        JComboBox<String> priorityCombo = new JComboBox<>(new String[]{"1 (Highest)", "2 (Medium)", "3 (Regular)"});
        priorityCombo.setSelectedIndex(oldTask.getPriority() - 1);

        panel.add(new JLabel("New Task Name:"));
        panel.add(nameField);
        panel.add(new JLabel("New Deadline:"));
        panel.add(datePanel);
        panel.add(new JLabel("New Priority:"));
        panel.add(priorityCombo);

        int res = JOptionPane.showConfirmDialog(this, panel, "✏️ Modify Task", JOptionPane.OK_CANCEL_OPTION);
        if (res == JOptionPane.OK_OPTION) {
            String newName = nameField.getText().trim();
            if (newName.isEmpty()) {
                JOptionPane.showMessageDialog(this, "Name cannot be empty!", "Error", JOptionPane.ERROR_MESSAGE);
                return;
            }
            String newDeadline = yearList.getSelectedValue() + "-" + monthList.getSelectedValue() + "-" + dayList.getSelectedValue();
            int newPriority = priorityCombo.getSelectedIndex() + 1;
            tasks.remove(oldTask);
            Task newTask = new Task(newName, newDeadline, newPriority);
            newTask.setStatus(oldTask.getStatus());
            tasks.add(newTask);
            JOptionPane.showMessageDialog(this, "Task info updated!", "Success", JOptionPane.INFORMATION_MESSAGE);
            viewTasks();
        }
    }

    // 删除任务
    private void deleteTask() {
        if (tasks.isEmpty()) {
            JOptionPane.showMessageDialog(this, "No tasks to delete!", "Tip", JOptionPane.INFORMATION_MESSAGE);
            return;
        }
        if (sortedTasks == null) sortedTasks = sortTasks(tasks);
        String[] taskOptions = new String[sortedTasks.size()];
        for (int i = 0; i < sortedTasks.size(); i++) {
            Task t = sortedTasks.get(i);
            taskOptions[i] = (i + 1) + ". " + t.getName() + " | " + t.getDeadline();
        }

        String selectedTask = (String) JOptionPane.showInputDialog(
                this, "Select task to delete:", "Delete Task",
                JOptionPane.QUESTION_MESSAGE, null, taskOptions, taskOptions[0]
        );
        if (selectedTask != null) {
            int displayIndex = Integer.parseInt(selectedTask.substring(0, selectedTask.indexOf("."))) - 1;
            Task task = sortedTasks.get(displayIndex);
            tasks.remove(task);
            JOptionPane.showMessageDialog(this, "Task deleted successfully!", "Done", JOptionPane.INFORMATION_MESSAGE);
            viewTasks();
        }
    }

    // 切换任务状态
    private void switchTaskStatus() {
        if (tasks.isEmpty()) {
            JOptionPane.showMessageDialog(this, "No tasks available!", "Tip", JOptionPane.WARNING_MESSAGE);
            return;
        }
        if (sortedTasks == null) sortedTasks = sortTasks(tasks);
        String[] taskArr = new String[sortedTasks.size()];
        for (int i = 0; i < sortedTasks.size(); i++) {
            taskArr[i] = (i + 1) + ". " + sortedTasks.get(i).getName();
        }

        String choose = (String) JOptionPane.showInputDialog(this,
        "Select task to change status", "Status Switch",
        JOptionPane.QUESTION_MESSAGE, null, taskArr, taskArr[0]);
        if (choose == null) return;

        int idx = Integer.parseInt(choose.substring(0, choose.indexOf("."))) - 1;
        Task target = sortedTasks.get(idx);
        if (target.getStatus().equals("Incomplete")) {
            target.setStatus("Completed");
            totalCompletedEver++;
            JOptionPane.showMessageDialog(this, "Marked as Completed! ✅\n" + checkAchievement(), "Great Job!", JOptionPane.INFORMATION_MESSAGE);
        } else {
            target.setStatus("Incomplete");
            JOptionPane.showMessageDialog(this, "Marked as Incomplete! ⏳");
        }
        viewTasks();
    }

    // 成就系统
    private String checkAchievement() {
        if (totalCompletedEver == 1) return "🏆 Achievement Unlocked: First Task Done!";
        if (totalCompletedEver == 5) return "🏆 Achievement Unlocked: Task Novice (5 tasks done)!";
        if (totalCompletedEver == 10) return "🏆 Achievement Unlocked: Task Master (10 tasks done)!";
        if (totalCompletedEver >= 20) return "🏆 Achievement Unlocked: Task Legend! You're on fire!";
        return "";
    }

    // 数据统计
    private void showTaskStatistics() {
        int total = tasks.size();
        int finish = 0;
        int unFinish = 0;
        int highPrio = 0;
        for (Task t : tasks) {
            if (t.getStatus().equals("Completed")) finish++;
            else unFinish++;
            if (t.getPriority() == 1) highPrio++;
        }
        double finishRate = total == 0 ? 0 : (double) finish / total * 100;
        StringBuilder bar = new StringBuilder("Completion Progress: [");
        int barLength = 20;
        int filled = (int) (finishRate / 100 * barLength);
        for (int i = 0; i < barLength; i++) {
            if (i < filled) bar.append("█");
            else bar.append("░");
        }
        bar.append("] ").append(String.format("%.1f%%", finishRate));
        String info = "========== TASK STATISTICS ==========\n"
                + "Total Tasks: " + total + "\n"
                + "Completed Tasks: " + finish + "\n"
                + "Unfinished Tasks: " + unFinish + "\n"
                + "Highest Priority Tasks: " + highPrio + "\n\n"
                + bar.toString() + "\n"
                + "====================================";
        JOptionPane.showMessageDialog(this, info, "Data Dashboard", JOptionPane.INFORMATION_MESSAGE);
    }

    // 一键清空
    private void clearAllTasks() {
        if (tasks.isEmpty()) {
            JOptionPane.showMessageDialog(this, "Task list is already empty!");
            return;
        }
        int sure = JOptionPane.showConfirmDialog(this,
                "Are you sure to delete ALL tasks?\nThis cannot be undone!",
                "Warning Clear All", JOptionPane.YES_NO_OPTION);
        if (sure == JOptionPane.YES_OPTION) {
            tasks.clear();
            JOptionPane.showMessageDialog(this, "All tasks cleared!");
            viewTasks();
        }
    }

    // 番茄钟
    private void startPomodoro() {
        if (tasks.isEmpty()) {
            JOptionPane.showMessageDialog(this, "Add a task first to start focus mode!", "Tip", JOptionPane.INFORMATION_MESSAGE);
            return;
        }
        JOptionPane.showMessageDialog(this, "🍅 Pomodoro started!\nFocus for 25 minutes, then take a 5-minute break!", "Focus Mode", JOptionPane.INFORMATION_MESSAGE);
        new Thread(() -> {
            try {
                Thread.sleep(10000);
                SwingUtilities.invokeLater(() -> JOptionPane.showMessageDialog(this, "🍅 Time's up! Take a 5-minute break!", "Break Time", JOptionPane.INFORMATION_MESSAGE));
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
        }).start();
    }

    // 主题切换
    private void switchTheme() {
        Object[] options = {"Light Mode", "Dark Mode", "Forest Mode"};
        int choice = JOptionPane.showOptionDialog(this,
                "Choose your theme:", "Theme Switch",
                JOptionPane.DEFAULT_OPTION, JOptionPane.QUESTION_MESSAGE, null, options, options[0]);
        switch (choice) {
            case 0:
                mainBg = new Color(245, 248, 255);
                panelBg = new Color(200, 220, 255);
                textColor = new Color(30, 30, 50);
                break;
            case 1:
                mainBg = new Color(40, 40, 55);
                panelBg = new Color(60, 60, 80);
                textColor = new Color(230, 230, 255);
                break;
            case 2:
                mainBg = new Color(230, 245, 230);
                panelBg = new Color(180, 220, 180);
                textColor = new Color(20, 50, 20);
                break;
        }
        getContentPane().setBackground(mainBg);
        ((JPanel) getContentPane().getComponent(0)).setBackground(panelBg);
        taskDisplayArea.setForeground(textColor);
        repaint();
        JOptionPane.showMessageDialog(this, "Theme updated! ✨");
    }

    public static void main(String[] args) {
        try {
            UIManager.setLookAndFeel(UIManager.getSystemLookAndFeelClassName());
        } catch (Exception e) {
            e.printStackTrace();
        }
        SwingUtilities.invokeLater(() -> {
            TaskManagerGUI gui = new TaskManagerGUI();
            gui.setVisible(true);
        });
    }
}