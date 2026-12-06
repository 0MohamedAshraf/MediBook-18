package com.medibook.web;

import com.google.gson.JsonArray;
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

@WebServlet("/SlotServlet")
public class SlotServlet extends HttpServlet {
    @Override protected void doGet(HttpServletRequest request, HttpServletResponse response) throws ServletException, IOException {
        if (request.getSession(false) == null || request.getSession(false).getAttribute("patient_id") == null) {
            response.sendRedirect("login.jsp"); return;
        }
        int doctorId;
        try { doctorId = Integer.parseInt(request.getParameter("doctor_id")); if (doctorId <= 0) throw new NumberFormatException(); }
        catch (NumberFormatException e) { response.sendRedirect("DoctorServlet"); return; }
        String date = request.getParameter("date");
        String path = "/api/doctors/" + doctorId + "/slots";
        if (date != null && !date.isBlank()) path += "?date=" + URLEncoder.encode(date, StandardCharsets.UTF_8);
        try {
            HttpResponse<String> doctorReply = ApiClient.get("doctor", "/api/doctors/" + doctorId);
            if (doctorReply.statusCode() != 200) { ApiClient.showError(request, response, doctorReply); return; }
            HttpResponse<String> slotReply = ApiClient.get("doctor", path);
            if (slotReply.statusCode() != 200) { ApiClient.showError(request, response, slotReply); return; }
            JsonObject doctor = ApiClient.json(doctorReply).getAsJsonObject();
            JsonArray slots = ApiClient.json(slotReply).getAsJsonArray();
            request.setAttribute("doctorId", doctorId);
            request.setAttribute("doctorName", Html.escape(doctor.get("name").getAsString()));
            request.setAttribute("doctorSpecialty", Html.escape(doctor.get("specialty").getAsString()));
            request.setAttribute("doctorRoom", Html.escape(doctor.get("room").getAsString()));
            request.setAttribute("doctorFee", String.format(java.util.Locale.US, "%.2f", doctor.get("consultation_fee").getAsDouble()));
            request.setAttribute("doctorImage", doctorId == 1 ? "assets/doctor-1.png" : "assets/doctor-placeholder.svg");
            request.setAttribute("selectedDate", date == null ? "" : Html.escape(date));
            request.setAttribute("slots", slots);
            request.setAttribute("noSlots", slots.size() == 0);
            request.getRequestDispatcher("/slots.jsp").forward(request, response);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt(); ApiClient.showUnavailable(request, response);
        } catch (IOException | RuntimeException e) {
            ApiClient.showUnavailable(request, response);
        }
    }
}
