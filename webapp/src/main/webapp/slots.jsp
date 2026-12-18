<%@ page import="com.medibook.web.Html" %>
<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<% if (session.getAttribute("patient_id") == null) { response.sendRedirect("login.jsp"); return; } if (request.getAttribute("slots") == null) { response.sendRedirect("DoctorServlet"); return; } %>
<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8"/>
<meta content="width=device-width, initial-scale=1.0" name="viewport"/>
<title>Doctor Availability ? <%= com.medibook.web.AppConfig.CLINIC_NAME %></title>
<script src="https://cdn.tailwindcss.com?plugins=forms,container-queries"></script>
<script id="tailwind-config">/** @type {import('tailwindcss').Config} */
globalThis.tailwind = globalThis.tailwind || {};
globalThis.tailwind.config = {
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        'primary': '#102E28',
        'on-primary': '#FFFFFF',
        'secondary': '#245448',
        'on-secondary': '#FFFFFF',
        'accent': '#C4A572',
        'accent-tint': '#FFEED8',
        'surface': '#F8F6F0',
        'on-surface': '#202824',
        'surface-white': '#FFFFFF',
        'on-surface-white': '#202824',
        'surface-subtle': '#F3F1EB',
        'on-surface-subtle': '#202824',
        'muted': '#78847D',
        'on-surface-variant': '#474743',
        'outline': '#E3E5DE',
        'success': '#287A55',
        'on-success': '#FFFFFF',
        'success-container': '#EBF5F0',
        'on-success-container': '#102E28',
        'error': '#B42318',
        'on-error': '#FFFFFF',
        'error-container': '#FEF3F2',
        'on-error-container': '#93000A',
      },
      borderRadius: {
        'sm': '4px',
        'DEFAULT': '8px',
        'md': '12px',
        'lg': '16px',
        'xl': '24px',
        'full': '9999px',
      },
      spacing: {
        'gutter-xs': '4px',
        'gutter-sm': '8px',
        'gutter-md': '16px',
        'gutter-lg': '24px',
        'gutter-xl': '32px',
        'section': '48px',
        'section-lg': '64px',
        'page-margin': '24px',
      },
      fontFamily: {
        'display': ['"Playfair Display"', 'sans-serif'],
        'headline': ['"Playfair Display"', 'sans-serif'],
        'title': ['"Inter"', 'sans-serif'],
        'body': ['"Inter"', 'sans-serif'],
        'label': ['"Inter"', 'sans-serif'],
      },
      fontSize: {
        'display-lg': ['48px', { lineHeight: '56px', letterSpacing: '-0.5px', fontWeight: '600' }],
        'display-lg-mobile': ['32px', { lineHeight: '40px', letterSpacing: '-0.25px', fontWeight: '600' }],
        'headline-lg': ['36px', { lineHeight: '44px', letterSpacing: '-0.35px', fontWeight: '600' }],
        'headline-lg-mobile': ['28px', { lineHeight: '36px', letterSpacing: '-0.2px', fontWeight: '600' }],
        'headline-md': ['28px', { lineHeight: '36px', letterSpacing: '-0.2px', fontWeight: '600' }],
        'headline-sm': ['22px', { lineHeight: '30px', letterSpacing: '-0.1px', fontWeight: '600' }],
        'title-lg': ['18px', { lineHeight: '26px', letterSpacing: '-0.1px', fontWeight: '600' }],
        'title-md': ['16px', { lineHeight: '24px', letterSpacing: '0px', fontWeight: '600' }],
        'body-lg': ['16px', { lineHeight: '26px', letterSpacing: '0px', fontWeight: '400' }],
        'body-md': ['14px', { lineHeight: '22px', letterSpacing: '0px', fontWeight: '400' }],
        'body-sm': ['12px', { lineHeight: '18px', letterSpacing: '0.1px', fontWeight: '400' }],
        'label-lg': ['14px', { lineHeight: '20px', letterSpacing: '0.1px', fontWeight: '500' }],
        'label-md': ['12px', { lineHeight: '16px', letterSpacing: '0.4px', fontWeight: '500' }],
        'label-sm': ['11px', { lineHeight: '16px', letterSpacing: '0.8px', fontWeight: '600' }],
      },
      transitionDuration: {
        'state-change': '150ms',
        'surface-enter': '220ms',
        'surface-exit': '150ms',
      },
      transitionDelay: {
        'state-change': '0ms',
        'surface-enter': '0ms',
        'surface-exit': '0ms',
      },
      transitionTimingFunction: {
        'state-change': 'ease-out',
        'surface-enter': 'cubic-bezier(0.2, 0, 0, 1)',
        'surface-exit': 'cubic-bezier(0.3, 0, 1, 1)',
      },
    },
  },
};
if (typeof module !== 'undefined') module.exports = globalThis.tailwind.config;
</script>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&amp;family=Playfair+Display:wght@500;600;700&amp;display=swap" rel="stylesheet"/>
<link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&amp;display=block" rel="stylesheet"/>
<style>.material-symbols-outlined, .material-symbols-rounded, .material-symbols-sharp, .material-icons { display: inline-block; width: 1em; height: 1em; line-height: 1 !important; box-sizing: content-box; overflow: hidden; white-space: nowrap; direction: ltr; vertical-align: middle; }</style>
</head>
<body class="bg-surface text-on-surface font-body antialiased flex flex-col min-h-[1024px]" data-stitch-vh="min-h-[1024px]===min-h-screen">
<!-- Authenticated Navigation Bar (identical shell to index.jsp) -->
<header class="bg-surface-white border-b border-outline sticky top-0 z-30">
<div class="max-w-7xl mx-auto px-6 md:px-10 h-20 flex items-center justify-between gap-4">
<div class="flex items-center gap-8">
<a class="inline-flex items-center gap-3 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent rounded" href="DoctorServlet">
<span class="w-9 h-9 rounded-full bg-primary flex items-center justify-center">
<span class="font-headline text-title-md text-accent">M</span>
</span>
<div class="flex flex-col">
<span class="font-headline text-title-lg text-primary leading-tight" data-design-text-token="title-lg"><%= com.medibook.web.AppConfig.CLINIC_NAME %></span>
<span class="font-body text-label-sm text-secondary uppercase tracking-wider hidden sm:block" data-design-text-token="label-sm"><%= com.medibook.web.AppConfig.CLINIC_NAME %></span>
</div>
</a>
<nav aria-label="Primary navigation" class="hidden md:flex items-center gap-6">
<a class="font-body text-label-lg text-on-surface-variant hover:text-primary py-1 transition-colors" data-design-text-token="label-lg" href="DoctorServlet">
            Find a Doctor
          </a>
