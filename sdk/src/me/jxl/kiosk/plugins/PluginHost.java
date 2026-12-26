package me.jxl.kiosk.plugins;

import java.util.Map;

// Only the SDK 1 method this plugin uses; never packaged with the plugin.
public interface PluginHost {
    void publishCardData(String key, Map<String, Object> data);
}
