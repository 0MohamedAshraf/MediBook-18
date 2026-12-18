package com.medibook.web;

import com.google.gson.JsonObject;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.net.http.HttpResponse;

@WebServlet("/BookServlet")
public class BookServlet extends HttpServlet {
    @Override protected void doPost(HttpServletRequest request, HttpServletResponse response) throws ServletException, IOException {
        if (request.getSession(false) == null || request.getSession(false).getAttribute("patient_id") == null) {
            response.sendRedirect("login.jsp"); return;
        }
        request.setCharacterEncoding("UTF-8");
        int doctorId, slotId;
        try {
            doctorId = Integer.parseInt(request.getParameter("doctor_id"));
            slotId = Integer.parseInt(request.getParameter("slot_id"));
            if (doctorId <= 0 || slotId <= 0) throw new NumberFormatException();
        } catch (NumberFormatException e) {
            response.sendRedirect("DoctorServlet"); return;
        }
        String reason = request.getParameter("reason");
        if (reason == null || reason.isBlank()) {
            request.setAttribute("errorMessage", "Please enter a reason for the appointment.");
            response.setStatus(400);
            request.getRequestDispatcher("/error.jsp").forward(request, response); return;
        }
        JsonObject body = new JsonObject();
        body.addProperty("patient_id", (Integer) request.getSession(false).getAttribute("patient_id"));
        body.addProperty("doctor_id", doctorId);
        body.addProperty("slot_id", slotId);
        body.addProperty("reason", reason.trim());
        try {
            HttpResponse<String> reply = ApiClient.post("appointment", "/api/appointments/book", body);
            if (reply.statusCode() != 201) { ApiClient.showError(request, response, reply); return; }
            request.setAttribute("booking", ApiClient.json(reply).getAsJsonObject());
            request.getRequestDispatcher("/confirmation.jsp").forward(request, response);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt(); ApiClient.showUnavailable(request, response);
        } catch (IOException | RuntimeException e) {
            ApiClient.showUnavailable(request, response);
        }
    }
}
