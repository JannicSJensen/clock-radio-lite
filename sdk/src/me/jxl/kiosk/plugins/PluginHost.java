package me.jxl.kiosk.plugins;

import java.util.Map;

// Compile-only SDK 1 signatures; never packaged with the plugin.
public interface PluginHost {
    interface CommandCallback {
        void onResult(boolean ok, Object data, String error);
    }

    void publishCardData(String key, Map<String, Object> data);
    void subscribe(String event);
    void executeCommand(String command, Map<String, Object> arguments, CommandCallback callback);
}
