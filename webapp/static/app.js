"use strict";
const $ = id => document.getElementById(id);
let selected = null, selectedExample = null, busy = false, result = null, ready = false;
let administrator = false, keyBusy = false, adminLoaded = false;
let maxUploadBytes = 40 * 1024 * 1024;
const fmt = new Intl.NumberFormat("en-US");
const LETTERS = "abcdefghijklmnopqrstuvwxyz".split("");

function showNotice(text, error = false) {
  $("notice").textContent = text;
  $("notice").hidden = !text;
  $("notice").classList.toggle("error", error);
}

function updateButton() {
  $("analyze").disabled = !selected || busy || !ready;
  $("remove").disabled = busy;
  $("file").disabled = busy;
  $("button-text").textContent = busy && !selectedExample ? "Analyzing…" : "Analyze PDF";
  $("spinner").hidden = !busy || !!selectedExample;
  for (const button of $("example-list").querySelectorAll("button")) {
    button.disabled = busy || !ready;
    button.setAttribute("aria-pressed", String(button.dataset.exampleId === selectedExample));
  }
}

async function checkStatus() {
  try {
    const response = await fetch("/api/status", {cache: "no-store"});
    if (response.status === 401) { window.location.assign("/login"); return; }
    if (!response.ok) throw new Error("Unavailable");
    const info = await response.json();
    ready = info.binary_ready;
    const previousAdmin = administrator;
    administrator = info.key_admin === true;
    $("nav-admin").hidden = !administrator;
    if (previousAdmin !== administrator) selectView();
    $("logout").hidden = !info.auth_required;
    if (Number.isFinite(info.max_pdf_bytes) && info.max_pdf_bytes > 0) {
      maxUploadBytes = info.max_pdf_bytes;
      $("upload-limit").textContent = "PDF · up to " + (maxUploadBytes / 1048576) + " MiB";
    }
    $("status-dot").className = "dot " + (info.binary_ready ? (info.decision_ready ? "ready" : "warn") : "offline");
    $("status-text").textContent = !info.binary_ready ? "Estimator unavailable" :
      typeof info.decision_ready !== "boolean" ? "Outdated server · restart required" :
      info.decision_ready ? "Ready" : info.classifier_ready ? "Calibration not built" : "Q02 ready · model not built";
  } catch {
    ready = false;
    if (administrator) {
      administrator = false;
      $("nav-admin").hidden = true;
      selectView();
    }
    $("status-dot").className = "dot offline";
    $("status-text").textContent = "Server unavailable";
  }
  updateButton();
}

function selectFile(file) {
  if (busy) return;
  if (!file) return;
  if (!/\.pdf$/i.test(file.name) && file.type !== "application/pdf") {
    showNotice("Please choose a PDF document.", true); return;
  }
  if (file.size > maxUploadBytes) {
    showNotice("This file exceeds " + (maxUploadBytes / 1048576) + " MiB.", true); return;
  }
  selected = file;
  selectedExample = null;
  result = null;
  $("file-name").textContent = file.name;
  $("file-size").textContent = (file.size / 1048576).toFixed(2) + " MiB";
  $("file-info").hidden = false;
  $("drop-title").textContent = "PDF selected";
  $("drop-description").textContent = "Choose another file or analyze the selected PDF";
  $("empty").hidden = false;
  $("output").hidden = $("download").hidden = true;
  showNotice("");
  updateButton();
}

$("file").addEventListener("change", e => selectFile(e.target.files[0]));
$("drop").addEventListener("keydown", e => {
  if (!busy && (e.key === "Enter" || e.key === " ")) {e.preventDefault(); $("file").click();}
});
for (const event of ["dragenter", "dragover"]) {
  $("drop").addEventListener(event, e => {e.preventDefault(); if (!busy) $("drop").classList.add("drag");});
}
for (const event of ["dragleave", "drop"]) {
  $("drop").addEventListener(event, e => {e.preventDefault(); $("drop").classList.remove("drag");});
}
$("drop").addEventListener("drop", e => selectFile(e.dataTransfer.files[0]));
$("remove").addEventListener("click", () => {
  selected = result = selectedExample = null; $("file").value = ""; $("file-info").hidden = true;
  $("drop-title").textContent = "Drop a PDF here";
  $("drop-description").textContent = "or click to choose a file";
  $("empty").hidden = false; $("output").hidden = $("download").hidden = true;
  showNotice(""); updateButton();
});

