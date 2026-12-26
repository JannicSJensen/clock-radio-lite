package me.jxl.kiosk.plugins;

import java.util.Map;

// Compile-only SDK 1 signatures. Kiosk Satellite supplies the interfaces at runtime.
public interface KioskPlugin {
    void start(PluginHost host, Map<String, Object> settings) throws Exception;
    void configure(Map<String, Object> settings) throws Exception;
    void execute(String command, Map<String, Object> arguments) throws Exception;
    void onEvent(String event, Map<String, Object> payload) throws Exception;
    void stop() throws Exception;
}
