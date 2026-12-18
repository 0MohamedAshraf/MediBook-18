<%@ page import="com.medibook.web.Html,com.medibook.web.AppConfig,com.google.gson.JsonObject,java.util.Locale" %>
<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<% if (session.getAttribute("patient_id") == null) { response.sendRedirect("login.jsp"); return; }
   if (request.getAttribute("booking") == null) { response.sendRedirect("DoctorServlet"); return; }
   JsonObject booking = (JsonObject) request.getAttribute("booking");
   JsonObject doctor = booking.getAsJsonObject("doctor");
   JsonObject slot = booking.getAsJsonObject("slot");
   JsonObject invoice = booking.getAsJsonObject("invoice"); %>
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Booking confirmed — <%= AppConfig.CLINIC_NAME %></title><script src="https://cdn.tailwindcss.com"></script></head>
<body class="min-h-screen bg-[#F8F6F0] text-[#202824] font-sans"><header class="bg-white border-b border-[#E3E5DE]"><div class="max-w-4xl mx-auto px-6 py-5"><a class="font-serif text-2xl font-semibold text-[#102E28]" href="DoctorServlet"><%= AppConfig.CLINIC_NAME %></a></div></header>
<main class="max-w-2xl mx-auto px-6 py-12"><div class="bg-white border border-[#E3E5DE] rounded-2xl p-8 shadow-sm">
<div class="w-14 h-14 rounded-full bg-[#EBF5F0] text-[#287A55] text-3xl flex items-center justify-center mb-5">✓</div>
<h1 class="font-serif text-4xl text-[#102E28] mb-2">Appointment confirmed</h1><p class="text-[#474743] mb-7">Your booking number is <strong>#<%= booking.get("appointment_id").getAsInt() %></strong>.</p>
<dl class="space-y-4"><div class="flex justify-between border-b pb-3"><dt>Doctor</dt><dd class="font-semibold"><%= Html.escape(doctor.get("name").getAsString()) %></dd></div>
<div class="flex justify-between border-b pb-3"><dt>Room</dt><dd><%= Html.escape(doctor.get("room").getAsString()) %></dd></div>
<div class="flex justify-between border-b pb-3"><dt>Date</dt><dd><%= Html.escape(slot.get("slot_date").getAsString()) %></dd></div>
<div class="flex justify-between border-b pb-3"><dt>Time</dt><dd><%= Html.escape(slot.get("start_time").getAsString()) %></dd></div>
<div class="flex justify-between border-b pb-3 text-xl font-semibold text-[#102E28]"><dt>Total to pay</dt><dd><%= String.format(Locale.US,"%.2f",invoice.get("total").getAsDouble()) %> EGP</dd></div>
<div class="flex justify-between"><dt>Notification</dt><dd><%= Html.escape(booking.get("notification").getAsString()) %></dd></div></dl>
<% if ("FAILED".equals(booking.get("notification").getAsString())) { %><p class="mt-5 rounded-lg bg-[#FFF4E4] p-3 text-sm">Your appointment is confirmed, but the notification could not be sent.</p><% } %>
<div class="flex flex-wrap gap-3 mt-8"><a href="MyAppointmentsServlet" class="inline-block px-6 py-3 rounded-lg bg-[#102E28] text-white hover:bg-[#245448]">My appointments</a><a href="DoctorServlet" class="inline-block px-6 py-3 rounded-lg border border-[#102E28] text-[#102E28]">Find another doctor</a></div>
</div></main></body></html>
