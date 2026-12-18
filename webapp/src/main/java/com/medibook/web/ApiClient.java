package com.medibook.web;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

public final class ApiClient {
    private static final HttpClient CLIENT = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(3)).build();
    private ApiClient() {}

    public static HttpResponse<String> get(String service, String path) throws IOException, InterruptedException {
        HttpRequest request = HttpRequest.newBuilder(URI.create(AppConfig.url(service) + path))
                .timeout(Duration.ofSeconds(60)).GET().build();
        return CLIENT.send(request, HttpResponse.BodyHandlers.ofString());
    }

    public static HttpResponse<String> post(String service, String path, JsonObject body) throws IOException, InterruptedException {
        HttpRequest request = HttpRequest.newBuilder(URI.create(AppConfig.url(service) + path))
                .timeout(Duration.ofSeconds(60)).header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(body.toString())).build();
        return CLIENT.send(request, HttpResponse.BodyHandlers.ofString());
    }

    public static HttpResponse<String> put(String service, String path, JsonObject body) throws IOException, InterruptedException {
        HttpRequest.Builder builder = HttpRequest.newBuilder(URI.create(AppConfig.url(service) + path))
                .timeout(Duration.ofSeconds(60));
        if (body == null) builder.PUT(HttpRequest.BodyPublishers.noBody());
        else builder.header("Content-Type", "application/json").PUT(HttpRequest.BodyPublishers.ofString(body.toString()));
        return CLIENT.send(builder.build(), HttpResponse.BodyHandlers.ofString());
    }

    public static JsonElement json(HttpResponse<String> reply) {
        return JsonParser.parseString(reply.body());
    }

    public static String errorMessage(HttpResponse<String> reply) {
        try {
            return json(reply).getAsJsonObject().getAsJsonObject("error").get("message").getAsString();
        } catch (RuntimeException ignored) {
            return "The requested service could not complete this request.";
        }
    }

    public static void showError(HttpServletRequest request, HttpServletResponse response, HttpResponse<String> reply)
            throws ServletException, IOException {
        request.setAttribute("errorMessage", errorMessage(reply));
        response.setStatus(reply.statusCode());
        request.getRequestDispatcher("/error.jsp").forward(request, response);
    }

    public static void showUnavailable(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        request.setAttribute("errorMessage", "This service is temporarily unavailable, please try again");
        response.setStatus(503);
        request.getRequestDispatcher("/error.jsp").forward(request, response);
    }
}
