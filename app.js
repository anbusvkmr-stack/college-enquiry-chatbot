/* St. Joseph's College chatbot - frontend (online use: needs internet for map tiles & voice) */
(() => {
  "use strict";
  const $ = (s) => document.querySelector(s);

  // ------------------------------------------------------------------ i18n
  const UI = {
    en: {
      title: "St. Joseph's College Assistant", subtitle: "Cuddalore · Autonomous", langBtn: "தமிழ்",
      map: "Campus Map", login: "Student Login", placeholder: "Ask about fees, timing, results...",
      mapTitle: "Campus Map", mapHint: "Tip: click any empty spot on the map to see its latitude/longitude (used to fix pin positions).",
      uid: "User ID (Roll No)", pwd: "Password", cancel: "Cancel", loginBtn: "Login", loginTitle: "Student Login",
      profileTitle: "My Details", logout: "Logout", close: "Close", myDetails: "My Details",
      name: "Name", roll: "Roll No", course: "Course", year: "Year", email: "Email", phone: "Phone", dob: "Date of birth",
      welcome: "Vanakkam! 🙏 I am the St. Joseph's College assistant. Ask me about fees, timing, blocks, students, schemes, results and more. You can type in English, Tamil or Tanglish, or tap the 🎙️ microphone.",
      chips: [["💰 CS fees (UG)", "computer science fees in ug"], ["🕘 College timing", "college timing"], ["🏫 Blocks", "how many blocks"],
              ["👥 Students", "how many students boys girls"], ["🎓 Govt schemes", "government schemes"], ["📝 Results", "result"],
              ["🗺️ Campus map", "campus map"], ["🍽️ Canteen", "where is canteen"], ["🛏️ Hostel", "hostel"]],
      listening: "Listening...", noMic: "Voice input is not supported in this browser. Please use Chrome or Edge.",
      offlineVoice: "Voice needs an internet connection.", micDenied: "Microphone permission was denied.",
      noSpeech: "Speech output is not supported in this browser.", noTamilVoice: "A Tamil voice is not installed on this device; using the default voice.",
      netErr: "Cannot reach the server. Please try again.", dbErr: "The database is not reachable right now.",
      loggedIn: (n) => `Welcome, ${n}! 🎉 You are logged in. Type "my details" to see your profile.`, loggedOut: "You have been logged out.",
      speak: "Read aloud", stop: "Stop", pinHere: "Lat/Lng", openChat: "Back to chat",
    },
    ta: {
      title: "செயின்ட் ஜோசப்ஸ் கல்லூரி உதவியாளர்", subtitle: "கடலூர் · தன்னாட்சி", langBtn: "English",
      map: "வளாக வரைபடம்", login: "மாணவர் உள்நுழைவு", placeholder: "கட்டணம், நேரம், முடிவுகள் பற்றி கேளுங்கள்...",
      mapTitle: "வளாக வரைபடம்", mapHint: "குறிப்பு: வரைபடத்தில் எங்கு வேண்டுமானாலும் கிளிக் செய்தால் அட்சரேகை/தீர்க்கரேகை தெரியும்.",
      uid: "பயனர் ஐடி (பதிவெண்)", pwd: "கடவுச்சொல்", cancel: "ரத்து", loginBtn: "உள்நுழை", loginTitle: "மாணவர் உள்நுழைவு",
      profileTitle: "என் விவரங்கள்", logout: "வெளியேறு", close: "மூடு", myDetails: "என் விவரங்கள்",
      name: "பெயர்", roll: "பதிவெண்", course: "படிப்பு", year: "ஆண்டு", email: "மின்னஞ்சல்", phone: "தொலைபேசி", dob: "பிறந்த தேதி",
      welcome: "வணக்கம்! 🙏 நான் செயின்ட் ஜோசப்ஸ் கல்லூரி உதவியாளர். கட்டணம், நேரம், தொகுதிகள், மாணவர் எண்ணிக்கை, திட்டங்கள், முடிவுகள் பற்றி கேளுங்கள். தமிழ், ஆங்கிலம் அல்லது Tanglish-ல் தட்டச்சு செய்யலாம்; 🎙️ மைக்கையும் பயன்படுத்தலாம்.",
      chips: [["💰 CS கட்டணம் (UG)", "computer science fees in ug"], ["🕘 கல்லூரி நேரம்", "college timing"], ["🏫 தொகுதிகள்", "how many blocks"],
              ["👥 மாணவர்கள்", "how many students boys girls"], ["🎓 அரசு திட்டங்கள்", "government schemes"], ["📝 முடிவுகள்", "result"],
              ["🗺️ வரைபடம்", "campus map"], ["🍽️ கேன்டீன்", "where is canteen"], ["🛏️ விடுதி", "hostel"]],
      listening: "கேட்கிறேன்...", noMic: "இந்த உலாவியில் குரல் உள்ளீடு இல்லை. Chrome அல்லது Edge பயன்படுத்தவும்.",
      offlineVoice: "குரல் வசதிக்கு இணைய இணைப்பு தேவை.", micDenied: "மைக் அனுமதி மறுக்கப்பட்டது.",
      noSpeech: "இந்த உலாவியில் குரல் வெளியீடு இல்லை.", noTamilVoice: "இந்த சாதனத்தில் தமிழ் குரல் இல்லை; இயல்புநிலை குரல் பயன்படுத்தப்படுகிறது.",
      netErr: "சேவையகத்தை அடைய முடியவில்லை. மீண்டும் முயற்சிக்கவும்.", dbErr: "தரவுத்தளம் தற்போது கிடைக்கவில்லை.",
      loggedIn: (n) => `வரவேற்கிறோம், ${n}! 🎉 உள்நுழைந்துவிட்டீர்கள். "my details" என தட்டச்சு செய்து விவரங்களைப் பாருங்கள்.`, loggedOut: "வெளியேறிவிட்டீர்கள்.",
      speak: "வாசிக்கவும்", stop: "நிறுத்து", pinHere: "அட்சரேகை/தீர்க்கரேகை", openChat: "அரட்டைக்கு திரும்பு",
    },
  };

  const store = {
    get(k, d) { try { return localStorage.getItem(k) ?? d; } catch { return d; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch { /* ignore */ } },
  };

  let lang = store.get("lang", "en");
  let student = null;
  const t = () => UI[lang];

  // ------------------------------------------------------------------ helpers
  const esc = (s) => s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  function fmt(text) {
    return esc(text)
      .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
      .replace(/(https?:\/\/[^\s<]+)/g, '<a href="$1" target="_blank" rel="noopener noreferrer">$1</a>')
      .replace(/\n/g, "<br>");
  }
  function toast(msg, ms = 3200) {
    const el = $("#toast");
    el.textContent = msg; el.classList.remove("hidden");
    clearTimeout(toast._t); toast._t = setTimeout(() => el.classList.add("hidden"), ms);
  }
  function scrollDown() { const m = $("#messages"); m.scrollTop = m.scrollHeight; }

  // ------------------------------------------------------------------ text-to-speech
  let speakingBtn = null;
  function cleanForSpeech(s) {
    return s.replace(/\*\*/g, "").replace(/https?:\/\/\S+/g, "").replace(/[\u{1F300}-\u{1FAFF}☀-➿⭐️]/gu, "")
      .replace(/Rs\./g, lang === "ta" ? "ரூபாய் " : "rupees ").replace(/[•\-]{1,2}\s/g, ", ").replace(/\n+/g, ". ");
  }
  function speak(text, replyLang, btn) {
    if (!("speechSynthesis" in window)) return toast(t().noSpeech);
    if (!navigator.onLine) return toast(t().offlineVoice);
    const synth = window.speechSynthesis;
    if (speakingBtn === btn && synth.speaking) { synth.cancel(); return; }
    synth.cancel();
    const u = new SpeechSynthesisUtterance(cleanForSpeech(text));
    u.lang = replyLang === "ta" ? "ta-IN" : "en-IN";
    const voices = synth.getVoices();
    const v = voices.find((x) => x.lang === u.lang) || voices.find((x) => x.lang.startsWith(replyLang === "ta" ? "ta" : "en"));
    if (v) u.voice = v; else if (replyLang === "ta") toast(t().noTamilVoice);
    u.rate = 0.95;
    if (speakingBtn) speakingBtn.classList.remove("active");
    speakingBtn = btn; btn.classList.add("active");
    u.onend = u.onerror = () => btn.classList.remove("active");
    synth.speak(u);
  }

  // ------------------------------------------------------------------ chat UI
  function addUser(text) {
    const d = document.createElement("div");
    d.className = "msg user";
    d.innerHTML = `<div class="bubble">${esc(text)}</div>`;
    $("#messages").appendChild(d); scrollDown();
  }
  function addBot(reply) {
    const d = document.createElement("div");
    d.className = "msg bot";
    d.innerHTML = `<div class="bubble">${fmt(reply.text)}</div>`;
    const tools = document.createElement("div");
    tools.className = "msg-tools";
    const sp = document.createElement("button");
    sp.type = "button"; sp.className = "tool-btn"; sp.textContent = "🔊"; sp.title = t().speak; sp.setAttribute("aria-label", t().speak);
    sp.addEventListener("click", () => speak(reply.text, reply.lang || lang, sp));
    tools.appendChild(sp); d.appendChild(tools);
    if (reply.buttons && reply.buttons.length) {
      const row = document.createElement("div"); row.className = "btn-row";
      reply.buttons.forEach((b) => {
        const el = document.createElement("button");
        el.type = "button"; el.className = "reply-btn"; el.textContent = b.label;
        el.addEventListener("click", () => send(b.send, b.label));
        row.appendChild(el);
      });
      d.appendChild(row);
    }
    $("#messages").appendChild(d); scrollDown();
  }
  function showTyping() {
    const d = document.createElement("div"); d.className = "msg bot"; d.id = "typing";
    d.innerHTML = '<div class="bubble"><span class="typing"><i></i><i></i><i></i></span></div>';
    $("#messages").appendChild(d); scrollDown();
  }
  const hideTyping = () => { const el = $("#typing"); if (el) el.remove(); };

  async function send(text, label) {
    text = (text || "").trim();
    if (!text) return;
    addUser(label || text);
    $("#input").value = "";
    showTyping();
    try {
      const res = await fetch("/api/chat", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ message: text, lang }) });
      hideTyping();
      if (res.status === 503) return addBot({ text: t().dbErr, lang });
      if (!res.ok) throw new Error("bad status");
      const reply = await res.json();
      addBot(reply);
      handleAction(reply.action);
    } catch {
      hideTyping(); addBot({ text: t().netErr, lang });
    }
  }

  function handleAction(a) {
    if (!a) return;
    if (a.type === "open_map") openMap(a.focus);
    if (a.type === "open_login") openLogin();
  }

  // ------------------------------------------------------------------ language
  function applyLang() {
    const u = t();
    document.documentElement.lang = lang === "ta" ? "ta" : "en";
    $("#title").textContent = u.title; $("#subtitle").textContent = u.subtitle; $("#langBtn").textContent = u.langBtn;
    $("#mapBtnLabel").textContent = u.map; $("#input").placeholder = u.placeholder;
    $("#loginBtnLabel").textContent = student ? student.name.split(" ")[0] : u.login;
    $("#mapTitle").textContent = u.mapTitle; $("#mapHint").textContent = u.mapHint;
    $("#loginTitle").textContent = u.loginTitle; $("#uidLabel").textContent = u.uid; $("#pwdLabel").textContent = u.pwd;
    $("#loginCancel").textContent = u.cancel; $("#loginSubmit").textContent = u.loginBtn;
    $("#profileTitle").textContent = u.profileTitle; $("#profileClose").textContent = u.close; $("#logoutBtn").textContent = u.logout;
    renderChips(); renderPlaceList(); if (student) renderProfile();
  }
  function renderChips() {
    const box = $("#chips"); box.innerHTML = "";
    t().chips.forEach(([label, q]) => {
      const b = document.createElement("button"); b.type = "button"; b.className = "chip"; b.textContent = label;
      b.addEventListener("click", () => send(q, label)); box.appendChild(b);
    });
  }

  // ------------------------------------------------------------------ voice input
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  let rec = null, listening = false;
  function toggleMic() {
    if (!SR) return toast(t().noMic);
    if (!navigator.onLine) return toast(t().offlineVoice);
    if (listening && rec) { rec.stop(); return; }
    rec = new SR();
    rec.lang = lang === "ta" ? "ta-IN" : "en-IN";
    rec.interimResults = true; rec.maxAlternatives = 1; rec.continuous = false;
    let finalText = "";
    rec.onstart = () => { listening = true; $("#micBtn").classList.add("listening"); toast(t().listening, 2000); };
    rec.onresult = (e) => {
      let interim = "";
      for (let i = e.resultIndex; i < e.results.length; i++) {
        const tr = e.results[i][0].transcript;
        if (e.results[i].isFinal) finalText += tr; else interim += tr;
      }
      $("#input").value = (finalText + interim).trim();
    };
    rec.onerror = (e) => { if (e.error === "not-allowed" || e.error === "service-not-allowed") toast(t().micDenied); else if (e.error === "network") toast(t().offlineVoice); };
    rec.onend = () => {
      listening = false; $("#micBtn").classList.remove("listening");
      const text = $("#input").value.trim(); if (text) send(text);
    };
    try { rec.start(); } catch { /* already started */ }
  }

  // ------------------------------------------------------------------ campus map
  let map = null, markers = {}, locations = [], tilesReady = false;
  const ICON = { academic: "🏫", admin: "🏛️", library: "📚", canteen: "🍽️", hostel: "🛏️", gate: "🚪", sports: "⚽", hall: "🎭", other: "📍" };
  const locName = (l) => (lang === "ta" ? l.name_ta : l.name_en);
  const locDesc = (l) => (lang === "ta" ? l.desc_ta : l.desc_en);

  async function ensureMap() {
    if (map) return;
    if (typeof L === "undefined") { toast(t().netErr); return; }
    try { locations = await (await fetch("/api/locations")).json(); } catch { toast(t().netErr); return; }
    const centre = locations.length ? [locations.reduce((s, l) => s + l.lat, 0) / locations.length, locations.reduce((s, l) => s + l.lng, 0) / locations.length] : [11.748, 79.765];
    map = L.map("map", { zoomControl: true }).setView(centre, 17);
    const street = L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 19, attribution: "&copy; OpenStreetMap contributors" });
    const sat = L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}", { maxZoom: 19, attribution: "Tiles &copy; Esri" });
    street.addTo(map);
    L.control.layers({ Street: street, Satellite: sat }).addTo(map);
    locations.forEach((l) => {
      const icon = L.divIcon({ className: "", html: `<div class="pin ${l.type}"><span>${ICON[l.type] || "📍"}</span></div>`, iconSize: [34, 34], iconAnchor: [17, 34], popupAnchor: [0, -32] });
      markers[l.id] = L.marker([l.lat, l.lng], { icon, title: l.name_en }).addTo(map);
      markers[l.id].bindPopup(popupHtml(l));
    });
    map.on("click", (e) => L.popup().setLatLng(e.latlng).setContent(`${t().pinHere}: <code>${e.latlng.lat.toFixed(6)}, ${e.latlng.lng.toFixed(6)}</code>`).openOn(map));
    renderPlaceList();
  }
  function popupHtml(l) { return `<strong>${esc(locName(l))}</strong><br>${esc(locDesc(l))}`; }
  function renderPlaceList() {
    const box = $("#placeList"); box.innerHTML = "";
    locations.forEach((l) => {
      const b = document.createElement("button"); b.type = "button"; b.className = "place-chip"; b.dataset.id = l.id;
      b.textContent = `${ICON[l.type] || "📍"} ${locName(l)}`;
      b.addEventListener("click", () => focusPlace(l.id)); box.appendChild(b);
    });
    Object.values(markers).forEach((m, i) => { const l = locations[i]; if (l) m.setPopupContent(popupHtml(l)); });
  }
  function focusPlace(id) {
    if (!map || !markers[id]) return;
    const l = locations.find((x) => x.id === id);
    map.flyTo([l.lat, l.lng], 19, { duration: 0.8});
    markers[id].openPopup();
    document.querySelectorAll(".place-chip").forEach((c) => c.classList.toggle("active", c.dataset.id === id));
  }
  async function openMap(focusId) {
    $("#mapPanel").classList.remove("hidden"); $("#layout").classList.add("with-map");
    await ensureMap();
    if (map) { setTimeout(() => { map.invalidateSize(); if (focusId) focusPlace(focusId); }, 250); }
  }
  function closeMap() { $("#mapPanel").classList.add("hidden"); $("#layout").classList.remove("with-map"); }

  // ------------------------------------------------------------------ student login
  function openLogin() {
    $("#loginError").classList.add("hidden");
    if (student) { renderProfile(); $("#loginView").classList.add("hidden"); $("#profileView").classList.remove("hidden"); }
    else { $("#loginView").classList.remove("hidden"); $("#profileView").classList.add("hidden"); $("#pwd").value = ""; }
    const dlg = $("#loginDialog"); if (!dlg.open) dlg.showModal();
    if (!student) $("#uid").focus();
  }
  function renderProfile() {
    const u = t(), s = student; if (!s) return;
    const rows = [[u.name, s.name], [u.roll, s.roll_no], [u.course, s.department], [u.year, s.year], [u.email, s.email || "-"], [u.phone, s.phone || "-"], [u.dob, s.dob || "-"]];
    $("#profileBody").innerHTML = rows.map(([k, v]) => `<dt>${esc(k)}</dt><dd>${esc(String(v))}</dd>`).join("");
  }
  async function doLogin(e) {
    e.preventDefault();
    const err = $("#loginError"); err.classList.add("hidden");
    try {
      const res = await fetch("/api/login", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ roll_no: $("#uid").value, password: $("#pwd").value }) });
      const data = await res.json();
      if (!res.ok || !data.ok) { err.textContent = data.message || t().netErr; err.classList.remove("hidden"); return; }
      student = data.student; $("#pwd").value = ""; $("#loginDialog").close(); applyLang();
      addBot({ text: t().loggedIn(student.name), lang, buttons: [{ label: "👤 " + t().myDetails, send: "my details" }] });
    } catch { err.textContent = t().netErr; err.classList.remove("hidden"); }
  }
  async function doLogout() {
    try { await fetch("/api/logout", { method: "POST" }); } catch { /* ignore */ }
    student = null; $("#loginDialog").close(); applyLang(); addBot({ text: t().loggedOut, lang });
  }
  async function loadSession() {
    try { const d = await (await fetch("/api/me")).json(); if (d.logged_in) student = d.student; } catch { /* ignore */ }
  }

  // ------------------------------------------------------------------ init
  $("#form").addEventListener("submit", (e) => { e.preventDefault(); send($("#input").value); });
  $("#micBtn").addEventListener("click", toggleMic);
  $("#langBtn").addEventListener("click", () => { lang = lang === "en" ? "ta" : "en"; store.set("lang", lang); applyLang(); });
  $("#mapBtn").addEventListener("click", () => ($("#mapPanel").classList.contains("hidden") ? openMap() : closeMap()));
  $("#mapClose").addEventListener("click", closeMap);
  $("#loginBtn").addEventListener("click", openLogin);
  $("#loginCancel").addEventListener("click", () => $("#loginDialog").close());
  $("#profileClose").addEventListener("click", () => $("#loginDialog").close());
  $("#loginForm").addEventListener("submit", doLogin);
  $("#logoutBtn").addEventListener("click", doLogout);
  if ("speechSynthesis" in window) window.speechSynthesis.getVoices();   // warm up the voice list

  (async () => { await loadSession(); applyLang(); addBot({ text: t().welcome, lang }); })();
})();
