const API = "";
const STATUS_LABELS = {new: "جديد", under_review: "قيد المراجعة", in_progress: "جارٍ العمل", resolved: "تم الحل"};
const PRIORITY_LABELS = {low:"منخفض", medium:"متوسط", normal:"عادي", high:"مرتفع", urgent:"عاجل"};
const SERVICE_ICONS = {
  "خدمات مدنية": '<path d="M3 21h18M5 21V7l7-4 7 4v14M9 21v-6h6v6M9 9h.01M15 9h.01"/>',
  "إدارة محلية": '<path d="M3 21h18M5 21V8l7-5 7 5v13M9 21v-7h6v7M9 10h.01M15 10h.01"/>',
  "مرافق": '<path d="M12 2v20M4 7h16M6 7l-3 6h6L6 7ZM18 7l-3 6h6l-3-6ZM8 22h8"/>',
  "صحة": '<path d="M12 22s8-4 8-11V5l-8-3-8 3v6c0 7 8 11 8 11Z"/><path d="M9 12h6M12 9v6"/>',
  "تعليم": '<path d="m2 10 10-5 10 5-10 5-10-5ZM6 12v5c4 3 8 3 12 0v-5M22 10v6"/>',
  "طوارئ وأمان": '<path d="M12 22s8-4 8-11V5l-8-3-8 3v6c0 7 8 11 8 11Z"/><path d="M12 8v5M12 16h.01"/>',
  "نقل ومواصلات": '<path d="M5 17h14l2-6-2-6H5l-2 6 2 6ZM5 17l-1 3M19 17l1 3M7 11h.01M17 11h.01M7 17v-3h10v3"/>',
  "سياحة وخدمات زائر": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a15 15 0 0 1 0 18M12 3a15 15 0 0 0 0 18"/>',
  "خدمات اجتماعية": '<path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1.1-1.1a5.5 5.5 0 0 0-7.8 7.8l1.1 1.1L12 21l7.8-7.5 1.1-1.1a5.5 5.5 0 0 0-.1-7.8Z"/>'
};
const CATEGORY_EN = {
  "خدمات مدنية":"Civil services", "إدارة محلية":"Local administration", "مرافق":"Utilities",
  "صحة":"Health", "تعليم":"Education", "طوارئ وأمان":"Emergency & safety",
  "نقل ومواصلات":"Transport", "سياحة وخدمات زائر":"Tourism & visitors",
  "خدمات اجتماعية":"Social services", "نظافة":"Waste & cleanliness",
  "إنارة":"Street lighting", "طرق":"Roads", "مياه":"Water", "إشغالات":"Public-space issues",
  "صرف صحي":"Sewage", "بيئة":"Environment", "خدمات عامة":"Public services",
  "أخرى":"Other", "شواطئ":"Beaches", "شواطئ ومعالم":"Beaches & landmarks",
  "ثقافة وأثر":"Culture & heritage", "واحات":"Oases", "مدن ومعالم":"Cities & landmarks",
  "مستشفيات":"Hospitals"
};
const LOCATION_EN = {
  "مرسى مطروح":"Marsa Matrouh", "الحمام":"El Hammam", "العلمين":"El Alamein",
  "الضبعة":"El Dabaa", "النجيلة":"El Negaila", "سيدي براني":"Sidi Barrani",
  "السلوم":"Sallum", "سيوة":"Siwa"
};
const PLACE_EN = {
  "مستشفى مطروح العام":"Matrouh General Hospital",
  "مستشفى العلمين العام":"El Alamein General Hospital",
  "مستشفى سيوة المركزي":"Siwa Central Hospital",
  "مستشفى براني المركزي":"Sidi Barrani Central Hospital",
  "مستشفى السلوم المركزي":"Sallum Central Hospital",
  "شاطئ الغرام":"El Gharam Beach",
  "شاطئ عيون موسى":"Ayoun Moussa Beach",
  "شاطئ سيدي عبد الرحمن":"Sidi Abdel Rahman Beach",
  "عين كليوباترا":"Cleopatra's Spring",
  "جبل الدكرور":"Gebel Dakrour",
  "شاطئ عجيبة":"Agiba Beach",
  "شاطئ كليوباترا":"Cleopatra Beach",
  "متحف روميل":"Rommel Museum",
  "واحة سيوة":"Siwa Oasis",
  "العلمين الجديدة والساحل الشمالي":"New Alamein and the North Coast",
  "بئر واحد":"Bir Wahed",
  "البحيرات الملحية في سيوة":"Siwa Salt Lakes",
  "بحر الرمال الأعظم":"Great Sand Sea",
  "المية البيضاء":"Al-Maya al-Baida",
  "ممشى العلمين الجديدة":"New Alamein Promenade",
  "متحف العلمين":"El Alamein Museum",
  "أنشطة مائية في مرسى مطروح":"Water activities in Marsa Matrouh"
};
const OFFICIAL_PLACE_COPY_EN = {
  "عين كليوباترا": {
    description: "Egypt's official tourism portal lists Cleopatra's Bath among Siwa's best-known springs. The association with Cleopatra is described as a story, not a confirmed historical fact.",
    highlights: ["One of Siwa's popular springs", "The source does not list prices or opening hours"],
    visitTime: "The source does not list visiting hours."
  },
  "شاطئ كليوباترا": {
    description: "The official tourism portal describes Cleopatra Beach as one of Marsa Matrouh's classic beaches, known for turquoise water.",
    highlights: ["A classic Mediterranean beach", "Turquoise water"],
    visitTime: "Summer is the main visiting season in the official guide; no daily hours are listed."
  },
  "واحة سيوة": {
    description: "Egypt's official tourism portal describes Siwa as a desert oasis with salt lakes, hot springs, Ptolemaic and Roman archaeological sites, palm and olive groves, and a distinctive Amazigh culture.",
    highlights: ["Salt lakes and hot springs", "Ptolemaic and Roman archaeological sites", "Palm and olive groves", "Siwan Amazigh culture"],
    visitTime: "The source does not specify a best visiting season."
  },
  "العلمين الجديدة والساحل الشمالي": {
    description: "The official tourism portal describes the North Coast as a summer destination and New Alamein as a year-round coastal city. Many North Coast beaches are private and require access through a residence, hotel, or rental.",
    highlights: ["Mediterranean beaches", "A 14 km public promenade in New Alamein", "Historical sites and a WWII museum"],
    visitTime: "The North Coast is a summer destination; New Alamein is described as a year-round destination."
  },
  "بئر واحد": {
    description: "The official Siwa guide describes Bir Wahed as a hot sulfur spring with a nearby lake where visitors can alternate between hot and cool water.",
    highlights: ["Hot sulfur spring", "Nearby cool-water lake"],
    visitTime: "The source does not list prices or visiting hours."
  },
  "البحيرات الملحية في سيوة": {
    description: "The official tourism portal highlights Siwa's clear blue salt lakes as a natural feature of the oasis.",
    highlights: ["Salt lakes", "Natural scenery in Siwa"],
    visitTime: "The source does not specify a best visiting season."
  },
  "بحر الرمال الأعظم": {
    description: "The official Siwa guide describes the Great Sand Sea south of the oasis, with dunes for walking and sandboarding. It recommends arranging desert trips through a licensed tour company.",
    highlights: ["Large desert dunes", "Walking and sandboarding", "Use a licensed tour company"],
    visitTime: "Check local weather and licensed tour availability before travelling."
  },
  "المية البيضاء": {
    description: "The official Marsa Matrouh guide describes Al-Maya al-Baida as shallow coastal water that can be explored by private boat.",
    highlights: ["Shallow water", "The source does not list boat prices or departure points"],
    visitTime: "The source does not specify a best visiting season."
  },
  "ممشى العلمين الجديدة": {
    description: "The official tourism portal describes a 14 km public promenade in New Alamein's entertainment district, with shops, restaurants, and a cinema.",
    highlights: ["14 km public promenade", "Shops, restaurants, and a cinema"],
    visitTime: "The source does not list daily opening hours."
  },
  "متحف العلمين": {
    description: "The official Alamein guide mentions a museum and sites commemorating the two major World War II battles fought there.",
    highlights: ["World War II history", "The source does not list admission fees or opening hours"],
    visitTime: "The source does not list visiting hours."
  },
  "أنشطة مائية في مرسى مطروح": {
    description: "The official tourism portal lists water activities in Marsa Matrouh, including jet skiing, sailing, parasailing, kitesurfing, and banana boating.",
    highlights: ["Jet skiing and sailing", "Parasailing and kitesurfing", "Banana boating"],
    visitTime: "The source does not list prices or booking providers."
  }
};
const SERVICE_TITLE_EN = {
  "الاستعلام عن خدمات الأحوال المدنية":"Civil status services information",
  "خدمات المحليات والتراخيص":"Local administration and permits",
  "معلومات خدمات المرافق":"Utilities information",
  "دليل الخدمات الصحية":"Health services directory",
  "دليل الخدمات التعليمية":"Education services directory",
  "دليل الإسعاف والطوارئ العامة":"Emergency services information",
  "معلومات النقل والمواصلات":"Transport information",
  "دليل الخدمات السياحية للزائر":"Tourism and visitor information",
  "المساعدات والخدمات الاجتماعية":"Social support services",
  "دليل المستشفيات والوحدات الصحية":"Hospitals and health units directory",
  "خدمات الطرق والنظافة":"Roads and waste services"
};
const OFFICIAL_SERVICE_COPY_EN = {
  "الاستعلام عن خدمات الأحوال المدنية": "The Ministry of Interior service directory lists national ID cards, birth, death, marriage and divorce certificates, and individual and family records.",
  "خدمات المحليات والتراخيص": "The Local Government Services portal covers building, shop, occupancy, and elevator permits, request tracking, published requirements, fees, and procedures.",
  "معلومات خدمات المرافق": "The Egyptian Electricity Holding Company portal provides bill lookup and payment, consumption tracking, maintenance requests, and outage reports. Call 121 for the 24-hour hotline.",
  "دليل الخدمات الصحية": "The Ministry of Health and Population website publishes official ministry news, announcements, and health guidance.",
  "دليل الخدمات التعليمية": "The Ministry of Education portal links to Madrasetna, the electronic library, live broadcasts, Taallam Maana, and teacher training.",
  "دليل الإسعاف والطوارئ العامة": "For an ambulance emergency, call 123. Do not use this platform's complaint form to request emergency assistance.",
  "معلومات النقل والمواصلات": "Use the Egyptian National Railways website for its official rail services and announcements. This directory does not list local routes or timetables.",
  "دليل الخدمات السياحية للزائر": "Egypt's official tourism portal provides destination information for Marsa Matrouh, Siwa, and the North Coast.",
  "المساعدات والخدمات الاجتماعية": "The Ministry of Social Solidarity provides digital services and a Takaful and Karama inquiry and complaints portal. Call 19680 for the program or 16439 for the ministry.",
  "دليل المستشفيات والوحدات الصحية": "The Ministry of Health and Population website publishes official health updates; this directory does not list hospital departments or operating hours.",
  "خدمات الطرق والنظافة": "Use the Local Government Services portal to check local service requests, published requirements, fees, and procedures."
};
const STATUS_EN = {new:"New", under_review:"Under review", in_progress:"In progress", resolved:"Resolved"};
const PRIORITY_EN = {low:"Low", medium:"Medium", normal:"Normal", high:"High", urgent:"Urgent"};
const state = {
  category: "", map: null, markers: [], placeMarkers: [],
  reportImageUrls: [],
  token: localStorage.getItem("matrouh_admin_token") || "",
  activeService: null,
  servicesActivated: true, placesActivated: false,
  language: localStorage.getItem("matrouh_language") === "en" ? "en" : "ar"
};
let adminMap = null;
let adminMarkers = [];

