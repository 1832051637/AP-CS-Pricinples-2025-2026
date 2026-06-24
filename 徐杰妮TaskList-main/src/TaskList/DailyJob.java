package TaskList;

public class DailyJob {
    public static void main(String[] args){
        runTask();
    }
    
    public static void runTask(){
        Service service = new Service();
        service.loadFromFile();
        service.checkDueTasks();
    }
}
