(function () {
  "use strict";

  const ACTION_META = {
    open_book_a_tour: { linkKey: "book_a_tour", label: "Book a Tour" },
    open_contact: { linkKey: "contact", label: "Contact us" },
    open_request_quote: { linkKey: "request_quote", label: "Request a Quote" },
    open_sign_up: { linkKey: "sign_up", label: "Sign up" },
    open_sign_in: { linkKey: "sign_in", label: "Sign in" },
    open_support: { linkKey: "support", label: "Support" },
    open_memberships: { linkKey: "memberships", label: "Memberships" },
    open_spaces: { linkKey: "spaces", label: "Spaces" },
    open_community: { linkKey: "community", label: "Community" },
    open_careers: { linkKey: "careers", label: "Careers" },
    open_faq: { linkKey: "faq", label: "FAQ" }
  };

  const DEFAULT_CONFIG = {
    assistant_name: "BW Assistant",
    greeting: "Hi, I'm BW Assistant. Ask me about spaces, day passes, tours or anything at Binary Works.",
    button_label: "",
    primary_color: "#000000",
    primary_text_color: "#ffffff",
    accent_color: "#000000",
    background_color: "#ffffff",
    font_family: "\"DM Sans\", \"Plus Jakarta Sans\", system-ui, -apple-system, BlinkMacSystemFont, \"Segoe UI\", sans-serif",
    position: "bottom-right",
    quick_suggestions: ["Book a tour", "Day pass price", "I'm a student", "Meeting rooms"],
    support_email: "support@b-w.ai",
    links: {},
    logo: null
  };

  const CHAT_BUBBLE_SVG =
    '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">' +
    '<path d="M4 5.5A1.5 1.5 0 0 1 5.5 4h13A1.5 1.5 0 0 1 20 5.5v9a1.5 1.5 0 0 1-1.5 1.5H9.2L5.5 19.5V16H5.5A1.5 1.5 0 0 1 4 14.5v-9z"/>' +
    "</svg>";

  const MIC_SVG =
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
    '<path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3z"></path>' +
    '<path d="M19 10v2a7 7 0 0 1-14 0v-2"></path>' +
    '<line x1="12" y1="19" x2="12" y2="22"></line>' +
    '<line x1="8" y1="22" x2="16" y2="22"></line>' +
    "</svg>";

  const SPEAKER_ON_SVG =
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
    '<polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon>' +
    '<path d="M15.54 8.46a5 5 0 0 1 0 7.07"></path>' +
    '<path d="M19.07 4.93a10 10 0 0 1 0 14.14"></path>' +
    "</svg>";

  const SPEAKER_OFF_SVG =
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
    '<polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon>' +
    '<line x1="23" y1="9" x2="17" y2="15"></line>' +
    '<line x1="17" y1="9" x2="23" y2="15"></line>' +
    "</svg>";

  function findScriptElement() {
    if (document.currentScript) {
      return document.currentScript;
    }
    const scripts = document.querySelectorAll('script[src*="bw-assistant.js"]');
    return scripts.length ? scripts[scripts.length - 1] : null;
  }

  function resolveApiBase(scriptEl) {
    if (scriptEl) {
      const attr = scriptEl.getAttribute("data-api");
      if (attr && attr.trim()) {
        return attr.trim().replace(/\/+$/, "");
      }
    }
    return window.location.origin;
  }

  function injectStylesheet(scriptEl) {
    let cssHref = "/widget/bw-assistant.css";
    if (scriptEl && scriptEl.src) {
      try {
        cssHref = new URL("bw-assistant.css", scriptEl.src).href;
      } catch (e) {
        cssHref = scriptEl.src.replace(/[^/]*$/, "bw-assistant.css");
      }
    }
    if (document.querySelector('link[data-bwa-css="1"]')) {
      return;
    }
    const link = document.createElement("link");
    link.rel = "stylesheet";
    link.href = cssHref;
    link.setAttribute("data-bwa-css", "1");
    (document.head || document.documentElement).appendChild(link);
  }

  function parseHexColor(hex) {
    if (typeof hex !== "string") {
      return null;
    }
    const clean = hex.trim().replace(/^#/, "");
    if (/^[0-9a-fA-F]{3}$/.test(clean)) {
      return {
        r: parseInt(clean[0] + clean[0], 16),
        g: parseInt(clean[1] + clean[1], 16),
        b: parseInt(clean[2] + clean[2], 16),
        hex: "#" + clean[0] + clean[0] + clean[1] + clean[1] + clean[2] + clean[2]
      };
    }
    if (/^[0-9a-fA-F]{6}$/.test(clean)) {
      return {
        r: parseInt(clean.slice(0, 2), 16),
        g: parseInt(clean.slice(2, 4), 16),
        b: parseInt(clean.slice(4, 6), 16),
        hex: "#" + clean.toLowerCase()
      };
    }
    return null;
  }

  function luminance(rgb) {
    const channels = [rgb.r, rgb.g, rgb.b].map(function (c) {
      const v = c / 255;
      return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
    });
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2];
  }

  function contrastRatio(rgbA, rgbB) {
    const l1 = luminance(rgbA);
    const l2 = luminance(rgbB);
    const lighter = Math.max(l1, l2);
    const darker = Math.min(l1, l2);
    return (lighter + 0.05) / (darker + 0.05);
  }

  function pickReadableTextColor(bgHex, preferredTextHex) {
    const bg = parseHexColor(bgHex);
    if (!bg) {
      return "#ffffff";
    }
    const preferred = parseHexColor(preferredTextHex);
    if (preferred && contrastRatio(bg, preferred) >= 4.5) {
      return preferred.hex;
    }
    const white = { r: 255, g: 255, b: 255, hex: "#ffffff" };
    const dark = { r: 17, g: 24, b: 39, hex: "#111827" };
    return contrastRatio(bg, white) >= 4.5 ? white.hex : dark.hex;
  }

  function escapeHtml(text) {
    return String(text)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function formatReplyHtml(text) {
    return escapeHtml(text).replace(/\r?\n/g, "<br>");
  }

  function generateUuid() {
    if (window.crypto && typeof window.crypto.randomUUID === "function") {
      return window.crypto.randomUUID();
    }
    return "xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx".replace(/[xy]/g, function (ch) {
      const r = (Math.random() * 16) | 0;
      const v = ch === "x" ? r : (r & 0x3) | 0x8;
      return v.toString(16);
    });
  }

  let memorySessionId = null;
  function getSessionId() {
    try {
      let sid = window.sessionStorage.getItem("bwa_session_id");
      if (!sid || sid.length < 8) {
        sid = generateUuid();
        window.sessionStorage.setItem("bwa_session_id", sid);
      }
      return sid;
    } catch (e) {
      if (!memorySessionId) {
        memorySessionId = generateUuid();
      }
      return memorySessionId;
    }
  }

  let memoryMuted = false;
  function loadMuted() {
    try {
      return window.localStorage.getItem("bwa_muted") === "1";
    } catch (e) {
      return memoryMuted;
    }
  }

  function saveMuted(muted) {
    memoryMuted = muted;
    try {
      window.localStorage.setItem("bwa_muted", muted ? "1" : "0");
    } catch (e) {
      // Ignore storage failures in restricted contexts
    }
  }

  function initWidget() {
    if (document.getElementById("bwa-root")) {
      return;
    }

    const scriptEl = findScriptElement();
    const apiBase = resolveApiBase(scriptEl);
    injectStylesheet(scriptEl);

    const SpeechRecognitionCtor =
      window.SpeechRecognition || window.webkitSpeechRecognition || null;
    const speechSupported = Boolean(SpeechRecognitionCtor);

    const state = {
      config: Object.assign({}, DEFAULT_CONFIG),
      isOpen: false,
      sending: false,
      muted: loadMuted(),
      hasGreeted: false,
      hasSentMessage: false,
      shownUnsupportedNotice: false,
      listening: false,
      recognition: null,
      thinkingEl: null
    };

    const root = document.createElement("div");
    root.id = "bwa-root";
    root.className = "bwa-root bwa-pos-bottom-right";

    root.innerHTML =
      '<div class="bwa-panel" role="dialog" aria-modal="false" aria-labelledby="bwa-title" hidden>' +
      '  <div class="bwa-header">' +
      '    <div class="bwa-header-brand">' +
      '      <img class="bwa-logo" alt="" hidden>' +
      '      <h2 id="bwa-title" class="bwa-title"></h2>' +
      "    </div>" +
      '    <div class="bwa-header-actions">' +
      '      <button type="button" class="bwa-hdr-btn bwa-hdr-icon-btn bwa-mute-btn" aria-label="Mute voice" aria-pressed="false"></button>' +
      '      <button type="button" class="bwa-hdr-btn bwa-new-btn" aria-label="Start new chat">New chat</button>' +
      '      <button type="button" class="bwa-hdr-btn bwa-hdr-icon-btn bwa-close-btn" aria-label="Close assistant">&#10005;</button>' +
      "    </div>" +
      "  </div>" +
      '  <div class="bwa-transcript" role="log" aria-live="polite"></div>' +
      '  <div class="bwa-status" hidden></div>' +
      '  <form class="bwa-composer" novalidate>' +
      '    <input type="text" class="bwa-input" maxlength="1000" placeholder="Type your question..." aria-label="Message input">' +
      '    <button type="submit" class="bwa-send-btn" aria-label="Send message">Send</button>' +
      '    <button type="button" class="bwa-mic-btn" aria-label="Start voice input">' + MIC_SVG + "</button>" +
      "  </form>" +
      "</div>" +
      '<div class="bwa-launcher-wrap">' +
      '  <button type="button" class="bwa-launcher" aria-label="Open BW Assistant" aria-expanded="false">' +
      '    <span class="bwa-launcher-icon">' + CHAT_BUBBLE_SVG + "</span>" +
      '    <span class="bwa-launcher-label" hidden></span>' +
      "  </button>" +
      "</div>";

    document.body.appendChild(root);

    const panelEl = root.querySelector(".bwa-panel");
    const logoEl = root.querySelector(".bwa-logo");
    const titleEl = root.querySelector(".bwa-title");
    const muteBtn = root.querySelector(".bwa-mute-btn");
    const newBtn = root.querySelector(".bwa-new-btn");
    const closeBtn = root.querySelector(".bwa-close-btn");
    const transcriptEl = root.querySelector(".bwa-transcript");
    const statusEl = root.querySelector(".bwa-status");
    const formEl = root.querySelector(".bwa-composer");
    const inputEl = root.querySelector(".bwa-input");
    const sendBtn = root.querySelector(".bwa-send-btn");
    const micBtn = root.querySelector(".bwa-mic-btn");
    const launcherBtn = root.querySelector(".bwa-launcher");
    const launcherLabelEl = root.querySelector(".bwa-launcher-label");

    if (!speechSupported) {
      micBtn.hidden = true;
    }

    function cancelSpeech() {
      if (window.speechSynthesis && typeof window.speechSynthesis.cancel === "function") {
        try {
          window.speechSynthesis.cancel();
        } catch (e) {
          // Ignore synthesis errors
        }
      }
    }

    function pickVoice() {
      if (!window.speechSynthesis || typeof window.speechSynthesis.getVoices !== "function") {
        return null;
      }
      const voices = window.speechSynthesis.getVoices() || [];
      let i;
      for (i = 0; i < voices.length; i += 1) {
        if (voices[i].lang && voices[i].lang.toLowerCase().indexOf("en-in") === 0) {
          return voices[i];
        }
      }
      for (i = 0; i < voices.length; i += 1) {
        if (voices[i].lang && voices[i].lang.toLowerCase().indexOf("en-gb") === 0) {
          return voices[i];
        }
      }
      for (i = 0; i < voices.length; i += 1) {
        if (voices[i].lang && voices[i].lang.toLowerCase().indexOf("en") === 0) {
          return voices[i];
        }
      }
      return null;
    }

    function speakText(text) {
      if (state.muted || !text || !window.speechSynthesis || typeof window.SpeechSynthesisUtterance !== "function") {
        return;
      }
      cancelSpeech();
      try {
        const utterance = new window.SpeechSynthesisUtterance(text);
        const voice = pickVoice();
        if (voice) {
          utterance.voice = voice;
          utterance.lang = voice.lang;
        } else {
          utterance.lang = "en-IN";
        }
        window.speechSynthesis.speak(utterance);
      } catch (e) {
        // Ignore TTS playback errors
      }
    }

    if (window.speechSynthesis && typeof window.speechSynthesis.addEventListener === "function") {
      window.speechSynthesis.addEventListener("voiceschanged", function () {
        pickVoice();
      });
    }

    function updateMuteUi() {
      muteBtn.innerHTML = state.muted ? SPEAKER_OFF_SVG : SPEAKER_ON_SVG;
      muteBtn.setAttribute("aria-pressed", state.muted ? "true" : "false");
      muteBtn.setAttribute("aria-label", state.muted ? "Unmute voice" : "Mute voice");
    }

    function setStatus(message, isError) {
      if (!message) {
        statusEl.textContent = "";
        statusEl.hidden = true;
        statusEl.className = "bwa-status";
        return;
      }
      statusEl.textContent = message;
      statusEl.hidden = false;
      statusEl.className = isError ? "bwa-status bwa-status-error" : "bwa-status";
    }

    function scrollToBottom() {
      transcriptEl.scrollTop = transcriptEl.scrollHeight;
    }

    function setSending(isSending) {
      state.sending = isSending;
      sendBtn.disabled = isSending;
      inputEl.disabled = isSending;
      micBtn.disabled = isSending;
      const chips = transcriptEl.querySelectorAll(".bwa-chip");
      for (let i = 0; i < chips.length; i += 1) {
        chips[i].disabled = isSending;
      }
    }

    function showThinking() {
      removeThinking();
      const row = document.createElement("div");
      row.className = "bwa-msg-row";
      row.innerHTML =
        '<div class="bwa-bubble bwa-bubble-bot">' +
        '  <span class="bwa-thinking">Thinking' +
        '    <span class="bwa-dots" aria-hidden="true">' +
        '      <span class="bwa-dot"></span><span class="bwa-dot"></span><span class="bwa-dot"></span>' +
        "    </span>" +
        "  </span>" +
        "</div>";
      state.thinkingEl = row;
      transcriptEl.appendChild(row);
      scrollToBottom();
    }

    function removeThinking() {
      if (state.thinkingEl && state.thinkingEl.parentNode) {
        state.thinkingEl.parentNode.removeChild(state.thinkingEl);
      }
      state.thinkingEl = null;
    }

    function appendUserBubble(text) {
      const row = document.createElement("div");
      row.className = "bwa-msg-row bwa-msg-row-user";
      const bubble = document.createElement("div");
      bubble.className = "bwa-bubble bwa-bubble-user";
      bubble.textContent = text;
      row.appendChild(bubble);
      transcriptEl.appendChild(row);
      scrollToBottom();
    }

    function resolveAction(actionName) {
      if (!actionName || actionName === "none") {
        return null;
      }
      const cfg = state.config;
      if (actionName === "email_support") {
        const email = cfg.support_email ? String(cfg.support_email).trim() : "";
        if (!email || email.indexOf("REPLACE") !== -1) {
          return null;
        }
        return { href: "mailto:" + email, label: "Email support" };
      }
      const meta = ACTION_META[actionName];
      if (!meta) {
        return null;
      }
      const links = cfg.links || {};
      const url = links[meta.linkKey] ? String(links[meta.linkKey]).trim() : "";
      if (!url || url.indexOf("REPLACE") !== -1) {
        return null;
      }
      return { href: url, label: meta.label };
    }

    function createChipsElement(items) {
      if (!Array.isArray(items) || !items.length) {
        return null;
      }
      const wrap = document.createElement("div");
      wrap.className = "bwa-chips";
      for (let i = 0; i < items.length; i += 1) {
        const label = String(items[i] || "").trim();
        if (!label) {
          continue;
        }
        const chip = document.createElement("button");
        chip.type = "button";
        chip.className = "bwa-chip";
        chip.textContent = label;
        chip.setAttribute("aria-label", label);
        chip.disabled = state.sending;
        chip.addEventListener("click", function () {
          sendMessage(label, "text");
        });
        wrap.appendChild(chip);
      }
      return wrap.children.length ? wrap : null;
    }

    function appendBotReply(reply) {
      const row = document.createElement("div");
      row.className = "bwa-msg-row";

      const bubble = document.createElement("div");
      bubble.className = "bwa-bubble bwa-bubble-bot";

      const displayText =
        reply.display && String(reply.display).trim()
          ? String(reply.display).trim()
          : String(reply.speech || "").trim();

      const body = document.createElement("div");
      body.innerHTML = formatReplyHtml(displayText);
      bubble.appendChild(body);

      const actionInfo = resolveAction(reply.action);
      if (actionInfo) {
        const actionWrap = document.createElement("div");
        actionWrap.className = "bwa-action-wrap";
        const anchor = document.createElement("a");
        anchor.className = "bwa-action-btn";
        anchor.href = actionInfo.href;
        anchor.target = "_blank";
        anchor.rel = "noopener noreferrer";
        anchor.textContent = actionInfo.label;
        actionWrap.appendChild(anchor);
        bubble.appendChild(actionWrap);
      }

      if (reply.handoff) {
        const supportEmail =
          state.config.support_email && String(state.config.support_email).trim()
            ? String(state.config.support_email).trim()
            : "support@b-w.ai";
        const contactLink =
          state.config.links && state.config.links.contact
            ? String(state.config.links.contact).trim()
            : "";

        const handoffEl = document.createElement("div");
        handoffEl.className = "bwa-handoff";
        const safeEmail = escapeHtml(supportEmail);
        let contactHtml = "the Contact page";
        if (contactLink && contactLink.indexOf("REPLACE") === -1) {
          contactHtml =
            '<a href="' +
            escapeHtml(contactLink) +
            '" target="_blank" rel="noopener noreferrer">Contact page</a>';
        }
        handoffEl.innerHTML =
          'Need a person? Email <a href="mailto:' +
          safeEmail +
          '">' +
          safeEmail +
          "</a> or use " +
          contactHtml +
          ".";
        bubble.appendChild(handoffEl);
      }

      row.appendChild(bubble);

      const chipsEl = createChipsElement(reply.suggestions);
      if (chipsEl) {
        row.appendChild(chipsEl);
      }

      transcriptEl.appendChild(row);
      scrollToBottom();
    }

    function appendErrorBubble(message, retryPayload) {
      const row = document.createElement("div");
      row.className = "bwa-msg-row";
      const bubble = document.createElement("div");
      bubble.className = "bwa-bubble bwa-bubble-error";

      const textEl = document.createElement("div");
      textEl.textContent = message;
      bubble.appendChild(textEl);

      if (retryPayload) {
        const retryBtn = document.createElement("button");
        retryBtn.type = "button";
        retryBtn.className = "bwa-retry-btn";
        retryBtn.setAttribute("aria-label", "Retry sending message");
        retryBtn.textContent = "Retry";
        retryBtn.addEventListener("click", function () {
          if (row.parentNode) {
            row.parentNode.removeChild(row);
          }
          sendMessage(retryPayload.message, retryPayload.channel, true);
        });
        bubble.appendChild(retryBtn);
      }

      row.appendChild(bubble);
      transcriptEl.appendChild(row);
      scrollToBottom();
    }

    function showGreeting() {
      const row = document.createElement("div");
      row.className = "bwa-msg-row";

      const bubble = document.createElement("div");
      bubble.className = "bwa-bubble bwa-bubble-bot";
      bubble.innerHTML = formatReplyHtml(state.config.greeting || DEFAULT_CONFIG.greeting);
      row.appendChild(bubble);

      const chipsEl = createChipsElement(state.config.quick_suggestions);
      if (chipsEl) {
        row.appendChild(chipsEl);
      }

      transcriptEl.appendChild(row);
      state.hasGreeted = true;
      scrollToBottom();
    }

    function stopListening() {
      if (state.recognition && state.listening) {
        try {
          state.recognition.stop();
        } catch (e) {
          // Ignore stop errors
        }
      }
      state.listening = false;
      micBtn.classList.remove("bwa-listening");
      micBtn.setAttribute("aria-label", "Start voice input");
    }

    function startListening() {
      if (!SpeechRecognitionCtor || state.sending) {
        return;
      }
      cancelSpeech();
      setStatus("", false);

      const recognition = new SpeechRecognitionCtor();
      recognition.lang = "en-IN";
      recognition.interimResults = true;
      recognition.continuous = false;

      let sentFinal = false;

      recognition.onstart = function () {
        state.listening = true;
        micBtn.classList.add("bwa-listening");
        micBtn.setAttribute("aria-label", "Stop voice input");
        setStatus("Listening\u2026", false);
      };

      recognition.onresult = function (event) {
        let interim = "";
        let finalText = "";
        for (let i = event.resultIndex; i < event.results.length; i += 1) {
          const piece = event.results[i][0] ? event.results[i][0].transcript : "";
          if (event.results[i].isFinal) {
            finalText += piece;
          } else {
            interim += piece;
          }
        }
        const combined = (finalText || interim).trim();
        if (combined) {
          inputEl.value = combined;
        }
        if (finalText.trim() && !sentFinal) {
          sentFinal = true;
          stopListening();
          setStatus("", false);
          sendMessage(finalText.trim(), "voice");
        }
      };

      recognition.onerror = function (event) {
        const err = event && event.error ? event.error : "";
        stopListening();
        if (err === "not-allowed" || err === "service-not-allowed") {
          setStatus("Please allow microphone access", true);
        } else if (err === "no-speech") {
          setStatus("I didn't catch that, try again", true);
        } else if (err !== "aborted") {
          setStatus("Voice input failed. You can type your question here.", true);
        } else {
          setStatus("", false);
        }
      };

      recognition.onend = function () {
        const wasListening = state.listening;
        state.listening = false;
        micBtn.classList.remove("bwa-listening");
        micBtn.setAttribute("aria-label", "Start voice input");
        if (wasListening && !sentFinal && statusEl.textContent === "Listening\u2026") {
          setStatus("", false);
        }
      };

      state.recognition = recognition;
      try {
        recognition.start();
      } catch (e) {
        stopListening();
        setStatus("Couldn't start microphone. Please try again.", true);
      }
    }

    async function sendMessage(rawText, channel, isRetry) {
      const text = String(rawText || "").trim();
      if (!text || state.sending) {
        return;
      }

      cancelSpeech();
      stopListening();
      if (!speechSupported && state.shownUnsupportedNotice) {
        // Leave unsupported notice visible once or clear transient status
      } else {
        setStatus("", false);
      }

      if (!isRetry) {
        appendUserBubble(text);
        inputEl.value = "";
      }
      state.hasSentMessage = true;
      setSending(true);
      showThinking();

      const sessionId = getSessionId();
      try {
        const response = await window.fetch(apiBase + "/api/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            session_id: sessionId,
            message: text,
            channel: channel === "voice" ? "voice" : "text"
          })
        });

        removeThinking();

        if (response.status === 429) {
          let detail = "Too many messages. Please wait a minute and try again.";
          try {
            const errBody = await response.json();
            if (errBody && errBody.detail) {
              detail = String(errBody.detail);
            }
          } catch (e) {
            // Use default detail
          }
          appendErrorBubble(detail, null);
          return;
        }

        if (!response.ok) {
          appendErrorBubble("Sorry, something went wrong. Please try again.", null);
          return;
        }

        const data = await response.json();
        appendBotReply(data);
        if (data && data.speech) {
          speakText(String(data.speech));
        }
      } catch (e) {
        removeThinking();
        appendErrorBubble("I couldn't connect. Please try again.", {
          message: text,
          channel: channel
        });
      } finally {
        setSending(false);
        if (state.isOpen) {
          inputEl.focus();
        }
      }
    }

    function openPanel() {
      if (state.isOpen) {
        return;
      }
      state.isOpen = true;
      panelEl.hidden = false;
      launcherBtn.setAttribute("aria-expanded", "true");

      if (!state.hasGreeted) {
        showGreeting();
      }
      if (!speechSupported && !state.shownUnsupportedNotice) {
        state.shownUnsupportedNotice = true;
        setStatus(
          "Voice works in Chrome and Edge. You can type your question here.",
          false
        );
      }
      inputEl.focus();
    }

    function closePanel() {
      if (!state.isOpen) {
        return;
      }
      state.isOpen = false;
      cancelSpeech();
      stopListening();
      panelEl.hidden = true;
      launcherBtn.setAttribute("aria-expanded", "false");
      launcherBtn.focus();
    }

    async function resetChat() {
      cancelSpeech();
      stopListening();
      const sessionId = getSessionId();
      try {
        await window.fetch(apiBase + "/api/reset", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ session_id: sessionId })
        });
      } catch (e) {
        // Clear local UI even if reset request fails
      }
      transcriptEl.innerHTML = "";
      state.hasGreeted = false;
      state.hasSentMessage = false;
      showGreeting();
      if (state.isOpen) {
        inputEl.focus();
      }
    }

    function applyConfig(cfg) {
      const merged = Object.assign({}, DEFAULT_CONFIG, cfg || {});
      state.config = merged;

      const primaryParsed = parseHexColor(merged.primary_color);
      const primaryColor = primaryParsed ? primaryParsed.hex : DEFAULT_CONFIG.primary_color;
      const primaryText = pickReadableTextColor(primaryColor, merged.primary_text_color);

      const accentParsed = parseHexColor(merged.accent_color);
      const accentColor = accentParsed ? accentParsed.hex : DEFAULT_CONFIG.accent_color;
      const accentText = pickReadableTextColor(accentColor, "#ffffff");

      const bgParsed = parseHexColor(merged.background_color);
      const bgColor = bgParsed ? bgParsed.hex : DEFAULT_CONFIG.background_color;

      root.style.setProperty("--bwa-primary", primaryColor);
      root.style.setProperty("--bwa-primary-text", primaryText);
      root.style.setProperty("--bwa-accent", accentColor);
      root.style.setProperty("--bwa-accent-text", accentText);
      root.style.setProperty("--bwa-bg", bgColor);
      if (merged.font_family) {
        root.style.setProperty("--bwa-font", String(merged.font_family));
      }

      const validPositions = {
        "bottom-right": "bwa-pos-bottom-right",
        "bottom-left": "bwa-pos-bottom-left",
        "top-right": "bwa-pos-top-right",
        "top-left": "bwa-pos-top-left"
      };
      const posClass = validPositions[merged.position] || "bwa-pos-bottom-right";
      root.className = "bwa-root " + posClass;

      const assistantName = merged.assistant_name || DEFAULT_CONFIG.assistant_name;
      titleEl.textContent = assistantName;
      launcherBtn.setAttribute("aria-label", "Open " + assistantName);

      const btnLabel = merged.button_label ? String(merged.button_label).trim() : "";
      if (btnLabel) {
        launcherLabelEl.textContent = btnLabel;
        launcherLabelEl.hidden = false;
        launcherBtn.classList.add("bwa-launcher-with-label");
      } else {
        launcherLabelEl.textContent = "";
        launcherLabelEl.hidden = true;
        launcherBtn.classList.remove("bwa-launcher-with-label");
      }

      if (merged.logo && String(merged.logo).trim()) {
        const rawLogo = String(merged.logo).trim();
        logoEl.src = rawLogo.indexOf("/") === 0 ? apiBase + rawLogo : rawLogo;
        logoEl.alt = assistantName;
        logoEl.hidden = false;
        titleEl.classList.add("bwa-sr-only");
      } else {
        logoEl.hidden = true;
        titleEl.classList.remove("bwa-sr-only");
      }
    }

    launcherBtn.addEventListener("click", function () {
      if (state.isOpen) {
        closePanel();
      } else {
        openPanel();
      }
    });

    closeBtn.addEventListener("click", function () {
      closePanel();
    });

    newBtn.addEventListener("click", function () {
      resetChat();
    });

    muteBtn.addEventListener("click", function () {
      state.muted = !state.muted;
      saveMuted(state.muted);
      updateMuteUi();
      if (state.muted) {
        cancelSpeech();
      }
    });

    micBtn.addEventListener("click", function () {
      cancelSpeech();
      if (state.listening) {
        stopListening();
        setStatus("", false);
      } else {
        startListening();
      }
    });

    formEl.addEventListener("submit", function (event) {
      event.preventDefault();
      sendMessage(inputEl.value, "text");
    });

    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && state.isOpen) {
        event.preventDefault();
        closePanel();
      }
    });

    updateMuteUi();
    applyConfig(DEFAULT_CONFIG);

    window
      .fetch(apiBase + "/api/config")
      .then(function (res) {
        return res.ok ? res.json() : null;
      })
      .then(function (cfg) {
        if (cfg) {
          applyConfig(cfg);
          if (state.hasGreeted && !state.hasSentMessage) {
            transcriptEl.innerHTML = "";
            showGreeting();
          }
        }
      })
      .catch(function () {
        // Keep defaults if /api/config is unreachable
      });

    window.BWAssistant = {
      open: openPanel,
      close: closePanel,
      reset: resetChat
    };
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initWidget);
  } else {
    initWidget();
  }
})();
