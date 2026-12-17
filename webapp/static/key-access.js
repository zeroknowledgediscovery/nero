"use strict";
const statusLine = document.getElementById("access-status");

async function postJson(path, body) {
  const res = await fetch(path, {
    method: "POST", cache: "no-store", credentials: "same-origin",
    headers: {"Content-Type": "application/json"}, body: JSON.stringify(body),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Try again.");
  return data;
}

const form = document.getElementById("access-request");
if (form) {
  form.addEventListener("submit", async e => {
    e.preventDefault();
    const button = form.querySelector("button");
    if (button.disabled) return;
    button.disabled = true;
    statusLine.textContent = "Submitting…";
    try {
      await postJson("/api/key-requests", {
        email: document.getElementById("access-email").value,
        agreed: document.getElementById("access-agreed").checked,
        website: document.getElementById("access-website").value,
        agreement_version: form.dataset.version,
      });
      form.reset();
      form.hidden = true;
      statusLine.textContent = "Request received. If approved, the NERO administrator will send you a one-time claim link.";
    } catch (error) {
      statusLine.textContent = error.message;
      button.disabled = false;
    }
  });
}

const reveal = document.getElementById("access-reveal");
if (reveal) {
  const token = location.hash.slice(1);
  // Never include the claim in a URL sent to the server or a referrer.
  if (location.hash) history.replaceState(null, "", location.pathname);
  if (/^[a-f0-9]{16}\.[A-Za-z0-9_-]{43}$/.test(token)) reveal.disabled = false;
  else statusLine.textContent = "Open the full link from your NERO approval email.";
  reveal.addEventListener("click", async () => {
    if (reveal.disabled) return;
    reveal.disabled = true;
    statusLine.textContent = "Revealing…";
    try {
      const data = await postJson("/api/key-claims", {token});
      document.getElementById("access-key").textContent = data.api_key;
      document.getElementById("access-key-panel").hidden = false;
      reveal.hidden = true;
      statusLine.textContent = "Key activated.";
    } catch (error) {
      statusLine.textContent = error.message;
      reveal.disabled = false;
    }
  });
  document.getElementById("access-copy").addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(document.getElementById("access-key").textContent);
      statusLine.textContent = "Key copied.";
    } catch {
      statusLine.textContent = "Copy the displayed key manually.";
    }
  });
}
