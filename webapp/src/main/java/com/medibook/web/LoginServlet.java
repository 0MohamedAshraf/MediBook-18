package com.medibook.web;

import com.google.gson.JsonObject;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.net.http.HttpResponse;

@WebServlet("/LoginServlet")
public class LoginServlet extends HttpServlet {
    @Override protected void doPost(HttpServletRequest request, HttpServletResponse response) throws ServletException, IOException {
        request.setCharacterEncoding("UTF-8");
        JsonObject body = new JsonObject();
        body.addProperty("email", request.getParameter("email"));
        body.addProperty("password", request.getParameter("password"));
        try {
            HttpResponse<String> reply = ApiClient.post("patient", "/api/patients/login", body);
            if (reply.statusCode() == 200) {
                JsonObject patient = ApiClient.json(reply).getAsJsonObject();
                request.getSession().setAttribute("patient_id", patient.get("patient_id").getAsInt());
                String name = patient.get("name").getAsString();
                request.getSession().setAttribute("patient_name", name);
                request.getSession().setAttribute("patient_initial", name.isBlank() ? "P" : name.substring(0, 1).toUpperCase(java.util.Locale.ROOT));
                response.sendRedirect("DoctorServlet");
            } else {
                request.setAttribute("errorMessage", Html.escape(ApiClient.errorMessage(reply)));
                response.setStatus(reply.statusCode());
                request.getRequestDispatcher("/login.jsp").forward(request, response);
            }
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt(); showUnavailable(request, response);
        } catch (IOException | RuntimeException e) {
            showUnavailable(request, response);
        }
    }

    private void showUnavailable(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        request.setAttribute("errorMessage", "This service is temporarily unavailable, please try again");
        response.setStatus(503);
        request.getRequestDispatcher("/login.jsp").forward(request, response);
    }
}
