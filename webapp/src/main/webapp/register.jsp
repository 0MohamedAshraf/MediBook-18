<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8"/>
<meta content="width=device-width, initial-scale=1.0" name="viewport"/>
<title>Create Account ? <%= com.medibook.web.AppConfig.CLINIC_NAME %></title>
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
<style>.material-symbols-outlined, .material-symbols-rounded, .material-symbols-sharp, .material-icons { display: inline-block; width: 1em; height: 1em; line-height: 1 !important; box-sizing: content-box; overflow: hidden; white-space: nowrap; direction: ltr; vertical-align: middle; } [hidden] { display: none !important; }</style>
</head>
<body class="bg-surface text-on-surface font-body antialiased">
<main class="min-h-[1024px] grid grid-cols-1 lg:grid-cols-12" data-stitch-vh="min-h-[1024px]===min-h-screen">
<!-- Left Editorial Photography Panel -->
<section class="relative lg:col-span-5 bg-primary text-on-primary flex flex-col justify-between p-8 md:p-12 min-h-[320px] lg:min-h-[1024px] overflow-hidden" data-stitch-vh="lg:min-h-[1024px]===lg:min-h-screen">
<img alt="MediBook private clinic reception lounge" class="absolute inset-0 w-full h-full object-cover" onerror="this.style.display='none'" src="https://lh3.googleusercontent.com/aida/ALJJyrAcQtpmtlyDmKZVwwK-Y6GFvwWTRWhPxv5Nkg6wpWeoFfhKiy3vSicHUkHzeERz57CL0kFix0snaH1mYoZ9royTsVfiVGrWk8246AHIam6QgU91brHIVUNGFb2lyhpA6k5XuJAH0RSGa3FZcrOdQLMOW4fzDka4c3IyvBCVF5-u4a14Jgta7o4Zq8NMdwqc5SUDfa2CkIPgHXn--MG_fE1Bl9PJivEBSQMtbmQ5jovCOwQy0rrQkThKE2jpn83t"/>
<div aria-hidden="true" class="absolute inset-0 bg-primary/85"></div>
<!-- Brand Mark -->
<header class="relative z-10 flex items-center justify-between">
<a class="inline-flex items-center gap-3 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent rounded" href="DoctorServlet">
<span class="w-9 h-9 rounded-full border border-accent/70 flex items-center justify-center bg-primary/80">
<span class="font-headline text-title-md text-accent">M</span>
</span>
<div class="flex flex-col">
<span class="font-headline text-title-lg text-on-primary tracking-tight" data-design-text-token="title-lg"><%= com.medibook.web.AppConfig.CLINIC_NAME %></span>
<span class="font-body text-label-sm text-on-primary/90 uppercase tracking-widest" data-design-text-token="label-sm"><%= com.medibook.web.AppConfig.CLINIC_NAME %> Clinic</span>
</div>
</a>
</header>
<!-- Editorial Headline -->
<div class="relative z-10 mt-12 lg:mt-auto max-w-md flex flex-col gap-4">
<div aria-hidden="true" class="w-12 h-px bg-accent"></div>
<h1 class="font-headline text-display-lg-mobile lg:text-display-lg text-on-primary text-balance" data-design-text-token="display-lg">
          Exceptional care begins here.
        </h1>
<p class="font-body text-body-lg text-on-primary/90 text-pretty" data-design-text-token="body-lg">
          Private, unhurried consultations with leading specialists—designed around your comfort, privacy, and peace of mind.
        </p>
</div>
</section>
<!-- Right Registration Form Panel -->
<section class="lg:col-span-7 flex flex-col justify-center px-6 py-10 md:px-12 lg:px-20 bg-surface">
<div class="w-full max-w-lg mx-auto bg-surface-white border border-outline rounded-lg p-6 md:p-10 flex flex-col gap-6">
<header class="flex flex-col gap-2">
<span class="font-body text-label-sm uppercase tracking-widest text-secondary" data-design-text-token="label-sm">Patient Registration</span>
<h2 class="font-headline text-headline-lg-mobile md:text-headline-lg text-on-surface" data-design-text-token="headline-lg">
            Create your account
          </h2>
<p class="font-body text-body-md text-on-surface-variant" data-design-text-token="body-md">
            Register once to browse specialists and view real-time clinic availability.
          </p>
