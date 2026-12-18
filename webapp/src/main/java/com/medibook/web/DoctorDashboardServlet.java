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
import java.time.LocalDate;

@WebServlet("/DoctorDashboardServlet")
public class DoctorDashboardServlet extends HttpServlet {
    @Override protected void doGet(HttpServletRequest request, HttpServletResponse response) throws ServletException, IOException {
        if (request.getSession(false) == null || request.getSession(false).getAttribute("patient_id") == null) {
            response.sendRedirect("login.jsp"); return;
        }
        try {
            HttpResponse<String> doctorsReply = ApiClient.get("doctor", "/api/doctors");
            if (doctorsReply.statusCode() != 200) { ApiClient.showError(request, response, doctorsReply); return; }
            JsonArray doctors = ApiClient.json(doctorsReply).getAsJsonArray();
            if (doctors.size() == 0) {
                request.setAttribute("errorMessage", "No doctors are available.");
                response.setStatus(404);
                request.getRequestDispatcher("/error.jsp").forward(request, response);
                return;
            }
            int doctorId;
            String selected = request.getParameter("doctor_id");
            if (selected == null && doctors.size() > 0) doctorId = doctors.get(0).getAsJsonObject().get("doctor_id").getAsInt();
            else {
                try { doctorId = Integer.parseInt(selected); if (doctorId <= 0) throw new NumberFormatException(); }
                catch (NumberFormatException e) { response.sendRedirect("DoctorServlet"); return; }
            }
            String day = request.getParameter("date");
            if (day == null || day.isBlank()) day = LocalDate.now().toString();
            HttpResponse<String> appointmentsReply = ApiClient.get("appointment", "/api/appointments?doctor_id=" + doctorId + "&date=" + URLEncoder.encode(day, StandardCharsets.UTF_8));
            if (appointmentsReply.statusCode() != 200) { ApiClient.showError(request, response, appointmentsReply); return; }
            request.setAttribute("doctors", doctors);
            request.setAttribute("doctorId", doctorId);
            request.setAttribute("date", day);
            request.setAttribute("appointments", ApiClient.json(appointmentsReply).getAsJsonArray());
            request.getRequestDispatcher("/doctor.jsp").forward(request, response);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt(); ApiClient.showUnavailable(request, response);
        } catch (IOException | RuntimeException e) {
            ApiClient.showUnavailable(request, response);
        }
    }
}
