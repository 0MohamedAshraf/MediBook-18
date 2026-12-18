<%@ page import="com.medibook.web.Html" %>
<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<% if (session.getAttribute("patient_id") == null) { response.sendRedirect("login.jsp"); return; } %>
<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Something went wrong — <%= com.medibook.web.AppConfig.CLINIC_NAME %></title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&amp;family=Playfair+Display:wght@600&amp;display=swap" rel="stylesheet">
<style>body{margin:0;background:#F8F6F0;color:#202824;font-family:Inter,sans-serif}header{padding:24px 6%;background:#102E28;color:white;font-family:'Playfair Display',serif;font-size:22px}main{max-width:560px;margin:12vh auto;background:white;border:1px solid #E3E5DE;border-radius:16px;padding:40px}h1{font-family:'Playfair Display',serif;color:#102E28}p{line-height:1.6}a{color:#245448}</style></head>
<body><header><%= com.medibook.web.AppConfig.CLINIC_NAME %></header><main><h1>We could not complete your request.</h1><p role="alert"><%= Html.escape((String) request.getAttribute("errorMessage")) %></p><a href="javascript:history.back()">Go back</a></main></body></html>
