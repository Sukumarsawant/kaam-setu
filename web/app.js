// Kaam Setu web client. Speech uses the browser's Web Speech API by default; when the
// server reports speech "sarvam", recorded audio goes to /api/stt and replies to /api/tts.
const UI = {
  mr: {tagline: "पगार स्लिप वाचा, प्रश्न विचारा, तक्रारीची तयारी करा", send: "पाठवा", upload: "📄 स्लिप", placeholder: "बोला किंवा इथे लिहा…",
       facts: "माहिती", docs: "कागदपत्रे", steps: "पायऱ्या", findings: "स्लिपमध्ये आढळलेले", draft: "मसुदा", sources: "स्रोत",
       copy: "कॉपी करा", download: "डाउनलोड", copied: "कॉपी झाले", required: "आवश्यक", listening: "ऐकत आहे…", reading: "स्लिप वाचत आहे…",
       noMic: "या ब्राउझरमध्ये आवाज ओळख नाही. कृपया लिहा.", from: "स्लिप", footer: "काम सेतू कायदेशीर सल्ला देत नाही आणि काहीही पाठवत नाही. माहिती संच: "},
  hi: {tagline: "वेतन पर्ची पढ़ें, सवाल पूछें, शिकायत की तैयारी करें", send: "भेजें", upload: "📄 पर्ची", placeholder: "बोलिए या यहां लिखिए…",
       facts: "जानकारी", docs: "दस्तावेज़", steps: "कदम", findings: "पर्ची में मिला", draft: "मसौदा", sources: "स्रोत",
       copy: "कॉपी करें", download: "डाउनलोड", copied: "कॉपी हुआ", required: "ज़रूरी", listening: "सुन रहा हूं…", reading: "पर्ची पढ़ रहा हूं…",
       noMic: "इस ब्राउज़र में आवाज़ पहचान नहीं है। कृपया लिखें।", from: "पर्ची", footer: "काम सेतु कानूनी सलाह नहीं देता और कुछ नहीं भेजता। सूचना संग्रह: "},
  en: {tagline: "Read your wage slip, ask questions, get ready to complain", send: "Send", upload: "📄 Slip", placeholder: "Speak or type here…",
       facts: "Facts", docs: "Documents", steps: "Steps", findings: "Found on the slip", draft: "Draft", sources: "Sources",
       copy: "Copy", download: "Download", copied: "Copied", required: "needed", listening: "Listening…", reading: "Reading the slip…",
       noMic: "This browser has no speech recognition. Please type.", from: "slip", footer: "Kaam Setu gives no legal advice and sends nothing. Information pack: "},
};
const BCP = {mr: "mr-IN", hi: "hi-IN", en: "en-IN"};
let S = {id: null, lang: "mr", pack: null, status: null, docs: {}};
const $ = (id) => document.getElementById(id);

async function api(path, opts = {}) {
  const r = await fetch(path, opts);
  if (!r.ok) throw new Error((await r.text()) || r.status);
  return r.headers.get("content-type")?.includes("json") ? r.json() : r.blob();
}
const post = (path, body) => api(path, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)});

function paint() {
  const u = UI[S.lang];
  document.documentElement.lang = S.lang;
  $("tagline").textContent = u.tagline; $("send").textContent = u.send; $("uploadLabel").textContent = u.upload;
  $("text").placeholder = u.placeholder;
  for (const [id, k] of [["hFacts","facts"],["hDocs","docs"],["hSteps","steps"],["hFindings","findings"],["hDraft","draft"],["hSources","sources"],["copy","copy"],["download","download"]]) $(id).textContent = u[k];
  document.querySelectorAll(".langs button").forEach(b => b.classList.toggle("on", b.dataset.lang === S.lang));
  if (S.status) $("footer").textContent = u.footer + S.status.pack + " (" + S.status.pack_retrieved + ")";
}

function source(id) { return S.pack.sources.find(s => s.id === id); }
function showSource(id) {
  const s = source(id); if (!s) return;
  $("srcTitle").textContent = s.title; $("srcQuote").textContent = "“" + s.quote + "”";
  $("srcSummary").textContent = s[S.lang] || s.en; $("srcUrl").textContent = s.authority; $("srcUrl").href = s.url;
  $("srcDialog").showModal();
}

function add(who, text, sources = []) {
  const d = document.createElement("div"); d.className = "msg " + who;
  if (who === "bot") {
    const b = document.createElement("button"); b.className = "speak"; b.textContent = "🔊"; b.title = "Listen";
    b.onclick = () => speak(text); d.appendChild(b);
  }
  d.appendChild(document.createTextNode(text));
  const ids = [...new Set(sources)];
  if (ids.length) {
    const c = document.createElement("div"); c.className = "chips";
    const slip = ids.filter(x => x.startsWith("slip:"));
    if (slip.length) { const s = document.createElement("span"); s.className = "chip slip"; s.textContent = "📄 " + UI[S.lang].from; s.title = slip.map(x => x.slice(5)).join(", "); c.appendChild(s); }
    for (const id of ids.filter(x => !x.startsWith("slip:"))) {
      const s = document.createElement("button"); s.className = "chip"; s.textContent = id; s.onclick = () => showSource(id); c.appendChild(s);
    }
    d.appendChild(c);
  }
  $("log").appendChild(d); $("log").scrollTop = $("log").scrollHeight;
}

