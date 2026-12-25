{
const $ = (id) => document.getElementById(id);
const esc = (text) => String(text).replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const KEY = "written-vs-done";
const day = (iso) => new Date(`${iso}T12:00:00`).toLocaleDateString("en-GB", { day: "numeric", month: "short" });
const monthOf = (iso) => new Date(`${iso}T12:00:00`).toLocaleDateString("en-GB", { month: "long", year: "numeric" });
const some = (n, one, many = `${one}s`) => `${n} ${n === 1 ? one : many}`;
const ANSWERS = {
  change_document: "The document is old", help_team: "The team needs help", exception: "It is an allowed exception",
};
let data, now, decided = {};
try { decided = JSON.parse(localStorage.getItem(KEY)) || {}; } catch { /* private window: decisions last until it closes */ }
const keep = () => { try { localStorage.setItem(KEY, JSON.stringify(decided)); } catch { /* same */ } };
const marked = (text, part) => {
  const at = part ? text.toLowerCase().indexOf(part.toLowerCase()) : -1;
  return at < 0 ? esc(text) : `${esc(text.slice(0, at))}<mark>${esc(text.slice(at, at + part.length))}</mark>${esc(text.slice(at + part.length))}`;
};
const first = (text) => text.replace(/^\w/, (c) => c.toUpperCase());

function list() {
  const done = Object.keys(decided).length;
  $("progress").textContent = done ? `${done} of ${data.findings.length} decided` : `${data.findings.length} mismatches found`;
  $("reset").hidden = !done;
  $("list").innerHTML = data.findings.map((f) => `<li class="${decided[f.rule] ? "decided" : ""}"><button type="button" data-rule="${f.rule}" aria-current="${f.rule === now}"><i class="dot"></i><span>${esc(f.title)}</span></button></li>`).join("");
}

function show(rule, focus) {
  now = rule;
  const f = data.findings.find((item) => item.rule === rule), choice = decided[rule];
  const differ = f.cases.filter((c) => c.result === "differs"), rest = f.cases.filter((c) => c.result !== "differs");
  const note = (c) => `<li><span>${day(c.closed)}, ${esc(c.agent)}</span>${marked(c.note, c.quote)}</li>`;
  const size = (text) => (text.length > 13 ? "big long" : "big");
  $("case").innerHTML = `
  <div class="pair">
    <section class="side written"><h3>Written</h3><p class="${size(f.says)}">${esc(first(f.says))}</p>
      <blockquote>${marked(f.body.replace(/^# .*\n+/, ""), f.says)}</blockquote>
      <small>${esc(f.title)}, version ${f.version}. ${esc(f.owner)} last reviewed it in ${monthOf(f.reviewed)}.</small></section>
    <section class="side done"><h3>Done</h3><p class="${size(f.done)}">${esc(first(f.done))}</p>
      <div class="strip" role="img" aria-label="${f.differs} of ${f.relevant} tickets differ">${f.cases.map((c) => `<i class="${c.result}" title="${day(c.closed)}: ${c.result}"></i>`).join("")}</div>
      <p><strong>${f.differs} of ${some(f.relevant, "ticket")}</strong> by ${some(f.agents, "agent")}, since ${day(f.first_seen)}.${f.exceptions ? ` ${some(f.exceptions, "allowed exception")} left out.` : ""}</p>
      <ul class="notes">${differ.slice(0, 2).map(note).join("")}</ul>
      ${differ.length > 2 || rest.length ? `<details><summary>Read the other ${differ.length - Math.min(2, differ.length) + rest.length}</summary><ul class="notes">${[...differ.slice(2), ...rest].map(note).join("")}</ul></details>` : ""}</section>
  </div>
  <div class="ask">${choice ? outcome(f, choice) : `<h3>Who is right?</h3>
    <p>${f.probably === "document" ? "Most of the team works like this, so the document is probably old." : `Only ${some(f.agents, "agent")} ${f.agents === 1 ? "works" : "work"} like this, so the document is probably right.`}</p>
    <div class="choices">${Object.entries(ANSWERS).map(([key, text]) => `<button type="button" data-choice="${key}">${text}</button>`).join("")}</div>`}</div>`;
  list();
  if (focus) $("case").focus({ preventScroll: true });
}

function outcome(f, choice) {
  const clean = (text) => text.replace(/^# .*\n+/, "");
  const at = f.body.indexOf(f.says);
  const texts = {
    change_document: !f.suggested ? `<h3>The owner writes the new text</h3><p>There is no simple correction for “${esc(f.says)}”, so the tool does not invent one.</p>` : `<h3>Version ${f.version + 1} is ready</h3><p>${esc(clean(f.body.slice(0, at)))}<del>${esc(f.says)}</del> <ins>${esc(f.suggested)}</ins>${esc(f.body.slice(at + f.says.length))}</p>
      <p>In the real flow the owner can change this text before publishing. Then n8n tells the team what is new.</p>`,
    help_team: `<h3>The document stays as it is</h3><p>The team lead gets the ${some(f.differs, "ticket")} and talks to the person in private. No name goes to the rest of the team.</p>`,
    exception: `<h3>Noted as an exception</h3><p>It does not come back while this version is in use. If it happens often, it belongs in the procedure.</p>`,
  };
  const hint = { document: "change_document", practice: "help_team", exception: "exception" }[f.planted];
  const truth = hint ? `<p>${hint === choice ? "<strong>That matches what was planted.</strong>" : `<strong>Something else was planted:</strong> “${ANSWERS[hint]}”.`}</p>`
    : `<p><strong>This one is a false alarm.</strong> The work matched the procedure and the reader got it wrong.</p>`;
  const next = data.findings.find((item) => !decided[item.rule]);
  return `${texts[choice]}${truth}<div class="choices">${next ? `<button type="button" data-rule="${next.rule}">Next mismatch</button>` : ""}<button type="button" class="plain" data-undo="${f.rule}">Decide again</button></div>`;
}

function scores() {
  const { main, simple } = data.measured, same = data.reader.reader === simple.name;
  const row = (name, small, s) => `<div class="row"><b>${name}<small>${small}</small></b><div>
    <div class="squares" role="img" aria-label="${s.found} of ${s.planted} found, ${s.false_alarms.length} false alarms">${"<i></i>".repeat(s.found)}${'<i class="miss"></i>'.repeat(s.planted - s.found)}${s.false_alarms.length ? '<i class="gap"></i>' + '<i class="false"></i>'.repeat(s.false_alarms.length) : ""}</div>
    <p><strong>${s.found} of ${s.planted}</strong> found, <strong>${some(s.false_alarms.length, "false alarm")}</strong>. It fell for ${s.traps_sprung} of ${s.traps} traps.</p></div></div>`;
  $("scores").innerHTML = (same ? "" : row("With AI", esc(data.reader.reader), main.total)) + row("Without AI", "a search for keywords and numbers", simple.total);
  const s = main.total, name = (rule) => `${esc(data.rules[rule].title)}: ${esc(data.rules[rule].ask)}`;
  const wrong = [...s.missed.map((r) => `<li>Missed. ${name(r)}</li>`), ...s.false_alarms.map((r) => `<li>False alarm. ${name(r)}</li>`), ...s.wrong_kind.map((r) => `<li>Found, but blamed the wrong side. ${name(r)}</li>`)];
  $("mistakes").innerHTML = `<p>Ten procedures were used while building. On the other 20 it found ${main.unseen.found} of ${main.unseen.planted}, with ${some(main.unseen.false_alarms.length, "false alarm")}.</p>
    ${wrong.length ? `<details><summary>See its ${some(wrong.length, "mistake")}</summary><ul>${wrong.join("")}</ul></details>` : "<p>It made no mistakes on this set. The set is small and invented, so expect mistakes on real tickets.</p>"}`;
}

document.addEventListener("click", (event) => {
  const button = event.target.closest("button");
  if (!button) return;
  const { rule, choice, undo } = button.dataset;
  if (rule) show(rule, true);
  else if (choice) { decided[now] = choice; keep(); show(now, true); }
  else if (undo) { delete decided[undo]; keep(); show(undo, true); }
  else if (button.id === "reset") { decided = {}; keep(); show(now, true); }
});

fetch("data/demo.json").then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); }).then((loaded) => {
  data = loaded;
  for (const rule of Object.keys(decided)) if (!data.findings.some((f) => f.rule === rule)) delete decided[rule];
  scores();
  show((data.findings.find((f) => f.rule === "P02-R1") || data.findings[0]).rule);
}).catch(() => { $("case").innerHTML = '<p class="wait">The findings could not be loaded. If you opened this file from your computer, start it with <code>python -m http.server -d docs</code>.</p>'; });
}