function resultPredictiveValue(result) {
  const pv = result.predictive_value;
  const expectedTail = result.decision === "AI-generated" ? "at_or_above" : "at_or_below";
  if (!Number.isFinite(result.classifier_score) || pv?.score !== result.classifier_score ||
      pv?.tail !== expectedTail) return null;
  return pv && [pv.lower, pv.value, pv.upper].every(Number.isFinite) &&
    0 <= pv.lower && pv.lower <= pv.value && pv.value <= pv.upper &&
    pv.upper <= 1 && pv.confidence_level === 0.95 ? pv : null;
}

function selectView() {
  const about = location.hash === "#about";
  const admin = administrator && location.hash === "#admin";
  $("about-view").hidden = !about;
  $("admin-view").hidden = !admin;
  $("analyze-view").hidden = about || admin;
  if (!admin) {
    clearNewKey();
    clearClaimLink();
    if (!administrator) adminLoaded = false;
  } else if (!adminLoaded && !keyBusy) {
    refreshKeys();
  }
  $("examples-menu").open = false;
  $("nav-about").setAttribute("aria-current", about ? "page" : "false");
  $("nav-analyze").setAttribute("aria-current", about || admin ? "false" : "page");
  $("nav-admin").setAttribute("aria-current", admin ? "page" : "false");
}
window.addEventListener("hashchange", selectView);
document.addEventListener("click", e => {
  if (!$("examples-menu").contains(e.target)) $("examples-menu").open = false;
});
$("examples-menu").addEventListener("keydown", e => {
  if (e.key === "Escape" && $("examples-menu").open) {
    $("examples-menu").open = false;
    $("examples-menu").querySelector("summary").focus();
  }
});