const EN_COPY = {
  ".prototype-strip": "Prototype demonstration — not officially affiliated with Matrouh Governorate",
  ".brand strong": "Matrouh Services", ".brand small": "Digital services platform",
  ".main-nav a": ["Home", "Services", "Discover Matrouh", "AI assistant", "Complaints", "Matrouh map", "Administration"],
  ".nav-cta": "Submit a complaint", ".hero-copy .eyebrow": "Your digital gateway to Matrouh",
  ".hero h1": "Matrouh, closer to you",
  ".hero-copy > p": "Find organized service information, explore the governorate, and share feedback in one digital experience.",
  ".hero-actions .button-primary": "Explore services", ".hero-actions .button-light": "Submit a complaint",
  ".hero-actions .button-ghost": "Discover Matrouh", ".hero-trust > span:last-child": "A digital prototype<br><b>designed around your needs</b>",
  ".hero-note b": "From the coast to the oasis", ".hero-note small": "Matrouh brings diverse places together",
  ".scroll-hint": "Explore the platform", ".search-title strong": "How can we help?",
  ".hero-bottom > span:first-child a:first-child": "Photo: Imannaguib7",
  ".search-title small": "Search for a service or information",
  ".search-form button": "Search", ".search-shortcuts > span": "Popular:",
  ".search-shortcuts button": ["Health", "Utilities", "Education"],
  ".quick-help article strong": ["Egyptian ambulance", "Egyptian police", "Fire & civil defence"],
  ".quick-help article small": [
    "General emergency number — check local availability",
    "For situations requiring urgent police assistance",
    "General number; local availability may vary"
  ],
  ".quick-help article > a": "Call now",
  ".sr-only": ["Search for a service", "Write your question", "Tracking number"],
  "#services .eyebrow": "Services in one place", "#services .section-heading h2": "Service directory",
  "#services .section-heading p": "Browse service categories in this demonstration platform.",
  "#showAllServices": "View all services", "#serviceCount": "Choose a category or search to view services",
  "#discover .section-heading .eyebrow": "Discover Matrouh & Siwa",
  "#discover .section-heading h2": "Places worth discovering",
  "#discover .section-heading p": "From Mediterranean beaches to Siwa Oasis. Choose a destination and explore the directory.",
  "#discover .section-heading .demo-pill": "Confirm visit details",
  ".place-catalog-heading h2": "Places and activities directory",
  ".place-catalog-heading p": "Search by destination type or area. Operational information requires local verification.",
  ".destination-card .destination-copy": ["Mediterranean coast|Marsa Matrouh|Beaches and coastal landmarks", "Oasis & heritage|Siwa|Nature and cultural experiences", "Northern coast|El Alamein|Coastal city and historic landmarks"],
  ".place-disclaimer": "Map locations and visit details are indicative. Check the listed official source before planning a visit.",
  ".how-section .eyebrow": "Clearer digital services", "#howTitle": "Help in a few simple steps",
  ".how-section .section-heading p": "Organized information and a consistent experience — this prototype is not connected to government agencies.",
  ".how-card h3": ["Find information", "Share feedback", "Track updates"],
  ".how-card p": [
    "Browse the services and destinations directory using simple search.",
    "Try the complaint form and keep your reference number for platform updates.",
    "Use your tracking number to see the latest status recorded in this platform."
  ],
  ".stats-intro .eyebrow": "Matrouh at a glance",
  ".stats-intro h2": "A governorate of<br>remarkable landscapes.",
  ".stats-intro p": "Approximate introductory figures for demonstration only; not official statistics.",
  ".stat-card b": ["Cities and districts", "Coastline", "Siwa Oasis"],
  ".stat-card > strong": ["8", "≈450", "1"],
  ".stat-card strong span": "km",
  ".stat-card small": ["Illustrative sample", "Approximate introductory figure", "Unofficial information"],
  ".stats-foot": "Approximate figures for demonstration only — not government-approved data",
  "#assistant .eyebrow": "Your digital assistant",
  ".assistant-intro h2": "Clear answers,<br>when you need them.",
  ".assistant-intro > p": "Ask about the platform or its services and places directory. Demo or unverified records are labeled clearly.",
  ".safe-note b": "Responsible information",
  ".safe-note small": "We do not guess official procedures or fees.",
  ".chat-header strong": "Matrouh Services assistant",
  ".chat-header small": "Answers from the platform directory · AI when configured",
  "#chatMessages > .assistant-message:first-child small": "Now",
  ".chat-foot": "The prototype assistant does not provide official government advice.",
  "#chatMessages > .message p": "Welcome! I can help explain this prototype and its directory. Verified government procedures are not available here.",
  ".suggestions button": ["Do complaints reach the Governorate?", "How can I track a complaint?"],
  ".report-copy .eyebrow": "Your feedback matters",
  ".report-copy h2": "Noticed an issue<br>in your area?",
  ".report-copy > p": "Submit a demonstration complaint and follow it with a reference number. This prototype does not send reports to the Governorate.",
  ".report-perks b": ["Describe the issue", "Keep your tracking number"],
  ".report-perks small": ["Choose an area and provide a clear description", "Use it to check the recorded status"],
  ".demo-alert": "Prototype only: complaints are not sent to government agencies.",
  ".form-heading h3": "Submit a prototype complaint",
  ".form-heading p": "Fields marked <i>*</i> are required",
  ".optional": "Optional",
  "#useLocation": "Use my current location",
  "#reportForm > label, #reportForm .form-row > label": [
    "Name", "Phone number", "City or district", "Issue category", "Description",
    "Attach an image", "Location on map"
  ],
  ".submit-report": "Submit prototype complaint",
  ".tracking-inner .eyebrow": "Complaint tracking", ".tracking-inner h2": "Have a tracking number?",
  ".tracking-inner p": "Enter the number received when you submitted the prototype complaint.",
  ".track-form button": "Check status",
  "#community-insights .eyebrow": "Community insights",
  "#community-insights .section-heading h2": "What needs attention?",
  "#community-insights .section-heading p": "Summary of reports from the last 30 days, without names, phone numbers, or precise locations.",
  "#insightsLabel": "Demo data", ".insight-card h3": ["Reports by district", "Frequently reported issues"],
  ".insights-note": "These insights show general patterns only; they do not establish the cause or service level. Figures in this prototype are illustrative.",
  ".map-section .eyebrow": "Explore the governorate", ".map-section .section-heading h2": "Matrouh map",
  ".map-section .section-heading p": "Complaint counts grouped at approximate district centers.",
  ".map-filter": "Filter complaints by category",
  ".map-caption": "Map data © OpenStreetMap. District centers are approximate; counts come from platform records, not official statistics.",
  ".map-legend span": ["Approximate district center", "Recorded complaint count"],
  ".quick-help-icon": ["123", "122", "180"],
  ".news-section .eyebrow": "Platform updates", ".news-section h2": "Announcements and updates",
  ".news-section .section-heading p": "Demonstration content showing how platform announcements could appear.",
  ".news-section .demo-pill": "Demo examples",
  ".news-card h3": ["Introducing the digital service directory", "Your feedback can improve the experience", "Coast and oasis in one governorate"],
  ".news-card .news-tag": ["Platform update", "Community participation", "About Matrouh"],
  ".news-card time": ["Demo example", "Demo example", "Introductory information"],
  ".news-card p": [
    "A prototype for organizing service information in one place.",
    "Try the complaint form and follow its reference number inside the platform.",
    "Introductory visual content in this early platform prototype."
  ],
  ".news-card > a": ["Explore the directory", "Learn about complaints", "Explore the map"],
  ".admin-section .eyebrow": "Administration workspace",
  ".admin-section h2": "Administration dashboard",
  ".admin-section .section-heading p": "Sign in using the administrator account configured in the environment file.",
  ".admin-section .demo-pill": "Protected sign-in", ".admin-toolbar h3": "Citizen issue management",
  ".admin-privacy-note": "CSV exports exclude names, phone numbers, free-text descriptions, and coordinates. Review complaints before making decisions.",
  "#exportReports": "Export filtered CSV", "#logoutButton": "Sign out",
  ".admin-filters button": "Apply filters",
  "#admin table th": ["Tracking number", "Category", "District", "Complaint", "Date", "Priority", "Department", "Status", "Actions"],
  "#loginForm label": ["Username", "Password"], "#loginForm button": "Sign in securely",
  ".admin-services h3": ["Add a service to the directory", "Add a destination"],
  ".footer-brand strong": "Matrouh Services", ".footer-brand small": "Digital services platform",
  ".footer-main > p": "A digital prototype for the people of Matrouh.<br>Not an official government channel.",
  ".footer-links a": ["Service directory", "Submit a complaint", "Map"],
  ".footer-bottom span": ["© 2025 Matrouh Services — prototype", "Designed around citizen needs"],
  ".how-card > a": ["Go to the service directory", "Go to the complaint form", "Go to complaint tracking"],
  ".service-dialog-grid h3": ["Documents required", "Application steps"],
  ".service-dialog-meta strong": ["Service office", "Contact", "Working hours", "Official source"],
  ".service-dialog-warning": "Demonstration information only; it is not an official procedure. Verify with an authorized government source before submitting documents or paying fees.",
  ".place-dialog-grid h3": ["Highlights", "Facilities and services"],
  ".place-dialog-meta strong": ["Visit planning", "Verification and source"],
  ".place-dialog-warning": "Locations, facilities, hours, and prices may change seasonally. These unverified examples are not a substitute for official local guidance."
};

function localize(value) {
  return state.language === "en" ? (CATEGORY_EN[value] || LOCATION_EN[value] || PLACE_EN[value] || value) : value;
}
function renderAdminMap(points, areaCounts = []) {
  const mapElement = document.getElementById("adminMap");
  if (!mapElement) return;
  const mapCard = mapElement.closest(".admin-map-card");
  mapCard.querySelector("strong").textContent = state.language === "en" ? "Complaint locations" : "مواقع البلاغات المسجلة";
  mapElement.setAttribute("aria-label", state.language === "en" ? "Map of complaints with shared locations" : "خريطة البلاغات التي حُدد موقعها");
  const validPoints = points.filter(point =>
    Number.isFinite(point.latitude) && Number.isFinite(point.longitude)
  );
  const validAreas = areaCounts.filter(area => mapPlaces.some(place => place.name === area.name));
  const emptyMessage = state.language === "en"
    ? "No complaints match these filters."
    : "لا توجد بلاغات مطابقة للفلاتر المحددة.";
  mapCard.querySelector(".admin-map-empty").textContent = validPoints.length || validAreas.length ? "" : emptyMessage;
  if (!window.L) {
    mapCard.querySelector(".admin-map-empty").textContent = state.language === "en"
      ? "Map unavailable. Check your internet connection."
      : "الخريطة غير متاحة. تحقق من اتصال الإنترنت.";
    return;
  }
  if (!adminMap) {
    adminMap = L.map(mapElement, {scrollWheelZoom:false, attributionControl:true}).setView([30.75,27.4], 7);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom:18,
      attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
    }).addTo(adminMap);
  }
  adminMarkers.forEach(marker => marker.remove());
  adminMarkers = validAreas.map(area => {
    const place = mapPlaces.find(item => item.name === area.name);
    const marker = L.circleMarker(place.coords, {
      radius: Math.min(18, 6 + Math.sqrt(area.count) * 2),
      color: area.unresolved ? "#bd6a38" : "#159eaa",
      fillColor: area.unresolved ? "#e8a06c" : "#159eaa",
      fillOpacity: .55,
      weight: 2
    }).addTo(adminMap);
    marker.bindPopup(`<b>${escapeHtml(localize(area.name))}</b><br>${area.count} ${state.language === "en" ? "recorded complaints" : "بلاغ مسجل"} · ${area.unresolved} ${state.language === "en" ? "unresolved" : "غير محلول"}`);
    return marker;
  });
  adminMarkers.push(...validPoints.map(point => {
    const marker = L.circleMarker([point.latitude, point.longitude], {
      radius: 4,
      color: point.priority === "urgent" ? "#a34036" : "#159eaa",
      fillColor: point.priority === "urgent" ? "#a34036" : "#159eaa",
      fillOpacity: .85,
      weight: 2
    }).addTo(adminMap);
    marker.bindPopup(`<b>${escapeHtml(point.tracking_number)}</b><br>${escapeHtml(localize(point.category))} · ${escapeHtml(state.language === "en" ? STATUS_EN[point.status] : STATUS_LABELS[point.status])}`);
    return marker;
  }));
  adminMap.invalidateSize();
}

function setVisibleText(element, text) {
  const textNode = Array.from(element.childNodes).find(node =>
    node.nodeType === Node.TEXT_NODE && node.textContent.trim()
  );
  if (textNode) {
    if (!element.hasAttribute("data-ar-text")) element.dataset.arText = textNode.textContent;
    textNode.textContent = state.language === "en" ? ` ${text} ` : element.dataset.arText;
  } else {
    if (!element.hasAttribute("data-ar-text")) element.dataset.arText = element.textContent;
    element.textContent = state.language === "en" ? text : element.dataset.arText;
  }
}

function setLocalizedAttribute(selector, attribute, translation) {
  document.querySelectorAll(selector).forEach((element, index) => {
    const key = `original${attribute.replace(/[^a-z]/gi, "")}`;
    if (!element.dataset[key]) element.dataset[key] = element.getAttribute(attribute) || "";
    const value = Array.isArray(translation) ? translation[index] : translation;
    if (value !== undefined) element.setAttribute(attribute, state.language === "en" ? value : element.dataset[key]);
  });
}

