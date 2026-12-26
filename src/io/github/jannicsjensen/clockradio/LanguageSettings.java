package io.github.jannicsjensen.clockradio;

import java.util.Collections;
import java.util.Map;
import me.jxl.kiosk.plugins.KioskPlugin;
import me.jxl.kiosk.plugins.PluginHost;

public final class LanguageSettings implements KioskPlugin {
    private PluginHost host;

    @Override
    public void start(PluginHost host, Map<String, Object> settings) {
        this.host = host;
        configure(settings);
    }

    @Override
    public void configure(Map<String, Object> settings) {
        String language = "automatic";
        if ("Danish".equals(settings.get("language"))) {
            language = "da";
        } else if ("English".equals(settings.get("language"))) {
            language = "en";
        }
        host.publishCardData("settings", Collections.singletonMap("language", language));
    }

    @Override
    public void execute(String command, Map<String, Object> arguments) {}

    @Override
    public void onEvent(String event, Map<String, Object> payload) {}

    @Override
    public void stop() {
        host = null;
    }
}
