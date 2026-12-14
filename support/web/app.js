/* Earshot: page logic. Records or reads a clip, sends it to /api/analyse as WAV and draws the answer. */
(() => {
  "use strict";

  const $ = (id) => document.getElementById(id);
  const el = (tag, cls, text) => {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined) node.textContent = text;
    return node;
  };
  const pct = (x, digits = 0) => `${(100 * x).toFixed(digits)}%`;
  const MAX_SECONDS = 8;
  const NOTES = {
    english: "English speech is transcribed and matched, exactly as in our experiments.",
    any: "Whisper detects the language and translates the speech to English before matching. Demo only: " +
         "the other models were trained on English commands.",
  };

  const state = { mode: "english", meta: null, busy: false, log: [], audioUrl: null, recorder: null };

  // ------------------------------------------------------------ start-up
  async function loadMeta() {
    const meta = await (await fetch("/api/meta")).json();
    state.meta = meta;
    drawResults(meta);
    drawCommands(meta.phrases);
    drawReady(meta);
    const course = meta.course || {};
    const bits = [course.code, course.section ? `section ${course.section}` : "", course.group ? `group ${course.group}` : ""].filter(Boolean);
    $("foot-course").textContent = bits.length ? ` (${bits.join(", ")})` : "";
    $("foot-team").textContent = (meta.team || []).join(" · ");
    if (meta.whisper.status === "loading") setTimeout(loadMeta, 2500);
    const waiting = meta.whisper.status === "loading";
    $("rec-sub").textContent = waiting ? "Whisper is still loading; the other models are ready." : "One command, up to 6 seconds.";
  }

  function drawResults(meta) {
    const box = $("bars");
    const live = new Set([...(meta.models || []).map((m) => m.run), meta.whisper.status !== "off" ? "whisper_small" : ""]);
    const rows = (meta.results || []).filter((r) => r.unseen !== null && r.unseen !== undefined);
    box.replaceChildren();
    $("bars-empty").hidden = rows.length > 0;
    for (const r of rows) {
      const row = el("div", "bar-row" + (live.has(r.run) ? " is-live" : ""));
      const name = el("div", "bar-name", r.name);
      if (live.has(r.run)) name.append(el("span", "tag", "in this demo"));
      name.append(el("small", "", r.detail || r.stage_name));
      const track = el("div", "bar-track");
      const fill = el("div", "bar-fill");
      track.append(fill);
      row.append(name, track, el("div", "bar-value", pct(r.unseen, 1)));
      box.append(row);
      requestAnimationFrame(() => requestAnimationFrame(() => { fill.style.width = pct(r.unseen, 1); }));
    }
    if (rows.length) box.append(el("p", "bars-note", "Chance level for 50 commands is 2.0%. Coloured bars are the models answering on this page."));
  }

  /** The idle panel lists the recognisers that will answer. */
  function drawReady(meta) {
    const list = $("ready-list");
    list.replaceChildren();
    const entries = [];
    if (meta.whisper.status !== "off") entries.push({ ...meta.whisper, loading: meta.whisper.status === "loading", failed: meta.whisper.status === "error" });
    entries.push(...(meta.models || []));
    for (const m of entries) {
      const li = el("li");
      const title = el("div", "m-name", m.name);
      title.append(el("span", "m-detail", m.detail));
      const accuracy = el("div", "ready-acc");
      if (m.unseen !== null && m.unseen !== undefined) {
        accuracy.append(el("b", "", pct(m.unseen, 1)), el("span", "", "on unseen speakers"));
      }
      li.append(title, accuracy, el("span", `m-mark ${m.loading || m.failed ? "is-differ" : "is-agree"}`, m.failed ? "not loaded" : m.loading ? "loading" : "ready"));
      list.append(li);
    }
    $("ready").hidden = entries.length === 0;
  }

  function drawCommands(phrases) {
    const groups = new Map();
    for (const p of phrases) {
      const key = p.category || "commands";
      if (!groups.has(key)) groups.set(key, []);
      groups.get(key).push(p);
    }
    const box = $("groups");
    box.replaceChildren();
    for (const [name, items] of groups) {
      const group = el("div", "group");
      group.append(el("h3", "", `${name} · ${items.length}`));
      const list = el("ol");
      for (const p of items) {
        const li = el("li");
        li.dataset.id = p.phrase_id;
        li.append(el("code", "", p.phrase_id), el("span", "", p.text));
        list.append(li);
      }
      group.append(list);
      box.append(group);
    }
  }

  // ------------------------------------------------------------ language mode
  document.querySelectorAll(".segment button").forEach((button) => {
    button.addEventListener("click", () => {
      state.mode = button.dataset.mode;
      document.querySelectorAll(".segment button").forEach((b) => {
        const on = b === button;
        b.classList.toggle("is-on", on);
        b.setAttribute("aria-checked", String(on));
      });
      $("mode-note").textContent = NOTES[state.mode];
    });
  });

  // ------------------------------------------------------------ audio helpers
  function mixToMono(buffer) {
    const out = new Float32Array(buffer.length);
    for (let c = 0; c < buffer.numberOfChannels; c++) {
      const data = buffer.getChannelData(c);
      for (let i = 0; i < data.length; i++) out[i] += data[i] / buffer.numberOfChannels;
    }
    return out;
  }

  function encodeWav(samples, rate) {
    const view = new DataView(new ArrayBuffer(44 + samples.length * 2));
    const text = (offset, s) => { for (let i = 0; i < s.length; i++) view.setUint8(offset + i, s.charCodeAt(i)); };
    text(0, "RIFF"); view.setUint32(4, 36 + samples.length * 2, true); text(8, "WAVEfmt ");
    view.setUint32(16, 16, true); view.setUint16(20, 1, true); view.setUint16(22, 1, true);
    view.setUint32(24, rate, true); view.setUint32(28, rate * 2, true); view.setUint16(32, 2, true); view.setUint16(34, 16, true);
    text(36, "data"); view.setUint32(40, samples.length * 2, true);
    for (let i = 0; i < samples.length; i++) {
      const s = Math.max(-1, Math.min(1, samples[i]));
      view.setInt16(44 + i * 2, s < 0 ? s * 0x8000 : s * 0x7fff, true);
    }
    return new Blob([view], { type: "audio/wav" });
  }

  /** Any audio the browser can decode -> a mono 16-bit WAV blob; null when it cannot be decoded here. */
  async function toWav(blob) {
    const Ctx = window.AudioContext || window.webkitAudioContext;
    if (!Ctx) return null;
    const ctx = new Ctx();
    try {
      const buffer = await ctx.decodeAudioData(await blob.arrayBuffer());
      return encodeWav(mixToMono(buffer), buffer.sampleRate);
    } catch (err) {
      return null;
    } finally {
      ctx.close();
    }
  }

  // ------------------------------------------------------------ recording
  const recButton = $("rec");
  const meter = $("meter");

  function drawMeter(levels) {
    const g = meter.getContext("2d");
    const { width, height } = meter;
    g.clearRect(0, 0, width, height);
    const n = levels.length, step = width / n;
    for (let i = 0; i < n; i++) {
      const h = Math.max(2, levels[i] * height);
      g.fillStyle = levels[i] > 0.02 ? "#e4472b" : "#ddd6c6";
      g.fillRect(i * step, (height - h) / 2, Math.max(1, step - 2), h);
    }
  }
  drawMeter(new Array(44).fill(0));

  async function startRecording() {
    let stream;
    try {
      stream = await navigator.mediaDevices.getUserMedia({ audio: { channelCount: 1, echoCancellation: false, noiseSuppression: false } });
    } catch (err) {
      showError("The microphone is not available. Allow microphone access for this page, or upload a clip instead.");
      return;
    }
    const Ctx = window.AudioContext || window.webkitAudioContext;
    const ctx = new Ctx();
    const analyser = ctx.createAnalyser();
    analyser.fftSize = 1024;
    ctx.createMediaStreamSource(stream).connect(analyser);
    const chunks = [];
    const recorder = new MediaRecorder(stream);
    const levels = new Array(44).fill(0);
    const started = performance.now();
    let frame = 0;

    const tick = () => {
      const data = new Float32Array(analyser.fftSize);
      analyser.getFloatTimeDomainData(data);
      let peak = 0;
      for (const v of data) peak = Math.max(peak, Math.abs(v));
      levels.push(Math.min(1, peak * 1.6));
      levels.shift();
      drawMeter(levels);
      const seconds = (performance.now() - started) / 1000;
      $("rec-title").textContent = `Recording ${seconds.toFixed(1)} s`;
      if (seconds >= MAX_SECONDS) stopRecording();
      else frame = requestAnimationFrame(tick);
    };

    recorder.ondataavailable = (event) => { if (event.data.size) chunks.push(event.data); };
    recorder.onstop = async () => {
      cancelAnimationFrame(frame);
      stream.getTracks().forEach((track) => track.stop());
      ctx.close();
      recButton.classList.remove("is-recording");
      recButton.setAttribute("aria-label", "Start recording");
      $("rec-title").textContent = "Press and speak";
      state.recorder = null;
      const blob = new Blob(chunks, { type: recorder.mimeType });
      await submit(blob, `Microphone ${new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" })}`, true);
    };
    state.recorder = recorder;
    recorder.start();
    recButton.classList.add("is-recording");
    recButton.setAttribute("aria-label", "Stop recording");
    $("rec-sub").textContent = "Press again to stop.";
    tick();
  }

  function stopRecording() {
    if (state.recorder && state.recorder.state !== "inactive") state.recorder.stop();
  }

  recButton.addEventListener("click", () => {
    if (state.busy) return;
    if (state.recorder) stopRecording(); else startRecording();
  });

  // ------------------------------------------------------------ upload
  const drop = $("drop");
  $("file").addEventListener("change", (event) => {
    const file = event.target.files[0];
    if (file) submit(file, file.name.replace(/\.[^.]+$/, ""));
    event.target.value = "";
  });
  ["dragenter", "dragover"].forEach((type) => drop.addEventListener(type, (event) => { event.preventDefault(); drop.classList.add("is-over"); }));
  ["dragleave", "drop"].forEach((type) => drop.addEventListener(type, (event) => { event.preventDefault(); drop.classList.remove("is-over"); }));
  drop.addEventListener("drop", (event) => {
    const file = event.dataTransfer.files[0];
    if (file) submit(file, file.name.replace(/\.[^.]+$/, ""));
  });

  $("play").addEventListener("click", () => { if (state.audioUrl) new Audio(state.audioUrl).play(); });

  // ------------------------------------------------------------ analyse
  function setState(name) { $("verdict").dataset.state = name; }
  function showError(message) { $("error-text").textContent = message; setState("error"); }

  async function post(body) {
    const response = await fetch(`/api/analyse?translate=${state.mode === "any" ? 1 : 0}`, {
      method: "POST", headers: { "Content-Type": "application/octet-stream" }, body,
    });
    return response.json();
  }

  /**
   * Analyse a clip. An uploaded file is sent exactly as it is, so the models receive the same
   * samples as `python app.py --check`; only a microphone recording (WebM/Opus in most browsers)
   * is converted to WAV here first, and so is a file the server cannot decode.
   */
  async function submit(blob, name, fromMicrophone = false) {
    if (state.busy) return;
    state.busy = true;
    recButton.disabled = true;
    setState("busy");
    $("busy-text").textContent = state.mode === "any"
      ? "Detecting the language, translating to English and asking each model."
      : "Pre-processing the clip and asking each model.";
    try {
      let body = fromMicrophone ? (await toWav(blob)) || blob : blob;
      let result = await post(body);
      if (!result.ok && !fromMicrophone && /not audio/.test(result.message || "")) {
        const wav = await toWav(blob);  // e.g. M4A on a computer without ffmpeg: let the browser decode it
        if (wav) { body = wav; result = await post(body); }
      }
      if (state.audioUrl) URL.revokeObjectURL(state.audioUrl);
      state.audioUrl = URL.createObjectURL(body);
      if (!result.ok) { showError(result.message || "The clip could not be analysed."); return; }
      render(result, name);
    } catch (err) {
      showError("The demo server did not answer. Is python app.py still running?");
    } finally {
      state.busy = false;
      recButton.disabled = false;
      $("rec-sub").textContent = "One command, up to 6 seconds.";
    }
  }

  function modelRow(name, detail, accuracy, top, mark, markClass) {
    const li = el("li");
    const title = el("div", "m-name", name);
    title.append(el("span", "m-detail", detail));
    if (accuracy) title.append(el("span", "m-detail", accuracy));
    const answer = el("div", "m-answer");
    if (top && top.length) {
      answer.textContent = top[0].text;
      answer.append(el("small", "", top[0].phrase_id));
    } else {
      answer.textContent = "no answer";
    }
    const bar = el("div", "m-bar");
    const track = el("i"), fill = el("b");
    const score = top && top.length ? top[0].score : 0;
    track.append(fill);
    bar.append(track, el("span", "", pct(score)));
    li.append(title, answer, bar, el("span", `m-mark ${markClass}`, mark));
    requestAnimationFrame(() => requestAnimationFrame(() => { fill.style.width = pct(score); }));
    return li;
  }

  function render(result, name) {
    const verdict = result.verdict, whisper = result.whisper;
    const phrase = $("phrase");
    const chips = $("verdict-chips");
    chips.replaceChildren();
    phrase.className = "phrase";

    if (!verdict) {
      showError("No model is loaded. Start the demo with --model <saved model>, or without --no-whisper.");
      return;
    }
    if (verdict.rejected) {
      $("verdict-label").textContent = "No command detected";
      phrase.textContent = "Not one of the 50 commands";
      phrase.classList.add("is-rejected");
      chips.append(el("span", "chip", `closest: ${verdict.text}`));
    } else {
      $("verdict-label").textContent = "Detected command";
      phrase.textContent = verdict.text;
      if (verdict.text.length > 30) phrase.classList.add("is-long");
      chips.append(el("span", "chip is-signal", verdict.phrase_id));
      if (verdict.category) chips.append(el("span", "chip", verdict.category));
      chips.append(el("span", "chip is-moss", verdict.source === "whisper_small" ? `${pct(verdict.score)} word match` : `${pct(verdict.score)} confidence`));
    }
    // restart the entrance animation of the phrase
    phrase.style.animation = "none"; void phrase.offsetWidth; phrase.style.animation = "";

    const heard = $("heard");
    heard.replaceChildren();
    if (whisper) {
      const said = el("span", "said", `“${whisper.transcript}”`);
      if (result.translate) {
        heard.append("Whisper's language guess: ", el("b", "", whisper.language_name || "unknown"), " · its English translation: ", said);
      } else {
        heard.append("Whisper transcript: ", said);
      }
    } else {
      heard.textContent = "Whisper is not loaded; the answer is the first model's best command.";
    }

    const list = $("model-list");
    list.replaceChildren();
    const unseen = (run) => {
      const found = (state.meta.results || []).find((r) => r.run === run);
      return found && found.unseen !== null && found.unseen !== undefined ? `${pct(found.unseen, 1)} on unseen speakers` : "";
    };
    if (whisper) {
      list.append(modelRow(whisper.name, whisper.detail, unseen("whisper_small"), whisper.top, "headline", "is-lead"));
    }
    let agreeing = 0;
    for (const m of result.models) {
      if (m.agrees) agreeing += 1;
      const lead = !whisper && m === result.models[0];
      list.append(modelRow(m.name, m.detail, unseen(m.run), m.top,
        lead ? "headline" : m.agrees ? "agrees" : "differs", lead ? "is-lead" : m.agrees ? "is-agree" : "is-differ"));
    }
    setState("done");

    // the clip line under the recorder
    $("clip").hidden = false;
    $("clip-name").textContent = name;
    $("clip-facts").textContent = `16 kHz mono · ${result.clip.speech_s} s of speech`;

    // the signal panels
    document.querySelector(".signal").classList.add("has-clip");
    $("signal-facts").textContent = `This clip: ${result.clip.input_s} s recorded, ` +
      `${result.clip.speech_s} s of speech after trimming, peak ${result.clip.peak_dbfs} dBFS.`;
    drawWaveform($("cv-wave"), result.signal.waveform);
    drawHeat($("cv-mel"), result.signal.logmel, [[251, 247, 238], [243, 201, 168], [228, 71, 43], [122, 29, 18], [27, 20, 18]]);
    drawHeat($("cv-mfcc"), result.signal.mfcc, [[26, 62, 46], [143, 190, 164], [251, 247, 238], [240, 178, 140], [169, 46, 23]]);

    // the command list
    document.querySelectorAll(".group li.is-hit").forEach((li) => li.classList.remove("is-hit"));
    if (!verdict.rejected) {
      const hit = document.querySelector(`.group li[data-id="${verdict.phrase_id}"]`);
      if (hit) hit.classList.add("is-hit");
    }

    // the session log
    state.log.push({
      name, language: whisper ? (result.translate ? (whisper.language_name || "unknown") : "English") : "",
      transcript: whisper ? whisper.transcript : "", verdict, agreeing, models: result.models.length,
    });
    drawLog();
  }

  function drawLog() {
    $("log").hidden = state.log.length === 0;
    const body = $("log-body");
    body.replaceChildren();
    state.log.forEach((entry, index) => {
      const tr = el("tr", index === state.log.length - 1 ? "is-new" : "");
      const transcript = el("td");
      if (entry.transcript) transcript.append(el("span", "said", `“${entry.transcript}”`));
      const got = el("td");
      const answer = el("span", "got", entry.verdict.rejected ? "not one of the 50" : entry.verdict.text);
      if (!entry.verdict.rejected) answer.append(el("small", "", entry.verdict.phrase_id));
      got.append(answer);
      tr.append(el("td", "num", String(index + 1)), el("td", "", entry.name), el("td", "", entry.language), transcript, got,
        el("td", "num", entry.models ? `${entry.agreeing} of ${entry.models}` : ""));
      body.append(tr);
    });
    const voices = state.log.length;
    const languages = new Set(state.log.map((e) => e.language).filter(Boolean)).size;
    const found = state.log.filter((e) => !e.verdict.rejected).length;
    $("log-summary").textContent = `${voices} clip${voices === 1 ? "" : "s"} so far` +
      (languages ? `, ${languages} language${languages === 1 ? "" : "s"}` : "") + `; a command was detected in ${found}.`;
  }

  // ------------------------------------------------------------ drawing
  function drawWaveform(canvas, pairs) {
    const g = canvas.getContext("2d");
    const { width, height } = canvas;
    g.clearRect(0, 0, width, height);
    g.fillStyle = "#fbf7ee"; g.fillRect(0, 0, width, height);
    g.fillStyle = "#ddd6c6"; g.fillRect(0, height / 2, width, 1);
    const step = width / pairs.length, mid = height / 2, scale = height / 2 - 6;
    g.fillStyle = "#17191c";
    pairs.forEach(([low, high], i) => {
      const top = mid - high * scale, bottom = mid - low * scale;
      g.fillRect(i * step, top, Math.max(1, step - 1), Math.max(1.5, bottom - top));
    });
  }

  function colourAt(stops, t) {
    const x = Math.max(0, Math.min(1, t)) * (stops.length - 1);
    const i = Math.min(stops.length - 2, Math.floor(x)), f = x - i;
    return stops[i].map((c, k) => Math.round(c + (stops[i + 1][k] - c) * f));
  }

  function drawHeat(canvas, rows, stops) {
    const bands = rows.length, frames = rows[0].length;
    const small = document.createElement("canvas");
    small.width = frames; small.height = bands;
    const sg = small.getContext("2d");
    const image = sg.createImageData(frames, bands);
    for (let b = 0; b < bands; b++) {
      for (let t = 0; t < frames; t++) {
        const [r, gr, bl] = colourAt(stops, rows[b][t] / 255);
        const at = ((bands - 1 - b) * frames + t) * 4;  // low band at the bottom
        image.data[at] = r; image.data[at + 1] = gr; image.data[at + 2] = bl; image.data[at + 3] = 255;
      }
    }
    sg.putImageData(image, 0, 0);
    const g = canvas.getContext("2d");
    g.imageSmoothingEnabled = false;
    g.clearRect(0, 0, canvas.width, canvas.height);
    g.drawImage(small, 0, 0, canvas.width, canvas.height);
  }

  loadMeta().catch(() => showError("The demo server did not answer. Is python app.py still running?"));
})();
