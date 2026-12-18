package com.medibook.web;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.net.http.HttpResponse;

@WebServlet("/MyAppointmentsServlet")
public class MyAppointmentsServlet extends HttpServlet {
    @Override protected void doGet(HttpServletRequest request, HttpServletResponse response) throws ServletException, IOException {
        if (request.getSession(false) == null || request.getSession(false).getAttribute("patient_id") == null) {
            response.sendRedirect("login.jsp"); return;
        }
        int patientId = (Integer) request.getSession(false).getAttribute("patient_id");
        try {
            HttpResponse<String> reply = ApiClient.get("patient", "/api/patients/" + patientId + "/appointments");
            if (reply.statusCode() != 200) { ApiClient.showError(request, response, reply); return; }
            JsonObject profile = ApiClient.json(reply).getAsJsonObject();
            JsonArray appointments = profile.getAsJsonArray("appointments");
            for (var element : appointments) {
                JsonObject appointment = element.getAsJsonObject();
                int doctorId = appointment.get("doctor_id").getAsInt();
                int slotId = appointment.get("slot_id").getAsInt();
                HttpResponse<String> doctorReply = ApiClient.get("doctor", "/api/doctors/" + doctorId);
                if (doctorReply.statusCode() != 200) { ApiClient.showError(request, response, doctorReply); return; }
                HttpResponse<String> slotReply = ApiClient.get("doctor", "/api/slots/" + slotId);
                if (slotReply.statusCode() != 200) { ApiClient.showError(request, response, slotReply); return; }
                appointment.add("doctor", ApiClient.json(doctorReply));
                appointment.add("slot", ApiClient.json(slotReply));
                if ("CONFIRMED".equals(appointment.get("status").getAsString())) {
                    HttpResponse<String> slotsReply = ApiClient.get("doctor", "/api/doctors/" + doctorId + "/slots");
                    if (slotsReply.statusCode() != 200) { ApiClient.showError(request, response, slotsReply); return; }
                    appointment.add("available_slots", ApiClient.json(slotsReply));
                }
            }
            request.setAttribute("profile", profile);
            request.setAttribute("appointments", appointments);
            request.getRequestDispatcher("/my-appointments.jsp").forward(request, response);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt(); ApiClient.showUnavailable(request, response);
        } catch (IOException | RuntimeException e) {
            ApiClient.showUnavailable(request, response);
        }
    }
}
