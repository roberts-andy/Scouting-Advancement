"use strict";

function parseCsv(text) {
  const rows = [];
  let row = [], field = "", quoted = false, closedQuote = false;
  text = text.replace(/^\uFEFF/, "");
  for (let i = 0; i < text.length; i++) {
    const char = text[i];
    if (quoted) {
      if (char === '"') {
        if (text[i + 1] === '"') { field += '"'; i++; }
        else { quoted = false; closedQuote = true; }
      } else { field += char; }
    } else if (char === '"') {
      if (field.trim() || closedQuote) throw new Error("Unexpected quote in CSV. Check the report for malformed fields.");
      field = "";
      quoted = true;
    } else if (char === ",") {
      row.push(field); field = ""; closedQuote = false;
    } else if (char === "\n" || char === "\r") {
      if (char === "\r" && text[i + 1] === "\n") i++;
      row.push(field); rows.push(row); row = []; field = ""; closedQuote = false;
    } else if (closedQuote) {
      if (!/\s/.test(char)) throw new Error("Unexpected text after a quoted CSV field.");
    } else { field += char; }
  }
  if (quoted) throw new Error("A quoted CSV field is not closed.");
  if (field || row.length || closedQuote) { row.push(field); rows.push(row); }
  return rows;
}

function readReport(text) {
  const rows = parseCsv(text);
  const headerIndex = rows.findIndex(row => {
    const cells = row.map(cell => cell.trim().toLowerCase());
    return ["name", "type", "recognition"].every(label => cells.includes(label));
  });
  if (headerIndex < 0) throw new Error("Could not find a Name, Type, Recognition header. Upload a troop recognition report CSV.");
  const header = rows[headerIndex].map(cell => cell.trim().toLowerCase());
  const index = label => header.indexOf(label);
  const records = [];
  for (let i = headerIndex + 1; i < rows.length; i++) {
    const row = rows[i];
    if (row[0]?.trim().toLowerCase() === "summary") break;
    if (row.every(cell => !cell.trim())) continue;
    const get = label => (row[index(label)] || "").trim();
    const name = get("name"), type = get("type"), recognition = get("recognition");
    if (!name || !type || !recognition) {
      throw new Error(`Report row ${i + 1} is missing a name, type, or recognition. Correct the CSV and try again.`);
    }
    records.push({ name, type, recognition });
  }
  if (!records.length) throw new Error("No individual recognition records were found in the report.");
  return records;
}

function category(type) {
  const normalized = type.trim().toLowerCase().replace(/\s+/g, " ");
  if (normalized === "merit badge" || normalized === "merit badges") return "Merit badges";
  if (normalized === "rank" || normalized === "ranks" || normalized === "rank badge" || normalized === "rank badges") return "Rank advancements";
  return "Awards and other recognitions";
}

function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function add(parent, tag, text, className) {
  const node = element(tag, text, className);
  parent.append(node);
  return node;
}

function compare(a, b) { return a.localeCompare(b, undefined, { sensitivity: "base", numeric: true }); }

function nameParts(name) {
  const comma = name.indexOf(",");
  if (comma !== -1) return [name.slice(0, comma).trim(), name.slice(comma + 1).trim()];
  const parts = name.trim().split(/\s+/);
  const suffix = parts.length > 1 && /^(jr\.?|sr\.?|ii|iii|iv)$/i.test(parts.at(-1)) ? parts.pop() : "";
  const last = parts.length > 1 ? parts.pop() : parts[0];
  return [last, `${parts.join(" ")} ${suffix}`.trim()];
}

function compareNames(a, b) {
  const [lastA, firstA] = nameParts(a);
  const [lastB, firstB] = nameParts(b);
  return compare(lastA, lastB) || compare(firstA, firstB) || compare(a, b);
}