<a class="font-body text-label-lg text-on-surface-variant hover:text-primary py-1" href="MyAppointmentsServlet">My appointments</a>
<a class="font-body text-label-lg text-on-surface-variant hover:text-primary py-1" href="DoctorDashboardServlet">Doctor dashboard</a>
</nav>
</div>
<!-- Patient Name & Account Indicator -->
<div class="flex items-center gap-4">
<div class="flex items-center gap-3 px-3 py-1.5 rounded-full bg-surface border border-outline">
<span class="w-7 h-7 rounded-full bg-primary text-on-primary flex items-center justify-center font-body text-label-md"><%= Html.escape((String) session.getAttribute("patient_initial")) %></span>
<span class="font-body text-label-lg text-on-surface hidden sm:inline" data-design-text-token="label-lg"><%= Html.escape((String) session.getAttribute("patient_name")) %></span>
</div>

</div>
</div>
</header>
<main class="flex-1 max-w-7xl w-full mx-auto px-6 md:px-10 py-8 md:py-12 flex flex-col gap-8">
<!-- Breadcrumb & Back Link -->
<div class="flex flex-wrap items-center justify-between gap-4">
<nav aria-label="Breadcrumb" class="flex items-center gap-2 text-body-sm text-on-surface-variant">
<a class="hover:text-primary transition-colors" href="DoctorServlet">Doctors</a>
<span aria-hidden="true">/</span>
<span aria-current="page" class="text-on-surface font-medium">Availability</span>
</nav>
<a class="inline-flex items-center gap-2 text-label-lg text-primary hover:text-secondary transition-colors" href="DoctorServlet">
<span aria-hidden="true" class="material-symbols-outlined text-[18px]">arrow_back</span>
<span data-design-text-token="label-lg">Back to Doctors</span>
</a>
</div>
<div class="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
<!-- Doctor Profile Summary Card -->
<aside class="lg:col-span-4">
<article class="bg-surface-white border border-outline rounded-lg overflow-hidden flex flex-col" data-component-id="card-elevated" data-component-type="card" data-component-variant="elevated">
<div class="aspect-[4/3] bg-surface-subtle overflow-hidden">
<img alt="Doctor portrait" class="w-full h-full object-cover object-top" src="${doctorImage}"/>
</div>
<div class="p-6 flex flex-col gap-4">
<header class="flex flex-col gap-1">
<span class="font-body text-label-sm uppercase tracking-wider text-secondary" data-design-text-token="label-sm">${doctorSpecialty}</span>
<h2 class="font-headline text-headline-md text-on-surface" data-design-text-token="headline-md">${doctorName}</h2>
</header>
<div class="pt-4 border-t border-outline flex flex-col gap-3">
<div class="flex items-center justify-between">
<span class="font-body text-body-md text-on-surface-variant" data-design-text-token="body-md">Room</span>
<span class="font-body text-label-lg text-on-surface tabular-nums" data-design-text-token="label-lg">${doctorRoom}</span>
</div>
<div class="flex items-center justify-between">
<span class="font-body text-body-md text-on-surface-variant" data-design-text-token="body-md">Consultation fee</span>
<span class="font-body text-title-md text-on-surface tabular-nums" data-design-text-token="title-md">${doctorFee} EGP</span>
</div>
</div>
</div>
</article>
</aside>
<!-- Availability & Time Slots Section -->
<section class="lg:col-span-8 flex flex-col gap-6">
<header class="flex flex-col md:flex-row md:items-end justify-between gap-4 border-b border-outline pb-6">
<div class="flex flex-col gap-2">
<span class="font-body text-label-sm uppercase tracking-widest text-secondary" data-design-text-token="label-sm">Clinic Schedule</span>
<h1 class="font-headline text-headline-lg-mobile md:text-headline-lg text-on-surface text-balance" data-design-text-token="headline-lg">
              Find a time that works for you.
            </h1>
