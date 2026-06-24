package TaskList;

import java.awt.BorderLayout;
import java.awt.CardLayout;
import java.awt.Color;
import java.awt.Component;
import java.awt.Dimension;
import java.awt.event.MouseAdapter;
import java.awt.event.MouseEvent;
import java.text.ParseException;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.logging.Level;
import java.util.logging.Logger;
import javax.swing.*;
import javax.swing.table.DefaultTableCellRenderer;
import javax.swing.table.DefaultTableModel;
import javax.swing.table.TableCellRenderer;
import javax.swing.table.TableColumnModel;

public class GUI {

	private static final Logger logger = Logger.getLogger(GUI.class.getName());

    private final Service service;
	private JFrame frame;
	private JPanel container;
	CardLayout layout;

	private JTable defaultTable;
	private DefaultTableModel defaultModel;
	private JTable completedTable;
	private DefaultTableModel completedModel;

    public GUI(Service service){
		this.service = service;
		initUI();
    }

	private void initUI(){
		frame = new JFrame("Task List");
		frame.setMinimumSize(new Dimension(300, 200));
		frame.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);

		layout = new CardLayout();
		container = new JPanel(layout);

		JPanel defaultTaskPage = createDefaultTaskPage();
		JPanel completedTaskPage = createCompletedTaskPage();

		container.add(defaultTaskPage, "defaultTask");
		container.add(completedTaskPage, "completedTask");
		