function clearNewKey() {
  $("key-token").textContent = "";
  $("key-created").hidden = true;
}
function keyNotice(text, error = false) {
  $("key-notice").textContent = text;
  $("key-notice").hidden = !text;
  $("key-notice").classList.toggle("error", error);
}
async function adminRequest(path, method = "GET", body, resource = "keys") {
  const options = {method, cache: "no-store"};
  if (body !== undefined) {
    options.headers = {"Content-Type": "application/json"};
    options.body = JSON.stringify(body);
  }
  const res = await fetch("/api/admin/" + resource + path, options);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Admin request failed.");
  return data;
}
async function paintKeys() {
  const data = await adminRequest("");
  const rows = $("key-rows");
  rows.replaceChildren();
  for (const k of data.keys) {
    const row = document.createElement("tr");
    const count = fmt.format(k.completed);
    const values = [k.name, k.enabled ? "Enabled" : "Disabled",
      count + " (" + fmt.format(k.api_completed) + " API / " + fmt.format(k.browser_completed) + " web)",
      fmt.format(k.failed), k.last_used ? k.last_used.replace("T", " ").replace("+00:00", "") : "—"];
    values.forEach((value, i) => {
      const cell = document.createElement(i === 0 ? "th" : "td");
      if (i === 0) cell.scope = "row";
      cell.textContent = value;
      row.append(cell);
    });
    const action = document.createElement("td"), button = document.createElement("button");
    button.type = "button";
    button.className = "quiet";
    button.textContent = k.enabled ? "Disable" : "Enable";
    button.setAttribute("aria-label", button.textContent + " " + k.name);
    button.addEventListener("click", () => withAdmin(async () => {
      await adminRequest("/" + encodeURIComponent(k.id), "PATCH", {enabled: !k.enabled});
      await paintKeys();
      keyNotice(k.enabled ? "Key disabled." : "Key enabled.");
    }));
    action.append(button);
    row.append(action);
    rows.append(row);
  }
  if (data.keys.length === 0) {
    const row = document.createElement("tr"), cell = document.createElement("td");
    cell.colSpan = 6;
    cell.textContent = "No keys yet.";
    row.append(cell);
    rows.append(row);
  }
  adminLoaded = true;
}
function clearClaimLink() {
  $("claim-link").textContent = "";
  $("claim-recipient").textContent = "";
  $("claim-created").hidden = true;
}
async function paintRequests() {
  const {requests} = await adminRequest("", "GET", undefined, "requests");
  $("requests-status").textContent = requests.length ?
    "Generate a claim link and share it privately. Keys activate only after they are claimed." : "No pending requests.";
  const rows = $("request-rows");
  rows.replaceChildren();
  for (const r of requests) {
    const expired = r.expires_at && r.expires_at * 1000 <= Date.now();
    const status = r.request_state === "pending" ? "Pending" : expired ? "Link expired" :
      "Link created, awaiting claim";
    const row = document.createElement("tr");
    [r.name, r.agreed_at + " · " + r.agreement_version, status].forEach((value, i) => {
      const cell = document.createElement(i === 0 ? "th" : "td");
      if (i === 0) cell.scope = "row";
      cell.textContent = value;
      row.append(cell);
    });
    const action = document.createElement("td"), button = document.createElement("button");
    button.type = "button";
    button.className = "quiet";
    button.textContent = r.request_state === "pending" ? "Generate link" : "Replace link";
    button.setAttribute("aria-label", button.textContent + " for " + r.name);
    button.addEventListener("click", () => withAdmin(async () => {
      clearClaimLink();
      const data = await adminRequest("/" + encodeURIComponent(r.id) + "/issue", "POST", undefined, "requests");
      if (location.hash === "#admin" && administrator) {
        $("claim-recipient").textContent = data.request.name;
        $("claim-link").textContent = location.origin + data.claim_path;
        $("claim-created").hidden = false;
        $("claim-copy").focus();
      }
      await paintRequests();
      keyNotice("Claim link generated. No email was sent.");
    }));
    action.append(button);
    row.append(action);
    rows.append(row);
  }
}
async function withAdmin(action) {
  if (!administrator || keyBusy) return;
  keyBusy = true;
  $("admin-view").setAttribute("aria-busy", "true");
  keyNotice("");
  try { await action(); }
  catch (error) { keyNotice(error.message, true); }
  finally { keyBusy = false; $("admin-view").setAttribute("aria-busy", "false"); }
}
function refreshKeys() { return withAdmin(() => Promise.all([paintKeys(), paintRequests()])); }
$("key-create").addEventListener("submit", e => {
  e.preventDefault();
  withAdmin(async () => {
    clearNewKey();
    const data = await adminRequest("", "POST", {name: $("key-name").value});
    if (location.hash === "#admin" && administrator) {
      $("key-token").textContent = data.api_key;
      $("key-created").hidden = false;
      $("key-name").value = "";
    }
    await paintKeys();
  });
});
$("keys-refresh").addEventListener("click", refreshKeys);
$("claim-dismiss").addEventListener("click", clearClaimLink);
$("claim-copy").addEventListener("click", async () => {
  const link = $("claim-link").textContent;
  if (!link) return;
  try { await navigator.clipboard.writeText(link); keyNotice("Claim link copied."); }
  catch { keyNotice("Copy the displayed link manually.", true); }
});
$("requests-refresh").addEventListener("click", refreshKeys);
$("key-dismiss").addEventListener("click", clearNewKey);
$("key-copy").addEventListener("click", async () => {
  const key = $("key-token").textContent;
  if (!key) return;
  try { await navigator.clipboard.writeText(key); keyNotice("Key copied."); }
  catch { keyNotice("Copy the displayed key manually.", true); }
});

