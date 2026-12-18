package com.medibook.web;

import com.google.gson.JsonObject;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.net.URLEncoder;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;

@WebServlet("/CompleteServlet")
public class CompleteServlet extends HttpServlet {
    @Override protected void doPost(HttpServletRequest request, HttpServletResponse response) throws ServletException, IOException {
        if (request.getSession(false) == null || request.getSession(false).getAttribute("patient_id") == null) {
            response.sendRedirect("login.jsp"); return;
        }
        int id, doctorId;
        try {
            id = Integer.parseInt(request.getParameter("appointment_id"));
            doctorId = Integer.parseInt(request.getParameter("doctor_id"));
            if (id <= 0 || doctorId <= 0) throw new NumberFormatException();
        } catch (NumberFormatException e) { response.sendRedirect("DoctorDashboardServlet"); return; }
        String day = request.getParameter("date");
        try {
            HttpResponse<String> current = ApiClient.get("appointment", "/api/appointments/" + id);
            if (current.statusCode() != 200) { ApiClient.showError(request, response, current); return; }
            JsonObject appointment = ApiClient.json(current).getAsJsonObject();
            if (appointment.get("doctor_id").getAsInt() != doctorId) { response.sendError(400); return; }
            HttpResponse<String> reply = ApiClient.put("appointment", "/api/appointments/" + id + "/complete", null);
            if (reply.statusCode() != 200) { ApiClient.showError(request, response, reply); return; }
            response.sendRedirect("DoctorDashboardServlet?doctor_id=" + doctorId + "&date=" + URLEncoder.encode(day == null ? "" : day, StandardCharsets.UTF_8));
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt(); ApiClient.showUnavailable(request, response);
        } catch (IOException | RuntimeException e) {
            ApiClient.showUnavailable(request, response);
        }
    }
}
