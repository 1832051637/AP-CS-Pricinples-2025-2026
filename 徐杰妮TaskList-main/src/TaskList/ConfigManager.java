package TaskList;

import java.io.*;
import java.util.Properties;
import java.util.logging.Level;
import java.util.logging.Logger;

public class ConfigManager {

    private static final String DATA_DIR =
        System.getProperty("user.home") + "/.tasklist";

    private static final String CONFIG_PATH =
        DATA_DIR + "/config.properties";

    private static final String KEY_DUE_DAYS = "dueDays";
    private static final String KEY_NOTIFY = "notify";

    private final Properties props;

    private static final Logger logger =
        Logger.getLogger(ConfigManager.class.getName());

    public ConfigManager() {

        File dir = new File(DATA_DIR);

        if (!dir.exists()) {
            dir.mkdirs();
        }

        props = new Properties();

        load();
    }

    private void load() {

        File file = new File(CONFIG_PATH);

        if (!file.exists()) {

            createDefaultConfig();
            save();

            return;
        }

        try (FileInputStream fis =
                 new FileInputStream(file)) {

            props.load(fis);

        } catch (IOException e) {
            logger.log(Level.SEVERE,
                "Failed to load config.",
                e
            );
        }
    }

    private void createDefaultConfig() {

        props.clear();

        props.setProperty(KEY_DUE_DAYS, "3");
        props.setProperty(KEY_NOTIFY, "true");
    }

    public void save() {

        try (FileOutputStream fos =
                 new FileOutputStream(CONFIG_PATH)) {

            props.store(fos, "TaskList Config");

        } catch (IOException e) {
            logger.log(Level.SEVERE,
                "Failed to save config.",
                e
            );
        }
    }

    public int getDueDays() {

        return Integer.parseInt(
            props.getProperty(KEY_DUE_DAYS, "3")
        );
    }

    public void setDueDays(String days) {

        props.setProperty(
            KEY_DUE_DAYS,
            days
        );

        save();
    }

    public boolean getNotify() {

        return Boolean.parseBoolean(
            props.getProperty(KEY_NOTIFY, "true")
        );
    }

    public void setNotify(boolean notify) {

        props.setProperty(
            KEY_NOTIFY,
            String.valueOf(notify)
        );

        save();
    }
}