function render(r) {
  $("technical").open = false;
  $("empty").hidden = true; $("output").hidden = $("download").hidden = false;
  $("example-source").hidden = !r.example;
  if (r.example) {
    $("example-title").textContent = r.example.title;
    $("example-origin").textContent = r.example.cohort + " · Known source: " +
      r.example.known_authorship + " · Archived reconstruction";
  }
  $("q02").textContent = Number.isFinite(r.q02) ? r.q02.toFixed(4) : "—";
  $("score").textContent = Number.isFinite(r.classifier_score) ? r.classifier_score.toFixed(8) : "—";
  $("score-meter").hidden = !Number.isFinite(r.classifier_score);
  $("score-fill").style.width = Number.isFinite(r.classifier_score) ? (100 * r.classifier_score) + "%" : "0";
  $("score-note").textContent = r.classifier_status === "scored" ?
    "Higher scores favor the machine-generated class. This uncalibrated score is not proof of authorship." :
    (r.classifier_status === "incomplete_profile" ? "Incomplete all-letter reconstruction; scores withheld." :
    "No deployment model is available. Q02 is computed using the frozen estimator.");
  const decided = r.decision_status === "scored" &&
    ["Human", "AI-generated"].includes(r.decision) && Number.isFinite(r.decision_threshold);
  $("decision-box").className = "decision " + (decided ? (r.decision === "AI-generated" ? "decision-ai" : "decision-human") : "decision-unavailable");
  $("decision-label").textContent = decided ? r.decision : "Decision unavailable";
  $("decision-calibration").hidden = !decided;
  $("decision-info").hidden = decided;
  const pv = decided ? resultPredictiveValue(r) : null;
  $("decision-value").hidden = !decided;
  if (decided) {
    const pct = x => (100 * x).toFixed(1) + "%";
    $("decision-value-number").textContent = pv ? pct(pv.value) : "—";
    const label = r.decision === "AI-generated" ? "AI predictive value" : "Human predictive value";
    $("decision-value-label").textContent = label + " at this score";
    $("decision-value-basis").textContent = pv ?
      "95% interval: " + pct(pv.lower) + "–" + pct(pv.upper) + " · Held-out calibration cohort" :
      "Estimate unavailable at this score.";
  }
  if (decided) {
    const point = r.operating_point || (r.calibration?.threshold === r.decision_threshold ? r.calibration : {});
    const rate = x => Number.isFinite(x) ? (100 * x).toFixed(2) + "%" : "—";
    $("decision-threshold").textContent = String(r.decision_threshold);
    $("decision-specificity").textContent = rate(point.specificity);
    $("decision-sensitivity").textContent = rate(point.sensitivity);

  } else {
    const reasons = {
      incomplete_profile: "All 26 letter estimates are required for a decision.",
      model_unavailable: "Classifier not built. Stop the server and run bash webapp/start.sh.",
      calibration_unavailable: "The loaded classifier is uncalibrated. Stop the server, unset NERO_MODEL if set, and run bash webapp/start.sh to load the calibrated model.",
      scored: "The server returned incomplete decision data. Restart after updating the repository."
    };
    $("decision-info").textContent = reasons[r.decision_status] ||
      "The running server is outdated: stop it, run git pull and bash webapp/start.sh, then reload and analyze again.";
  }
  $("pages").textContent = Number.isFinite(r.pages) ? fmt.format(r.pages) : "—";
  $("length").textContent = fmt.format(r.normalized_length);
  $("window").textContent = fmt.format(r.window_length);
  $("letters").textContent = r.valid_letters + " / 26";
  $("warnings").replaceChildren();
  for (const warning of r.warnings || []) {
    const p = document.createElement("p"); p.textContent = warning; $("warnings").append(p);
  }
  $("warnings").hidden = !r.warnings?.length;
  const max = Math.max(0.0001, ...Object.values(r.letter_medians));
  $("plot").replaceChildren();
  for (const c of LETTERS) {
    const val = r.letter_medians[c];
    const valid = Number.isFinite(val);
    const item = document.createElement("div");
    item.className = "bar-item"; item.setAttribute("role", "listitem"); item.tabIndex = 0;
    const description = c + ": " + (valid ? val.toFixed(4) + " bits per character" : "unavailable");
    item.title = description; item.setAttribute("aria-label", description);
    const track = document.createElement("div"); track.className = "bar-track";
    const bar = document.createElement("div");
    bar.className = "bar" + (!valid ? " missing" : c === r.rank1 || c === r.rank2 ? " low" : "");
    bar.style.height = valid ? (100 * val / max) + "%" : "2px";
    track.append(bar);
    const label = document.createElement("span"); label.className = "bar-letter"; label.textContent = c;
    item.append(track, label); $("plot").append(item);
  }
}

