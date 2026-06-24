package TaskList;

import java.awt.*;
import java.awt.image.BufferedImage;
import java.io.*;
import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.logging.Level;
import java.util.logging.Logger;


public class Service {

    private static final String DATA_DIR =
        System.getProperty("user.home") + "/.tasklist/";

    private static final String DATA_PATH =
        DATA_DIR + "/data/tasks.dat";

	private static final Logger logger = Logger.getLogger(Service.class.getName());
	private static final File FILE = new File(DATA_PATH);

	private TrayIcon trayIcon;

	ConfigManager config = new ConfigManager();
	
	ArrayList<Task> incompleteTasks = new ArrayList<>();
	ArrayList<Task> pinnedTasks = new ArrayList<>();
	ArrayList<Task> completedTasks = new ArrayList<>();

	public void saveToFile(){
		File parent = FILE.getParentFile();

		if (!parent.exists()) {
			parent.mkdirs();
		}
		
		try (ObjectOutputStream oos =
			new ObjectOutputStream(new FileOutputStream(FILE))) {
			oos.writeObject(pinnedTasks);
			oos.writeObject(incompleteTasks);
			oos.writeObject(completedTasks);
		} catch (Exception e) {
			logger.log(Level.SEVERE, "Something went wrong.", e);
		}
	}

	@SuppressWarnings("unchecked")
	public void loadFromFile(){

		if (!FILE.exists()) {
			logger.info("No previous data found.");
			return;
		}

		try (ObjectInputStream ois =
				new ObjectInputStream(new FileInputStream(FILE))) {

			pinnedTasks = (ArrayList<Task>) ois.readObject();
			incompleteTasks = (ArrayList<Task>) ois.readObject();
			completedTasks = (ArrayList<Task>) ois.readObject();

			rebuildCounter();

		} catch (Exception e){
			logger.log(Level.SEVERE, "Failed to load tasks.dat", e);
		}
	}

	public Task createTask(String content, String dueDate, String notes, boolean pin, boolean status){
		Task t = new Task();
		if (content.isBlank()){
			return t;
		}
		t.setContent(content);
		if (!dueDate.isBlank()){
			t.setDueDate(dueDate);
		}
		if (!notes.isBlank()){
			t.setNotes(notes);
		}
		if (pin){
			t.setPin(pin);
		}
		if (status){
			t.setStatus(status);
		}
		return t;
	}

	public void add(Task t) {
		if (t.getStatus()){
			return;
		}
		if (t.getPin()){
			pinnedTasks.add(t);
			sort(pinnedTasks);
		}else{
			incompleteTasks.add(t);
			sort(incompleteTasks);
		}
		saveToFile();
	}

	public void modify(Task t, String item, String modifiedContent) {
		if (item.equals("Content")){
			t.setContent(modifiedContent);
			return;
		}
		if (item.equals("DueDate")) {
			t.setDueDate(modifiedContent);
			return;
		}
		if (item.equals("Notes")) {
			t.setNotes(modifiedContent);
			return;
		}
		saveToFile();
	}

	public void sort(ArrayList<Task> list){
        //sort list chronologically
		int listSize = list.size();

		for (int i = 0; i < listSize - 1; i++){
			for (int j = 0; j < listSize - 1; j++){
				Task currentTask = list.get(j);
				Task nextTask = list.get(j + 1);

				String currentDueDate = currentTask.getDueDate();
				String nextDueDate = nextTask.getDueDate();

				if (currentTask.getCompletedDate().isBlank()){
					if (nextDueDate.compareTo(currentDueDate)<0){
						list.set(j, nextTask);
						list.set(j + 1, currentTask);
					}
				}else{
					if (nextDueDate.compareTo(currentDueDate)>0){
						list.set(j, nextTask);
						list.set(j + 1, currentTask);
					}
				}
			}
		}
	}

	public void mark(Task t){
		//mark as incomplete or completed
		if (incompleteTasks.remove(t) || pinnedTasks.remove(t)){
			t.setStatus(true);

			LocalDate today = LocalDate.now();
			DateTimeFormatter formatter = DateTimeFormatter.ofPattern("yyyy-MM-dd");
			t.setCompletedDate(today.format(formatter));

			completedTasks.add(t);
			sort(completedTasks);
		}else if (completedTasks.remove(t)){
			t.setStatus(false);

			t.setCompletedDate("");

			incompleteTasks.add(t);
			sort(incompleteTasks);
		}
		saveToFile();
	}

