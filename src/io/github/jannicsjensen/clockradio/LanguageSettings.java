package io.github.jannicsjensen.clockradio;

import java.util.Collections;
import java.util.Map;
import java.util.Objects;
import me.jxl.kiosk.plugins.KioskPlugin;
import me.jxl.kiosk.plugins.PluginHost;

public final class LanguageSettings implements KioskPlugin {
    private PluginHost host;
    private int session;
    private boolean alarmKnown;
    private String alarm;

    @Override
    public synchronized void start(PluginHost host, Map<String, Object> settings) {
        this.host = host;
        int currentSession = ++session;
        alarmKnown = false;
        alarm = null;
        configure(settings);
        host.publishCardData("alarm", Collections.singletonMap("next", null));
        host.subscribe("alarm.state");
        host.executeCommand("getAlarmState", Collections.emptyMap(), (ok, data, error) -> {
            synchronized (this) {
                if (this.host == null || session != currentSession || alarmKnown || !ok || !(data instanceof Map)) {
                    return;
                }
                updateAlarm((Map<?, ?>) data);
            }
        });
    }

    @Override
    public synchronized void configure(Map<String, Object> settings) {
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
    public synchronized void onEvent(String event, Map<String, Object> payload) {
        if (host != null && "ks.alarm.state".equals(event)) {
            updateAlarm(payload);
        }
    }

    private void updateAlarm(Map<?, ?> payload) {
        if (!payload.containsKey("next")) {
            return;
        }
        Object next = payload.get("next");
        String value = next instanceof String ? (String) next : null;
        boolean changed = !Objects.equals(alarm, value);
        alarmKnown = true;
        alarm = value;
        if (changed) {
            host.publishCardData("alarm", Collections.singletonMap("next", alarm));
        }
    }

    @Override
    public synchronized void stop() {
        host = null;
        session++;
    }
}
