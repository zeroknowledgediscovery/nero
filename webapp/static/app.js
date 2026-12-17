"use strict";
const $ = id => document.getElementById(id);
let selected = null, selectedExample = null, busy = false, result = null, ready = false;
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
    $("logout").hidden = !info.auth_required;
    if (Number.isFinite(info.max_pdf_bytes) && info.max_pdf_bytes > 0) {
      maxUploadBytes = info.max_pdf_bytes;
      $("upload-limit").textContent = "PDF · up to " + (maxUploadBytes / 1048576) + " MiB";
    }
    $("status-dot").className = "dot " + (info.binary_ready ? (info.decision_ready ? "ready" : "warn") : "offline");
    $("status-text").textContent = !info.binary_ready ? "Estimator unavailable" :
      typeof info.decision_ready !== "boolean" ? "Outdated server · restart required" :
      info.decision_ready ? "99%-specificity classifier ready" : info.classifier_ready ? "Calibration not built" : "Q02 ready · model not built";
  } catch {
    ready = false;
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

function render(r) {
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
    ["Human", "AI-generated"].includes(r.decision) && r.calibration &&
    [r.calibration.threshold, r.calibration.specificity, r.calibration.sensitivity].every(Number.isFinite);
  $("decision-box").className = "decision " + (decided ? (r.decision === "AI-generated" ? "decision-ai" : "decision-human") : "decision-unavailable");
  $("decision-label").textContent = decided ? r.decision : "Decision unavailable";
  $("decision-calibration").hidden = !decided;
  if (decided) {
    const cal = r.calibration;
    $("decision-threshold").textContent = cal.threshold.toFixed(8);
    $("decision-specificity").textContent = (100 * cal.specificity).toFixed(2) + "%";
    $("decision-sensitivity").textContent = (100 * cal.sensitivity).toFixed(2) + "%";
    $("decision-info").textContent = "AI if score > cutoff. Calibrated on " + fmt.format(cal.n_human) +
      " held-out human and " + fmt.format(cal.n_ai) + " AI documents; not a guarantee for an individual PDF.";
  } else {
    const reasons = {
      incomplete_profile: "All 26 letter estimates are required for a decision.",
      model_unavailable: "Classifier not built. Stop the server and run bash webapp/start.sh.",
      calibration_unavailable: "The loaded classifier is uncalibrated. Stop the server, unset NERO_MODEL if set, and run bash webapp/start.sh to load the 99%-specificity model.",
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

checkStatus();
loadExamples();
