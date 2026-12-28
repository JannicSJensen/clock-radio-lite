import io.github.jannicsjensen.clockradio.LanguageSettings;
import java.util.Collections;
import java.util.Map;
import me.jxl.kiosk.plugins.PluginHost;

public final class LanguageSettingsTest {
    private static final class Host implements PluginHost {
        private String language;
        private int updates;
        private String alarm;
        private int alarmUpdates;
        private CommandCallback callback;
        private boolean subscribed;

        @Override
        public void publishCardData(String key, Map<String, Object> data) {
            if ("alarm".equals(key)) {
                assert data.size() == 1 && data.containsKey("next") : data;
                alarm = (String) data.get("next");
                alarmUpdates++;
                return;
            }
            assert "settings".equals(key) : key;
            assert data.size() == 1 : data;
            language = (String) data.get("language");
            updates++;
        }

        @Override
        public void subscribe(String event) {
            assert "alarm.state".equals(event) : event;
            subscribed = true;
        }

        @Override
        public void executeCommand(String command, Map<String, Object> arguments, CommandCallback result) {
            assert subscribed;
            assert "getAlarmState".equals(command) : command;
            assert arguments.isEmpty();
            callback = result;
        }
    }

    public static void main(String[] args) {
        LanguageSettings plugin = new LanguageSettings();
        Host host = new Host();
        plugin.start(host, Collections.emptyMap());
        assert "automatic".equals(host.language);
        assert host.subscribed && host.callback != null;
        assert host.alarm == null && host.alarmUpdates == 1;
        host.callback.onResult(true, Collections.singletonMap("next", "2026-12-29T06:30:00Z"), null);
        assert "2026-12-29T06:30:00Z".equals(host.alarm);
        assert host.alarmUpdates == 2;
        plugin.onEvent("ks.alarm.state", Collections.singletonMap("next", "2026-12-29T07:00:00Z"));
        assert "2026-12-29T07:00:00Z".equals(host.alarm);
        assert host.alarmUpdates == 3;
        plugin.onEvent("ks.alarm.state", Collections.singletonMap("next", "2026-12-29T07:00:00Z"));
        plugin.onEvent("ks.other", Collections.singletonMap("next", "ignored"));
        plugin.onEvent("ks.alarm.state", Collections.emptyMap());
        assert host.alarmUpdates == 3;
        plugin.onEvent("ks.alarm.state", Collections.singletonMap("next", null));
        assert host.alarm == null && host.alarmUpdates == 4;
        plugin.configure(Collections.singletonMap("language", "Danish"));
        assert "da".equals(host.language);
        plugin.configure(Collections.singletonMap("language", "English"));
        assert "en".equals(host.language);
        plugin.configure(Collections.singletonMap("language", "Kiosk Satellite"));
        assert "automatic".equals(host.language);
        plugin.configure(Collections.singletonMap("language", "unknown"));
        assert "automatic".equals(host.language);
        plugin.configure(Collections.emptyMap());
        assert "automatic".equals(host.language);
        assert host.updates == 6 : host.updates;
        plugin.stop();
        Host restarted = new Host();
        plugin.start(restarted, Collections.singletonMap("language", "Danish"));
        assert "da".equals(restarted.language);
        assert restarted.updates == 1;
        assert host.updates == 6;
        host.callback.onResult(true, Collections.singletonMap("next", "2026-12-30T06:00:00Z"), null);
        assert restarted.alarm == null;
        plugin.onEvent("ks.alarm.state", Collections.singletonMap("next", "2026-12-30T07:00:00Z"));
        restarted.callback.onResult(true, Collections.singletonMap("next", "2026-12-30T06:00:00Z"), null);
        assert "2026-12-30T07:00:00Z".equals(restarted.alarm);
        plugin.onEvent("ks.alarm.state", Collections.singletonMap("next", null));
        restarted.callback.onResult(true, Collections.singletonMap("next", "2026-12-30T06:00:00Z"), null);
        assert restarted.alarm == null;
        plugin.stop();
        plugin.onEvent("ks.alarm.state", Collections.singletonMap("next", "ignored"));
        assert restarted.alarm == null;
        Host noAlarm = new Host();
        plugin.start(noAlarm, Collections.emptyMap());
        plugin.onEvent("ks.alarm.state", Collections.singletonMap("next", null));
        noAlarm.callback.onResult(true, Collections.singletonMap("next", "2026-12-30T06:00:00Z"), null);
        assert noAlarm.alarm == null && noAlarm.alarmUpdates == 1;
        plugin.stop();
        System.out.println("Language and alarm bridge tests passed");
    }
}
