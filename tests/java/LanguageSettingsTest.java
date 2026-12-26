import io.github.jannicsjensen.clockradio.LanguageSettings;
import java.util.Collections;
import java.util.Map;
import me.jxl.kiosk.plugins.PluginHost;

public final class LanguageSettingsTest {
    private static final class Host implements PluginHost {
        private String language;
        private int updates;

        @Override
        public void publishCardData(String key, Map<String, Object> data) {
            assert "settings".equals(key) : key;
            assert data.size() == 1 : data;
            language = (String) data.get("language");
            updates++;
        }
    }

    public static void main(String[] args) {
        LanguageSettings plugin = new LanguageSettings();
        Host host = new Host();
        plugin.start(host, Collections.emptyMap());
        assert "automatic".equals(host.language);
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
        plugin.stop();
        System.out.println("Language bridge: KS default, Danish, English, fallback and restart passed");
    }
}