</div>
<!-- Optional Date Filter & State Preview -->
<div class="flex flex-wrap items-center gap-3">
<form action="SlotServlet" class="flex gap-2 items-end" method="get"><input name="doctor_id" type="hidden" value="${doctorId}"/><label class="flex flex-col gap-1">
<span class="font-body text-label-md text-on-surface-variant" data-design-text-token="label-md">Filter by date</span>
<input class="min-h-[40px] px-3.5 py-2 rounded-md bg-surface-white border border-outline text-body-sm text-on-surface" name="date" type="date" value="${selectedDate}"></input>
</label><button class="px-4 py-2 rounded-md bg-primary text-on-primary" type="submit">Apply</button></form>

</div>
</header>
<!-- Service Unavailable Error State -->

<!-- No Available Slots Empty State -->
<div class="bg-surface-white border border-outline rounded-lg p-12 text-center flex flex-col items-center gap-4" id="slots-empty" style='display:${noSlots ? "flex" : "none"}'>
<span class="w-12 h-12 rounded-full bg-surface flex items-center justify-center text-primary">
<span aria-hidden="true" class="material-symbols-outlined text-[24px]">event_busy</span>
</span>
<div class="flex flex-col gap-1 max-w-md">
<h2 class="font-headline text-headline-sm text-on-surface" data-design-text-token="headline-sm">No available slots</h2>
<p class="font-body text-body-md text-on-surface-variant" data-design-text-token="body-md">There are no open consultation times for the selected date. Try viewing all upcoming dates or choosing another specialist.</p>
</div>
<a class="px-5 py-2.5 rounded-md bg-primary text-on-primary text-label-lg hover:bg-secondary" href="SlotServlet?doctor_id=${doctorId}" id="clear-date-filter">Show All Dates</a>
</div>
<!-- Loading Skeleton State -->

<!-- Available Time Slots Grouped by Date -->
<div class="flex flex-col gap-8" id="slots-list"><% String previousDate = ""; for (com.google.gson.JsonElement item : (com.google.gson.JsonArray) request.getAttribute("slots")) { com.google.gson.JsonObject slot = item.getAsJsonObject(); String slotDate = slot.get("slot_date").getAsString(); if (!slotDate.equals(previousDate)) { if (!previousDate.isEmpty()) { %></div></div><% } previousDate = slotDate; %><div class="date-group flex flex-col gap-4"><h2 class="font-headline text-headline-sm text-on-surface"><%=Html.escape(java.time.LocalDate.parse(slotDate).format(java.time.format.DateTimeFormatter.ofPattern("EEEE, d MMMM yyyy", java.util.Locale.ENGLISH)))%></h2><div class="grid grid-cols-1 sm:grid-cols-2 gap-4"><% } %><div class="bg-surface-white border border-outline rounded-md p-4 flex items-center justify-between"><div class="flex items-center gap-3"><span class="w-10 h-10 rounded-full bg-surface flex items-center justify-center text-primary"><span class="material-symbols-outlined">schedule</span></span><div><p class="font-body text-title-md text-on-surface tabular-nums"><%=Html.escape(slot.get("start_time").getAsString())%></p><p class="font-body text-body-sm text-on-surface-variant">Consultation</p></div></div><a class="px-4 py-2 rounded-md bg-primary text-on-primary text-label-md hover:bg-secondary" href="QuoteServlet?doctor_id=${doctorId}&amp;slot_id=<%=slot.get("slot_id").getAsInt()%>">Book</a></div><% } if (!previousDate.isEmpty()) { %></div></div><% } %></div>
</section>
</div>
</main>
<!-- Shared Clinic Footer (identical to index.jsp) -->
<footer class="bg-surface-white border-t border-outline mt-auto">
<div class="max-w-7xl mx-auto px-6 md:px-10 py-8 flex flex-col sm:flex-row items-center justify-between gap-4">
<div class="flex items-center gap-2">
<span class="font-headline text-title-md text-primary"><%= com.medibook.web.AppConfig.CLINIC_NAME %></span>
<span class="text-muted">·</span>
<span class="font-body text-body-sm text-on-surface-variant" data-design-text-token="body-sm"><%= com.medibook.web.AppConfig.CLINIC_NAME %> Private Healthcare Clinic</span>
</div>
<p class="font-body text-body-sm text-on-surface-variant" data-design-text-token="body-sm">
        MediBook · Clinic Appointment System
      </p>
</div>
</footer>

</body></html>
