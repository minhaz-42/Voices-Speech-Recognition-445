/* The demo website: page logic. Plays or records a clip, sends it to /api/analyse and draws the answer. */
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
  const known = (x) => x !== null && x !== undefined;
  const MAX_SECONDS = 8;
  const SURE = 0.5;   // below this, Whisper's language guess is shown as unclear (clips of a second are hard)
  const NOTES = {
    english: "English speech is transcribed and matched, exactly as in our experiments.",
    any: "Whisper names the language and translates it to English before matching (demo only).",
  };

  // small line icons (24 x 24, drawn with the current colour)
  const svg = (body) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${body}</svg>`;
  const ICONS = {
    person: svg('<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>'),
    music: svg('<path d="M9 18V6l10-2v12"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="16.5" cy="16" r="2.5"/>'),
    light: svg('<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.6 10.8c.6.5 1 1.2 1.1 2.2h5c.1-1 .5-1.7 1.1-2.2A6 6 0 0 0 12 3z"/>'),
    volume: svg('<path d="M4 9.5v5h3.5L12 18.5v-13L7.5 9.5z"/><path d="M15.5 9a4 4 0 0 1 0 6M18 6.5a7.5 7.5 0 0 1 0 11"/>'),
    heat: svg('<path d="M12 4a2 2 0 0 0-2 2v8.3a4 4 0 1 0 4 0V6a2 2 0 0 0-2-2z"/><path d="M12 11v6"/>'),
    language: svg('<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>'),
    found: svg('<path d="m5 12.5 4.5 4.5L19 7.5"/>'),
    check: svg('<circle cx="12" cy="12" r="9"/><path d="m7.8 12.4 2.8 2.8 5.6-6"/>'),
    other: svg('<circle cx="12" cy="12" r="9"/><path d="M8 10h8M8 14h8"/>'),
    wait: svg('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'),
  };
  const iconFor = (text) => {
    if (/light|lamp/.test(text)) return ICONS.light;
    if (/music/.test(text)) return ICONS.music;
    if (/volume|loud|quiet/.test(text)) return ICONS.volume;
    if (/heat|temperature/.test(text)) return ICONS.heat;
    if (/language/.test(text)) return ICONS.language;
    return ICONS.found;
  };

  const state = { mode: "english", meta: null, busy: false, log: [], audioUrl: null, recorder: null, player: null };

  // ------------------------------------------------------------ start-up
  async function loadMeta() {
    const meta = await (await fetch("/api/meta")).json();
    const first = state.meta === null;
    state.meta = meta;
    drawResults(meta);
    if (first) { drawCommands(meta.phrases); drawVoices(meta.samples || []); }
    if (!state.log.length && !state.busy) drawRecognisers(null);
    const course = meta.course || {};
    const bits = [course.code, course.section ? `section ${course.section}` : "", course.group ? `group ${course.group}` : ""].filter(Boolean);
    $("foot-course").textContent = bits.length ? ` (${bits.join(", ")})` : "";
    $("foot-team").textContent = (meta.team || []).join(" · ");
    if (meta.whisper.status === "loading") setTimeout(loadMeta, 2500);
    if (!state.recorder && !state.busy) {
      $("rec-sub").textContent = meta.whisper.status === "loading" ? "Whisper is still loading; the other models are ready."
        : "One command, up to 6 seconds.";
    }
  }

  function drawResults(meta) {
    const box = $("bars");
    const live = new Set([...(meta.models || []).map((m) => m.run), meta.whisper.status !== "off" ? "whisper_small" : ""]);
    const rows = (meta.results || []).filter((r) => known(r.unseen));
    box.replaceChildren();
    $("bars-empty").hidden = rows.length > 0;
    const stages = new Map();
    for (const r of rows) {
      if (r.stage) stages.set(r.stage, r.stage_name);
      const row = el("div", "bar-row");
      row.dataset.stage = r.stage;
      const name = el("div", "bar-name", r.name);
      if (live.has(r.run)) name.append(el("span", "tag", "answers on this page"));
      name.append(el("small", "", r.detail || r.stage_name));
      const track = el("div", "bar-track");
      const fill = el("div", "bar-fill");
      track.append(fill);
      row.append(name, track, el("div", "bar-value", pct(r.unseen, 1)));
      box.append(row);
      requestAnimationFrame(() => requestAnimationFrame(() => { fill.style.width = pct(r.unseen, 1); }));
    }
    const legend = $("legend");
    legend.replaceChildren();
    for (const [stage, name] of [...stages].sort((a, b) => a[0] - b[0])) {
      const item = el("span");
      item.dataset.stage = stage;
      item.append(el("i"), name);
      legend.append(item);
    }
    if (rows.length) box.append(el("p", "bars-note", "Guessing would be right 2.0% of the time (1 of 50 commands)."));
  }

  /** The cards of the recognisers: waiting (result === null) or with each one's answer. */
  function drawRecognisers(result, listening = false) {
    const meta = state.meta;
    const list = $("model-list");
    list.replaceChildren();
    const accuracy = (run) => {
      const found = (meta.results || []).find((r) => r.run === run);
      return found && known(found.unseen) ? found.unseen : null;
    };
    const entries = [];
    if (result) {
      if (result.whisper) entries.push({ ...result.whisper, lead: true });
      result.models.forEach((m, i) => entries.push({ ...m, lead: !result.whisper && i === 0 }));
    } else {
      if (meta.whisper.status !== "off") entries.push({ ...meta.whisper });
      entries.push(...(meta.models || []));
    }
    const guess = Boolean(result && result.verdict && result.verdict.guess);
    for (const m of entries) {
      const card = el("li", "model-card");
      card.dataset.stage = m.stage;
      card.dataset.run = m.run;
      const head = el("div", "mc-head");
      head.append(el("p", "mc-stage", m.stage_name), el("p", "mc-name", m.name));
      const body = el("div", "mc-body");
      const acc = el("p", "mc-acc");
      const value = known(m.unseen) ? m.unseen : accuracy(m.run);
      if (known(value)) acc.append(el("b", "", pct(value, 1)), "on new voices");
      const answer = el("p", "mc-answer");
      const mark = el("span", "mc-mark");
      const set = (icon, words, cls) => { mark.innerHTML = icon; mark.append(words); if (cls) { mark.classList.add(cls); card.classList.add(cls); } };
      if (!result) {
        const failed = m.status === "error", loading = m.status === "loading";
        answer.classList.add("is-waiting");
        answer.textContent = failed ? "could not be loaded" : loading ? "loading the model…" : listening ? "listening…" : "waiting for a voice";
        set(ICONS.wait, failed ? "not loaded" : loading ? "loading" : listening ? "listening" : "ready");
      } else {
        const best = m.top && m.top.length ? m.top[0] : null;
        answer.textContent = best ? best.text : "no answer";
        card.dataset.phrase = best ? best.phrase_id : "";
        if (m.lead) set(ICONS.check, guess ? "its closest match" : "decides the answer", guess ? "" : "is-lead");
        else if (m.agrees) set(ICONS.check, "same answer", "is-agree");
        else set(ICONS.other, "another answer");
      }
      const foot = el("div", "mc-foot");
      foot.append(mark);
      body.append(el("p", "mc-plain", m.plain || m.detail), acc, el("p", "mc-answer-label", result ? "Its answer" : "Status"), answer, foot);
      card.append(head, body);
      list.append(card);
    }
    $("models-note").textContent = entries.length
      ? "The percentage is how often each one was right on speakers it never heard in training (see Results below)." : "";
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

  // ------------------------------------------------------------ the recorded voices
  const titleOf = (sample) => (sample.mode === "any" && sample.language ? `${sample.language} voice`
    : sample.file.replace(/\.[^.]+$/, "").split(" - ")[0]);
  const whoOf = (sample) => (sample.mode === "any" ? "real speaker" : sample.voice || sample.language || "");
  const sure99 = (x) => `${Math.min(99, Math.round(100 * x))}%`;   // never "100% sure"

  function drawVoices(samples) {
    const grid = $("sample-grid");
    grid.replaceChildren();
    $("samples").hidden = samples.length === 0;
    $("own-label").textContent = samples.length ? "Or use your own voice" : "Use your own voice";
    if (!samples.length) return;
    const real = samples.some((s) => s.licence);
    $("samples-label").textContent = real ? "Real voices · press one to hear it" : "Test voices · press one to hear it";
    for (const sample of samples) {
      const card = el("button", "sample");
      card.type = "button";
      card.dataset.file = sample.file;
      card.dataset.name = sample.name || "";
      card.dataset.mode = sample.mode === "any" ? "any" : "english";
      const avatar = el("span", "avatar");
      avatar.innerHTML = sample.mode === "any" ? ICONS.language : ICONS.person;
      const text = el("span");
      text.append(el("span", "sample-name", titleOf(sample)),
        el("span", "sample-who", sample.meaning ? `= ${sample.meaning}` : whoOf(sample)));
      if (sample.spoken) text.append(el("span", "sample-said", `“${sample.spoken}”`));
      card.append(avatar, text);
      card.addEventListener("click", () => playSample(sample, card));
      grid.append(card);
    }
    const byLicence = new Map();   // licence -> the sources under it
    for (const s of samples.filter((x) => x.licence)) {
      if (!byLicence.has(s.licence)) byLicence.set(s.licence, new Set());
      byLicence.get(s.licence).add(s.source || "see the clip list");
    }
    const sources = [...byLicence].map(([licence, names]) => `${[...names].join(", ")} (${licence})`);
    $("samples-credit").textContent = real
      ? `Real people, not our team and not our training data. Sources: ${sources.join("; ")}.`
      : "Computer voices (text to speech), not recordings of people.";
  }

  /** Play a recorded voice aloud and analyse it; the answer appears when the voice has finished. */
  async function playSample(sample, card) {
    if (state.busy || state.recorder) return;
    let blob;
    try {
      const response = await fetch(`/samples/${encodeURIComponent(sample.file)}`, { cache: "no-store" });
      if (!response.ok) throw new Error(String(response.status));
      blob = await response.blob();
    } catch (err) {
      showError("This voice could not be loaded from the demo server.");
      return;
    }
    setMode(sample.mode === "any" ? "any" : "english");
    document.querySelectorAll(".sample.is-playing").forEach((c) => c.classList.remove("is-playing"));
    card.classList.add("is-playing");
    await submit(blob, titleOf(sample), { sample });
    card.classList.remove("is-playing");
  }

  /** Play a clip; resolves when it has finished (or after its length, if the browser stays silent). */
  function playAloud(url, video) {
    return new Promise((resolve) => {
      stopPlayer();
      const player = video || new Audio();
      state.player = player;
      let done = false, timer = 0;
      const finish = () => { if (!done) { done = true; clearTimeout(timer); resolve(); } };
      player.onended = finish;
      player.onerror = finish;
      player.onloadedmetadata = () => {
        clearTimeout(timer);
        const seconds = Number.isFinite(player.duration) ? player.duration : 4;
        timer = setTimeout(finish, 1000 * seconds + 500);
      };
      timer = setTimeout(finish, 9000);
      player.src = url;
      const started = player.play();
      if (started && started.catch) started.catch(() => { /* autoplay refused: the timer still ends the wait */ });
    });
  }

  function stopPlayer() {
    if (state.player) { try { state.player.pause(); } catch (err) { /* nothing is playing */ } }
    state.player = null;
  }

  // ------------------------------------------------------------ language mode
  function setMode(mode) {
    state.mode = mode;
    document.querySelectorAll(".segment button").forEach((b) => {
      const on = b.dataset.mode === mode;
      b.classList.toggle("is-on", on);
      b.setAttribute("aria-checked", String(on));
    });
    $("mode-note").textContent = NOTES[mode];
  }
  document.querySelectorAll(".segment button").forEach((button) => {
    button.addEventListener("click", () => setMode(button.dataset.mode));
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
      g.fillStyle = levels[i] > 0.02 ? "#1167d6" : "#cbd3e3";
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
    stopPlayer();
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
      $("rec-sub").textContent = "One command, up to 6 seconds.";
      state.recorder = null;
      const blob = new Blob(chunks, { type: recorder.mimeType });
      await submit(blob, "Your recording", { fromMicrophone: true });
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

  $("play").addEventListener("click", () => { if (state.audioUrl && !state.busy) playAloud(state.audioUrl); });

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
   * Analyse a clip. A file (uploaded or a recorded voice) is sent exactly as it is, so the models
   * receive the same samples as `python app.py --check-list`; only a microphone recording
   * (WebM/Opus in most browsers) is converted to WAV here first, and so is a file the server
   * cannot decode. A recorded voice is also played aloud, and its answer waits for the end of it.
   */
  async function submit(blob, name, options = {}) {
    if (state.busy) return;
    const { fromMicrophone = false, sample = null } = options;
    state.busy = true;
    recButton.disabled = true;
    document.querySelectorAll(".sample").forEach((c) => { c.disabled = true; });
    const video = $("now-video");
    const isVideo = /^video\//.test(blob.type || "") && Boolean(sample);
    video.hidden = !isVideo;
    $("play").hidden = true;
    $("busy-label").textContent = sample ? "Now speaking" : "Listening";
    $("now-name").textContent = name;
    $("now-sub").textContent = sample ? [whoOf(sample), "the three recognisers are listening"].filter(Boolean).join(" · ")
      : state.mode === "any" ? "Naming the language, translating to English and asking each recogniser."
      : "Pre-processing the clip and asking each recogniser.";
    setState("busy");
    drawRecognisers(null, true);

    try {
      let body = fromMicrophone ? (await toWav(blob)) || blob : blob;
      if (state.audioUrl) URL.revokeObjectURL(state.audioUrl);
      state.audioUrl = URL.createObjectURL(body);
      const voice = sample ? playAloud(state.audioUrl, isVideo ? video : null) : Promise.resolve();
      let result = await post(body);
      if (!result.ok && !fromMicrophone && /not audio/.test(result.message || "")) {
        const wav = await toWav(blob);  // e.g. M4A on a computer without ffmpeg: let the browser decode it
        if (wav) { body = wav; result = await post(body); }
      }
      await voice;
      if (!result.ok) { showError(result.message || "The clip could not be analysed."); drawRecognisers(null); return; }
      render(result, name, sample);
    } catch (err) {
      showError("The demo server did not answer. Is python app.py still running?");
    } finally {
      state.busy = false;
      recButton.disabled = false;
      document.querySelectorAll(".sample").forEach((c) => { c.disabled = false; });
    }
  }

  function render(result, name, sample) {
    const verdict = result.verdict, whisper = result.whisper;
    if (!verdict) {
      showError("No model is loaded. Start the demo with --model <saved model>, or without --no-whisper.");
      return;
    }
    // the answer is always one of the 50 commands; a weak match is called the closest command
    const phrase = $("phrase");
    phrase.className = "phrase" + (verdict.text.length > 22 ? " is-long" : "");
    phrase.textContent = verdict.text;
    $("verdict-label").textContent = verdict.guess ? "Closest command" : "Command detected";
    $("phrase-icon").innerHTML = iconFor(verdict.text);
    phrase.style.animation = "none"; void phrase.offsetWidth; phrase.style.animation = "";

    const chips = $("verdict-chips");
    chips.replaceChildren();
    const spoken = whisper && whisper.spoken_language_name ? whisper.spoken_language_name : "";
    const sure = whisper && known(whisper.spoken_probability) ? whisper.spoken_probability : null;
    const clear = Boolean(spoken) && (sure === null || sure >= SURE);
    if (spoken) {   // the language Whisper hears, with how sure it is
      const chip = el("span", "chip is-lang");
      chip.dataset.language = clear ? spoken : "unclear";
      chip.innerHTML = ICONS.language;
      if (clear) chip.append(el("b", "", spoken), el("small", "", sure === null ? "" : `${sure99(sure)} sure`));
      else chip.append(el("b", "", "Language unclear"), el("small", "", "short clip"));
      chip.title = `The language Whisper hears in this clip${clear ? "" : ` (its best guess: ${spoken}, ${pct(sure)})`}`;
      chips.append(chip);
    }
    const match = el("span", "chip" + (verdict.guess ? "" : " is-ok"));
    match.innerHTML = verdict.guess ? ICONS.other : ICONS.check;
    match.append(verdict.source === "whisper_small" ? `${pct(verdict.score)} word match` : `${pct(verdict.score)} confidence`);
    chips.append(match);

    const heard = $("heard");
    heard.replaceChildren();
    if (whisper) {
      const said = el("span", "said", `“${whisper.transcript}”`);
      if (result.translate) heard.append("Whisper heard ", el("b", "", whisper.language_name || "another language"), " and translated it: ", said);
      else {
        heard.append("Whisper wrote down: ", said);
        if (!sample && clear && spoken !== "English") {
          heard.append(el("span", "tip", `This sounds like ${spoken}: choose “Any language” to have it translated first.`));
        }
      }
    } else {
      heard.textContent = "Whisper is not loaded; the answer is the first model's best command.";
    }

    drawRecognisers(result);
    setState("done");
    $("play").hidden = false;
    $("clip-name").textContent = `Play ${name} again`;

    // the signal panels
    document.querySelector(".signal").classList.add("has-clip");
    $("signal-facts").textContent = `This clip: ${result.clip.input_s} s recorded, ` +
      `${result.clip.speech_s} s of speech after trimming, peak ${result.clip.peak_dbfs} dBFS.`;
    drawWaveform($("cv-wave"), result.signal.waveform);
    drawHeat($("cv-mel"), result.signal.logmel, [[4, 10, 61], [15, 27, 134], [17, 103, 214], [79, 179, 255], [190, 230, 255], [255, 255, 255]]);
    drawHeat($("cv-mfcc"), result.signal.mfcc, [[79, 179, 255], [8, 16, 107], [255, 255, 255]]);

    // the command list
    document.querySelectorAll(".group li.is-hit").forEach((li) => li.classList.remove("is-hit"));
    const hit = document.querySelector(`.group li[data-id="${verdict.phrase_id}"]`);
    if (hit) hit.classList.add("is-hit");

    // the session log
    state.log.push({
      name, who: sample ? whoOf(sample) : "", said: sample ? sample.spoken || "" : "", meaning: sample ? sample.meaning || "" : "",
      language: clear ? spoken : spoken ? "unclear" : "", sure: clear ? sure : null,
      transcript: whisper ? whisper.transcript : "", verdict,
      agreeing: result.models.filter((m) => m.agrees).length, models: result.models.length,
    });
    drawLog();
  }

  function drawLog() {
    $("log").hidden = state.log.length === 0;
    const body = $("log-body");
    body.replaceChildren();
    state.log.forEach((entry, index) => {
      const tr = el("tr", index === state.log.length - 1 ? "is-new" : "");
      const voice = el("td");
      voice.append(el("span", "who", entry.name));
      if (entry.who) voice.append(el("span", "who-sub", entry.who));
      const said = el("td");
      if (entry.said) {
        said.append(el("span", "said", `“${entry.said}”`));
        if (entry.meaning) said.append(el("span", "who-sub", `= ${entry.meaning}`));
      } else said.textContent = "–";
      const language = el("td");
      if (entry.language) {
        language.append(el("span", "lang-tag", entry.language === "unclear" ? "Unclear" : entry.language));
        if (entry.sure !== null) language.append(el("span", "who-sub", `${sure99(entry.sure)} sure`));
      } else language.textContent = "–";
      const transcript = el("td");
      if (entry.transcript) transcript.append(el("span", "said", `“${entry.transcript}”`));
      const got = el("td");
      const answer = el("span", "got", entry.verdict.text);
      answer.append(el("small", "", entry.verdict.phrase_id));
      got.append(answer);
      tr.append(el("td", "num", String(index + 1)), voice, said, language, transcript, got,
        el("td", "num", entry.models ? `${entry.agreeing} of ${entry.models}` : ""));
      body.append(tr);
    });
    const voices = state.log.length;
    const languages = new Set(state.log.map((e) => e.language).filter((l) => l && l !== "unclear")).size;
    $("log-summary").textContent = `${voices} clip${voices === 1 ? "" : "s"} so far` +
      (languages > 1 ? `, in ${languages} languages` : "") + ". Each row is what the site heard and answered.";
  }

  // ------------------------------------------------------------ drawing
  function drawWaveform(canvas, pairs) {
    const g = canvas.getContext("2d");
    const { width, height } = canvas;
    g.clearRect(0, 0, width, height);
    g.fillStyle = "#040a3d"; g.fillRect(0, 0, width, height);
    g.fillStyle = "#1c2ca3"; g.fillRect(0, height / 2, width, 1);
    const step = width / pairs.length, mid = height / 2, scale = height / 2 - 6;
    g.fillStyle = "#4fb3ff";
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