function applyLanguage() {
  const english = state.language === "en";
  document.documentElement.lang = english ? "en" : "ar";
  document.documentElement.dir = english ? "ltr" : "rtl";
  document.title = english ? "Matrouh Services | Digital Services Platform" : "خدمات مطروح | منصة الخدمات الرقمية";
  const toggle = document.getElementById("languageToggle");
  toggle.textContent = english ? "عربي" : "EN";
  toggle.lang = english ? "ar" : "en";
  toggle.setAttribute("aria-label", english ? "Switch language to Arabic" : "التبديل إلى الإنجليزية");
  document.getElementById("menuToggle").setAttribute("aria-label", english ? "Open navigation" : "فتح القائمة");
  document.getElementById("map").setAttribute("aria-label", english ? "Illustrative map of Matrouh cities and districts" : "خريطة توضيحية لمراكز ومدن مطروح");
  setLocalizedAttribute(".brand:not(.footer-brand)", "aria-label", "Matrouh Services home");
  setLocalizedAttribute("#mainNav", "aria-label", "Main navigation");
  setLocalizedAttribute(".quick-help article > a", "aria-label", [
    "Call the Egyptian ambulance on 123",
    "Call the Egyptian police on 122",
    "Call fire and civil defence on 180"
  ]);
  setLocalizedAttribute(".chat-input button", "aria-label", "Send question");
  setLocalizedAttribute(".dialog-close, .place-dialog-close", "aria-label", "Close dialog");
  setLocalizedAttribute(".how-card > a", "aria-label", [
    "Go to the service directory",
    "Go to the complaint form",
    "Go to complaint tracking"
  ]);
  [
    ["title", "Service name"],
    ["description", "Service description"],
    ["office", "Service office"],
    ["contact", "Published contact details"],
    ["working_hours", "Published working hours"],
    ["required_documents", "Required documents, one per line"],
    ["application_steps", "Application steps, one per line"],
    ["official_source", "Official source URL"]
  ].forEach(([name, label]) => {
    setLocalizedAttribute(`#serviceForm [name="${name}"]`, "aria-label", label);
  });
  setLocalizedAttribute(".hero-image", "alt", "Coastal view of Marsa Matrouh");

  for (const [selector, translations] of Object.entries(EN_COPY)) {
    const elements = document.querySelectorAll(selector);
    elements.forEach((element, index) => {
      const translation = Array.isArray(translations) ? translations[index] : translations;
      if (translation === undefined) return;
      if (selector === ".destination-card .destination-copy") {
        const [eyebrow, title, description] = translation.split("|");
        const parts = element.querySelectorAll("small, strong, span");
        const arabicParts = [
          "ساحل المتوسط|مرسى مطروح|شواطئ ومعالم ساحلية",
          "واحة وتراث|سيوة|طبيعة وتجارب ثقافية",
          "ساحل شمالي|العلمين|مدينة ساحلية ومعالم تاريخية"
        ][index].split("|");
        [eyebrow, title, description].forEach((text, partIndex) => {
          if (parts[partIndex]) {
            if (!parts[partIndex].dataset.arText) parts[partIndex].dataset.arText = arabicParts[partIndex];
            parts[partIndex].textContent = english ? text : parts[partIndex].dataset.arText;
          }
        });
      } else if ([
        ".hero-trust > span:last-child", ".footer-main > p", ".stats-intro h2",
        ".assistant-intro h2", ".report-copy h2", ".form-heading p"
      ].includes(selector)) {
        if (!element.dataset.arHtml) element.dataset.arHtml = element.innerHTML;
        element.innerHTML = english ? translation : element.dataset.arHtml;
      } else {
        setVisibleText(element, translation);
      }
    });
  }

  document.querySelectorAll("input, textarea").forEach(element => {
    if (!element.dataset.arPlaceholder) element.dataset.arPlaceholder = element.placeholder;
  });
  const placeholders = {
    heroSearchInput:["مثال: خدمات المرافق، التعليم...","e.g. utilities, education"],
    serviceSearch:["ابحث في الخدمات","Search services"],
    placeSearch:["ابحث عن شاطئ أو واحة أو معلم","Search beaches, oases, or landmarks"],
    chatQuestion:["اكتب سؤالك هنا...","Ask a question"],
    trackingNumber:["مثال: MTR-A1B2C3D4E5","e.g. MTR-A1B2C3D4E5"],
    adminSearch:["بحث برقم التتبع أو الوصف","Search by tracking number or description"],
    reportForm:["",""]
  };
  for (const [id, values] of Object.entries(placeholders)) {
    const element = document.getElementById(id);
    if (element) element.placeholder = english ? values[1] : element.dataset.arPlaceholder;
  }
  const reportFields = document.querySelectorAll("#reportForm input[name=citizen_name], #reportForm input[name=phone], #reportForm textarea[name=description]");
  const reportPlaceholders = [
    ["الاسم (اختياري)", "Name (optional)"],
    ["01xxxxxxxxx", "01xxxxxxxxx"],
    ["اكتب وصفًا مختصرًا وواضحًا...", "Provide a short, clear description..."]
  ];
  reportFields.forEach((field, index) => {
    if (english) field.placeholder = reportPlaceholders[index][1];
    else field.placeholder = reportPlaceholders[index][0];
  });
  const adminPlaceholders = [
    ["#serviceForm [name=title]", "اسم الخدمة", "Service name"],
    ["#serviceForm [name=description]", "وصف الخدمة والمعلومات التي تم التحقق منها", "Service description; include verified information only"],
    ["#serviceForm [name=office]", "جهة تقديم الخدمة", "Service office"],
    ["#serviceForm [name=contact]", "وسيلة تواصل منشورة", "Published contact details"],
    ["#serviceForm [name=working_hours]", "ساعات العمل المعلنة", "Published working hours"],
    ["#serviceForm [name=required_documents]", "المستندات المطلوبة — كل مستند في سطر", "Required documents — one per line"],
    ["#serviceForm [name=application_steps]", "خطوات التقديم — كل خطوة في سطر", "Application steps — one per line"],
    ["#serviceForm [name=official_source]", "رابط مصدر رسمي (https://...)", "Official source URL (https://...)"],
    ["#placeForm [name=name]", "اسم المكان", "Destination name"],
    ["#placeForm [name=description]", "الوصف الموثق فقط", "Verified description only"],
    ["#placeForm [name=official_source]", "رابط مصدر رسمي موثوق", "Link to an official source"]
  ];
  adminPlaceholders.forEach(([selector, arabic, translated]) => {
    const field = document.querySelector(selector);
    if (field) field.placeholder = english ? translated : arabic;
  });
  const fileName = document.getElementById("fileName");
  if (fileName && !document.getElementById("reportImage").files.length) {
    if (!fileName.dataset.arText) fileName.dataset.arText = fileName.textContent;
    fileName.textContent = english ? "Add an image (JPG, PNG, WEBP)" : fileName.dataset.arText;
  }
  document.querySelectorAll("#serviceForm label, #placeForm label").forEach((label, index) => {
    if (!label.querySelector('input[type="checkbox"]')) return;
    const checkboxText = label.childNodes[label.childNodes.length - 1];
    if (checkboxText?.nodeType === Node.TEXT_NODE) {
      if (!label.dataset.arCheckbox) label.dataset.arCheckbox = checkboxText.textContent;
      checkboxText.textContent = english
        ? (label.closest("#serviceForm") ? " Source verified" : " Source verified")
        : label.dataset.arCheckbox;
    }
  });

  const optionTranslations = {
    "اختر المدينة أو المركز":"Choose a city or district", "اختر الفئة":"Choose a category",
    "كل أنواع الأماكن":"All destination types", "كل المدن والمناطق":"All cities and areas",
    "كل الأماكن":"All places", "كل الفئات":"All categories", "كل الحالات":"All statuses",
    "كل الأولويات":"All priorities", "كل المدن":"All cities", "الفئة":"Category",
    "المنطقة":"Area", "كل الخدمات":"All services"
  };
  Object.assign(optionTranslations, {جديد:"New", "قيد المراجعة":"Under review", "جارٍ العمل":"In progress", "تم الحل":"Resolved", "عاجل":"Urgent", "مرتفع":"High", "عادي":"Normal"});
  document.querySelectorAll("select option").forEach(option => {
    const arabic = option.dataset.arLabel || option.textContent;
    if (!option.dataset.arLabel) {
      option.dataset.arLabel = arabic;
      option.dataset.arValue = option.value;
      option.value = option.dataset.arValue;
    }
    option.textContent = english
      ? (LOCATION_EN[arabic] || CATEGORY_EN[arabic] || optionTranslations[arabic] || arabic)
      : option.dataset.arLabel;
  });
  document.querySelectorAll(".category-chip, .place-filter-chip").forEach(button => {
    const isServiceChip = button.hasAttribute("data-category");
    const category = isServiceChip ? button.dataset.category : button.dataset.placeCategory;
    if (category !== undefined) {
      const arabic = button.dataset.arLabel || button.textContent.trim().replace(/\d+$/, "").trim();
      if (!button.dataset.arLabel) button.dataset.arLabel = arabic;
      const counter = button.querySelector("b");
      const label = english
        ? (CATEGORY_EN[category] || (isServiceChip ? "All services" : "All places"))
        : button.dataset.arLabel;
      button.firstChild.textContent = `${label} `;
      if (counter) button.append(counter);
    }
  });
  const adminSidebar = document.querySelector(".admin-sidebar");
  if (adminSidebar) {
    const labels = english
      ? ["Administration", "Overview", "Analytics", "Complaints", "Services directory", "Places directory"]
      : ["الإدارة", "نظرة عامة", "التحليلات", "البلاغات", "دليل الخدمات", "دليل الأماكن"];
    adminSidebar.setAttribute("aria-label", english ? "Administration navigation" : "التنقل في لوحة الإدارة");
    adminSidebar.querySelector("strong").textContent = labels[0];
    adminSidebar.querySelectorAll("a").forEach((link, index) => { link.textContent = labels[index + 1]; });
  }
  const serviceEditControls = document.getElementById("serviceEditControls");
  if (serviceEditControls) {
    serviceEditControls.querySelector("label").textContent = english ? "Current services" : "الخدمات الحالية";
    serviceEditControls.querySelector("option").textContent = english ? "Choose a service to edit" : "اختر خدمة لتعديلها";
    serviceEditControls.querySelector("#editServiceButton").textContent = english ? "Load for editing" : "تحميل للتعديل";
    serviceEditControls.querySelector("#cancelServiceEdit").textContent = english ? "Cancel editing" : "إلغاء التعديل";
  }
  const serviceSubmit = document.querySelector("#serviceForm button[type=submit]");
  if (serviceSubmit) {
    serviceSubmit.textContent = document.getElementById("serviceForm").dataset.serviceId
      ? (english ? "Save changes" : "حفظ التعديلات")
      : (english ? "Add to directory" : "إضافة إلى الدليل");
  }
  if (state.activeService && document.getElementById("serviceDialog").open) {
    renderServiceDetails(state.activeService);
  }
  if (state.map && window.L) {
    state.map.invalidateSize();
    renderMapMarkers();
  }
  if (state.servicesActivated) loadServices();
  if (state.placesActivated) loadPlaces();
  loadCommunityInsights();
  if (state.token) loadDashboard();
}