		frame.add(container);
		frame.pack();
	}

	public void show(){
		frame.setLocationRelativeTo(null);
		frame.setVisible(true);
	}

	public JPanel createDefaultTaskPage(){
		JPanel panel = new JPanel(new BorderLayout());
		panel.setPreferredSize(new Dimension(400, 250));

		JButton moveBtn = new JButton("Show completed tasks");
		JButton addBtn = new JButton("Add Task");

		initDefaultTable();
		refreshDefaultTable();

		JScrollPane scroll = new JScrollPane(
			defaultTable,
			JScrollPane.VERTICAL_SCROLLBAR_AS_NEEDED,
			JScrollPane.HORIZONTAL_SCROLLBAR_NEVER
		);

		JPanel buttonPanel = new JPanel();
		buttonPanel.add(moveBtn);
		buttonPanel.add(addBtn);

		moveBtn.addActionListener(e -> {
			layout.show(container, "completedTask");
			frame.setTitle("Completed Task List");
		});

		addBtn.addActionListener(e -> {
			showTaskDialog(null);
		});
		
		panel.add(scroll, BorderLayout.CENTER);
		panel.add(buttonPanel, BorderLayout.SOUTH);

		return panel;
	}

	public JPanel createCompletedTaskPage(){
		JPanel panel = new JPanel(new BorderLayout());
		panel.setPreferredSize(new Dimension(400, 250));

		initCompletedTable();
		refreshCompletedTable();

		JScrollPane scroll = new JScrollPane(
			completedTable,
			JScrollPane.VERTICAL_SCROLLBAR_AS_NEEDED,
			JScrollPane.HORIZONTAL_SCROLLBAR_NEVER
		);

		JButton backBtn = new JButton("Back");

		backBtn.addActionListener(e -> {
			layout.show(container, "defaultTask");
			frame.setTitle("Task List");
		});

		panel.add(scroll, BorderLayout.CENTER);
		panel.add(backBtn, BorderLayout.SOUTH);

		return panel;
	}

	public void showTaskDialog(Task task){
		String title = "Add Task";
		String taskContent = "";
		String taskDueDate = "";
		String taskNotes = "";

		if (task != null){
			title = "Edit Task";
			taskContent = task.getContent();
			taskDueDate = task.getDueDate();
			taskNotes = task.getNotes();
		}

		JDialog dialog = new JDialog(frame, title, true);

		dialog.setMinimumSize(new Dimension(300, 200));
		dialog.setLocationRelativeTo(frame);

		Dimension fixedHeight = new Dimension(Integer.MAX_VALUE, 30);

		JPanel panel = new JPanel();
		panel.setLayout(new BoxLayout(panel, BoxLayout.Y_AXIS));

		JTextField taskTextField = new JTextField(taskContent);
		taskTextField.setMaximumSize(fixedHeight);

		JPanel taskPanel = new JPanel();
		taskPanel.setLayout(new BoxLayout(taskPanel, BoxLayout.X_AXIS));

		JLabel taskLabel = new JLabel("Task:");
		taskLabel.setPreferredSize(new Dimension(60, 30));

		taskPanel.add(taskLabel);
		taskPanel.add(Box.createHorizontalStrut(30));
		taskPanel.add(taskTextField);

		JSpinner dateSpinner = new JSpinner(new SpinnerDateModel());
		dateSpinner.setEditor(new JSpinner.DateEditor(dateSpinner, "yyyy-MM-dd"));
		dateSpinner.setMaximumSize(fixedHeight);
		if (task != null){
			try {
				Date date = new SimpleDateFormat("yyyy-MM-dd")
						.parse(taskDueDate);

				dateSpinner.setValue(date);

			} catch (ParseException e) {
				logger.log(Level.SEVERE, "Something went wrong: ", e);
			}
		}

		JPanel datePanel = new JPanel();
		datePanel.setLayout(new BoxLayout(datePanel, BoxLayout.X_AXIS));

		datePanel.add(new JLabel("Due Date:"));
		datePanel.add(Box.createHorizontalStrut(30));
		datePanel.add(dateSpinner);

		JTextArea notesTextArea = new JTextArea(taskNotes, 5, 20);
		notesTextArea.setLineWrap(true);
		notesTextArea.setWrapStyleWord(true);

		JScrollPane notesScrollPane = new JScrollPane(
			notesTextArea,
			JScrollPane.VERTICAL_SCROLLBAR_AS_NEEDED,
			JScrollPane.HORIZONTAL_SCROLLBAR_NEVER
		);
		JPanel notesPanel = new JPanel(new BorderLayout());
		notesPanel.add(new JLabel("Notes:"), BorderLayout.NORTH);
		notesPanel.add(notesScrollPane, BorderLayout.CENTER);

		JButton cancelBtn = new JButton("Cancel");
		JButton saveBtn = new JButton("Save");
		dialog.getRootPane().setDefaultButton(saveBtn);
		SwingUtilities.invokeLater(() -> {
			saveBtn.requestFocusInWindow();
		});

		JPanel buttonPanel = new JPanel();
		buttonPanel.add(cancelBtn);
		buttonPanel.add(saveBtn);

		panel.add(taskPanel);
		panel.add(datePanel);
		panel.add(notesPanel);
		panel.add(buttonPanel);

		dialog.add(panel);

		cancelBtn.addActionListener(e -> dialog.dispose());

		saveBtn.addActionListener(e -> {
			String content = taskTextField.getText();
			String notes = notesTextArea.getText();

			Date selectedDate = (Date) dateSpinner.getValue();
			SimpleDateFormat formatter = new SimpleDateFormat("yyyy-MM-dd");
			String dueDate = formatter.format(selectedDate);

			if (task != null){
				String originalContent = task.getContent();
				String originalDueDate = task.getDueDate();
				String originalNotes = task.getNotes();
				if (!content.equals(originalContent)){
					service.modify(task, "Content", content);
				}
				if (!dueDate.equals(originalDueDate)){
					service.modify(task, "DueDate", dueDate);
				}
				if (!notes.equals(originalNotes)){
					service.modify(task, "Notes", notes);
				}
			}else{
				if (!content.isBlank()){
					service.add(service.createTask(content, dueDate, notes, false, false));
					refreshDefaultTable();
				}
			}

			dialog.dispose();
		});

		dialog.setVisible(true);

	}

	public void initDefaultTable(){

		defaultModel = new DefaultTableModel(){
			@Override
			public boolean isCellEditable(int row, int column){
				int lastTwoStart = getColumnCount() - 2;
				return column >= lastTwoStart;
			}
		};
		defaultModel.addColumn("t");
		defaultModel.addColumn("Task");
		defaultModel.addColumn("Due Date");
		defaultModel.addColumn(""); //Pin button
		defaultModel.addColumn(""); //Done button

		defaultTable = new JTable(defaultModel);

		defaultTable.setDefaultRenderer(Object.class, new DefaultTableCellRenderer() {
			@Override
			public Component getTableCellRendererComponent(
					JTable table, Object value,
					boolean isSelected, boolean hasFocus,
					int row, int column) {

				Component c = super.getTableCellRendererComponent(
						table, value, isSelected, hasFocus, row, column);
				
				// 把 view row 转 model row（很重要）
				int modelRow = table.convertRowIndexToModel(row);

				// 取隐藏的 Task（第0列）
				Task task = (Task) table.getModel().getValueAt(modelRow, 0);

				// 用 service 判断 overdue
				if (service.isOverdue(task) && column ==2) {
					c.setForeground(Color.RED);
				}else if (task.getPin() && column == 2) {
					c.setForeground(Color.ORANGE);
				}else{
					c.setForeground(Color.BLACK);
				}

				return c;
			}
		});

		defaultTable.addMouseListener(new MouseAdapter() {
			@Override
			public void mouseClicked(MouseEvent e) {

				int row = defaultTable.rowAtPoint(e.getPoint());
				int column = defaultTable.columnAtPoint(e.getPoint());

				if (row >= 0) {

					// 整行选中
					defaultTable.setRowSelectionInterval(row, row);

					Task task = (Task) defaultTable.getValueAt(row, 0);

					Object[] options = {"Close", "Edit"};


					// 防止点按钮列时重复触发
					if (column != 3 && column != 4) {

						int result;

						do{
							result = JOptionPane.showOptionDialog(
								frame,
								"Task: " + task.getContent() +
								"\n\nDue: " + task.getDueDate() +
								"\n\nNotes: " + task.getNotes(),
								"Task Detail",
								JOptionPane.DEFAULT_OPTION,
								JOptionPane.INFORMATION_MESSAGE,
								null,
								options,
								options[0]
							);

							if (result == 1){
								showTaskDialog(task);
							}

						}while (result == 1);
					}
				}
			}
		});

		TableColumnModel tcm = defaultTable.getColumnModel();
		tcm.getColumn(0).setMinWidth(0);
		tcm.getColumn(0).setMaxWidth(0);
		tcm.getColumn(2).setMinWidth(100);
		tcm.getColumn(2).setMaxWidth(120);
		tcm.getColumn(3).setMinWidth(50);
		tcm.getColumn(3).setMaxWidth(50);
		tcm.getColumn(4).setMinWidth(50);
		tcm.getColumn(4).setMaxWidth(50);
	}

	public void refreshDefaultTable(){
		defaultModel.setRowCount(0);
		for (Task t: service.pinnedTasks){
			Object[] item = new Object[]{
				t,
				t.getContent(),
				t.getDueDate(),
				"Unpin",
				"Done"
				};
			defaultModel.addRow(item);
		}
		for (Task t: service.incompleteTasks){
			Object[] item = new Object[]{
				t,
				t.getContent(),
				t.getDueDate(),
				"Pin",
				"Done"
				};
			defaultModel.addRow(item);
		}

		ButtonEditor buttonEditor = new ButtonEditor(new JCheckBox(), service, 
													 this::refreshDefaultTable, 
													 this::refreshCompletedTable);
		TableColumnModel cm = defaultTable.getColumnModel();
		cm.getColumn(3).setCellRenderer(new ButtonRenderer());
		cm.getColumn(3).setCellEditor(buttonEditor);
		cm.getColumn(4).setCellRenderer(new ButtonRenderer());
		cm.getColumn(4).setCellEditor(buttonEditor);
	}

	public void initCompletedTable(){
		completedModel = new DefaultTableModel();
		completedModel.addColumn("t");
		completedModel.addColumn("Task");
		completedModel.addColumn("Due Date");
		completedModel.addColumn("Completed");
		completedModel.addColumn(""); //Undo button
		completedModel.addColumn(""); //Delete button

		completedTable = new JTable(completedModel);

		TableColumnModel tcm = completedTable.getColumnModel();
		tcm.getColumn(0).setMinWidth(0);
		tcm.getColumn(0).setMaxWidth(0);
		tcm.getColumn(2).setMinWidth(100);
		tcm.getColumn(2).setMaxWidth(120);
		tcm.getColumn(3).setMinWidth(100);
		tcm.getColumn(3).setMaxWidth(120);
		tcm.getColumn(4).setMinWidth(50);
		tcm.getColumn(4).setMaxWidth(50);
		tcm.getColumn(5).setMinWidth(50);
		tcm.getColumn(5).setMaxWidth(50);
	}

	public void refreshCompletedTable(){
		completedModel.setRowCount(0);
		for (Task t: service.completedTasks){
			Object[] item = new Object[]{
				t,
				t.getContent(),
				t.getDueDate(),
				t.getCompletedDate(),
				"Undo",
				"Delete"
				};
			completedModel.addRow(item);
		}

		ButtonEditor buttonEditor = new ButtonEditor(new JCheckBox(), service, 
													 this::refreshDefaultTable, 
													 this::refreshCompletedTable);
		TableColumnModel cm = completedTable.getColumnModel();

		cm.getColumn(4).setCellRenderer(new ButtonRenderer());
		cm.getColumn(4).setCellEditor(buttonEditor);
		cm.getColumn(5).setCellRenderer(new ButtonRenderer());
		cm.getColumn(5).setCellEditor(buttonEditor);
	}
	
}

