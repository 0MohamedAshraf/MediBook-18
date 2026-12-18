<%@ page import="com.medibook.web.Html" %>
<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<% if (session.getAttribute("patient_id") == null) { response.sendRedirect("login.jsp"); return; } if (request.getAttribute("doctors") == null) { response.sendRedirect("DoctorServlet"); return; } %>
<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8"/>
<meta content="width=device-width, initial-scale=1.0" name="viewport"/>
<title>Find a Doctor ? <%= com.medibook.web.AppConfig.CLINIC_NAME %></title>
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
<!-- Authenticated Navigation Bar -->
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
<a aria-current="page" class="font-body text-label-lg text-primary border-b-2 border-accent py-1" data-design-text-token="label-lg" href="DoctorServlet">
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
<main class="flex-1">
<!-- Hero Section -->
<section class="bg-primary text-on-primary border-b border-outline">
<div class="max-w-7xl mx-auto px-6 md:px-10 py-12 md:py-16 grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-12 items-center">
<div class="lg:col-span-6 flex flex-col gap-5">
<div class="flex items-center gap-3">
<span aria-hidden="true" class="w-8 h-px bg-accent"></span>
<span class="font-body text-label-sm uppercase tracking-widest text-accent" data-design-text-token="label-sm">
              PERSONALIZED HEALTHCARE
            </span>
</div>
<h1 class="font-headline text-display-lg-mobile md:text-display-lg text-on-primary text-balance" data-design-text-token="display-lg">
            Exceptional doctors. Personalized care.
          </h1>
<p class="font-body text-body-lg text-on-primary/90 max-w-prose text-pretty" data-design-text-token="body-lg">
            Discover our board-certified specialists across Cardiology, ENT, Dermatology, Pediatrics, and Dentistry, and view upcoming consultation hours at <%= com.medibook.web.AppConfig.CLINIC_NAME %>.
          </p>
</div>
<div class="lg:col-span-6">
<div class="rounded-lg overflow-hidden border border-accent/30 aspect-[4/3]">
<img alt="Serene private medical consultation suite at MediBook" class="w-full h-full object-cover" onerror="this.style.display='none'" src="https://lh3.googleusercontent.com/aida/ALJJyrDkrDa53rLoknwdlQD9sfBvUoBCrlgjkCgGdlELvr0zZFjRK3XkO0V6FzCl-ef0CpFq8QAucUsEjiobxSJ9aYnbwYuXbUnELTCbA6CrI_b7KpILzIwl3Uq2h4AoSwFp3HT8rXn1Xq42IKciOYf88KC4-oWm5zGcfmHwTmyRuJ56q4g6tcJ0seDTtNLqRelJigSgAUpE31UbhfsFa81lyAv6XM6E3V1a7io028Js_OLtGOxXhJ36iHwNOfW4aLrKExp_sw"/>
</div>
</div>
</div>
</section>
<!-- Doctor Discovery Section -->
<section class="max-w-7xl mx-auto px-6 md:px-10 py-12 md:py-16 flex flex-col gap-8">
<div class="flex flex-col md:flex-row md:items-end justify-between gap-4 border-b border-outline pb-6">
<div class="flex flex-col gap-2">
<h2 class="font-headline text-headline-lg-mobile md:text-headline-lg text-on-surface" data-design-text-token="headline-lg">
            Meet our specialists
          </h2>
<p class="font-body text-body-md text-on-surface-variant" data-design-text-token="body-md">
            Select a medical specialty to filter available physicians.
          </p>
</div>
<!-- Subtle State Preview Control for QA/Review -->

</div>
<!-- Specialty Filter Chips -->
<div aria-label="Filter by medical specialty" class="flex flex-wrap items-center gap-2.5" role="group">
<a aria-pressed="true" class="filter-chip inline-flex items-center justify-center px-5 py-2.5 min-h-[40px] rounded-full bg-primary text-on-primary border border-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent transition-colors duration-state-change" data-component-id="chip-filter-selected" data-component-type="chip" data-component-variant="filter" data-filter="All" href="DoctorServlet">
<span class="font-body text-label-lg" data-design-text-token="label-lg">All Specialties</span>
</a>
<a aria-pressed="false" class="filter-chip inline-flex items-center justify-center px-5 py-2.5 min-h-[40px] rounded-full bg-surface-white text-on-surface border border-outline hover:border-primary hover:bg-surface-subtle focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent transition-colors duration-state-change" data-component-id="chip-action" data-component-type="chip" data-component-variant="filter" data-filter="Cardiology" href="DoctorServlet?specialty=Cardiology">
<span class="font-body text-label-lg" data-design-text-token="label-lg">Cardiology</span>
</a>
<a aria-pressed="false" class="filter-chip inline-flex items-center justify-center px-5 py-2.5 min-h-[40px] rounded-full bg-surface-white text-on-surface border border-outline hover:border-primary hover:bg-surface-subtle focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent transition-colors duration-state-change" data-component-id="chip-action" data-component-type="chip" data-component-variant="filter" data-filter="ENT" href="DoctorServlet?specialty=ENT">
<span class="font-body text-label-lg" data-design-text-token="label-lg">ENT</span>
</a>
<a aria-pressed="false" class="filter-chip inline-flex items-center justify-center px-5 py-2.5 min-h-[40px] rounded-full bg-surface-white text-on-surface border border-outline hover:border-primary hover:bg-surface-subtle focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent transition-colors duration-state-change" data-component-id="chip-action" data-component-type="chip" data-component-variant="filter" data-filter="Dermatology" href="DoctorServlet?specialty=Dermatology">
<span class="font-body text-label-lg" data-design-text-token="label-lg">Dermatology</span>
</a>
<a aria-pressed="false" class="filter-chip inline-flex items-center justify-center px-5 py-2.5 min-h-[40px] rounded-full bg-surface-white text-on-surface border border-outline hover:border-primary hover:bg-surface-subtle focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent transition-colors duration-state-change" data-component-id="chip-action" data-component-type="chip" data-component-variant="filter" data-filter="Pediatrics" href="DoctorServlet?specialty=Pediatrics">
<span class="font-body text-label-lg" data-design-text-token="label-lg">Pediatrics</span>
</a>
<a aria-pressed="false" class="filter-chip inline-flex items-center justify-center px-5 py-2.5 min-h-[40px] rounded-full bg-surface-white text-on-surface border border-outline hover:border-primary hover:bg-surface-subtle focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent transition-colors duration-state-change" data-component-id="chip-action" data-component-type="chip" data-component-variant="filter" data-filter="Dentistry" href="DoctorServlet?specialty=Dentistry">
<span class="font-body text-label-lg" data-design-text-token="label-lg">Dentistry</span>
</a>
</div>
<!-- API Error State -->

