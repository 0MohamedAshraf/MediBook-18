package com.medibook.web;

import com.google.gson.JsonArray;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.net.URLEncoder;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;

@WebServlet("/DoctorServlet")
public class DoctorServlet extends HttpServlet {
    @Override protected void doGet(HttpServletRequest request, HttpServletResponse response) throws ServletException, IOException {
        if (request.getSession(false) == null || request.getSession(false).getAttribute("patient_id") == null) {
            response.sendRedirect("login.jsp"); return;
        }
        String specialty = request.getParameter("specialty");
        String path = "/api/doctors";
        if (specialty != null && !specialty.isBlank()) {
            path += "?specialty=" + URLEncoder.encode(specialty, StandardCharsets.UTF_8);
        }
        try {
            HttpResponse<String> reply = ApiClient.get("doctor", path);
            if (reply.statusCode() != 200) { ApiClient.showError(request, response, reply); return; }
            JsonArray doctors = ApiClient.json(reply).getAsJsonArray();
            request.setAttribute("doctors", doctors);
            request.setAttribute("noDoctors", doctors.size() == 0);
            request.getRequestDispatcher("/index.jsp").forward(request, response);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt(); ApiClient.showUnavailable(request, response);
        } catch (IOException | RuntimeException e) {
            ApiClient.showUnavailable(request, response);
        }
    }
}
