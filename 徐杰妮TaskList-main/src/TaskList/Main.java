package TaskList;

import java.io.File;

public class Main {

    private static final String INSTALL_DIR = new File(
                Main.class.getProtectionDomain()
                    .getCodeSource()
                    .getLocation()
                    .getPath()
            ).getParent();
    private static final String SCRIPT_DIR = INSTALL_DIR + "/scripts";

    public static void main(String[] args) {

        ConfigManager config = new ConfigManager();

        if (args.length == 0){
            Service service = new Service();
            service.loadFromFile();
            GUI gui = new GUI(service);
            gui.show();
            service.checkDueTasks();
        }else{

            switch (args[0]){

                case "-h", "--help" -> {
                    showHelp();
                    System.exit(0);
                }

                case "rs", "reset" -> ScriptUtils.runScript(SCRIPT_DIR + "/reset.sh");

                case "sc", "schedule" -> ScriptUtils.runScript(SCRIPT_DIR + "/setup.sh");

                case "rm", "remove" -> ScriptUtils.runScript(SCRIPT_DIR + "/remove.sh");

                case "un", "uninstall" -> ScriptUtils.runScript(SCRIPT_DIR + "/uninstall.sh");

                case "rb", "rebuild" -> {
                    ScriptUtils.runScript(SCRIPT_DIR + "/clean.sh");
                    ScriptUtils.runScript(SCRIPT_DIR + "/build.sh");
                }

                case "r", "remind" -> {
                    if (args.length < 2) {
                        System.err.println("Usage: tl r <days>");
                        System.err.println("Examples:");
                        System.err.println("  tl r 7    # Remind tasks due in 7 days");
                        System.exit(1);
                    }
                    String days = args[1];
                    config.setDueDays(days);
                    Service service = new Service();
                    service.loadFromFile();
                    service.checkDueTasks();
                    System.exit(0);
                }
                    
                default -> System.out.println("Unknown command");
            }
        }
    }

    private static void showHelp() {
        System.out.println("TaskList - Task Management System");
        System.out.println();
        System.out.println("Usage: tl [command] [options]");
        System.out.println();
        System.out.println("Commands:");
        System.out.println("  (no args)                  Start GUI");
        System.out.println("  r <days>, remind <days>    Check due tasks");
        System.out.println("  rb, rebuild                Rebuild TaskList");
        System.out.println("  sc, schedule               Setup schedule");
        System.out.println("  rm, remove                 Remove schedule");
        System.out.println("  un, uninstall              Uninstall TaskList");
        System.out.println("  -h, --help                 Show this help");
        System.out.println();
        System.out.println("Examples:");
        System.out.println("  tl r 7");
        System.out.println("  tl rs");
    }
}