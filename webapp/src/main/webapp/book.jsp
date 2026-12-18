<%@ page import="com.medibook.web.Html,com.medibook.web.AppConfig,com.google.gson.JsonObject,java.util.Locale" %>
<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<% if (session.getAttribute("patient_id") == null) { response.sendRedirect("login.jsp"); return; }
   if (request.getAttribute("quote") == null) { response.sendRedirect("DoctorServlet"); return; }
   JsonObject doctor = (JsonObject) request.getAttribute("doctor");
   JsonObject slot = (JsonObject) request.getAttribute("slot");
   JsonObject quote = (JsonObject) request.getAttribute("quote");
   int doctorId = doctor.get("doctor_id").getAsInt();
   int slotId = slot.get("slot_id").getAsInt(); %>
<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Review booking — <%= AppConfig.CLINIC_NAME %></title>
<script src="https://cdn.tailwindcss.com"></script></head>
<body class="min-h-screen bg-[#F8F6F0] text-[#202824] font-sans">
<header class="bg-white border-b border-[#E3E5DE]"><div class="max-w-5xl mx-auto px-6 py-5 flex items-center justify-between"><a class="font-serif text-2xl font-semibold text-[#102E28]" href="DoctorServlet"><%= AppConfig.CLINIC_NAME %></a><span class="text-sm text-[#474743]">Signed in as <%= Html.escape((String) session.getAttribute("patient_name")) %></span></div></header>
<main class="max-w-3xl mx-auto px-6 py-10">
<a class="text-[#245448] hover:underline" href="SlotServlet?doctor_id=<%= doctorId %>">← Back to available times</a>
<h1 class="font-serif text-4xl text-[#102E28] mt-8 mb-2">Review your booking</h1>
<p class="text-[#474743] mb-8">Check the visit and price before confirming.</p>
<section class="bg-white border border-[#E3E5DE] rounded-2xl p-6 mb-6 shadow-sm">
<h2 class="font-serif text-2xl mb-4">Visit details</h2>
<dl class="grid sm:grid-cols-2 gap-4"><div><dt class="text-sm text-[#666]">Doctor</dt><dd class="font-semibold"><%= Html.escape(doctor.get("name").getAsString()) %></dd></div>
<div><dt class="text-sm text-[#666]">Specialty</dt><dd><%= Html.escape(doctor.get("specialty").getAsString()) %></dd></div>
<div><dt class="text-sm text-[#666]">Date and time</dt><dd><%= Html.escape(slot.get("slot_date").getAsString()) %> at <%= Html.escape(slot.get("start_time").getAsString()) %></dd></div>
<div><dt class="text-sm text-[#666]">Room</dt><dd><%= Html.escape(doctor.get("room").getAsString()) %></dd></div></dl></section>
<section class="bg-white border border-[#E3E5DE] rounded-2xl p-6 mb-6 shadow-sm"><h2 class="font-serif text-2xl mb-4">Price breakdown</h2>
<dl class="space-y-3"><div class="flex justify-between"><dt>Consultation</dt><dd><%= String.format(Locale.US,"%.2f",quote.get("consultation_fee").getAsDouble()) %> EGP</dd></div>
<div class="flex justify-between"><dt>Loyalty discount</dt><dd>−<%= String.format(Locale.US,"%.2f",quote.get("loyalty_discount").getAsDouble()) %> EGP</dd></div>
<div class="flex justify-between"><dt>Insurance covered <% if (!quote.get("insurance_plan").isJsonNull()) { %>(<%= Html.escape(quote.get("insurance_plan").getAsString()) %>)<% } %></dt><dd>−<%= String.format(Locale.US,"%.2f",quote.get("insurance_covered").getAsDouble()) %> EGP</dd></div>
<div class="flex justify-between"><dt>Booking fee</dt><dd><%= String.format(Locale.US,"%.2f",quote.get("booking_fee").getAsDouble()) %> EGP</dd></div>
<div class="flex justify-between border-t pt-4 text-xl font-semibold text-[#102E28]"><dt>Total to pay</dt><dd><%= String.format(Locale.US,"%.2f",quote.get("total").getAsDouble()) %> EGP</dd></div></dl></section>
<form action="BookServlet" method="post" class="bg-white border border-[#E3E5DE] rounded-2xl p-6 shadow-sm">
<input type="hidden" name="doctor_id" value="<%= doctorId %>"><input type="hidden" name="slot_id" value="<%= slotId %>">
<label for="reason" class="block font-semibold mb-2">Reason for visit</label><textarea id="reason" name="reason" required maxlength="255" rows="3" class="w-full rounded-lg border border-[#ABB8AF] p-3 focus:outline-none focus:ring-2 focus:ring-[#C4A572]" placeholder="Briefly describe your concern"></textarea>
<button type="submit" class="mt-5 w-full sm:w-auto px-6 py-3 rounded-lg bg-[#102E28] text-white hover:bg-[#245448] font-semibold">Confirm booking</button>
</form></main></body></html>
