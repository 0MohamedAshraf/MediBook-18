package com.medibook.web;

import com.google.gson.JsonObject;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.net.http.HttpResponse;

@WebServlet("/QuoteServlet")
public class QuoteServlet extends HttpServlet {
    @Override protected void doGet(HttpServletRequest request, HttpServletResponse response) throws ServletException, IOException {
        if (request.getSession(false) == null || request.getSession(false).getAttribute("patient_id") == null) {
            response.sendRedirect("login.jsp"); return;
        }
        int doctorId, slotId;
        try {
            doctorId = Integer.parseInt(request.getParameter("doctor_id"));
            slotId = Integer.parseInt(request.getParameter("slot_id"));
            if (doctorId <= 0 || slotId <= 0) throw new NumberFormatException();
        } catch (NumberFormatException e) {
            response.sendRedirect("DoctorServlet"); return;
        }
        try {
            HttpResponse<String> doctorReply = ApiClient.get("doctor", "/api/doctors/" + doctorId);
            if (doctorReply.statusCode() != 200) { ApiClient.showError(request, response, doctorReply); return; }
            HttpResponse<String> slotReply = ApiClient.get("doctor", "/api/slots/" + slotId);
            if (slotReply.statusCode() != 200) { ApiClient.showError(request, response, slotReply); return; }
            JsonObject doctor = ApiClient.json(doctorReply).getAsJsonObject();
            JsonObject slot = ApiClient.json(slotReply).getAsJsonObject();
            if (slot.get("doctor_id").getAsInt() != doctorId || !"AVAILABLE".equals(slot.get("status").getAsString())) {
                request.setAttribute("errorMessage", "This slot is no longer available.");
                response.setStatus(409);
                request.getRequestDispatcher("/error.jsp").forward(request, response); return;
            }
            JsonObject body = new JsonObject();
            body.addProperty("patient_id", (Integer) request.getSession(false).getAttribute("patient_id"));
            body.addProperty("doctor_id", doctorId);
            HttpResponse<String> quoteReply = ApiClient.post("billing", "/api/billing/quote", body);
            if (quoteReply.statusCode() != 200) { ApiClient.showError(request, response, quoteReply); return; }
            request.setAttribute("doctor", doctor);
            request.setAttribute("slot", slot);
            request.setAttribute("quote", ApiClient.json(quoteReply).getAsJsonObject());
            request.getRequestDispatcher("/book.jsp").forward(request, response);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt(); ApiClient.showUnavailable(request, response);
        } catch (IOException | RuntimeException e) {
            ApiClient.showUnavailable(request, response);
        }
    }
}