async function speak(text) {
  if (S.status?.speech === "sarvam") {
    try { const wav = await api("/api/tts", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({text, lang: S.lang})});
          new Audio(URL.createObjectURL(wav)).play(); return; } catch (e) { /* fall back to the browser voice */ }
  }
  if (!window.speechSynthesis) return;
  speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(text); u.lang = BCP[S.lang];
  const v = speechSynthesis.getVoices().find(v => v.lang === BCP[S.lang]) || speechSynthesis.getVoices().find(v => v.lang.startsWith(S.lang));
  if (v) u.voice = v;
  speechSynthesis.speak(u);
}

function render(r) {
  if (r.lang && r.lang !== S.lang) { S.lang = r.lang; paint(); }
  if (r.text) add("bot", r.text, r.sources || []);
  if (r.casefile) caseFile(r.casefile);
}

function caseFile(cf) {
  $("case").hidden = false;
  $("caseTitle").textContent = cf.title; $("caseAuthority").textContent = cf.authority; $("caseNext").textContent = cf.next_action;
  $("caseFacts").replaceChildren(...cf.facts.map(f => { const li = document.createElement("li"); li.textContent = f.label + ": " + (f.value || "—"); if (!f.value) li.className = "missing"; return li; }));
  $("caseDocs").replaceChildren(...cf.documents.map(d => {
    const li = document.createElement("li"); const cb = document.createElement("input"); cb.type = "checkbox"; cb.checked = d.have === true;
    cb.onchange = async () => { S.docs[d.key] = cb.checked; render(await post("/api/documents", {id: S.id, have: {[d.key]: cb.checked}})); };
    const lab = document.createElement("label"); lab.append(cb, " " + d.label);
    if (d.required) { const r = document.createElement("span"); r.className = "req"; r.textContent = "(" + UI[S.lang].required + ")"; lab.append(r); }
    li.append(lab); return li; }));
  $("caseSteps").replaceChildren(...cf.steps.map(s => { const li = document.createElement("li"); li.textContent = s; return li; }));
  $("caseFindings").replaceChildren(...cf.findings.map(f => { const li = document.createElement("li"); li.textContent = f.text; return li; }));
  $("hFindings").hidden = !cf.findings.length;
  $("draftNote").textContent = cf.draft.kind + ". " + cf.draft.note; $("draft").value = cf.draft.body;
  $("caseSources").replaceChildren(...cf.sources.map(s => { const li = document.createElement("li"); const a = document.createElement("a");
    a.href = "#"; a.textContent = s.id + ": " + s.title; a.onclick = (e) => { e.preventDefault(); showSource(s.id); }; li.append(a); return li; }));
}

async function sendText(text) {
  text = text.trim(); if (!text) return;
  add("me", text); $("text").value = "";
  try { render(await post("/api/say", {id: S.id, text})); } catch (e) { await start(S.lang); }
}

$("composer").onsubmit = (e) => { e.preventDefault(); sendText($("text").value); };
$("file").onchange = async () => {
  const f = $("file").files[0]; if (!f) return;
  add("me", "📄 " + f.name); $("status").textContent = UI[S.lang].reading;
  const fd = new FormData(); fd.append("id", S.id); fd.append("file", f);
  try { render(await api("/api/slip", {method: "POST", body: fd})); } finally { $("status").textContent = ""; $("file").value = ""; }
};
document.querySelectorAll(".langs button").forEach(b => b.onclick = () => { S.lang = b.dataset.lang; paint(); start(S.lang); });
$("srcClose").onclick = () => $("srcDialog").close();
$("copy").onclick = async () => { await navigator.clipboard.writeText($("draft").value); $("status").textContent = UI[S.lang].copied; };
$("download").onclick = () => { const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([$("draft").value], {type: "text/plain"})); a.download = "kaam-setu-draft.txt"; a.click(); };

// Speech in: browser recognition, or recorded audio sent to the server when Sarvam is on.
let rec = null, mediaRec = null;
$("mic").onclick = async () => {
  if (S.status?.speech === "sarvam") return recordForServer();
  const R = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!R) { $("status").textContent = UI[S.lang].noMic; return; }
  if (rec) { rec.stop(); return; }
  rec = new R(); rec.lang = BCP[S.lang]; rec.interimResults = true;
  $("mic").classList.add("live"); $("status").textContent = UI[S.lang].listening;
  rec.onresult = (e) => { const r = e.results[e.results.length - 1]; $("text").value = r[0].transcript; if (r.isFinal) sendText(r[0].transcript); };
  rec.onend = () => { rec = null; $("mic").classList.remove("live"); $("status").textContent = ""; };
  rec.onerror = () => { $("status").textContent = UI[S.lang].noMic; };
  rec.start();
};
async function recordForServer() {
  if (mediaRec) { mediaRec.stop(); return; }
  const stream = await navigator.mediaDevices.getUserMedia({audio: true}); const chunks = [];
  mediaRec = new MediaRecorder(stream); mediaRec.ondataavailable = (e) => chunks.push(e.data);
  mediaRec.onstop = async () => {
    stream.getTracks().forEach(t => t.stop()); $("mic").classList.remove("live"); mediaRec = null;
    const fd = new FormData(); fd.append("file", new Blob(chunks), "speech.webm"); fd.append("lang", S.lang);
    const r = await api("/api/stt", {method: "POST", body: fd}); if (r.text) sendText(r.text);
  };
  mediaRec.start(); $("mic").classList.add("live"); $("status").textContent = UI[S.lang].listening;
}

async function start(lang) {
  if (S.id) fetch("/api/session/" + S.id, {method: "DELETE"});
  const r = await post("/api/session", {lang});
  S.id = r.id; S.lang = r.lang; $("log").replaceChildren(); $("case").hidden = true; paint(); add("bot", r.text);
}
(async () => { [S.status, S.pack] = await Promise.all([api("/api/status"), api("/api/pack")]); await start("mr"); })();
