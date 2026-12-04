package com.frica.banyu;

import java.net.URI;

/** Fixed public entry, modeled on ROAD FURY XI. Debug only uses the emulator backend. */
final class GameEntry {
    static final String PRODUCTION = "http://www.xueshanshenjiu.com/banyu/";
    static final String DEBUG = "http://10.0.2.2:8771/banyu/";
    private GameEntry() {}
    static String startUrl(boolean debug) { return debug ? DEBUG : PRODUCTION; }
    static boolean allowed(String raw, boolean debug) {
        try {
            URI u = new URI(raw);
            String scheme = u.getScheme(), host = u.getHost(), path = u.getRawPath();
            if (host == null || u.getRawUserInfo() != null) return false;
            if (debug) {
                if (!"http".equalsIgnoreCase(scheme) || !"10.0.2.2".equals(host) || u.getPort() != 8771) return false;
            } else {
                if (!"www.xueshanshenjiu.com".equalsIgnoreCase(host)) return false;
                if (!"http".equalsIgnoreCase(scheme) && !"https".equalsIgnoreCase(scheme)) return false;
                int port = "https".equalsIgnoreCase(scheme) ? 443 : 80;
                if (u.getPort() != -1 && u.getPort() != port) return false;
            }
            return "/banyu".equals(path) || "/banyu/".equals(path) || "/banyu/index.html".equals(path);
        } catch (Exception e) { return false; }
    }
}