$("analyze").addEventListener("click", async () => {
  if (!selected || busy || !ready) return;
  if (selected.size > maxUploadBytes) {
    showNotice("This file exceeds " + (maxUploadBytes / 1048576) + " MiB.", true); return;
  }
  selectedExample = null;
  const form = new FormData(); form.append("file", selected);
  await runAnalysis("/api/analyze", form,
    "Extracting the PDF and evaluating 26 reconstruction profiles. This may take a few seconds.");
});

async function runAnalysis(url, body, message) {
  busy = true; result = null; updateButton();
  $("output").hidden = $("download").hidden = true; $("empty").hidden = false;
  showNotice(message);
  try {
    const res = await fetch(url, {method: "POST", body, cache: "no-store"});
    if (res.status === 401) { window.location.assign("/login"); return; }
    const payload = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(typeof payload.detail === "string" ? payload.detail : "Analysis failed.");
    result = payload;
    render(payload); showNotice("");
  } catch (error) {showNotice(error.message || "Analysis failed.", true);}
  finally {busy = false; updateButton(); checkStatus();}
}

async function loadExamples() {
  try {
    const res = await fetch("/api/examples", {cache: "no-store"});
    if (res.status === 401) {window.location.assign("/login"); return;}
    if (!res.ok) throw new Error("Examples unavailable");
    const payload = await res.json();
    const list = $("example-list");
    list.replaceChildren();
    for (const e of payload.examples) {
      const button = document.createElement("button");
      button.className = "example-button"; button.type = "button";
      button.dataset.exampleId = e.id;
      const title = document.createElement("strong");
      title.textContent = e.title;
      const subtitle = document.createElement("span");
      subtitle.textContent = e.subtitle;
      button.append(title, subtitle);
      button.addEventListener("click", async () => {
        if (busy || !ready) return;
        $("examples-menu").open = false;
        if (location.hash !== "#analyze") location.hash = "#analyze";
        selectView();
        selected = null; selectedExample = e.id;
        $("file").value = ""; $("file-info").hidden = true;
        $("drop-title").textContent = "Drop a PDF here";
        $("drop-description").textContent = "or click to choose a file";
        await runAnalysis("/api/examples/" + encodeURIComponent(e.id) + "/analyze", null,
          "Loading the original cohort reconstruction and scoring with the current classifier…");
      });
      list.append(button);
    }
    $("example-unavailable").hidden = true;
  } catch {
    $("example-unavailable").hidden = false;
  }
  updateButton();
}

$("download").addEventListener("click", () => {
  if (!result) return;
  const url = URL.createObjectURL(new Blob([JSON.stringify(result, null, 2)], {type: "application/json"}));
  const a = document.createElement("a");
  a.href = url; a.download = (result.example?.id || selected?.name || "document").replace(/\.pdf$/i, "") + ".nero.json";
  a.click(); setTimeout(() => URL.revokeObjectURL(url), 1000);
});

selectView();
checkStatus();
loadExamples();
