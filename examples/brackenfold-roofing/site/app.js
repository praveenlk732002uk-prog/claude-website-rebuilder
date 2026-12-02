/* Shared header, footer, icons and demo behaviour. Business details live in SITE only,
   and every value in SITE must be a verified fact in prospect.json. */
const SITE = {
  name: 'Brackenfold Roofing',
  tagline: 'Leeds roofers',
  phone: '0113 496 0147',
  phoneHref: 'tel:+441134960147',
  email: 'info@brackenfold-roofing.example',
  address: 'Unit 4, Example Trading Estate, Leeds LS99 9ZZ',
  agency: 'Your Agency',          // shown in the concept banner
  fictional: true,                // test fixture: remove for a real prospect
  nav: [['index', 'Home'], ['services', 'Services'], ['contact', 'Contact']],
  services: [
    ['reroofs', 'Slate and tile re-roofs'], ['repairs', 'Roof repairs'], ['flat', 'Flat roofing'],
    ['chimneys', 'Chimney repairs and repointing'], ['gutters', 'Guttering, fascias and soffits'], ['leadwork', 'Leadwork'],
  ],
};

const P = (d) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
const ICONS = {
  phone: P('<path d="M5 4h3l2 5-2.5 1.5a11 11 0 0 0 6 6L15 14l5 2v3a2 2 0 0 1-2 2A15 15 0 0 1 3 6a2 2 0 0 1 2-2z"/>'),
  arrow: P('<path d="M5 12h14M13 6l6 6-6 6"/>'),
  check: P('<path d="M4 12.5l5 5L20 6.5"/>'),
  menu: P('<path d="M4 7h16M4 12h16M4 17h16"/>'),
  roof: P('<path d="M3 12l9-8 9 8M6 10v9h12v-9"/>'),
  drop: P('<path d="M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.500 6-11 6-11z"/>'),
  tiles: P('<path d="M3 7h18M3 12h18M3 17h18M8 7v5M16 7v5M12 12v5M5 17v3M19 17v3"/>'),
  flat: P('<path d="M3 9h18v3H3zM5 12v8M19 12v8M8 16c1.500-1 2.500 1 4 0s2.500 1 4 0"/>'),
  chimney: P('<path d="M3 13l9-8 9 8M6 11v9h12v-9M15 7.600V4h3v6.300"/>'),
  gutter: P('<path d="M3 6h18v3a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4zM17 13v8M14 21h6"/>'),
  lead: P('<path d="M4 20V9l8-5 8 5v11M4 14h16M9 20v-6M15 20v-6"/>'),
  clock: P('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'),
  family: P('<circle cx="8" cy="8" r="3"/><circle cx="17" cy="9" r="2.500"/><path d="M2.500 20a5.500 5.500 0 0 1 11 0M14 20a4 4 0 0 1 7.500-2"/>'),
  quote: P('<path d="M6 3h9l4 4v14H6zM14 3v5h5M9 13h7M9 17h5"/>'),
  calendar: P('<rect x="3.500" y="5" width="17" height="15" rx="2"/><path d="M3.500 10h17M8 3v4M16 3v4"/>'),
  pin: P('<path d="M12 21s7-6.200 7-11.500a7 7 0 0 0-14 0C5 14.800 12 21 12 21z"/><circle cx="12" cy="9.500" r="2.500"/>'),
  mail: P('<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.500 7l8.500 6 8.500-6"/>'),
  camera: P('<path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.500"/>'),
};

document.documentElement.classList.add('js');
const page = document.body.dataset.page;
const logo = `<a class="logo" href="index.html" aria-label="${SITE.name} home">
  <svg viewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" rx="9" fill="#f5a524"/><path d="M7 23l13-12 13 12" fill="none" stroke="#12161b" stroke-width="3.400" stroke-linecap="round" stroke-linejoin="round"/><path d="M12 22v8h16v-8" fill="none" stroke="#12161b" stroke-width="3.400" stroke-linejoin="round"/></svg>
  <span>${SITE.name}<small>${SITE.tagline}</small></span></a>`;

document.body.insertAdjacentHTML('afterbegin', `
<a class="skip" href="#main">Skip to content</a>
<div class="demo-banner" data-demo-banner role="note">Design concept by ${SITE.agency}. This is not the official website of ${SITE.name}.${SITE.fictional ? ' Fictional business used for testing.' : ''} Forms are switched off.</div>
<div class="strip"><div class="wrap"><span>Leak or storm damage? 24 hour emergency call out.</span><a href="${SITE.phoneHref}">Call ${SITE.phone}</a></div></div>
<header class="header"><div class="wrap">
  ${logo}
  <nav class="nav" id="nav" aria-label="Main">
    ${SITE.nav.map(([p, t]) => `<a href="${p}.html"${p === page ? ' aria-current="page"' : ''}>${t}</a>`).join('')}
    <a class="btn btn-primary" href="contact.html#quote">Get a free quote</a>
  </nav>
  <a class="header-phone" href="${SITE.phoneHref}">${SITE.phone}</a>
  <button class="menu-btn" aria-controls="nav" aria-expanded="false" aria-label="Menu">${ICONS.menu}</button>
</div></header>`);

document.body.insertAdjacentHTML('beforeend', `
<footer class="footer"><div class="wrap">
  <div>${logo}<p style="margin-top:16px;max-width:38ch">Family run roofers in Leeds, established 1998. Domestic and commercial roofing.</p></div>
  <div><h3>Services</h3><ul>${SITE.services.map(([id, t]) => `<li><a href="services.html#${id}">${t}</a></li>`).join('')}</ul></div>
  <div><h3>Contact</h3><ul>
    <li><a href="${SITE.phoneHref}">${SITE.phone}</a></li>
    <li><a href="mailto:${SITE.email}">${SITE.email}</a></li>
    <li>${SITE.address}</li></ul></div>
  <p class="small">Design concept by ${SITE.agency} for ${SITE.name}. Not a live website. Privacy and cookie policy pages would be added before launch.</p>
</div></footer>
<div class="callbar"><a class="btn btn-ghost" href="${SITE.phoneHref}">${ICONS.phone} Call now</a><a class="btn btn-primary" href="contact.html#quote">Free quote</a></div>`);

// Icons: <i data-icon="roof"></i>
document.querySelectorAll('[data-icon]').forEach((el) => { el.outerHTML = ICONS[el.dataset.icon] || ''; });

// Mobile menu
const btn = document.querySelector('.menu-btn'), nav = document.getElementById('nav');
btn.addEventListener('click', () => btn.setAttribute('aria-expanded', nav.classList.toggle('open')));

// Demo forms: nothing is sent anywhere
document.querySelectorAll('form[data-demo]').forEach((f) => f.addEventListener('submit', (e) => { e.preventDefault(); f.classList.add('sent'); }));

// Reveal on scroll
const els = document.querySelectorAll('.reveal');
if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const io = new IntersectionObserver((entries) => entries.forEach((en) => { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } }), { rootMargin: '0px 0px -8% 0px' });
  els.forEach((el) => io.observe(el));
} else { els.forEach((el) => el.classList.add('in')); }
