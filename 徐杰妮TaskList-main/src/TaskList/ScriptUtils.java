package TaskList;

import java.io.IOException;
import java.util.logging.Level;
import java.util.logging.Logger;

public class ScriptUtils {

	private static final Logger logger = Logger.getLogger(ScriptUtils.class.getName());

    public static void runScript(String scriptPath) {

        try {

            ProcessBuilder pb = new ProcessBuilder(
                "bash",
                scriptPath
            );

            pb.inheritIO();

            Process process = pb.start();

            process.waitFor();

        } catch (IOException | InterruptedException e) {
            logger.log(Level.SEVERE, "Something went wrong. ",e);
        }
    }
}