	public void pin(Task t){
		//pin or unpin a task; changes the value of t.pin to the opposite
		if (t.getPin()){
			pinnedTasks.remove(t);
			incompleteTasks.add(t);
			t.setPin(false);
			sort(incompleteTasks);
		}else if(!t.getPin()){
			incompleteTasks.remove(t);
			pinnedTasks.add(t);
			t.setPin(true);
			sort(pinnedTasks);
		}
		saveToFile();
	}

	public void delete(Task t){
		completedTasks.remove(t);
		saveToFile();
	}

    private void rebuildCounter() {
        int maxId = -1;
		
		for (Task t: incompleteTasks){
			maxId = Math.max(maxId, t.getId());
		}
		for (Task t: pinnedTasks){
			maxId = Math.max(maxId, t.getId());
		}
		for (Task t: completedTasks){
			maxId = Math.max(maxId, t.getId());
		}

		Task.setCounter(maxId + 1);
    }

	public boolean isOverdue(Task t){
		LocalDate today = LocalDate.now();
		DateTimeFormatter formatter = DateTimeFormatter.ofPattern("yyyy-MM-dd");
		String date = today.format(formatter);
		String dueDate = t.getDueDate();
		return (dueDate.compareTo(date) < 0);
	}

	public void initNotification() {
		if (!SystemTray.isSupported()) {
			return;
		}

		try {
			SystemTray tray = SystemTray.getSystemTray();

			BufferedImage image =
					new BufferedImage(
							16,
							16,
							BufferedImage.TYPE_INT_ARGB
					);

			trayIcon = new TrayIcon(image, "Task List");
			trayIcon.setImageAutoSize(true);

			tray.add(trayIcon);

		} catch (AWTException e) {
			logger.log(Level.SEVERE, "Something went wrong", e);
		}
	}

	public void notify(String title, String content) {

		if (trayIcon == null) {
			return;
		}

		trayIcon.displayMessage(
			title,
			content,
			TrayIcon.MessageType.INFO
		);
	}

	public String notiContent(ArrayList<String> list){

		int size = list.size();
		
		int dueDays = config.getDueDays();
		
		String timeLimit;
		String notiContent = "";

		if (dueDays >= 2){
			timeLimit = "within " + String.valueOf(dueDays) + " days";
		}else{
			switch (dueDays) {
				case 1 -> timeLimit = "tomorrow";
				case 0 -> timeLimit = "today";
				default -> {return notiContent;}
			}
		}

		switch (size) {
			case 0 -> 
				notiContent = "No task is due " + timeLimit + ".";

			case 1 -> 
				notiContent = list.get(0)
						+ " is due " + timeLimit + "!";

			case 2 -> 
				notiContent = list.get(0)
						+ " and "
						+ list.get(1)
						+ " are due " + timeLimit + "!";

			default -> {
				int others = size - 2;
				notiContent = String.format(
					"%s, %s and %d other task%s are due %s!",
					list.get(0),
					list.get(1),
					others,
					others > 1 ? "s" : "",
					timeLimit
				);
			}
		}

		return notiContent;
	}

	public void checkDueTasks(){

		if (!config.getNotify()){
			return;
		}

		int dueDays =config.getDueDays();

		LocalDate today = LocalDate.now();

		ArrayList<String> dueTaskList = new ArrayList<>();

		ArrayList<Task> all = new ArrayList<>();
		all.addAll(pinnedTasks);
		all.addAll(incompleteTasks);

		for (Task t: all){
			String dueDate = t.getDueDate();
			String content = t.getContent();

			try {
				DateTimeFormatter formatter = DateTimeFormatter.ofPattern("yyyy-MM-dd");
				LocalDate date = LocalDate.parse(dueDate, formatter);

				long daysLeft = ChronoUnit.DAYS.between(today, date);

				if (daysLeft <= dueDays && daysLeft >= 0){
					dueTaskList.add(content);
				}
			} catch (Exception e) {
				logger.log(Level.SEVERE, "Something went wrong: ", e);
			}
		}

		String notiContent = notiContent(dueTaskList);

		if (!notiContent.isBlank()){
			initNotification();
			notify("Task Reminder", notiContent);
		}
	}

}