function ensureAdminLayout() {
  const dashboard = document.getElementById("adminDashboard");
  if (dashboard.dataset.layoutReady) return;
  const content = document.createElement("div");
  content.className = "admin-content";
  const sidebar = document.createElement("nav");
  sidebar.className = "admin-sidebar";
  sidebar.setAttribute("aria-label", state.language === "en" ? "Administration navigation" : "التنقل في لوحة الإدارة");
  sidebar.innerHTML = `
    <strong>${state.language === "en" ? "Administration" : "الإدارة"}</strong>
    <a href="#adminStats">${state.language === "en" ? "Overview" : "نظرة عامة"}</a>
    <a href="#adminCharts">${state.language === "en" ? "Analytics" : "التحليلات"}</a>
    <a href="#adminReportsSection">${state.language === "en" ? "Complaints" : "البلاغات"}</a>
    <a href="#adminServiceEditor">${state.language === "en" ? "Services directory" : "دليل الخدمات"}</a>
    <a href="#adminPlaceEditor">${state.language === "en" ? "Places directory" : "دليل الأماكن"}</a>`;
  Array.from(dashboard.children).forEach(child => content.append(child));
  dashboard.append(sidebar, content);
  dashboard.classList.add("admin-layout");
  dashboard.querySelector(".admin-analytics").id = "adminCharts";
  const filters = dashboard.querySelector(".admin-filters");
  filters.id = "adminReportsSection";
  const categoryFilter = document.getElementById("adminCategory");
  ["صرف صحي", "بيئة", "خدمات عامة"].forEach(category => {
    const option = document.createElement("option");
    option.value = category;
    option.textContent = category;
    categoryFilter.append(option);
  });
  const priorityFilter = document.getElementById("adminPriority");
  ["low", "medium"].forEach(priority => {
    const option = document.createElement("option");
    option.value = priority;
    option.textContent = state.language === "en" ? PRIORITY_EN[priority] : PRIORITY_LABELS[priority];
    priorityFilter.insertBefore(option, priorityFilter.querySelector('[value="normal"]'));
  });
  const dateFields = document.createElement("div");
  dateFields.className = "admin-date-filters";
  dateFields.innerHTML = `
    <label for="adminDateFrom">${state.language === "en" ? "From date" : "من تاريخ"}<input id="adminDateFrom" type="date"></label>
    <label for="adminDateTo">${state.language === "en" ? "To date" : "إلى تاريخ"}<input id="adminDateTo" type="date"></label>`;
  dateFields.querySelectorAll("input").forEach(input => input.addEventListener("change", refreshAdminFilters));
  filters.append(dateFields);
  dashboard.querySelectorAll(".admin-services")[0].id = "adminServiceEditor";
  dashboard.querySelectorAll(".admin-services")[1].id = "adminPlaceEditor";
  const mapCard = document.createElement("article");
  mapCard.className = "analytics-chart admin-map-card";
  mapCard.innerHTML = `<strong>${state.language === "en" ? "Complaint locations" : "مواقع البلاغات المسجلة"}</strong><div id="adminMap" role="img" aria-label="${state.language === "en" ? "Map of complaints with shared locations" : "خريطة البلاغات التي حُدد موقعها"}"></div><p class="admin-map-empty"></p>`;
  dashboard.querySelector(".admin-analytics").append(mapCard);
  const table = dashboard.querySelector(".table-scroll");
  table.id = "adminTable";
  sidebar.querySelectorAll("a").forEach(link => link.addEventListener("click", () => {
    sidebar.querySelectorAll("a").forEach(item => item.removeAttribute("aria-current"));
    link.setAttribute("aria-current", "location");
  }));
  dashboard.dataset.layoutReady = "true";
}

async function request(url, options = {}) {
  const headers = new Headers(options.headers || {});
  if (state.token && url.startsWith("/api/admin")) headers.set("Authorization", `Bearer ${state.token}`);
  const response = await fetch(`${API}${url}`, {...options, headers});
  const body = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(body.detail || "تعذر إكمال الطلب. حاول مرة أخرى.");
  return body;
}