<!-- Empty Results State -->
<div class="bg-surface-white border border-outline rounded-lg p-12 text-center flex flex-col items-center gap-4" id="discovery-empty" style='display:${noDoctors ? "flex" : "none"}'>
<span class="w-12 h-12 rounded-full bg-surface flex items-center justify-center text-primary">
<span aria-hidden="true" class="material-symbols-outlined text-[24px]">person_search</span>
</span>
<div class="flex flex-col gap-1 max-w-md">
<h3 class="font-headline text-headline-sm text-on-surface" data-design-text-token="headline-sm">No specialists found</h3>
<p class="font-body text-body-md text-on-surface-variant" data-design-text-token="body-md">There are currently no specialists matching your selected filter.</p>
</div>
<a class="px-5 py-2.5 rounded-md bg-primary text-on-primary text-label-lg hover:bg-secondary" href="DoctorServlet" id="reset-filters-btn">Show All Specialties</a>
</div>
<!-- Loading Skeleton Grid -->

<!-- Doctor Cards Grid (3 col desktop, 2 col tablet, 1 col mobile) -->
<div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 items-stretch" id="doctors-grid"><% for (com.google.gson.JsonElement item : (com.google.gson.JsonArray) request.getAttribute("doctors")) { com.google.gson.JsonObject d = item.getAsJsonObject(); int id = d.get("doctor_id").getAsInt(); String image = id == 1 ? "assets/doctor-1.png" : "assets/doctor-placeholder.svg"; %>
  <article class="doctor-card bg-surface-white border border-outline rounded-lg overflow-hidden flex flex-col h-full hover:shadow-lg transition-shadow">
    <div class="aspect-[4/3] bg-surface-subtle overflow-hidden"><img src="<%=image%>" alt="Doctor portrait" class="w-full h-full object-cover object-top"></div>
    <div class="p-6 flex flex-col flex-1 gap-4"><header class="flex flex-col gap-1"><span class="font-body text-label-sm uppercase tracking-wider text-secondary"><%=Html.escape(d.get("specialty").getAsString())%></span><h3 class="font-headline text-headline-sm text-on-surface"><%=Html.escape(d.get("name").getAsString())%></h3></header>
      <div class="flex items-center justify-between py-3 border-y border-outline"><div class="flex flex-col"><span class="font-body text-body-sm text-on-surface-variant">Consultation fee</span><span class="font-body text-title-md text-on-surface tabular-nums"><%=String.format(java.util.Locale.US,"%.2f",d.get("consultation_fee").getAsDouble())%> EGP</span></div><div class="flex flex-col text-right"><span class="font-body text-body-sm text-on-surface-variant">Room</span><span class="font-body text-label-lg text-on-surface"><%=Html.escape(d.get("room").getAsString())%></span></div></div>
      <footer class="mt-auto"><a href="SlotServlet?doctor_id=<%=id%>" class="w-full inline-flex items-center justify-center gap-2 px-5 py-3 rounded-md bg-primary text-on-primary hover:bg-secondary">View Availability <span class="material-symbols-outlined">arrow_forward</span></a></footer></div></article>
  <% } %></div>
</section>
</main>
<!-- Shared Clinic Footer -->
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

<script>const selected = new URLSearchParams(location.search).get("specialty") || "All"; document.querySelectorAll(".filter-chip").forEach(chip => { const active = chip.dataset.filter === selected; chip.setAttribute("aria-pressed", String(active)); chip.classList.toggle("bg-primary", active); chip.classList.toggle("text-on-primary", active); chip.classList.toggle("border-primary", active); chip.classList.toggle("bg-surface-white", !active); chip.classList.toggle("text-on-surface", !active); chip.classList.toggle("border-outline", !active); });</script></body></html>
