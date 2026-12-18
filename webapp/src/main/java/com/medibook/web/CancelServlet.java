package com.medibook.web;

import com.google.gson.JsonObject;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.net.http.HttpResponse;

@WebServlet("/CancelServlet")
public class CancelServlet extends HttpServlet {
    @Override protected void doPost(HttpServletRequest request, HttpServletResponse response) throws ServletException, IOException {
        if (request.getSession(false) == null || request.getSession(false).getAttribute("patient_id") == null) {
            response.sendRedirect("login.jsp"); return;
        }
        int id;
        try { id = Integer.parseInt(request.getParameter("appointment_id")); if (id <= 0) throw new NumberFormatException(); }
        catch (NumberFormatException e) { response.sendRedirect("MyAppointmentsServlet"); return; }
        try {
            HttpResponse<String> current = ApiClient.get("appointment", "/api/appointments/" + id);
            if (current.statusCode() != 200) { ApiClient.showError(request, response, current); return; }
            JsonObject appointment = ApiClient.json(current).getAsJsonObject();
            if (appointment.get("patient_id").getAsInt() != (Integer) request.getSession(false).getAttribute("patient_id")) {
                response.sendError(403); return;
            }
            HttpResponse<String> reply = ApiClient.put("appointment", "/api/appointments/" + id + "/cancel", null);
            if (reply.statusCode() != 200) { ApiClient.showError(request, response, reply); return; }
            response.sendRedirect("MyAppointmentsServlet");
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt(); ApiClient.showUnavailable(request, response);
        } catch (IOException | RuntimeException e) {
            ApiClient.showUnavailable(request, response);
        }
    }
}