function escapeHtml(value = "") {
  return String(value).replace(/[&<>"']/g, char => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[char]));
}
function hasOfficialSource(record) {
  return Boolean(record.is_verified && /^https?:\/\//i.test(record.official_source || ""));
}
function renderServiceDetails(service) {
  const dialog = document.getElementById("serviceDialog");
  const english = state.language === "en";
  const official = hasOfficialSource(service);
  const office = service.office?.trim() === "غير متاح — يلزم التحقق من مصدر رسمي"
    ? ""
    : service.office?.trim();
  const details = [
    ...(service.required_documents || []),
    ...(service.application_steps || []),
    office,
    service.contact?.trim(),
    service.working_hours?.trim(),
    service.official_source?.trim()
  ].some(Boolean);

  dialog.querySelector(".service-dialog-title").textContent = state.language === "en"
    ? SERVICE_TITLE_EN[service.title] || service.title
    : service.title;
  dialog.querySelector(".service-dialog-category").textContent = localize(service.category);
  dialog.querySelector(".service-dialog-status").textContent = official
    ? (english ? "Information from the official source" : "معلومات من المصدر الرسمي")
    : service.is_verified
      ? (english ? "Source details need to be added." : "تفاصيل المصدر قيد الإضافة.")
      : (english ? "Service details are being added." : "تفاصيل الخدمة قيد الإضافة.");
  dialog.querySelector(".service-dialog-description").textContent = english
    ? OFFICIAL_SERVICE_COPY_EN[service.title] || service.description || "No description has been added."
    : service.description || "لا يوجد وصف مضاف لهذا السجل.";
  dialog.querySelector(".service-dialog-documents").innerHTML = service.required_documents?.length
    ? service.required_documents.map(item => `<li>${escapeHtml(item)}</li>`).join("")
    : `<li>${english
      ? official ? "Check the official portal for requirements for the selected service." : "No requirements have been entered."
      : official ? "اعرف المستندات الخاصة بالخدمة من البوابة الرسمية." : "لم تُسجل مستندات خاصة بهذه الخدمة بعد."}</li>`;
  dialog.querySelector(".service-dialog-steps").innerHTML = service.application_steps?.length
    ? service.application_steps.map(item => `<li>${escapeHtml(item)}</li>`).join("")
    : `<li>${english
      ? official ? "Use the portal to check the procedure for the selected service." : "No steps have been entered."
      : official ? "استخدم البوابة للاطلاع على إجراءات الخدمة المطلوبة." : "لم تُسجل خطوات خاصة بهذه الخدمة بعد."}</li>`;
  dialog.querySelector(".service-dialog-office").textContent = office || (english ? "Not provided in this record." : "غير مسجل في هذا السجل.");
  dialog.querySelector(".service-dialog-contact").textContent = service.contact?.trim() || (english ? "Not provided in this record." : "غير مسجل في هذا السجل.");
  dialog.querySelector(".service-dialog-hours").textContent = service.working_hours?.trim() || (english ? "Not provided in this record." : "غير مسجل في هذا السجل.");
  const sourceLink = dialog.querySelector(".service-dialog-source");
  const source = service.official_source?.trim();
  sourceLink.hidden = !source;
  sourceLink.textContent = source || "";
  if (source) sourceLink.href = source;
  else sourceLink.removeAttribute("href");
  dialog.querySelector(".service-dialog-no-source").textContent = source
    ? ""
    : (english ? "No official source recorded." : "لا يوجد مصدر رسمي مسجل.");
  const completeness = dialog.querySelector(".service-dialog-completeness");
  completeness.hidden = details || official;
  completeness.textContent = english
    ? "This demonstration record has no service-specific documents, steps, contact, hours, office, or source yet. An administrator must add details from a verified source."
    : "هذا السجل التجريبي لا يحتوي حتى الآن على مستندات أو خطوات أو تواصل أو مواعيد أو جهة تقديم أو مصدر خاص بالخدمة. يلزم أن يضيف المسؤول التفاصيل بعد مراجعة مصدر موثوق.";
  dialog.querySelector(".service-dialog-warning").hidden = official;
}

function showServiceDetails(service) {
  state.activeService = service;
  renderServiceDetails(service);
  const dialog = document.getElementById("serviceDialog");
  if (typeof dialog.showModal === "function") dialog.showModal();
  else dialog.setAttribute("open", "");
}
function showToast(message) {
  const toast = document.getElementById("toast");
  toast.textContent = message;
  toast.classList.add("show");
  window.setTimeout(() => toast.classList.remove("show"), 3400);
}
function formError(element, message) {
  element.textContent = message;
  element.classList.add("error");
}
function localDate(value) {
  const locale = state.language === "en" ? "en-GB" : "ar-EG";
  return value ? new Date(value).toLocaleDateString(locale, {year:"numeric", month:"short", day:"numeric"}) : "—";
}
function reviewDecisionLabel(decision) {
  const labels = state.language === "en"
    ? {accepted:"Accepted by employee", rejected:"Rejected by employee", manual:"Manual employee decision"}
    : {accepted:"اعتمده الموظف", rejected:"رفضه الموظف", manual:"قرار يدوي من الموظف"};
  return labels[decision] || (state.language === "en" ? "Awaiting employee review" : "بانتظار مراجعة الموظف");
}
function englishSearchToArabic(value) {
  if (state.language !== "en") return value;
  const terms = {
    "civil services":"خدمات مدنية", "local administration":"إدارة محلية",
    "emergency & safety":"طوارئ وأمان", "social services":"خدمات اجتماعية",
    "tourism & visitors":"سياحة وخدمات زائر", "marsa matrouh":"مرسى مطروح",
    "el alamein":"العلمين", "sidi barrani":"سيدي براني", "el hammam":"الحمام",
    "el dabaa":"الضبعة", "sallum":"السلوم", "el negaila":"النجيلة",
    "cleopatra's spring":"عين كليوباترا", "cleopatra beach":"شاطئ كليوباترا",
    "agiba beach":"شاطئ عجيبة", "el gharam beach":"شاطئ الغرام",
    "health":"صحة", "education":"تعليم", "utilities":"مرافق", "water":"مياه",
    "roads":"طرق", "road":"طرق", "waste":"نظافة", "lighting":"إنارة",
    "beach":"شاطئ", "beaches":"شواطئ", "siwa":"سيوة", "marsa matrouh":"مرسى مطروح",
    "el alamein":"العلمين", "heritage":"ثقافة وأثر", "hospital":"مستشفى"
  };
  return Object.entries(terms).reduce(
    (text, [english, arabic]) => text.replace(new RegExp(english, "ig"), arabic),
    value
  );
}
function aggregateBarsMarkup(entries, emptyText) {
  if (!entries.length) {
    return `<p class="insights-empty">${emptyText}</p>`;
  }
  const maximum = Math.max(1, ...entries.map(item => item.count));
  return entries.map(item => `<div class="aggregate-row"><span>${escapeHtml(localize(item.name))}</span><i><b style="width:${Math.round(item.count / maximum * 100)}%"></b></i><em>${item.count}</em></div>`).join("");
}
function renderAggregateBars(container, entries, emptyText) {
  container.innerHTML = aggregateBarsMarkup(entries, emptyText);
}
async function loadCommunityInsights() {
  try {
    const data = await request("/api/community/insights");
    document.getElementById("insightsLabel").textContent = state.language === "en"
      ? (data.data_is_demo ? "Demo data" : "Aggregated data")
      : (data.data_is_demo ? "بيانات تجريبية" : "بيانات مجمعة");
    document.getElementById("communityOverview").innerHTML = [
      [state.language === "en" ? "Total complaints" : "إجمالي البلاغات", data.total],
      [state.language === "en" ? "Open" : "تحتاج متابعة", data.open],
      [state.language === "en" ? "Resolved" : "تم حلها", data.resolved]
    ].map(([label, count]) => `<div class="community-stat"><strong>${count}</strong><span>${label} <small>${state.language === "en" ? `Last ${data.window_days} days` : `آخر ${data.window_days} يومًا`}</small></span></div>`).join("");
    const emptyText = state.language === "en" ? "No complaints recorded in this period." : "لا توجد بلاغات مسجلة في هذه الفترة.";
    renderAggregateBars(document.getElementById("locationInsights"), data.by_location, emptyText);
    renderAggregateBars(document.getElementById("categoryInsights"), data.by_category, emptyText);
  } catch (error) {
    document.getElementById("communityOverview").textContent = error.message;
  }
}

async function loadServices() {
  const container = document.getElementById("services-list");
  if (!state.servicesActivated) {
    document.getElementById("serviceCount").textContent = "اختر فئة أو ابحث لعرض الخدمات";
    container.innerHTML = '<div class="empty-state guide-placeholder">لم يتم عرض الخدمات بعد. اختر فئة من الأعلى أو ابحث عن خدمة.</div>';
    return;
  }
  const params = new URLSearchParams();
  if (state.category) params.set("category", state.category);
  const search = englishSearchToArabic(document.getElementById("serviceSearch").value.trim());
  if (search) params.set("search", search);
  try {
    const services = await request(`/api/services?${params}`);
    document.getElementById("serviceCount").textContent = state.language === "en"
      ? `${services.length} services in the directory`
      : `${services.length} خدمات في الدليل`;
    container.innerHTML = services.length ? services.map(service => {
      const official = hasOfficialSource(service);
      const description = state.language === "en"
        ? OFFICIAL_SERVICE_COPY_EN[service.title] || service.description || "No description has been added."
        : service.description || "لا يوجد وصف مضاف لهذا السجل.";
      const statusLabel = state.language === "en"
        ? official ? "Official source" : "Directory information"
        : official ? "مصدر رسمي" : "معلومات الدليل";
      return `
      <article class="service-card">
        <div class="service-card-top"><span class="service-icon"><svg viewBox="0 0 24 24" aria-hidden="true">${SERVICE_ICONS[service.category] || SERVICE_ICONS["خدمات مدنية"]}</svg></span><span class="demo-pill">${statusLabel}</span></div>
        <h3>${escapeHtml(state.language === "en" ? SERVICE_TITLE_EN[service.title] || service.title : service.title)}</h3>
        <p>${escapeHtml(description)}</p>
        <div class="service-card-foot"><span>${escapeHtml(localize(service.category))} · ${state.language === "en" ? (official ? "Official information" : "Directory") : (official ? "معلومات رسمية" : "الدليل")}</span><button type="button" data-service-details="${service.id}">${state.language === "en" ? "Details →" : "التفاصيل ←"}</button></div>
      </article>`;
    }).join("") : `<div class="empty-state">${state.language === "en" ? "No matching services. Try another search." : "لا توجد خدمات مطابقة. جرّب تغيير كلمات البحث."}</div>`;
    container.querySelectorAll("[data-service-details]").forEach(button => button.addEventListener("click", () => {
      const service = services.find(item => item.id === Number(button.dataset.serviceDetails));
      if (!service) return;
      showServiceDetails(service);
    }));
  } catch (error) {
    document.getElementById("serviceCount").textContent = state.language === "en" ? "Unable to load services" : "تعذر تحميل الخدمات";
    container.innerHTML = `<div class="empty-state">${escapeHtml(state.language === "en" ? "Unable to load services. Please try again." : error.message)}</div>`;
  }
}

async function loadPlaces() {
  const grid = document.getElementById("placeGrid");
  if (!state.placesActivated) {
    document.getElementById("placeResultCount").textContent = state.language === "en" ? "Choose a destination or search to begin" : "اختر مكانًا أو ابحث للعرض";
    document.getElementById("placeActiveFilter").textContent = state.language === "en" ? "No filter selected" : "لم يتم اختيار تصفية";
    grid.innerHTML = state.language === "en"
      ? '<div class="empty-state guide-placeholder">Choose “All places”, a destination type, or search to explore.</div>'
      : '<div class="empty-state guide-placeholder">لم يتم عرض الأماكن بعد. اضغط «كل الأماكن» أو اختر تصفية أو ابحث.</div>';
    try {
      if (!state.placeCatalog) state.placeCatalog = await request("/api/places");
      document.querySelectorAll(".place-filter-chip").forEach(chip => {
        const count = chip.dataset.placeCategory
          ? state.placeCatalog.filter(place => {
              if (chip.dataset.placeCategory === "شواطئ") {
                return place.category === "شواطئ" || place.category === "شواطئ ومعالم";
              }
              return place.category === chip.dataset.placeCategory;
            }).length
          : state.placeCatalog.length;
        chip.querySelector("b").textContent = count;
      });
    } catch (error) {
      grid.innerHTML = `<div class="empty-state">${escapeHtml(error.message)}</div>`;
    }
    return;
  }
  const params = new URLSearchParams();
  const search = englishSearchToArabic(document.getElementById("placeSearch").value.trim());
  const category = document.getElementById("placeCategory").value;
  const location = document.getElementById("placeLocation").value;
  if (search) params.set("search", search);
  if (category) params.set("category", category);
  if (location) params.set("location", location);
  try {
    const [places, allPlaces] = await Promise.all([
      request(`/api/places?${params}`),
      state.placeCatalog ? Promise.resolve(state.placeCatalog) : request("/api/places")
    ]);
    state.placeCatalog = allPlaces;
    const categoryLabel = category ? localize(category) : (state.language === "en" ? "All destination types" : "كل أنواع الأماكن");
    document.getElementById("placeResultCount").textContent =
      state.language === "en"
        ? `${places.length} ${places.length === 1 ? "place" : "places"}`
        : `${places.length} ${places.length === 1 ? "مكان أو وجهة" : "مكانًا ووجهة"}`;
    document.getElementById("placeActiveFilter").textContent = location
      ? `${categoryLabel} · ${localize(location)}`
      : categoryLabel;
    document.querySelectorAll(".place-filter-chip").forEach(chip => {
      chip.classList.toggle("active", chip.dataset.placeCategory === category);
      const count = chip.dataset.placeCategory
        ? allPlaces.filter(place => {
            if (chip.dataset.placeCategory === "شواطئ") {
              return place.category === "شواطئ" || place.category === "شواطئ ومعالم";
            }
            return place.category === chip.dataset.placeCategory;
          }).length
        : allPlaces.length;
      chip.querySelector("b").textContent = count;
    });
    grid.innerHTML = places.length ? places.map(place => {
      const official = hasOfficialSource(place);
      const officialCopy = official ? OFFICIAL_PLACE_COPY_EN[place.name] : null;
      const description = state.language === "en"
        ? officialCopy?.description || place.description || "No description has been added."
        : place.description || "لا يوجد وصف مضاف لهذا السجل.";
      const highlights = state.language === "en"
        ? officialCopy?.highlights || place.highlights.slice(0, 3)
        : place.highlights.slice(0, 3);
      return `
      <article class="place-card">
        <div class="place-card-top"><span>${escapeHtml(localize(place.category))}</span><span class="demo-pill">${state.language === "en" ? (official ? "Official source" : "Directory information") : (official ? "مصدر رسمي" : "معلومات الدليل")}</span></div>
        <h3>${escapeHtml(localize(place.name))}</h3>
        <p>${escapeHtml(localize(place.location_name))} · ${escapeHtml(description)}</p>
        <ul>${highlights.map(item => `<li>${escapeHtml(item)}</li>`).join("")}</ul>
        <button type="button" class="place-details" data-place-id="${place.id}">${state.language === "en" ? "Planning and visit details" : "تفاصيل التخطيط والزيارة"} <span>${state.language === "en" ? "→" : "←"}</span></button>
      </article>`;
    }).join("") : `<div class="empty-state">${state.language === "en" ? "No matching places. Try another search or filter." : "لا توجد أماكن مطابقة. جرّب بحثًا أو تصفية أخرى."}</div>`;
    grid.querySelectorAll("[data-place-id]").forEach(button => button.addEventListener("click", () => {
      const place = places.find(item => item.id === Number(button.dataset.placeId));
      if (place) showPlaceDetails(place);
    }));
    if (state.map && window.L) {
      state.placeMarkers.forEach(marker => marker.remove());
      state.placeMarkers = [];
      places.filter(place => place.latitude && place.longitude).forEach(place => {
        const marker = L.circleMarker([place.latitude, place.longitude], {
          radius: 6,
          color: "#b27732",
          fillColor: "#f1bd73",
          fillOpacity: 0.9,
          weight: 2,
        }).addTo(state.map);
        marker.bindPopup(`<b>${escapeHtml(place.name)}</b><br>${escapeHtml(localize(place.location_name))}<br>${state.language === "en" ? "Approximate display location" : "موقع تقريبي للعرض"}`);
        state.placeMarkers.push(marker);
      });
    }
  } catch (error) {
    grid.innerHTML = `<div class="empty-state">${escapeHtml(error.message)}</div>`;
  }
}

function showPlaceDetails(place) {
  const dialog = document.getElementById("placeDialog");
  const officialCopy = hasOfficialSource(place) ? OFFICIAL_PLACE_COPY_EN[place.name] : null;
  const official = hasOfficialSource(place);
  dialog.querySelector(".place-dialog-name").textContent = localize(place.name);
  dialog.querySelector(".place-dialog-category").textContent = `${localize(place.category)} · ${localize(place.location_name)}`;
  dialog.querySelector(".place-dialog-description").textContent = state.language === "en"
    ? officialCopy?.description || place.description || "No description has been added."
    : place.description || "لا يوجد وصف مضاف لهذا السجل.";
  dialog.querySelector(".place-dialog-highlights").innerHTML = state.language === "en"
    ? (officialCopy?.highlights || place.highlights).map(item => `<li>${escapeHtml(item)}</li>`).join("")
    : place.highlights.map(item => `<li>${escapeHtml(item)}</li>`).join("");
  dialog.querySelector(".place-dialog-facilities").innerHTML = state.language === "en"
    ? place.facilities.length
      ? place.facilities.map(item => `<li>${escapeHtml(item)}</li>`).join("")
      : "<li>No specific facilities are listed in the source.</li>"
    : official && place.facilities.length
      ? place.facilities.map(item => `<li>${escapeHtml(item)}</li>`).join("")
      : `<li>${official ? "لم يذكر المصدر الرسمي مرافق محددة." : "لا توجد مرافق مسجلة بعد."}</li>`;
  dialog.querySelector(".place-dialog-time").textContent = state.language === "en"
    ? officialCopy?.visitTime || place.best_time || "No seasonal visit information is listed."
    : place.best_time || (official ? "لا يحدد المصدر الرسمي موعدًا موسميًا." : "لا يوجد موعد موسمي مسجل بعد.");
  const sourceLink = dialog.querySelector(".place-dialog-source");
  sourceLink.href = official ? place.official_source : "";
  sourceLink.textContent = state.language === "en" ? "Open official tourism source" : "افتح مصدر السياحة الرسمي";
  sourceLink.hidden = !official;
  dialog.querySelector(".place-dialog-no-source").textContent = official
    ? ""
    : state.language === "en" ? "No source has been added yet." : "لا يوجد مصدر مسجل بعد.";
  dialog.querySelector(".place-dialog-warning").hidden = official;
  if (typeof dialog.showModal === "function") dialog.showModal();
  else dialog.setAttribute("open", "");
}

async function showDestinationDetails(card, location) {
  if (!card || !location) return;
  const dialog = document.getElementById("destinationDialog");
  const image = card.querySelector("img");
  const copy = card.querySelector(".destination-copy");
  const descriptions = {
    "مرسى مطروح": {
      ar: "مرسى مطروح وجهة صيفية على المتوسط. يذكر دليل السياحة الرسمي الشواطئ الفيروزية والأنشطة المائية والأسواق والمتاحف والرحلات المنظمة.",
      en: "Marsa Matrouh is a Mediterranean summer destination. The official tourism guide highlights beaches, water activities, markets, museums, and organized trips."
    },
    "سيوة": {
      ar: "واحة صحراوية تضم بحيرات ملحية وينابيع ساخنة ومواقع أثرية بطلمية ورومانية، وتتميز بالثقافة السيوية والنخيل والزيتون.",
      en: "A desert oasis with salt lakes, hot springs, Ptolemaic and Roman sites, Siwan culture, and palm and olive groves."
    },
    "العلمين": {
      ar: "وجهة ساحلية تضم مدينة العلمين الجديدة وممشى عامًا بطول 14 كم، إضافة إلى متحف ومواقع مرتبطة بمعارك الحرب العالمية الثانية.",
      en: "A coastal destination featuring New Alamein's 14 km public promenade and a museum and sites connected with World War II battles."
    }
  };
  const guides = {
    "مرسى مطروح": "https://www.experienceegypt.eg/en/city/3/marsa-matrouh",
    "سيوة": "https://www.experienceegypt.eg/en/city/15/siwa-oasis",
    "العلمين": "https://www.experienceegypt.eg/en/city/20/north-coast-al-alamein"
  };

  dialog.querySelector(".destination-dialog-image").src = image?.src || "";
  dialog.querySelector(".destination-dialog-image").alt = image?.alt || location;
  dialog.querySelector(".destination-dialog-eyebrow").textContent = copy?.querySelector("small")?.textContent || "";
  dialog.querySelector(".destination-dialog-name").textContent = location;
  dialog.querySelector(".destination-dialog-description").textContent =
    descriptions[location]?.[state.language === "en" ? "en" : "ar"] || "";
  const sourceLink = dialog.querySelector(".destination-dialog-source");
  sourceLink.href = guides[location] || "#";
  sourceLink.textContent = state.language === "en" ? "Open official tourism guide" : "افتح دليل السياحة الرسمي";
  sourceLink.hidden = !guides[location];

  const placesContainer = dialog.querySelector(".destination-dialog-places");
  placesContainer.innerHTML = `<div class="destination-place"><span>${state.language === "en" ? "Loading places..." : "جارٍ تحميل الأماكن..."}</span></div>`;
  try {
    const places = await request(`/api/places?location=${encodeURIComponent(location)}`);
    const destinationPlaces = places.filter(hasOfficialSource);
    placesContainer.innerHTML = destinationPlaces.length
      ? destinationPlaces.slice(0, 8).map(place => {
          const officialCopy = OFFICIAL_PLACE_COPY_EN[place.name];
          const description = state.language === "en"
            ? officialCopy?.description || place.description
            : place.description;
          const source = escapeHtml(place.official_source);
          return `
          <div class="destination-place">
            <strong>${escapeHtml(localize(place.name))}</strong>
            <span>${escapeHtml(localize(place.category))}</span>
            <p>${escapeHtml(description)}</p>
            <a href="${source}" target="_blank" rel="noopener noreferrer">${state.language === "en" ? "Official source" : "المصدر الرسمي"}</a>
          </div>`;
        }).join("")
      : `<div class="destination-place"><span>${state.language === "en" ? "No sourced places are listed yet." : "لا توجد أماكن بمصدر رسمي مسجلة لهذه الوجهة بعد."}</span></div>`;
  } catch (error) {
    placesContainer.innerHTML = `<div class="destination-place"><span>${escapeHtml(error.message)}</span></div>`;
  }

  dialog.querySelector(".destination-dialog-all").onclick = () => {
    if (typeof dialog.close === "function") dialog.close();
    else dialog.removeAttribute("open");
    document.getElementById("placeSearch").value = "";
    document.getElementById("placeCategory").value = "";
    document.getElementById("placeLocation").value = location;
    document.querySelectorAll(".destination-card").forEach(item => item.classList.remove("active"));
    card.classList.add("active");
    state.placesActivated = true;
    loadPlaces();
    document.querySelector(".place-catalog-heading")?.scrollIntoView({ behavior: "smooth", block: "start" });
  };
  dialog.querySelector(".destination-dialog-all").textContent = state.language === "en"
    ? "Browse all places in the directory"
    : "تصفحي جميع الأماكن في الدليل";

  if (typeof dialog.showModal === "function") dialog.showModal();
  else dialog.setAttribute("open", "");
}

window.showDestinationDetails = showDestinationDetails;

let placeSearchTimer;
document.getElementById("placeSearch").addEventListener("input", () => {
  clearTimeout(placeSearchTimer);
  if (document.getElementById("placeSearch").value.trim()) state.placesActivated = true;
  placeSearchTimer = setTimeout(loadPlaces, 250);
});
document.getElementById("placeCategory").addEventListener("change", () => {
  state.placesActivated = true;
  loadPlaces();
});
document.getElementById("placeLocation").addEventListener("change", () => {
  state.placesActivated = true;
  loadPlaces();
});
document.getElementById("placeFilterRow").addEventListener("click", event => {
  const chip = event.target.closest("[data-place-category]");
  if (!chip) return;
  state.placesActivated = true;
  document.getElementById("placeCategory").value = chip.dataset.placeCategory;
  loadPlaces();
});

document.getElementById("categoryFilters").addEventListener("click", event => {
  const button = event.target.closest("[data-category]");
  if (!button) return;
  state.servicesActivated = true;
  state.category = button.dataset.category;
  document.querySelectorAll(".category-chip").forEach(item => item.classList.toggle("active", item === button));
  loadServices();
});
document.getElementById("languageToggle").addEventListener("click", () => {
  state.language = state.language === "ar" ? "en" : "ar";
  localStorage.setItem("matrouh_language", state.language);
  applyLanguage();
});
let searchTimer;
document.getElementById("serviceSearch").addEventListener("input", () => {
  clearTimeout(searchTimer);
  if (document.getElementById("serviceSearch").value.trim()) state.servicesActivated = true;
  searchTimer = setTimeout(loadServices, 250);
});
document.getElementById("showAllServices").addEventListener("click", event => {
  event.preventDefault();
  state.servicesActivated = true;
  state.category = "";
  document.getElementById("serviceSearch").value = "";
  document.querySelectorAll(".category-chip").forEach(item => item.classList.toggle("active", item.dataset.category === ""));
  loadServices();
  document.getElementById("services-list").scrollIntoView({behavior:"smooth", block:"start"});
});
document.getElementById("heroSearch").addEventListener("submit", event => {
  event.preventDefault();
  document.getElementById("serviceSearch").value = document.getElementById("heroSearchInput").value;
  state.servicesActivated = Boolean(document.getElementById("serviceSearch").value.trim());
  document.getElementById("services").scrollIntoView({behavior:"smooth"});
  loadServices();
});
document.querySelectorAll("[data-search]").forEach(button => button.addEventListener("click", () => {
  document.getElementById("heroSearchInput").value = button.dataset.search;
  document.getElementById("serviceSearch").value = button.dataset.search;
  state.servicesActivated = true;
  loadServices();
}));

const chatMessages = document.getElementById("chatMessages");
document.getElementById("chatForm").addEventListener("submit", async event => {
  event.preventDefault();
  const input = document.getElementById("chatQuestion");
  const question = input.value.trim();
  if (!question) return;
  const suggestions = chatMessages.querySelector(".suggestions");
  if (suggestions) suggestions.remove();
  chatMessages.insertAdjacentHTML("beforeend", `<div class="message user-message"><div><p>${escapeHtml(question)}</p><small>الآن</small></div></div>`);
  input.value = "";
  const pending = document.createElement("div");
  pending.className = "message assistant-message";
  pending.innerHTML = `<span class="message-avatar">✳</span><div><p>${state.language === "en" ? "Checking available information..." : "أراجع المعلومات المتاحة..."}</p></div>`;
  chatMessages.append(pending);
  chatMessages.scrollTop = chatMessages.scrollHeight;
  try {
    const answer = await request("/api/chat", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({question})});
    pending.querySelector("p").textContent = answer.answer;
    const modeLabel = answer.mode === "ai"
      ? (state.language === "en" ? "AI-assisted · grounded in approved records" : "مساعد ذكاء اصطناعي · استنادًا إلى سجلات معتمدة")
      : answer.status === "provider_error" || answer.status === "invalid_response"
        ? (state.language === "en" ? "AI unavailable · showing local information" : "تعذر استخدام الذكاء الاصطناعي · تُعرض المعلومات المحلية")
        : answer.status === "catalog_answer"
        ? (state.language === "en" ? "Answer from the official directory" : "إجابة من الدليل الرسمي")
          : answer.status === "not_configured"
            ? (state.language === "en" ? "Local answer · no AI key configured" : "إجابة محلية · لم يتم إعداد مفتاح الذكاء الاصطناعي")
            : (state.language === "en" ? "Local platform information" : "معلومات محلية من المنصة");
    const sources = (answer.sources || []).map(source => {
      const title = escapeHtml(source.title || "");
      const label = source.updated_at ? `${title} · ${localDate(source.updated_at)}` : title;
      return source.url
        ? `<a href="${escapeHtml(source.url)}" target="_blank" rel="noopener noreferrer">${label}</a>`
        : label;
    }).filter(Boolean);
    pending.querySelector("div").insertAdjacentHTML("beforeend", `<small>${modeLabel}</small>${sources.length ? `<small class="assistant-sources">${state.language === "en" ? "Source: " : "المصدر: "}${sources.join("، ")}</small>` : ""}`);
  } catch (error) {
    pending.querySelector("p").textContent = error.message;
    pending.classList.add("error");
  }
  chatMessages.scrollTop = chatMessages.scrollHeight;
});
document.querySelector(".suggestions")?.addEventListener("click", event => {
  const button = event.target.closest("button");
  if (!button) return;
  document.getElementById("chatQuestion").value = button.textContent;
  document.getElementById("chatForm").requestSubmit();
});

document.getElementById("reportImage").addEventListener("change", event => {
  const file = event.target.files[0];
  document.getElementById("fileName").textContent = file
    ? file.name
    : state.language === "en" ? "Add an image (JPG, PNG, WEBP)" : "أضف صورة (JPG, PNG, WEBP)";
});
document.getElementById("useLocation").addEventListener("click", () => {
  if (!navigator.geolocation) return showToast(state.language === "en" ? "Location access is not supported by this browser." : "المتصفح لا يدعم تحديد الموقع.");
  navigator.geolocation.getCurrentPosition(position => {
    document.querySelector('[name="latitude"]').value = position.coords.latitude;
    document.querySelector('[name="longitude"]').value = position.coords.longitude;
    showToast(state.language === "en" ? "Location added to the prototype complaint." : "تم تحديد الموقع. سيُرفق بالبلاغ التجريبي.");
  }, () => showToast(state.language === "en" ? "Unable to get your location. Check browser permissions." : "تعذر تحديد الموقع. تحقق من إعدادات المتصفح."));
});
document.getElementById("reportForm").addEventListener("submit", async event => {
  event.preventDefault();
  const form = event.currentTarget;
  const result = document.getElementById("reportResult");
  result.className = "form-result";
  result.textContent = state.language === "en"
    ? "Submitting the prototype complaint and analyzing its description..."
    : "جارٍ تسجيل البلاغ التجريبي وتحليل وصفه...";
  const data = Object.fromEntries(new FormData(form).entries());
  const file = document.getElementById("reportImage").files[0];
  const payload = {
    citizen_name: data.citizen_name || null, phone: data.phone || null,
    location_name: data.location_name, category: data.category, description: data.description,
    latitude: data.latitude ? Number(data.latitude) : null, longitude: data.longitude ? Number(data.longitude) : null
  };
  const body = new FormData();
  body.append("payload", JSON.stringify(payload));
  if (file) body.append("image", file);
  try {
    const report = await request("/api/reports", {method:"POST", body});
    result.innerHTML = state.language === "en"
      ? `Prototype complaint submitted. Tracking number: <strong>${escapeHtml(report.tracking_number)}</strong>. Keep it to check updates.`
      : `تم تسجيل بلاغ تجريبي. رقم التتبع: <strong>${escapeHtml(report.tracking_number)}</strong> — احتفظ به للمتابعة.`;
    form.reset();
    document.getElementById("fileName").textContent = state.language === "en" ? "Add an image (JPG, PNG, WEBP)" : "أضف صورة (JPG, PNG, WEBP)";
    loadCommunityInsights();
  } catch (error) {
    formError(result, error.message);
  }
});
document.getElementById("trackForm").addEventListener("submit", async event => {
  event.preventDefault();
  const result = document.getElementById("trackingResult");
  result.textContent = state.language === "en" ? "Searching..." : "جارٍ البحث...";
  try {
    const report = await request(`/api/reports/${encodeURIComponent(document.getElementById("trackingNumber").value.trim())}`);
    const history = report.history.map(item => `<li><span class="status-badge status-${item.status}">${state.language === "en" ? STATUS_EN[item.status] || "Unknown" : STATUS_LABELS[item.status] || "غير معروف"}</span> ${escapeHtml(item.note)} · ${localDate(item.created_at)}</li>`).join("");
    const placeLabel = state.language === "en" ? "Prototype complaint in" : "بلاغ تجريبي في";
    const statusLabel = state.language === "en" ? STATUS_EN[report.status] || "Unknown" : STATUS_LABELS[report.status] || "غير معروف";
    result.innerHTML = `${placeLabel} ${escapeHtml(localize(report.location_name))} · ${escapeHtml(localize(report.category))} — <span class="status-badge status-${report.status}">${statusLabel}</span><ol class="tracking-history">${history}</ol>`;
  } catch (error) { result.textContent = error.message; }
});

document.getElementById("menuToggle").addEventListener("click", event => {
  const menu = document.getElementById("mainNav");
  const isOpen = menu.classList.toggle("open");
  event.currentTarget.setAttribute("aria-expanded", String(isOpen));
});
document.getElementById("mainNav").addEventListener("click", event => {
  if (event.target.closest("a")) {
    document.getElementById("mainNav").classList.remove("open");
    document.getElementById("menuToggle").setAttribute("aria-expanded", "false");
  }
});
document.querySelector(".dialog-close")?.addEventListener("click", () => {
  const dialog = document.getElementById("serviceDialog");
  if (typeof dialog.close === "function") dialog.close();
  else dialog.removeAttribute("open");
});
document.getElementById("serviceDialog")?.addEventListener("click", event => {
  if (event.target === event.currentTarget) event.currentTarget.close();
});
document.querySelector(".place-dialog-close")?.addEventListener("click", () => {
  const dialog = document.getElementById("placeDialog");
  if (typeof dialog.close === "function") dialog.close();
  else dialog.removeAttribute("open");
});
document.getElementById("placeDialog")?.addEventListener("click", event => {
  if (event.target === event.currentTarget) event.currentTarget.close();
});
document.querySelector(".destination-dialog-close")?.addEventListener("click", () => {
  const dialog = document.getElementById("destinationDialog");
  if (typeof dialog.close === "function") dialog.close();
  else dialog.removeAttribute("open");
});
document.getElementById("destinationDialog")?.addEventListener("click", event => {
  if (event.target === event.currentTarget) event.currentTarget.close();
});

const mapPlaces = [
  {name:"مرسى مطروح", coords:[31.3543,27.2373]}, {name:"الحمام", coords:[30.85,29.39]},
  {name:"العلمين", coords:[30.83,28.95]}, {name:"الضبعة", coords:[31.04,28.43]},
  {name:"النجيلة", coords:[31.07,26.88]}, {name:"سيدي براني", coords:[31.61,25.93]},
  {name:"السلوم", coords:[31.56,25.15]}, {name:"سيوة", coords:[29.20,25.52]}
];
async function renderMapMarkers() {
  if (!state.map || !window.L) return;
  state.markers.forEach(marker => marker.remove());
  state.markers = [];
  const category = document.getElementById("mapCategory").value;
  mapPlaces.forEach(place => {
    const city = L.circleMarker(place.coords, {radius:7, color:"#138c85", fillColor:"#28b9ae", fillOpacity:.9, weight:2}).addTo(state.map);
    city.bindPopup(`<b>${escapeHtml(localize(place.name))}</b><br>${state.language === "en" ? "Approximate district center" : "مركز المدينة أو المنطقة تقريبي"}`);
    state.markers.push(city);
  });
  try {
    const insights = await request("/api/community/insights");
    const counts = insights.by_location_category
      .filter(item => !category || item.category === category)
      .reduce((groups, item) => {
        groups[item.location] = (groups[item.location] || 0) + item.count;
        return groups;
      }, {});
    mapPlaces.forEach(place => {
      const count = counts[place.name] || 0;
      if (!count) return;
      const marker = L.circleMarker(place.coords, {
        radius: Math.min(20, 8 + Math.sqrt(count) * 2),
        color: "#bd6a38",
        fillColor: "#e8a06c",
        fillOpacity: .55,
        weight: 2
      }).addTo(state.map);
      marker.bindPopup(`<b>${escapeHtml(localize(place.name))}</b><br>${count} ${state.language === "en" ? "recorded complaints" : "بلاغ مسجل"}${category ? `<br>${escapeHtml(localize(category))}` : ""}${insights.data_is_demo ? `<br>${state.language === "en" ? "Includes demo records" : "تشمل بيانات تجريبية"}` : ""}`);
      state.markers.push(marker);
    });
    document.querySelector(".map-caption").textContent = state.language === "en"
      ? `Complaint counts use saved records at approximate district centers. ${insights.data_is_demo ? "Some records are explicitly labeled as demo data." : "These are not official statistics."}`
      : `الأعداد من البلاغات المسجلة وتظهر عند مراكز تقريبية للمناطق. ${insights.data_is_demo ? "بعض السجلات موسومة بوضوح بأنها تجريبية." : "ولا تمثل إحصاءات رسمية."}`;
  } catch (error) {
    document.querySelector(".map-caption").textContent = error.message;
  }
}
document.getElementById("mapCategory").addEventListener("change", renderMapMarkers);
if (window.L) {
  state.map = L.map("map", {scrollWheelZoom:false}).setView([30.75,27.4], 7);
  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {maxZoom:18, attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'}).addTo(state.map);
  renderMapMarkers();
} else {
  document.getElementById("map").innerHTML = '<div class="map-fallback">تعذر تحميل الخريطة. تحقق من اتصال الإنترنت.</div>';
}

function setAdminLoggedIn(loggedIn) {
  document.getElementById("adminLogin").classList.toggle("hidden", loggedIn);
  document.getElementById("adminDashboard").classList.toggle("hidden", !loggedIn);
}
document.getElementById("loginForm").addEventListener("submit", async event => {
  event.preventDefault();
  const data = Object.fromEntries(new FormData(event.currentTarget).entries());
  const message = document.getElementById("loginMessage");
  message.className = "form-result";
  try {
    const result = await request("/api/admin/login", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(data)});
    state.token = result.access_token;
    localStorage.setItem("matrouh_admin_token", state.token);
    setAdminLoggedIn(true);
    await loadDashboard();
  } catch (error) { formError(message, error.message); }
});
document.getElementById("logoutButton").addEventListener("click", () => {
  state.token = "";
  localStorage.removeItem("matrouh_admin_token");
  state.reportImageUrls.forEach(url => URL.revokeObjectURL(url));
  state.reportImageUrls = [];
  document.querySelectorAll(".report-image-preview").forEach(image => {
    image.removeAttribute("src");
    image.hidden = true;
  });
  setAdminLoggedIn(false);
});
async function loadDashboard() {
  if (!state.token) return;
  ensureAdminLayout();
  setAdminLoggedIn(true);
  try {
    await loadAdminOverview();
    await loadAdminServices();
    await loadAdminReports();
  } catch (error) {
    if (error.message.includes("تسجيل الدخول")) {
      state.token = "";
      localStorage.removeItem("matrouh_admin_token");
      setAdminLoggedIn(false);
    } else showToast(error.message);
  }
}
function adminFilterParams(includeSearch = false) {
  const params = new URLSearchParams();
  const values = [
    ["status", "adminStatus"], ["priority", "adminPriority"],
    ["category", "adminCategory"], ["location", "adminLocation"],
    ["date_from", "adminDateFrom"], ["date_to", "adminDateTo"]
  ];
  if (includeSearch) values.unshift(["search", "adminSearch"]);
  values.forEach(([key, id]) => {
    const element = document.getElementById(id);
    const value = element?.value.trim();
    if (value) params.set(key, value);
  });
  return params;
}
async function loadAdminOverview() {
  const overview = await request(`/api/admin/overview?${adminFilterParams()}`);
  const values = state.language === "en"
    ? [["Filtered complaints", overview.reports.total], ["New", overview.reports.new], ["Under review", overview.reports.under_review], ["In progress", overview.reports.in_progress], ["Resolved", overview.reports.resolved]]
    : [["البلاغات المطابقة", overview.reports.total], ["جديدة", overview.reports.new], ["قيد المراجعة", overview.reports.under_review], ["جارٍ العمل", overview.reports.in_progress], ["تم الحل", overview.reports.resolved]];
  document.getElementById("adminStats").innerHTML = values.map(([label, value]) => `<div class="admin-stat"><span>${label}</span><b>${value}</b></div>`).join("");
  renderAdminChart("statusChart", state.language === "en" ? "Complaints by status" : "توزيع البلاغات حسب الحالة", Object.entries(overview.reports).filter(([key]) => key !== "total").map(([name, count]) => ({name: state.language === "en" ? STATUS_EN[name] : STATUS_LABELS[name], count})));
  renderAdminChart("locationChart", state.language === "en" ? "Complaints by district" : "البلاغات حسب المركز", overview.by_location);
  renderAdminChart("categoryChart", state.language === "en" ? "Complaints by category" : "البلاغات حسب الفئة", overview.by_category);
  renderAdminChart("monthlyChart", state.language === "en" ? "Monthly trend" : "الاتجاه الشهري", overview.monthly_trends.map(item => ({name:item.month, count:item.count})));
  renderAdminChart("repeatedChart", state.language === "en" ? "Unresolved complaints by area" : "البلاغات غير المحلولة حسب المنطقة", overview.unresolved_by_area.map(item => ({name:`${localize(item.location)} · ${localize(item.category)}`, count:item.count})));
  renderAdminMap(overview.map_points || [], overview.by_location || []);
  document.querySelector(".admin-privacy-note").textContent = state.language === "en"
    ? (overview.data_is_demo
      ? "Includes records labeled as prototype data. Analytics use saved complaints and reflect your selected filters; they are not official statistics."
      : "Analytics use saved complaints and reflect your selected filters; they are not official statistics.")
    : (overview.data_is_demo
      ? "تتضمن سجلات موسومة بأنها تجريبية. التحليلات من البلاغات المسجلة ووفق الفلاتر المحددة، ولا تمثل إحصاءات رسمية."
      : "التحليلات من البلاغات المسجلة ووفق الفلاتر المحددة، ولا تمثل إحصاءات رسمية.");
}
function renderAdminChart(elementId, title, entries) {
  const chart = document.getElementById(elementId);
  chart.innerHTML = `<strong>${title}</strong>${aggregateBarsMarkup(entries, state.language === "en" ? "Not enough data to display." : "لا توجد بيانات كافية للعرض.")}`;
}
async function loadAdminReports() {
  const params = adminFilterParams(true);
  const tbody = document.getElementById("adminReports");
  try {
    const reports = await request(`/api/admin/reports?${params}`);
    tbody.innerHTML = reports.map(report => `<tr>
      <td><b>${escapeHtml(report.tracking_number)}</b></td><td>${escapeHtml(localize(report.category))}</td><td>${escapeHtml(localize(report.location_name))}</td>
      <td class="report-description">${escapeHtml(report.description)}</td><td>${localDate(report.created_at)}</td>
      <td><span>${state.language === "en" ? PRIORITY_EN[report.priority] || report.priority : PRIORITY_LABELS[report.priority] || report.priority}</span></td>
      <td>${escapeHtml(report.assigned_department || (state.language === "en" ? "Unassigned" : "غير محددة"))}</td>
      <td><select class="status-select status-${report.status}" aria-label="${state.language === "en" ? "Complaint status" : "حالة البلاغ"}">${Object.entries(STATUS_LABELS).map(([key,label]) => `<option value="${key}" ${key === report.status ? "selected" : ""}>${state.language === "en" ? STATUS_EN[key] : label}</option>`).join("")}</select></td>
      <td><details class="report-followup"><summary>${state.language === "en" ? "Add follow-up" : "إضافة متابعة"}</summary>
        ${report.image_path ? `<div class="report-image-control"><button type="button" class="button button-outline view-report-image" data-tracking="${escapeHtml(report.tracking_number)}">${state.language === "en" ? "View attached image" : "عرض الصورة المرفقة"}</button><img class="report-image-preview" alt="${state.language === "en" ? "Image attached to this complaint" : "الصورة المرفقة بهذا البلاغ"}" hidden></div>` : ""}
        <div class="ai-suggestion">
          <b>${state.language === "en" ? "Analysis suggestion — not a government decision" : "اقتراح التحليل — ليس قرارًا حكوميًا"}</b>
          <span class="ai-mode-badge">${report.ai_mode === "ai"
            ? (state.language === "en" ? "LLM analysis" : "تحليل بنموذج لغوي")
            : (report.ai_status === "not_configured"
              ? (state.language === "en" ? "Rule-based preliminary suggestion · no API key" : "اقتراح قواعد أولي · لا يوجد مفتاح API")
              : (state.language === "en" ? "Rule-based preliminary suggestion · AI unavailable" : "اقتراح قواعد أولي · خدمة الذكاء الاصطناعي غير متاحة"))}</span>
          <p><b>${state.language === "en" ? "Category:" : "الفئة:"}</b> ${escapeHtml(localize(report.ai_category || "غير متاح"))} ·
          <b>${state.language === "en" ? "Priority:" : "الأولوية:"}</b> ${state.language === "en" ? PRIORITY_EN[report.ai_priority] || "Unavailable" : PRIORITY_LABELS[report.ai_priority] || "غير متاح"} ·
          <b>${state.language === "en" ? "Department:" : "الجهة:"}</b> ${escapeHtml(report.ai_department || (state.language === "en" ? "Unavailable" : "غير متاح"))}</p>
          <p><b>${state.language === "en" ? "Summary:" : "الملخص:"}</b> ${escapeHtml(report.ai_summary || "غير متاح")}</p>
          <p><b>${state.language === "en" ? "Reason:" : "سبب الاقتراح:"}</b> ${escapeHtml(report.ai_reason || "غير متاح")}</p>
          <p><b>${state.language === "en" ? "Confidence:" : "الثقة التقديرية:"}</b> ${report.ai_confidence == null ? "—" : `${Math.round(report.ai_confidence * 100)}%`} · ${state.language === "en" ? "not a calibrated probability" : "تقدير غير معاير إحصائيًا"}</p>
          <p><b>${state.language === "en" ? "Next action:" : "الخطوة المقترحة:"}</b> ${escapeHtml(report.ai_recommended_action || "غير متاح")}</p>
        </div>
        <p class="review-state">${state.language === "en" ? "Employee decision:" : "قرار الموظف:"} ${escapeHtml(reviewDecisionLabel(report.ai_review_decision))}</p>
        <label>${state.language === "en" ? "Final category (manual review)" : "الفئة النهائية (مراجعة يدوية)"}<select class="review-category">${["نظافة","إنارة","طرق","مياه","صرف صحي","بيئة","خدمات عامة","إشغالات","أخرى"].map(category => `<option value="${category}" ${category === report.category ? "selected" : ""}>${escapeHtml(localize(category))}</option>`).join("")}</select></label>
        <label>${state.language === "en" ? "Final priority" : "الأولوية النهائية"}<select class="priority-select">${Object.entries(PRIORITY_LABELS).map(([key,label]) => `<option value="${key}" ${key === report.priority ? "selected" : ""}>${state.language === "en" ? PRIORITY_EN[key] : label}</option>`).join("")}</select></label>
        <label>${state.language === "en" ? "Final department" : "الجهة النهائية"}<input class="department-input" maxlength="120" value="${escapeHtml(report.assigned_department || report.ai_department || "")}"></label>
        <div class="analysis-actions">
          <button type="button" class="button button-primary review-analysis" data-decision="accepted" data-tracking="${escapeHtml(report.tracking_number)}">${state.language === "en" ? "Accept suggestions" : "اعتماد الاقتراحات"}</button>
          <button type="button" class="button button-outline review-analysis" data-decision="rejected" data-tracking="${escapeHtml(report.tracking_number)}">${state.language === "en" ? "Reject" : "رفض الاقتراحات"}</button>
          <button type="button" class="button button-outline review-analysis" data-decision="manual" data-tracking="${escapeHtml(report.tracking_number)}">${state.language === "en" ? "Save manual decision" : "حفظ القرار اليدوي"}</button>
        </div>
        <div class="related-complaints"><button type="button" class="button button-outline load-related" data-tracking="${escapeHtml(report.tracking_number)}">${state.language === "en" ? "Find potentially related complaints" : "البحث عن بلاغات مرتبطة محتملة"}</button><div class="related-results" aria-live="polite"></div></div>
        <details class="report-history"><summary>${state.language === "en" ? "Full complaint history" : "السجل الكامل للبلاغ"}</summary><ol>${(report.history || []).map(item => `<li>${escapeHtml(STATUS_LABELS[item.status] || item.status)} · ${escapeHtml(item.note)} · ${localDate(item.created_at)}</li>`).join("")}</ol></details>
        ${report.ai_reviews?.length ? `<details class="report-history"><summary>${state.language === "en" ? "Employee review audit" : "سجل مراجعات الموظفين"}</summary><ol>${report.ai_reviews.map(review => `<li>${escapeHtml(review.decision)} · ${escapeHtml(review.category || "")} / ${escapeHtml(review.priority || "")} · ${escapeHtml(review.department || "")} · ${escapeHtml(review.changed_by)} · ${localDate(review.created_at)}${review.note ? ` · ${escapeHtml(review.note)}` : ""}</li>`).join("")}</ol></details>` : ""}
        <label>${state.language === "en" ? "Public status update" : "تحديث يظهر للمواطن"}<input class="public-note" maxlength="240" placeholder="${state.language === "en" ? "Update visible to the citizen" : "معلومة عن حالة البلاغ"}"></label>
        <label>${state.language === "en" ? "Internal team note" : "ملاحظة داخلية للفريق"}<textarea class="internal-note" maxlength="2000" placeholder="${state.language === "en" ? "Not visible to the citizen" : "ملاحظة لا تظهر للمواطن"}"></textarea></label>
        ${report.internal_notes?.length ? `<ul>${report.internal_notes.map(note => `<li>${escapeHtml(note.note)} <small>${escapeHtml(note.changed_by)} · ${localDate(note.created_at)}</small></li>`).join("")}</ul>` : ""}
        <button type="button" class="button button-primary save-report" data-tracking="${escapeHtml(report.tracking_number)}">${state.language === "en" ? "Save update" : "حفظ التحديث"}</button>
      </details></td></tr>`).join("") || `<tr><td colspan="9">${state.language === "en" ? "No matching complaints." : "لا توجد بلاغات مطابقة."}</td></tr>`;
      state.reportImageUrls.forEach(url => URL.revokeObjectURL(url));
      state.reportImageUrls = [];
      tbody.querySelectorAll(".view-report-image").forEach(button => button.addEventListener("click", async () => {
        const preview = button.nextElementSibling;
        if (!preview.hidden) {
          preview.hidden = true;
          button.textContent = state.language === "en" ? "View attached image" : "عرض الصورة المرفقة";
          return;
        }
        try {
          const response = await fetch(
            `/api/admin/reports/${encodeURIComponent(button.dataset.tracking)}/image`,
            {headers: {Authorization: `Bearer ${state.token}`}}
          );
          if (!response.ok) {
            const body = await response.json().catch(() => ({}));
            throw new Error(body.detail || (state.language === "en" ? "Unable to load this image." : "تعذر تحميل الصورة."));
          }
          const url = URL.createObjectURL(await response.blob());
          state.reportImageUrls.push(url);
          preview.src = url;
          preview.hidden = false;
          button.textContent = state.language === "en" ? "Hide attached image" : "إخفاء الصورة";
        } catch (error) {
          showToast(error.message);
        }
      }));
    tbody.querySelectorAll(".load-related").forEach(button => button.addEventListener("click", async () => {
      const results = button.nextElementSibling;
      results.textContent = state.language === "en" ? "Checking recent open reports..." : "جارٍ فحص البلاغات المفتوحة الحديثة...";
      try {
        const result = await request(`/api/admin/reports/${encodeURIComponent(button.dataset.tracking)}/related`);
        if (!result.related.length) {
          results.textContent = state.language === "en" ? "No sufficiently similar open reports were found." : "لم تُعثر على بلاغات مفتوحة متشابهة بما يكفي.";
          return;
        }
        results.innerHTML = `<small>${result.method === "embeddings"
          ? (state.language === "en" ? "Semantic embeddings" : "تشابه دلالي باستخدام التضمينات")
          : (state.language === "en" ? "Text-overlap fallback" : "تطابق نصي احتياطي")}</small><ul>${result.related.map(item => `<li><b>${escapeHtml(item.tracking_number)}</b> · ${item.score}% · ${escapeHtml(localize(item.location_name))} · ${escapeHtml(STATUS_LABELS[item.status] || item.status)}${item.is_demo ? ` · ${state.language === "en" ? "demo record" : "سجل تجريبي"}` : ""}<br>${escapeHtml(item.reason)}</li>`).join("")}</ul>`;
      } catch (error) {
        results.textContent = error.message;
      }
    }));
    tbody.querySelectorAll(".review-analysis").forEach(button => button.addEventListener("click", async () => {
      const row = button.closest("tr");
      const decision = button.dataset.decision;
      const payload = {decision, note: ""};
      if (decision === "manual") {
        payload.category = row.querySelector(".review-category").value;
        payload.priority = row.querySelector(".priority-select").value;
        payload.department = row.querySelector(".department-input").value.trim();
      }
      try {
        await request(`/api/admin/reports/${encodeURIComponent(button.dataset.tracking)}/analysis`, {
          method:"PATCH", headers:{"Content-Type":"application/json"}, body:JSON.stringify(payload)
        });
        await loadDashboard();
        showToast(state.language === "en" ? "Employee review decision saved." : "تم حفظ قرار مراجعة الموظف.");
      } catch (error) { showToast(error.message); }
    }));
    tbody.querySelectorAll(".save-report").forEach(button => button.addEventListener("click", async () => {
      const row = button.closest("tr");
      try {
        const internalNote = row.querySelector(".internal-note").value.trim();
        await request(`/api/admin/reports/${encodeURIComponent(button.dataset.tracking)}/status`, {
          method:"PATCH", headers:{"Content-Type":"application/json"},
          body:JSON.stringify({
            status:row.querySelector(".status-select").value,
            note:row.querySelector(".public-note").value.trim(),
            internal_note:internalNote || null
          })
        });
        await loadDashboard();
        showToast("تم حفظ تحديث متابعة البلاغ.");
      } catch (error) { showToast(error.message); }
    }));
  } catch (error) { tbody.innerHTML = `<tr><td colspan="9">${escapeHtml(error.message)}</td></tr>`; }
}
async function loadAdminServices() {
  let controls = document.getElementById("serviceEditControls");
  if (!controls) {
    controls = document.createElement("div");
    controls.id = "serviceEditControls";
    controls.className = "service-edit-controls";
    controls.innerHTML = `<label for="serviceEditSelect">${state.language === "en" ? "Current services" : "الخدمات الحالية"}</label><select id="serviceEditSelect"><option value="">${state.language === "en" ? "Choose a service to edit" : "اختر خدمة لتعديلها"}</option></select><button type="button" class="button button-outline" id="editServiceButton">${state.language === "en" ? "Load for editing" : "تحميل للتعديل"}</button><button type="button" class="button button-outline hidden" id="cancelServiceEdit">${state.language === "en" ? "Cancel editing" : "إلغاء التعديل"}</button>`;
    document.getElementById("serviceForm").before(controls);
    document.getElementById("editServiceButton").addEventListener("click", () => {
      const service = state.adminServices.find(item => item.id === Number(document.getElementById("serviceEditSelect").value));
      if (!service) return showToast(state.language === "en" ? "Choose a service first." : "اختر خدمة من القائمة أولًا.");
      const form = document.getElementById("serviceForm");
      form.elements.title.value = service.title;
      form.elements.category.value = service.category;
      form.elements.description.value = service.description;
      form.elements.office.value = service.office || "";
      form.elements.contact.value = service.contact || "";
      form.elements.working_hours.value = service.working_hours || "";
      form.elements.required_documents.value = (service.required_documents || []).join("\n");
      form.elements.application_steps.value = (service.application_steps || []).join("\n");
      form.elements.official_source.value = service.official_source || "";
      form.elements.is_verified.checked = service.is_verified;
      form.dataset.serviceId = service.id;
      form.querySelector("button[type=submit]").textContent = state.language === "en" ? "Save changes" : "حفظ التعديلات";
      document.getElementById("cancelServiceEdit").classList.remove("hidden");
    });
    document.getElementById("cancelServiceEdit").addEventListener("click", resetServiceEditor);
  }
  try {
    state.adminServices = await request("/api/admin/services");
    const select = document.getElementById("serviceEditSelect");
    select.innerHTML = `<option value="">${state.language === "en" ? "Choose a service to edit" : "اختر خدمة لتعديلها"}</option>` + state.adminServices.map(item => `<option value="${item.id}">${escapeHtml(item.title)} · ${escapeHtml(item.category)}</option>`).join("");
  } catch (error) { showToast(error.message); }
}
function resetServiceEditor() {
  const form = document.getElementById("serviceForm");
  form.reset();
  delete form.dataset.serviceId;
  form.querySelector("button[type=submit]").textContent = state.language === "en" ? "Add to directory" : "إضافة إلى الدليل";
  document.getElementById("cancelServiceEdit").classList.add("hidden");
}
let adminSearchTimer;
async function refreshAdminFilters() {
  try {
    await Promise.all([loadAdminOverview(), loadAdminReports()]);
  } catch (error) {
    showToast(error.message);
  }
}
["adminSearch","adminStatus","adminPriority","adminCategory","adminLocation"].forEach(id => {
  const element = document.getElementById(id);
  element.addEventListener(element.tagName === "INPUT" ? "input" : "change", () => {
    clearTimeout(adminSearchTimer);
    adminSearchTimer = setTimeout(refreshAdminFilters, 220);
  });
});
document.getElementById("applyAdminFilters").addEventListener("click", refreshAdminFilters);
document.getElementById("exportReports").addEventListener("click", async () => {
  const params = adminFilterParams(true);
  try {
    const response = await fetch(`/api/admin/reports/export.csv?${params}`, {headers:{"Authorization":`Bearer ${state.token}`}});
    if (!response.ok) {
      const body = await response.json().catch(() => ({}));
      throw new Error(body.detail || "تعذر تنزيل التقرير.");
    }
    const url = URL.createObjectURL(await response.blob());
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = "matrouh-reports-summary.csv";
    anchor.click();
    URL.revokeObjectURL(url);
  } catch (error) { showToast(error.message); }
});
document.getElementById("serviceForm").addEventListener("submit", async event => {
  event.preventDefault();
  const form = event.currentTarget;
  const data = Object.fromEntries(new FormData(form).entries());
  data.is_verified = form.elements.is_verified.checked;
  data.is_demo = !data.is_verified;
  data.required_documents = form.elements.required_documents.value
    .split(/\r?\n/).map(value => value.trim()).filter(Boolean);
  data.application_steps = form.elements.application_steps.value
    .split(/\r?\n/).map(value => value.trim()).filter(Boolean);
  const result = document.getElementById("serviceAdminResult");
  result.className = "form-result";
  try {
    const serviceId = form.dataset.serviceId;
    const method = serviceId ? "PUT" : "POST";
    const url = serviceId ? `/api/admin/services/${serviceId}` : "/api/admin/services";
    await request(url, {method, headers:{"Content-Type":"application/json"}, body:JSON.stringify(data)});
    result.textContent = serviceId ? "تم تحديث الخدمة." : "تمت إضافة الخدمة إلى الدليل.";
    resetServiceEditor();
    await loadAdminServices();
    await loadServices();
  } catch (error) { formError(result, error.message); }
});
document.getElementById("placeForm").addEventListener("submit", async event => {
  event.preventDefault();
  const form = event.currentTarget;
  const data = Object.fromEntries(new FormData(form).entries());
  data.is_verified = form.elements.is_verified.checked;
  data.is_demo = !data.is_verified;
  data.highlights = [];
  data.facilities = [];
  data.best_time = "";
  data.official_source = data.official_source || "";
  data.latitude = null;
  data.longitude = null;
  const result = document.getElementById("placeAdminResult");
  result.className = "form-result";
  try {
    await request("/api/admin/places", {
      method:"POST",
      headers:{"Content-Type":"application/json"},
      body:JSON.stringify(data),
    });
    result.textContent = "تمت إضافة المكان إلى دليل مطروح.";
    form.reset();
    await loadPlaces();
  } catch (error) { formError(result, error.message); }
});
if (state.token) loadDashboard();
loadServices();
loadCommunityInsights();
loadPlaces();
applyLanguage();