function createScript(records, details) {
  const root = document.createDocumentFragment();
  add(root, "h2", "Court of Honor Ceremony Script");
  add(root, "p", [details.unit || "[Unit name]", details.date || "[Ceremony date]", details.location].filter(Boolean).join(" | "), "subtitle");
  add(root, "p", "Review and personalize this draft. Replace bracketed cues, confirm pronunciation and eligibility, and follow your troop's ceremony traditions.", "direction");
  add(root, "h3", "Opening ceremony");
  add(root, "p", "[Color guard: post the colors. Lead the Pledge of Allegiance, Scout Oath, Scout Law, and Outdoor Code as appropriate. Invite Scouts to be seated.]", "direction");
  add(root, "h3", "Welcome and introductions");
  add(root, "p", "Welcome, Scouts, families, leaders, and guests to our court of honor. Tonight we recognize the achievements and service of our Scouts.");
  add(root, "h3", "Special guests");
  add(root, "p", details.guests || "[Welcome special guests, if applicable.]", details.guests ? "entered-text" : "direction");
  add(root, "h3", "Invocation");
  add(root, "p", details.invocation || "[Invocation, if applicable; details may be provided separately.]", details.invocation ? "entered-text" : "direction");
  add(root, "p", "[Introduce the Scoutmasters.]", "direction");
  for (const group of ["Merit badges", "Awards and other recognitions", "Rank advancements"]) {
    const selected = records.filter(record => category(record.type) === group);
    if (!selected.length) continue;
    add(root, "h3", `Presentation of ${group.toLowerCase()}`);
    add(root, "p", "[Presenter: invite each Scout forward and present the appropriate recognition.]", "direction");
    const byScout = new Map();
    selected.forEach(record => {
      if (!byScout.has(record.name)) byScout.set(record.name, []);
      byScout.get(record.name).push(record);
    });
    const list = add(root, "ul");
    [...byScout.keys()].sort(compareNames).forEach(name => {
      const recognitions = byScout.get(name).map(record =>
        group === "Awards and other recognitions" ? `${record.recognition} (${record.type})` : record.recognition
      ).sort(compare);
      add(list, "li", `${name}: ${recognitions.join("; ")}`);
    });
  }
  add(root, "h3", "Announcements");
  add(root, "p", details.announcements || "[Announcements, if applicable; details may be provided separately.]", details.announcements ? "entered-text" : "direction");
  add(root, "h3", "Scoutmaster minute");
  add(root, "p", details.scoutmasterMinute || "[Invite the Scoutmaster to speak; remarks may be provided separately.]", details.scoutmasterMinute ? "entered-text" : "direction");
  add(root, "h3", "Closing ceremony");
  add(root, "p", "Congratulations to all of our Scouts, and thank you to the families and leaders who support them.");
  add(root, "p", "[Arrange a benediction if desired, retire the colors, and dismiss the assembly.]", "direction");
  return root;
}

function createShopping(records) {
  const root = document.createDocumentFragment();
  add(root, "h2", "Court of Honor Shopping List");
  add(root, "p", "Counts are based on individual report entries, not the report's summary. The report may include recognitions already awarded or earned outside the date range; check troop records before ordering. One pocket certificate or recognition card per entry is a planning estimate; verify availability and the appropriate card for each award with your Scout Shop.");
  add(root, "p", "Check existing inventory, purchase requirements, and local procedures before ordering. Cards may be sold in sheets or packs.", "direction");
  for (const group of ["Merit badges", "Rank advancements", "Awards and other recognitions"]) {
    const selected = records.filter(record => category(record.type) === group);
    if (!selected.length) continue;
    add(root, "h3", group);
    const counts = new Map();
    selected.forEach(record => {
      const label = group === "Awards and other recognitions" ? `${record.recognition} (${record.type})` : record.recognition;
      counts.set(label, (counts.get(label) || 0) + 1);
    });
    const table = add(root, "table");
    const header = add(add(table, "thead"), "tr");
    ["Recognition", "Items", "Cards to check"].forEach(label => add(header, "th", label));
    const body = add(table, "tbody");
    [...counts.keys()].sort(compare).forEach(label => {
      const row = add(body, "tr");
      add(row, "td", label);
      add(row, "td", String(counts.get(label)));
      add(row, "td", String(counts.get(label)));
    });
    add(root, "p", `${group}: ${selected.length} recognition item(s); ${selected.length} card(s) to check.`);
  }
  add(root, "p", `Total: ${records.length} recognition item(s); ${records.length} card(s) to check.`);
  add(root, "h3", "Other supplies");
  const supplies = add(root, "ul");
  const bags = add(supplies, "li");
  const link = add(bags, "a", "Brown paper sandwich bags");
  link.href = "https://www.amazon.com/dp/B0CGZXW4Y2";
  bags.append(document.createTextNode(` — ${new Set(records.map(record => record.name)).size} needed (one per Scout name); check inventory and confirm duplicate names.`));
  const rankScouts = new Set(records.filter(record => category(record.type) === "Rank advancements").map(record => record.name));
  add(supplies, "li", `Safety pins — ${rankScouts.size} needed (one per Scout earning a rank); check inventory.`);
  return root;
}