class ButtonRenderer extends JButton implements TableCellRenderer{
	public ButtonRenderer(){
		setOpaque(true);
	}

	@Override
	public Component getTableCellRendererComponent(JTable table, Object value,
												   boolean isSelected, boolean hasFocus,
												   int row, int column){
		setText((value == null) ? "" : value.toString());
		return this;
	}
}

class ButtonEditor extends DefaultCellEditor{
	private final Service service;
	private final Runnable refreshDefault;
	private final Runnable refreshCompleted;
	private Task currentTask;
	protected JButton button;
	private String label;
	private boolean clicked;
	private int column;

	public ButtonEditor(JCheckBox checkBox, Service service, 
						Runnable refreshDefault, 
						Runnable refreshCompleted){
		super(checkBox);
		this.service = service;
		this.refreshDefault = refreshDefault;
		this.refreshCompleted = refreshCompleted;

		button = new JButton();
		button.setOpaque(true);

		button.addActionListener(e -> {
			clicked=true;
			fireEditingStopped();

			SwingUtilities.invokeLater(() -> {
				this.refreshDefault.run();
				this.refreshCompleted.run();
			});
		});
	}

	@Override
	public Component getTableCellEditorComponent(JTable table, Object value,
												   boolean isSelected, int row, int column){
		this.column = column;
		currentTask = (Task) table.getValueAt(row, 0);
		label = ((value == null) ? "" : value.toString());
		button.setText(label);
		clicked = true;
		return button;
	}

	@Override
	public Object getCellEditorValue(){
		if (clicked){
			Task task = currentTask;

			switch (column) {
				case 3 -> {//Pin/Unpin button
					service.pin(task);
				}
				case 4 -> {//Done/Undo button
					boolean status = task.getStatus();
					service.mark(task);
					if (!status){
						JOptionPane.showMessageDialog(SwingUtilities.getWindowAncestor(button),
							"Task completed:\n" + task.getContent());
					}
				}
				case 5 -> {//Delete button
					int result = JOptionPane.showConfirmDialog(
						null, 
						"Delete task?\n" + task.getContent(),
						"Confirm",
						JOptionPane.YES_NO_OPTION
					);
					if (result == JOptionPane.YES_OPTION){
						service.delete(task);
					}
				}
				default -> {
				}
				
			}
		}
		clicked = false;
		return label;
	}

	@Override
	public boolean stopCellEditing(){
		clicked = false;
		return super.stopCellEditing();
	}

	@Override
	public void fireEditingStopped(){
		super.fireEditingStopped();
	}
}