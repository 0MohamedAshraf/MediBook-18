package com.medibook.web;

import java.io.IOException;
import java.io.InputStream;
import java.util.Properties;

public final class AppConfig {
    private static final Properties VALUES = new Properties();
    public static final int TEAM_NUMBER;
    public static final String CLINIC_NAME;
    public static final int BOOKING_FEE;
    public static final int LOYALTY_THRESHOLD;
    public static final int LOYALTY_DISCOUNT_PERCENT = 10;

    static {
        try (InputStream stream = AppConfig.class.getClassLoader().getResourceAsStream("config.properties")) {
            if (stream == null) throw new IllegalStateException("Missing config.properties");
            VALUES.load(stream);
        } catch (IOException e) {
            throw new ExceptionInInitializerError(e);
        }
        TEAM_NUMBER = Integer.parseInt(VALUES.getProperty("team.number"));
        CLINIC_NAME = "MediBook-" + TEAM_NUMBER;
        BOOKING_FEE = 20 + TEAM_NUMBER;
        LOYALTY_THRESHOLD = 3 + TEAM_NUMBER % 3;
    }

    private AppConfig() {}

    public static String url(String service) {
        String value = VALUES.getProperty(service + ".url");
        if (value == null) throw new IllegalArgumentException("Unknown service: " + service);
        String serviceOverride = System.getenv(service.toUpperCase() + "_SERVICE_URL");
        if (serviceOverride != null && !serviceOverride.isBlank()) return serviceOverride;
        String hostOverride = System.getenv("MEDIBOOK_SERVICE_HOST");
        return hostOverride == null || hostOverride.isBlank() ? value : value.replace("localhost", hostOverride);
    }
}