</header>
<!-- Form-level Error Alert (shown only after a failed submission) -->
<% if (request.getAttribute("errorMessage") != null) { %>
<div class="flex items-start justify-between gap-3 p-4 rounded-md bg-error-container border border-error/30 text-on-error-container" data-component-id="alert-error" data-component-type="alert" data-component-variant="error" id="register-form-alert" role="alert">
<div class="flex items-start gap-3">
<span aria-hidden="true" class="material-symbols-outlined text-[20px] text-error shrink-0 mt-0.5">error</span>
<span class="font-body text-body-md" data-design-text-token="body-md" id="register-form-alert-text">${errorMessage}</span>
</div>
</div>
<% } %>
<!-- Registration Form (JSP: action="RegisterServlet" method="post") -->
<form action="RegisterServlet" class="flex flex-col gap-5" id="register-form" method="post">
<!-- Full Name -->
<label class="flex flex-col gap-1.5" data-component-id="input-field-text" data-component-type="input-field" data-component-variant="text">
<span class="font-body text-label-lg text-on-surface" data-design-text-token="label-lg">Full name</span>
<input aria-describedby="fullName-error" autocomplete="name" class="w-full min-h-[44px] px-4 py-2.5 rounded-md bg-surface-white border border-outline text-body-md text-on-surface placeholder:text-muted focus:border-primary focus:ring-2 focus:ring-accent/40 focus:outline-none transition-colors duration-state-change" id="fullName" name="fullName" placeholder="Nadia El-Sayed" required="" type="text"/>
<span class="font-body text-body-sm text-error flex items-center gap-1.5" data-design-text-token="body-sm" hidden="" id="fullName-error" role="alert">
<span aria-hidden="true" class="material-symbols-outlined text-[16px]">error</span>
<span>Please enter your full name.</span>
</span>
</label>
<!-- Email Address -->
<label class="flex flex-col gap-1.5" data-component-id="input-field-icon" data-component-type="input-field" data-component-variant="with-icon">
<span class="font-body text-label-lg text-on-surface" data-design-text-token="label-lg">Email address</span>
<div class="relative flex items-center">
<span aria-hidden="true" class="material-symbols-outlined text-[20px] text-muted absolute left-3.5 pointer-events-none">mail</span>
<input aria-describedby="email-error" autocomplete="email" class="w-full min-h-[44px] pl-11 pr-4 py-2.5 rounded-md bg-surface-white border border-outline text-body-md text-on-surface placeholder:text-muted focus:border-primary focus:ring-2 focus:ring-accent/40 focus:outline-none transition-colors duration-state-change" id="email" inputmode="email" name="email" placeholder="nadia.elsayed@example.com" required="" type="email"/>
</div>
<span class="font-body text-body-sm text-error flex items-center gap-1.5" data-design-text-token="body-sm" hidden="" id="email-error" role="alert">
<span aria-hidden="true" class="material-symbols-outlined text-[16px]">error</span>
<span id="email-error-text">Enter a valid email address.</span>
</span>
</label>
<!-- Phone Number (Egyptian 11-digit starting with 01) -->
<label class="flex flex-col gap-1.5" data-component-id="input-field-phone" data-component-type="input-field" data-component-variant="tel">
<span class="font-body text-label-lg text-on-surface" data-design-text-token="label-lg">Phone number</span>
<input aria-describedby="phone-hint phone-error" autocomplete="tel" class="w-full min-h-[44px] px-4 py-2.5 rounded-md bg-surface-white border border-outline text-body-md text-on-surface placeholder:text-muted tabular-nums focus:border-primary focus:ring-2 focus:ring-accent/40 focus:outline-none transition-colors duration-state-change" id="phone" inputmode="numeric" maxlength="11" name="phone" pattern="01[0-9]{9}" placeholder="01012345678" required="" type="tel"/>
<span class="font-body text-body-sm text-on-surface-variant" data-design-text-token="body-sm" id="phone-hint">
              Egyptian mobile number (11 digits starting with 01)
            </span>
