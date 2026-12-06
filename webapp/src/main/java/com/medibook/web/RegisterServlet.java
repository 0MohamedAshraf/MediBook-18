package com.medibook.web;

import com.google.gson.JsonObject;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.net.http.HttpResponse;

@WebServlet("/RegisterServlet")
public class RegisterServlet extends HttpServlet {
    @Override protected void doPost(HttpServletRequest request, HttpServletResponse response) throws ServletException, IOException {
        request.setCharacterEncoding("UTF-8");
        JsonObject body = new JsonObject();
        body.addProperty("name", request.getParameter("fullName"));
        body.addProperty("email", request.getParameter("email"));
        body.addProperty("phone", request.getParameter("phone"));
        body.addProperty("password", request.getParameter("password"));
        String plan = request.getParameter("insurancePlan");
        if (plan != null && !plan.isBlank()) body.addProperty("insurance_plan_code", plan);
        try {
            HttpResponse<String> reply = ApiClient.post("patient", "/api/patients/register", body);
            if (reply.statusCode() == 201) response.sendRedirect("login.jsp?registered=1");
            else {
                request.setAttribute("errorMessage", Html.escape(ApiClient.errorMessage(reply)));
                response.setStatus(reply.statusCode());
                request.getRequestDispatcher("/register.jsp").forward(request, response);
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
        request.getRequestDispatcher("/register.jsp").forward(request, response);
    }
}
