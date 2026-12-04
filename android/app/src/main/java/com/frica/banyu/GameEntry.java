package com.frica.banyu;

import java.net.URI;

/** Fixed public entry, modeled on ROAD FURY XI. Debug only uses the emulator backend. */
final class GameEntry {
    static final String PRODUCTION = "https://www.frica01.com/banyu/";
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
                if (!"www.frica01.com".equalsIgnoreCase(host) || !"https".equalsIgnoreCase(scheme)) return false;
                String authority = u.getRawAuthority();
                if (!host.equalsIgnoreCase(authority) && !(host + ":443").equalsIgnoreCase(authority)) return false;
            }
            return "/banyu".equals(path) || "/banyu/".equals(path) || "/banyu/index.html".equals(path);
        } catch (Exception e) { return false; }
    }
}
