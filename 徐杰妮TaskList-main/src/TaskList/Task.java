package TaskList;

import java.io.Serializable;

public class Task implements Serializable{
	private static final long serialVersionUID = 1L;
	private String content = "";
	private String dueDate = "";
	private String completedDate = "";
	private String notes = "";
	private boolean pin = false;
	private boolean status = false;
	private static int counter = 0;
	private final int id;

	public Task() {
		this.id = counter++;
	}
	
	public String getContent() {
		return content;
	}

	public void setContent(String content) {
		this.content = content;
	}
	
	public String getDueDate() {
		return dueDate;
	}

	public void setDueDate(String dueDate) {
		this.dueDate = dueDate;
	}
	
	public String getCompletedDate() {
		return completedDate;
	}

	public void setCompletedDate(String completedDate) {
		this.completedDate = completedDate;
	}
	
	public String getNotes() {
		return notes;
	}

	public void setNotes(String notes) {
		this.notes = notes;
	}
	
	public boolean getPin() {
		return pin;
	}

	public void setPin(boolean pin) {
		this.pin = pin;
	}
	
	public boolean getStatus() {
		return status;
	}

	public void setStatus(boolean status) {
		this.status = status;
	}
	
	public int getId() {
		return id;
	}

	public static void setCounter(int value) {
		counter = value;
	}

	@Override
	public boolean equals(Object o){
		if (this == o) return true;
		if (!(o instanceof Task)) return false;
		Task t = (Task) o;
		return (this.id==t.id);
	} 

	@Override
	public int hashCode(){
		return Integer.hashCode(id);
	}

}