function createSetup(records) {
  const root = document.createDocumentFragment();
  add(root, "h2", "Court of Honor Setup Instructions");
  add(root, "p", "Verify Scout names, recognitions, and rank order against troop records before assembling the bags.");
  const steps = add(root, "ol");
  add(steps, "li", "Prepare one brown paper sandwich bag per Scout. Place their blue cards, merit badges, and pocket certificates in the bag.");
  add(steps, "li", "If a Scout earned more than one rank, staple all but the highest rank patch and all rank certificates to the outside of their bag.");
  add(steps, "li", "For each Scout who earned a rank, place a safety pin in the rank patch.");
  add(steps, "li", "Lay out the bags in the same order as the script: alphabetically by last name, then first name.");
  add(steps, "li", "Lay out the rank patches by rank.");
  add(root, "h3", "Bag order");
  add(root, "p", "The report has one name field. For names without a comma, the final word (excluding common suffixes) is treated as the last name. Check names with multiple-word surnames and any duplicate names before arranging bags.", "direction");
  const list = add(root, "ol");
  [...new Set(records.map(record => record.name))].sort(compareNames).forEach(name => add(list, "li", name));
  return root;
}

const form = document.getElementById("planner-form");
const results = document.getElementById("results");
const status = document.getElementById("status");
const warnings = document.getElementById("warnings");
let generation = 0;
const today = new Date();
document.getElementById("date").value = [
  today.getFullYear(),
  String(today.getMonth() + 1).padStart(2, "0"),
  String(today.getDate()).padStart(2, "0")
].join("-");

form.addEventListener("input", () => {
  generation++;
  results.hidden = true;
  status.textContent = "";
  warnings.replaceChildren();
});

form.addEventListener("submit", async event => {
  event.preventDefault();
  const current = ++generation;
  results.hidden = true;
  warnings.replaceChildren();
  status.textContent = "Reading report...";
  try {
    const file = document.getElementById("report").files[0];
    if (!file) throw new Error("Choose a recognition report CSV.");
    const records = readReport(await file.text());
    if (current !== generation) return;
    const rawDate = document.getElementById("date").value;
    const details = {
      unit: document.getElementById("unit").value.trim(),
      date: rawDate ? new Intl.DateTimeFormat(undefined, { dateStyle: "long", timeZone: "UTC" }).format(new Date(`${rawDate}T00:00:00Z`)) : "",
      location: document.getElementById("location").value.trim(),
      guests: document.getElementById("guests").value.trim(),
      invocation: document.getElementById("invocation").value.trim(),
      announcements: document.getElementById("announcements").value.trim(),
      scoutmasterMinute: document.getElementById("scoutmaster-minute").value.trim()
    };
    document.getElementById("script").replaceChildren(createScript(records, details));
    document.getElementById("shopping").replaceChildren(createShopping(records));
    document.getElementById("setup").replaceChildren(createSetup(records));
    const otherTypes = [...new Set(records.filter(record => category(record.type) === "Awards and other recognitions").map(record => record.type))].sort(compare);
    if (otherTypes.length) add(warnings, "p", `Review these report types under awards and other recognitions: ${otherTypes.join(", ")}. Verify the items and cards needed for each.`);
    const unique = new Set(records.map(record => JSON.stringify([record.name.toLowerCase(), record.type.toLowerCase(), record.recognition.toLowerCase()])));
    if (unique.size < records.length) add(warnings, "p", `The report contains ${records.length - unique.size} repeated name/type/recognition entry or entries. They are included in the counts; verify them against your records.`);
    status.textContent = `Generated resources for ${records.length} recognition entries.`;
    results.hidden = false;
  } catch (error) {
    if (current !== generation) return;
    status.textContent = "";
    add(warnings, "p", error instanceof Error ? error.message : "Could not read the report.");
  }
});

for (const kind of ["script", "shopping", "setup"]) {
  document.getElementById(`print-${kind}`).addEventListener("click", () => {
    document.body.dataset.print = kind;
    window.print();
  });
}
window.addEventListener("afterprint", () => { delete document.body.dataset.print; });
