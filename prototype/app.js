"use strict";

(() => {
  const main = document.querySelector("#main");
  const announcement = document.querySelector("#announcement");
  const memberSwitch = document.querySelector("#member-switch");
  const officialUrl = "https://www.troopwebhost.org/Troop1Bolton/Index.htm";
  const state = {
    data: null, member: false, memberData: null, memberLoading: false,
    category: "All outings", calendarCategory: "All", view: window.matchMedia("(max-width: 720px)").matches ? "list" : "month",
    year: 2026, month: 11, checked: new Set(), rsvp: {}
  };
  const escape = value => String(value).replace(/[&<>"']/g, char => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[char]);
  const date = value => new Date(`${value}T12:00:00`);
  const formatDate = value => date(value).toLocaleDateString("en-US", {month: "long", day: "numeric", year: "numeric"});
  const shortDate = value => date(value).toLocaleDateString("en-US", {month: "short", day: "numeric"});
  const isPast = event => event.date < state.data.previewDate;
  const arrow = '<span class="arrow" aria-hidden="true">↗</span>';
  const say = message => { announcement.textContent = message; };
  const eventById = id => state.data.events.find(event => event.id === id);
  const mediaFor = event => state.data.media[event.image];
  const dateBlock = value => `<span class="date-block"><span>${date(value).toLocaleDateString("en-US", {month: "short"})}</span><strong>${date(value).getDate()}</strong></span>`;

  async function getJson(path) {
    const response = await fetch(path);
    if (!response.ok) throw new Error(`Could not load ${path} (HTTP ${response.status}).`);
    return response.json();
  }

  function serviceArt() {
    return `<div class="service-art" aria-hidden="true"><svg viewBox="0 0 240 240"><circle cx="120" cy="116" r="67"/><circle cx="120" cy="116" r="56"/><path d="m120 64 7 15 16 2-12 11 3 16-14-8-14 8 3-16-12-11 16-2 7-15Z M83 67l-9-17m-3 28-19-6m17 24-21 1m21 19-20 8m25 12-17 13m26 6-11 17m25-3-4 20m64-122 9-17m3 28 19-6m-17 24 21 1m-21 19 20 8m-25 12 17 13m-26 6 11 17m-25-3 4 20 M119 125v57m0-45-17 10m17 5 18 10 M103 187l17-10 18 10-18 25-17-25Z"/><path d="M112 127c-12-13-24-2-15 9l23 18 23-18c9-11-3-22-15-9l-8 9-8-9Z"/></svg></div>`;
  }

  function photo(event, className = "") {
    const media = mediaFor(event);
    return media ? `<img class="${className}" src="${escape(media.src)}" alt="${escape(media.alt)}" loading="lazy">` : serviceArt();
  }

  function filters(categories, active, target) {
    return `<div class="filters" role="group" aria-label="${target === "calendar" ? "Calendar" : "Adventure"} activity filter">${categories.map(category => `<button data-action="filter" data-target="${target}" data-value="${escape(category)}" aria-pressed="${active === category}">${escape(category)}</button>`).join("")}</div>`;
  }

  function outingCard(event) {
    return `<a class="outing" href="#trip/${escape(event.id)}">
      <div class="outing-visual">${photo(event)}<span class="category">${escape(event.category)}</span>${event.image ? '<span class="photo-label">Illustrative photo</span>' : ""}</div>
      <div class="outing-copy">${dateBlock(event.date)}<div><h3>${escape(event.title)}</h3><p>${escape(event.tagline)}</p>${event.deadline ? `<span class="deadline">Sign-up deadline · ${shortDate(event.deadline)}</span>` : ""}</div>${arrow}</div>
    </a>`;
  }

  function storyCard(event) {
    return `<a class="story-card" href="#trip/${escape(event.id)}">
      <div class="story-image">${photo(event)}<span class="photo-label">Illustrative photo</span></div>
      <div class="story-meta"><span>${escape(event.category)} · ${shortDate(event.date)}, ${date(event.date).getFullYear()}</span><span>Story draft ${arrow}</span></div>
      <h3>${escape(event.shortTitle || event.tagline)}</h3><p class="story-subtitle">${escape(event.title)}</p>
    </a>`;
  }

  function memberPreview() {
    return state.member ? `<section class="member-preview" aria-label="Synthetic member preparation"><div><h2>A little prep. A better adventure.</h2><p>Try a sample RSVP and preparation checklist. Demo only—nothing is submitted.</p></div><a class="button outline" href="#trip/klondike">Try trip preparation ${arrow}</a></section>` : "";
  }

  function renderAdventures() {
    const feature = eventById("klondike");
    const winter = mediaFor(feature);
    main.innerHTML = `<section class="hero" aria-labelledby="home-title">
      <img src="${escape(winter.src)}" alt="${escape(winter.alt)}" fetchpriority="high">
      <div class="hero-heading"><h1 id="home-title" tabindex="-1">Good things<br>happen out there.</h1><p>Less scrolling. More stories worth telling.<br>Your next adventure with Troop 1 starts here.</p></div>
      <div class="hero-stamp" aria-hidden="true">BOLTON, MA<br>TAKE THE<br>LONG WAY</div>
      <span class="hero-credit">Illustrative landscape · Not a troop photo</span>
      <div class="hero-bottom">${dateBlock(feature.date)}<div><h2>${escape(feature.title)}</h2><p>Winter, together. · January 29, 2027 · Sign up by January 13</p></div><a class="button lime" href="#trip/klondike">Get to know the adventure ${arrow}</a></div>
    </section>
    <div class="wrap"><div class="season-line"><span>WINTER ON THE HORIZON</span><span>December 2026 — January 2027 · Sample season</span></div>${memberPreview()}
      <section aria-labelledby="next-heading"><div class="section-head"><div><h2 id="next-heading">Make a little room<br>for adventure.</h2><p>Big days out. Small acts of service. A reason to put the phone away.</p></div><a class="text-link" href="#calendar">See the full calendar ↗</a></div>
      <div class="toolbar">${filters(["All outings", "Winter", "Service", "Meetings"], state.category, "adventures")}<span id="result-count" class="result-count" role="status"></span></div>
      <div id="outings" class="outings"></div>
      <a class="meeting-strip" href="#trip/meeting"><div><span>ALSO ON THE CALENDAR</span><strong>Troop Meeting <span aria-hidden="true">↗</span></strong></div><span>Tuesday, December 22<br>See official details for time</span></a>
      <p class="draft-note">A look ahead, not a registration page. Descriptions are editorial drafts; final plans live with the troop.</p></section>
    </div>
    <section class="archive" aria-labelledby="archive-heading"><div class="wrap"><div class="section-head"><div><h2 id="archive-heading">The good stuff<br>stays with you.</h2><p>A place for the trips, the pictures, and the stories we will tell again.</p></div><a class="text-link" href="#stories">Explore the adventure journal ↗</a></div>
      <div class="story-grid">${storyCard(eventById("nantucket"))}${storyCard(eventById("wachusett"))}</div>
      <p class="draft-note">A preview of how troop stories could look. Illustrative stock photographs and drafted story concepts—not verified trip recaps.</p>
    </div></section>
    <section class="closing"><h2>You do not have to go far<br>to get out of the ordinary.</h2><a class="button" href="#calendar">Find your next day out ${arrow}</a></section>`;
    renderOutings();
  }

  function renderOutings() {
    const events = state.data.events.filter(event => !isPast(event) &&
      (state.category === "All outings" ? event.category !== "Meetings" : event.category === state.category))
      .sort((a, b) => a.date.localeCompare(b.date));
    const container = document.querySelector("#outings");
    container.innerHTML = events.map(outingCard).join("") || emptyState("No outings in this category.", "Try another activity to see what is coming up.", "reset-outings");
    document.querySelector("#result-count").textContent = `${events.length} ${events.length === 1 ? "event" : "events"} ahead`;
    document.querySelectorAll('[data-action="filter"][data-target="adventures"]').forEach(button => button.setAttribute("aria-pressed", button.dataset.value === state.category));
  }

  function emptyState(title, message, action) {
    return `<div class="empty-state"><h3>${escape(title)}</h3><p>${escape(message)}</p><button class="button outline" data-action="${action}">Reset to sample season ${arrow}</button></div>`;
  }

  function renderCalendar() {
    main.innerHTML = `<section class="calendar-page wrap"><div class="page-intro"><h1 tabindex="-1">A date with<br>the outdoors.</h1><p>The whole troop rhythm, from meetings to mountains. Browse the sample calendar or switch to a simple list.</p></div>
      <div class="calendar-tools">${filters(["All", "Winter", "Service", "Meetings", "Hiking", "Cycling", "Camping"], state.calendarCategory, "calendar")}
      <div class="view-toggle" role="group" aria-label="Calendar display"><button data-action="view" data-value="month" aria-pressed="${state.view === "month"}">Month</button><button data-action="view" data-value="list" aria-pressed="${state.view === "list"}">List</button></div></div>
      <div class="month-heading"><h2 id="month-title" aria-live="polite"></h2><button class="today-button" data-action="today">Sample today</button><button class="icon-button" data-action="previous" aria-label="Previous month">←</button><button class="icon-button" data-action="next" aria-label="Next month">→</button></div>
      <div id="calendar-content"></div><p class="draft-note">Preview date is fixed at December 16, 2026. Blank dates mean no sample events—not confirmed troop availability. Only the public start date is shown; duration is unverified.</p>
    </section>`;
    renderMonth();
  }

  function renderMonth() {
    const monthStart = new Date(state.year, state.month, 1, 12);
    document.querySelector("#month-title").textContent = monthStart.toLocaleDateString("en-US", {month: "long", year: "numeric"});
    const inMonth = value => {
      const eventDate = date(value);
      return eventDate.getFullYear() === state.year && eventDate.getMonth() === state.month &&
        !Number.isNaN(eventDate.getTime());
    };
    const categoryMatches = event => state.calendarCategory === "All" || event.category === state.calendarCategory;
    const matching = state.data.events.filter(event => inMonth(event.date) && categoryMatches(event))
      .sort((a, b) => a.date.localeCompare(b.date));
    const monthDeadlines = state.data.events.filter(event => event.deadline && inMonth(event.deadline) && categoryMatches(event));
    const content = document.querySelector("#calendar-content");
    if (state.view === "list") {
      const timeline = [
        ...matching.map(event => ({event, date: event.date, deadline: false})),
        ...monthDeadlines.map(event => ({event, date: event.deadline, deadline: true}))
      ].sort((a, b) => a.date.localeCompare(b.date));
      content.innerHTML = timeline.length ? timeline.map(item => listRow(item.event, item.deadline)).join("") : emptyState("An open page in the sample calendar.", "There are no sample events for this month and filter. Try December 2026 or January 2027.", "reset-calendar");
      return;
    }
    const prefix = `${state.year}-${String(state.month + 1).padStart(2, "0")}-`;
    const days = new Date(state.year, state.month + 1, 0).getDate();
    const cells = Array.from({length: monthStart.getDay()}, () => '<div class="calendar-day empty" aria-hidden="true"></div>');
    for (let day = 1; day <= days; day++) {
      const key = prefix + String(day).padStart(2, "0");
      const events = matching.filter(event => event.date === key);
      const deadlines = monthDeadlines.filter(event => event.deadline === key);
      const compactLabels = {Winter: "Winter", Service: "Serve", Meetings: "Meet", Hiking: "Hike", Cycling: "Bike", Camping: "Camp"};
      cells.push(`<div class="calendar-day${key === state.data.previewDate ? " today" : ""}" aria-label="${formatDate(key)}${key === state.data.previewDate ? ", sample today" : ""}"><span>${day}</span>${events.map(event => `<a class="calendar-event ${event.category.toLowerCase()}" href="#trip/${escape(event.id)}" aria-label="${escape(event.title)}, ${formatDate(event.date)}"><span class="calendar-event-name">${escape(event.title)}</span><span class="calendar-event-compact" aria-hidden="true">${compactLabels[event.category]}</span></a>`).join("")}${deadlines.map(event => `<a class="calendar-deadline" href="#trip/${escape(event.id)}" aria-label="Sign-up deadline for ${escape(event.title)}, ${formatDate(event.deadline)}"><span class="calendar-event-name">Sign-up deadline: ${escape(event.title)}</span><span class="calendar-event-compact" aria-hidden="true">Sign up</span></a>`).join("")}</div>`);
    }
    while (cells.length % 7) cells.push('<div class="calendar-day empty" aria-hidden="true"></div>');
    content.innerHTML = `<div class="calendar-grid" aria-label="${monthStart.toLocaleDateString("en-US", {month: "long", year: "numeric"})} calendar">${["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"].map(day => `<div class="weekday" aria-hidden="true">${day}</div>`).join("")}${cells.join("")}</div><p class="mobile-calendar-note draft-note">Month shows short activity labels on small screens. Select an activity for its trip details, or choose List for full titles.</p>${!matching.length && !monthDeadlines.length ? '<p class="draft-note" role="status">No sample events for this month and filter. Try December 2026 or January 2027.</p>' : ""}`;
  }

  function listRow(event, deadline = false) {
    const rowDate = deadline ? event.deadline : event.date;
    return `<a class="list-row${deadline ? " deadline-row" : ""}" href="#trip/${escape(event.id)}"><span class="list-date">${shortDate(rowDate)}<br>${date(rowDate).getFullYear()}</span><div><h3>${deadline ? "Sign-up deadline · " : ""}${escape(event.title)}</h3><p>${deadline ? "Use the official troop system to sign up. Nothing is submitted here." : `${escape(event.category)} · ${escape(event.tagline)}`}</p>${event.deadline && !deadline ? `<span class="deadline">Sign-up deadline: ${formatDate(event.deadline)}</span>` : ""}</div>${arrow}</a>`;
  }

  function renderStories() {
    const stories = state.data.events.filter(isPast).sort((a, b) => b.date.localeCompare(a.date));
    main.innerHTML = `<section class="wrap all-stories"><div class="page-intro"><h1 tabindex="-1">Adventures end.<br>Stories do not.</h1><p>A home for the good stuff: island days, mountain trails, and the moments in between. Everyone belongs in the next chapter.</p></div>
      <div class="story-grid">${storyCard(eventById("nantucket"))}${storyCard(eventById("wachusett"))}</div>
      <p class="draft-note">Story concepts only. All copy is drafted, all imagery illustrative. Real recaps will use verified, anonymized stories and permission-cleared troop photographs.</p>
      <div class="section-head"><h2>In the journal</h2><span class="result-count">${stories.length} public event examples</span></div>
      <div class="archive-list">${stories.map(event => listRow(event)).join("")}</div></section>`;
  }

  function preparation(event) {
    if (!state.member || isPast(event)) return "";
    const demo = state.memberData.events[event.id];
    if (!demo) return "";
    const selected = state.rsvp[event.id] || demo.rsvp;
    const count = demo.checklist.filter((_, index) => state.checked.has(`${event.id}-${index}`)).length;
    return `<section class="prep-panel" aria-label="Synthetic preparation demo"><h3>Your next step, simplified.</h3><p><strong>SYNTHETIC MEMBER DEMO</strong><br>Not real RSVP data or an official packing list. Changes stay in this page's memory only.</p>
      <label for="rsvp">Sample RSVP status</label><select id="rsvp" data-event="${escape(event.id)}">${["Not decided", "Interested", "Planning to go", "Cannot make it"].map(option => `<option${option === selected ? " selected" : ""}>${option}</option>`).join("")}</select>
      ${demo.checklist.map((item, index) => `<label class="check-item"><input type="checkbox" data-check="${event.id}-${index}"${state.checked.has(`${event.id}-${index}`) ? " checked" : ""}><span>${escape(item)}</span></label>`).join("")}
      <p class="prep-status" id="prep-status" role="status">${count} of ${demo.checklist.length} sample steps checked · Nothing submitted</p></section>`;
  }

  function renderDetail(id) {
    const event = eventById(id);
    if (!event) {
      main.innerHTML = '<section class="wrap page-intro detail"><h1 tabindex="-1">That trail is not here.</h1><p>This trip is not part of the prototype.</p><a class="button" href="#adventures">Back to adventures</a></section>';
      return;
    }
    const past = isPast(event);
    const media = mediaFor(event);
    main.innerHTML = `<article class="detail wrap">
      <header class="detail-heading"><a class="back-link" href="${past ? "#stories" : "#adventures"}">← ${past ? "The adventure journal" : "Next adventures"}</a><h1 tabindex="-1">${escape(event.title)}</h1>
      <div class="detail-meta"><span class="tag">${escape(event.category)}</span><time datetime="${event.date}">${formatDate(event.date)}</time>${past ? '<span>Past event · Story draft</span>' : ""}${event.deadline ? `<strong>Sign-up deadline: ${formatDate(event.deadline)}</strong>` : ""}</div></header>
      ${media ? `<figure class="detail-photo">${photo(event)}<figcaption>${escape(media.caption)}</figcaption></figure>` : ""}
      <div class="detail-columns"><div class="detail-story"><h2>${escape(event.tagline)}</h2><p>${escape(event.description)}</p><p class="invitation">${escape(event.invitation)}</p>
      <h3>${past ? "The story ingredients" : "Why make room for this one?"}</h3><ul class="highlights">${event.highlights.map(item => `<li>${escape(item)}</li>`).join("")}</ul>
      <div class="editorial-disclosure"><strong>${past ? "A story waiting for the real storytellers." : "An invitation, not a confirmed itinerary."}</strong>${escape(event.editorialNote)} No Scout or family names are included.</div>
      ${past && media ? `<section class="gallery"><h2>A little window into the feeling.</h2><p>One illustrative image for this concept—not a troop gallery. Select it for a closer look. Actual trip photos would appear here only with permission.</p><a href="${escape(media.src)}" class="gallery-link" data-action="gallery" data-event="${event.id}">${photo(event)}<span>View illustrative photograph ↗</span></a></section>` : ""}
      </div><aside><section class="logistics"><h2>${past ? "About this journal entry" : "The practical part"}</h2><dl><div><dt>${past ? "Event date" : "On the calendar"}</dt><dd>${formatDate(event.date)}</dd></div>${event.deadline ? `<div><dt>Sign-up deadline</dt><dd>${formatDate(event.deadline)}</dd></div>` : ""}${Object.entries(event.logistics).map(([key,value]) => `<div><dt>${escape(key)}</dt><dd>${escape(value)}</dd></div>`).join("")}</dl>
      <a class="button" href="${officialUrl}" target="_blank" rel="noopener noreferrer">Open official troop site ${arrow}</a><p>Opens the existing TroopWebHost site in a new tab. Find the event there; login may be required. This prototype does not register anyone.</p>
      ${!state.member && !past ? '<p>Curious about preparation tools? Use “Member demo” above to try a synthetic example.</p>' : ""}</section>
      ${preparation(event)}</aside></div>
      <div class="detail-next"><p>${past ? "Ready for the next chapter?" : "Keep a little adventure on the calendar."}</p><a class="text-link" href="${past ? "#adventures" : "#calendar"}">${past ? "Find the next adventure" : "Find another day out"} ↗</a></div>
    </article>`;
  }

  function renderRoute(focus = true) {
    if (!state.data) return;
    const hash = location.hash.slice(1) || "adventures";
    const section = hash.startsWith("trip/") ? "trip" : hash;
    if (hash === "main") { main.focus(); return; }
    if (section === "trip") renderDetail(hash.slice(5));
    else if (section === "calendar") renderCalendar();
    else if (section === "stories") renderStories();
    else renderAdventures();
    document.querySelectorAll("[data-nav]").forEach(link => {
      if (link.dataset.nav === section || (section === "trip" && link.dataset.nav === (isPast(eventById(hash.slice(5)) || {date: "9999"}) ? "stories" : "adventures"))) link.setAttribute("aria-current", "page");
      else link.removeAttribute("aria-current");
    });
    document.querySelector("#primary-nav").classList.remove("open");
    document.querySelector("#menu-button").setAttribute("aria-expanded", "false");
    document.title = `${section === "trip" ? eventById(hash.slice(5))?.title || "Trip not found" : section === "calendar" ? "Calendar" : section === "stories" ? "The adventure journal" : "Out there."} | Troop 1 Bolton`;
    if (focus) {
      window.scrollTo({top: 0, behavior: "instant"});
      main.querySelector("h1")?.focus({preventScroll: true});
    }
  }

  async function toggleMember() {
    if (state.memberLoading || !state.data) return;
    memberSwitch.disabled = true;
    state.memberLoading = true;
    try {
      if (!state.memberData) {
        const demo = await getJson("data/member-demo.json");
        if (demo.synthetic !== true || !demo.events) throw new Error("Member demonstration data is not labeled synthetic.");
        state.memberData = demo;
      }
      state.member = !state.member;
      memberSwitch.setAttribute("aria-pressed", String(state.member));
      memberSwitch.innerHTML = `${state.member ? "Public view" : "Member demo"} <span aria-hidden="true">↗</span>`;
      document.querySelector("#member-notice").hidden = !state.member;
      document.querySelector("#member-error")?.remove();
      const scroll = window.scrollY;
      renderRoute(false);
      window.scrollTo({top: scroll, behavior: "instant"});
      say(state.member ? "Synthetic member demonstration enabled. No real records or authentication." : "Public view enabled. Member demonstration tools hidden.");
    } catch (error) {
      console.error("Member demonstration could not be loaded:", error);
      document.querySelector("#member-error")?.remove();
      const errorBox = document.createElement("p");
      errorBox.id = "member-error";
      errorBox.className = "error";
      errorBox.setAttribute("role", "alert");
      errorBox.textContent = "The synthetic member example could not be loaded. Public content is unchanged. Check your connection or local preview server, then try Member demo again.";
      main.prepend(errorBox);
    } finally {
      state.memberLoading = false;
      memberSwitch.disabled = false;
    }
  }

  document.querySelector("#menu-button").addEventListener("click", event => {
    const button = event.currentTarget;
    const open = button.getAttribute("aria-expanded") !== "true";
    button.setAttribute("aria-expanded", String(open));
    document.querySelector("#primary-nav").classList.toggle("open", open);
  });
  document.addEventListener("keydown", event => {
    if (event.key === "Escape" && document.querySelector("#primary-nav").classList.contains("open")) {
      document.querySelector("#primary-nav").classList.remove("open");
      document.querySelector("#menu-button").setAttribute("aria-expanded", "false");
      document.querySelector("#menu-button").focus();
    }
  });
  memberSwitch.addEventListener("click", toggleMember);
  window.addEventListener("hashchange", () => renderRoute());
  main.addEventListener("click", event => {
    const button = event.target.closest("[data-action]");
    if (!button) return;
    const {action, value, target} = button.dataset;
    if (action === "filter" && target === "adventures") {
      state.category = value;
      renderOutings();
      say(`Showing ${value.toLowerCase()}.`);
    } else if (action === "filter" && target === "calendar") {
      state.calendarCategory = value;
      document.querySelectorAll('[data-action="filter"][data-target="calendar"]').forEach(item => item.setAttribute("aria-pressed", item.dataset.value === value));
      renderMonth();
      say(`Calendar filtered to ${value.toLowerCase()}.`);
    } else if (action === "view") {
      state.view = value;
      document.querySelectorAll('[data-action="view"]').forEach(item => item.setAttribute("aria-pressed", item.dataset.value === value));
      renderMonth();
      say(`${value} view selected.`);
    } else if (["previous", "next", "today", "reset-calendar"].includes(action)) {
      const next = new Date(state.year, state.month + (action === "next" ? 1 : action === "previous" ? -1 : 0), 1, 12);
      state.year = ["today", "reset-calendar"].includes(action) ? 2026 : next.getFullYear();
      state.month = ["today", "reset-calendar"].includes(action) ? 11 : next.getMonth();
      if (action === "reset-calendar") {
        state.calendarCategory = "All";
        renderCalendar();
        document.querySelector('[data-action="today"]').focus();
      } else renderMonth();
    } else if (action === "reset-outings") {
      state.category = "All outings";
      renderOutings();
    } else if (action === "retry") {
      load();
    } else if (action === "gallery") {
      event.preventDefault();
      const trip = eventById(button.dataset.event);
      const media = mediaFor(trip);
      const dialog = document.createElement("dialog");
      dialog.setAttribute("aria-label", "Illustrative landscape photograph");
      dialog.innerHTML = `<div class="lightbox-head"><strong>Illustrative landscape · Not a troop photograph</strong><button class="icon-button" aria-label="Close photograph">×</button></div><img src="${escape(media.src)}" alt="${escape(media.alt)}"><p>${escape(media.caption)}. Photographer attribution is in the page footer.</p>`;
      document.body.append(dialog);
      dialog.querySelector("button").addEventListener("click", () => dialog.close());
      dialog.addEventListener("close", () => { dialog.remove(); button.focus(); }, {once: true});
      dialog.showModal();
    }
  });
  main.addEventListener("change", event => {
    if (event.target.id === "rsvp") {
      state.rsvp[event.target.dataset.event] = event.target.value;
      const status = document.querySelector("#prep-status");
      status.textContent = `Sample RSVP: ${event.target.value} · Nothing submitted`;
    }
    if (event.target.matches("[data-check]")) {
      const key = event.target.dataset.check;
      if (event.target.checked) state.checked.add(key);
      else state.checked.delete(key);
      const id = location.hash.slice(6);
      const checklist = state.memberData.events[id].checklist;
      const count = checklist.filter((_, index) => state.checked.has(`${id}-${index}`)).length;
      document.querySelector("#prep-status").textContent = `${count} of ${checklist.length} sample steps checked · Nothing submitted`;
    }
  });

  async function load() {
    main.innerHTML = '<div class="loading" role="status">Unpacking the adventures…</div>';
    try {
      const data = await getJson("data/events.json");
      if (data.schemaVersion !== 1 || !Array.isArray(data.events) || !data.media || !data.previewDate) throw new Error("Unsupported public content shape.");
      state.data = data;
      renderRoute(false);
    } catch (error) {
      console.error("Public calendar could not be loaded:", error);
      main.innerHTML = '<div class="error" role="alert"><h1>We could not unpack the calendar.</h1><p>Check your connection and try again. For a local preview, start the server from the prototype folder; opening the HTML file directly cannot load the JSON content.</p><button class="button" data-action="retry">Try loading again</button></div>';
    }
  }
  load();
})();