<span class="font-body text-body-sm text-error flex items-center gap-1.5" data-design-text-token="body-sm" hidden="" id="phone-error" role="alert">
<span aria-hidden="true" class="material-symbols-outlined text-[16px]">error</span>
<span>Enter a valid 11-digit Egyptian mobile number starting with 01.</span>
</span>
</label>
<!-- Password with Visibility Toggle -->
<div class="flex flex-col gap-1.5" data-component-id="input-field-password" data-component-type="input-field" data-component-variant="password">
<label class="font-body text-label-lg text-on-surface" data-design-text-token="label-lg" for="password">Password</label>
<div class="relative flex items-center">
<input aria-describedby="password-error" autocomplete="new-password" class="w-full min-h-[44px] pl-4 pr-12 py-2.5 rounded-md bg-surface-white border border-outline text-body-md text-on-surface placeholder:text-muted focus:border-primary focus:ring-2 focus:ring-accent/40 focus:outline-none transition-colors duration-state-change" id="password" minlength="6" name="password" placeholder="Minimum 6 characters" required="" type="password"/>
<button aria-label="Show password" aria-pressed="false" class="absolute right-1.5 inline-flex items-center justify-center w-9 h-9 rounded text-muted hover:text-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent" id="toggle-password" type="button">
<span aria-hidden="true" class="material-symbols-outlined text-[20px]" id="toggle-password-icon">visibility</span>
</button>
</div>
<span class="font-body text-body-sm text-error flex items-center gap-1.5" data-design-text-token="body-sm" hidden="" id="password-error" role="alert">
<span aria-hidden="true" class="material-symbols-outlined text-[16px]">error</span>
<span>Password must contain at least 6 characters.</span>
</span>
</div>
<!-- Insurance Plan Dropdown -->
<label class="flex flex-col gap-1.5" data-component-id="select-native" data-component-type="select" data-component-variant="native">
<span class="font-body text-label-lg text-on-surface" data-design-text-token="label-lg">Insurance plan</span>
<select aria-describedby="insurance-error" class="w-full min-h-[44px] px-4 py-2.5 rounded-md bg-surface-white border border-outline text-body-md text-on-surface focus:border-primary focus:ring-2 focus:ring-accent/40 focus:outline-none transition-colors duration-state-change" id="insurancePlan" name="insurancePlan">

<option data-design-text-token="body-md" value="">No Insurance</option>
<option data-design-text-token="body-md" value="BASIC">BASIC — Basic Health</option>
<option data-design-text-token="body-md" value="GOLD">GOLD — Gold Care</option>
<option data-design-text-token="body-md" value="STAFF">STAFF — University Staff</option>
</select>
<span class="font-body text-body-sm text-error flex items-center gap-1.5" data-design-text-token="body-sm" hidden="" id="insurance-error" role="alert">
<span aria-hidden="true" class="material-symbols-outlined text-[16px]">error</span>
<span>Please select a valid insurance plan.</span>
</span>
</label>
<!-- Submit Button -->
<button class="mt-2 w-full inline-flex items-center justify-center gap-2 px-6 py-3.5 min-h-[48px] rounded-md bg-primary text-on-primary hover:bg-secondary active:bg-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent focus-visible:ring-offset-2 transition-colors duration-state-change ease-state-change disabled:opacity-50 disabled:cursor-not-allowed" data-component-id="button-primary" data-component-type="button" data-component-variant="primary" id="submit-btn" type="submit">
<span class="font-body text-label-lg" data-design-text-token="label-lg">Create Account</span>
</button>
</form>
<footer class="pt-4 border-t border-outline text-center">
<p class="font-body text-body-md text-on-surface-variant" data-design-text-token="body-md">
            Already have an account?
            <a class="font-medium text-primary hover:text-secondary underline underline-offset-4 decoration-accent" href="login.jsp">
              Sign in.
            </a>
</p>
</footer>
</div>
</section>
</main>

<script>
document.querySelectorAll("button[id^=toggle-]").forEach(function(button){button.addEventListener("click",function(){var field=button.parentElement.querySelector("input[type=password],input[type=text]");if(field)field.type=field.type==="password"?"text":"password";});});
document.querySelectorAll("#register-form input[aria-describedby]").forEach(function(field) {
  var error = document.getElementById(field.id + "-error");
  if (!error) return;
  field.addEventListener("invalid", function() {
    error.hidden = false;
    field.setAttribute("aria-invalid", "true");
  });
  field.addEventListener("input", function() {
    if (field.validity.valid) {
      error.hidden = true;
      field.removeAttribute("aria-invalid");
    }
  });
});
</script></body></html>
