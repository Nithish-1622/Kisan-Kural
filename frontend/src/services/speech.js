import { SPEECH_CODE } from "../i18n/strings";
import { speakWithSarvam, transcribeWithSarvam } from "./api";

let activeAudio = null;
let playToken = 0;

export function stopSpeaking() {
  playToken += 1;
  try {
    if (activeAudio) {
      activeAudio.onended = null;
      activeAudio.onerror = null;
      activeAudio.pause();
      activeAudio = null;
    }
    if (typeof window !== "undefined" && "speechSynthesis" in window) {
      window.speechSynthesis.cancel();
    }
  } catch {
    // ignore
  }
}

export function speakWithBrowser(text, langCode, onDone) {
  stopSpeaking();
  if (typeof window === "undefined" || !("speechSynthesis" in window) || !text) {
    if (onDone) onDone();
    return false;
  }
  try {
    const utter = new SpeechSynthesisUtterance(text);
    const target = SPEECH_CODE[langCode] || langCode || "hi-IN";
    utter.lang = target;
    utter.rate = 0.92;
    const voices = window.speechSynthesis.getVoices ? window.speechSynthesis.getVoices() : [];
    const match =
      voices.find((v) => v.lang.toLowerCase() === target.toLowerCase()) ||
      voices.find((v) => v.lang.toLowerCase().startsWith(target.slice(0, 2).toLowerCase()));
    if (match) utter.voice = match;
    if (onDone) {
      utter.onend = onDone;
      utter.onerror = onDone;
    }
    window.speechSynthesis.speak(utter);
    return true;
  } catch {
    if (onDone) onDone();
    return false;
  }
}

export function playReplyAudio(speechPayload, lang, { onFallback, onDone } = {}) {
  stopSpeaking();
  const myToken = playToken;
  if (!speechPayload || !speechPayload.speak_text) {
    if (onDone) onDone();
    return;
  }
  if (speechPayload.audio_base64 && !speechPayload.tts_fallback) {
    try {
      const mime = speechPayload.audio_mime || "audio/wav";
      const audio = new Audio(`data:${mime};base64,${speechPayload.audio_base64}`);
      activeAudio = audio;
      audio.onended = () => {
        if (myToken !== playToken) return;
        activeAudio = null;
        if (onDone) onDone();
      };
      audio.onerror = () => {
        if (myToken !== playToken) return;
        activeAudio = null;
        if (onFallback) onFallback();
        speakWithBrowser(speechPayload.speak_text, lang, onDone);
      };
      const playPromise = audio.play();
      if (playPromise && typeof playPromise.catch === "function") {
        playPromise.catch((err) => {
          if (myToken !== playToken || err?.name === "AbortError") {
            return;
          }
          if (err?.name === "NotAllowedError") {
            // Browser blocked autoplay before user interaction; keep Sarvam audio ready for click.
            if (onDone) onDone();
            return;
          }
          if (onFallback) onFallback();
          speakWithBrowser(speechPayload.speak_text, lang, onDone);
        });
      }
      return;
    } catch {
      // fall through to browser speech
    }
  }
  if (speechPayload.tts_fallback && onFallback) {
    onFallback();
  }
  speakWithBrowser(speechPayload.speak_text, lang, onDone);
}

export async function speakText(text, lang, { sarvamEnabled = false, onFallback, onDone } = {}) {
  if (!text) return;
  stopSpeaking();
  const myToken = playToken;
  if (sarvamEnabled) {
    try {
      const payload = await speakWithSarvam(text, lang);
      if (myToken !== playToken) return;
      playReplyAudio(payload, lang, { onFallback, onDone });
      return;
    } catch {
      if (myToken !== playToken) return;
      if (onFallback) onFallback();
    }
  } else if (onFallback) {
    onFallback();
  }
  if (myToken !== playToken) return;
  speakWithBrowser(text, lang, onDone);
}

export function hasBrowserSpeechRecognition() {
  if (typeof window === "undefined") return false;
  return Boolean(window.SpeechRecognition || window.webkitSpeechRecognition);
}

/**
 * Starts a voice recording / recognition session up to `maxSeconds` (default 30s).
 * Uses Web Speech API for live transcript preview, and if `sarvamEnabled` is true
 * also captures audio via MediaRecorder to send to the Django Sarvam STT proxy.
 * Falls back cleanly to Web Speech if Sarvam errors or is not configured.
 */
export function createVoiceListener({
  lang = "ta",
  sarvamEnabled = false,
  maxSeconds = 30,
  onInterim,
  onResult,
  onError,
  onFallback,
}) {
  let stopped = false;
  let finalTranscript = "";
  let finalConfidence = 0.85;
  let interimTranscript = "";
  let timerId = null;
  let recognition = null;
  let mediaRecorder = null;
  let mediaStream = null;
  const audioChunks = [];

  const SpeechRec =
    typeof window !== "undefined" ? window.SpeechRecognition || window.webkitSpeechRecognition : null;

  const canRecordAudio =
    sarvamEnabled &&
    typeof navigator !== "undefined" &&
    navigator.mediaDevices &&
    typeof navigator.mediaDevices.getUserMedia === "function" &&
    typeof window.MediaRecorder !== "undefined";

  if (!SpeechRec && !canRecordAudio) {
    return {
      supported: false,
      stop: () => {},
    };
  }

  let finished = false;
  const finishWith = (transcript, confidence) => {
    if (finished) return;
    finished = true;
    if (timerId) clearTimeout(timerId);
    if (onResult) {
      onResult({
        transcript: (transcript || "").trim(),
        confidence: Number.isFinite(confidence) ? confidence : 0.8,
      });
    }
  };

  const stopMedia = () => {
    try {
      if (mediaStream) {
        mediaStream.getTracks().forEach((track) => track.stop());
        mediaStream = null;
      }
    } catch {
      // ignore
    }
  };

  if (SpeechRec) {
    try {
      recognition = new SpeechRec();
      recognition.lang = SPEECH_CODE[lang] || "hi-IN";
      recognition.continuous = true;
      recognition.interimResults = true;
      recognition.maxAlternatives = 1;

      recognition.onresult = (event) => {
        let finalPart = "";
        let interimPart = "";
        let lastConf = finalConfidence;
        for (let i = 0; i < event.results.length; i += 1) {
          const res = event.results[i];
          const text = res[0]?.transcript || "";
          if (res.isFinal) {
            finalPart += `${text} `;
            if (typeof res[0]?.confidence === "number" && res[0].confidence > 0) {
              lastConf = res[0].confidence;
            }
          } else {
            interimPart += `${text} `;
          }
        }
        finalTranscript = finalPart.trim();
        interimTranscript = interimPart.trim();
        finalConfidence = lastConf;
        if (onInterim) {
          onInterim([finalTranscript, interimTranscript].filter(Boolean).join(" "));
        }
      };

      recognition.onerror = (event) => {
        if (event?.error === "not-allowed" || event?.error === "service-not-allowed") {
          if (onError) onError(event.error);
        }
      };

      recognition.onend = () => {
        if (!canRecordAudio) {
          finishWith(finalTranscript || interimTranscript, finalConfidence);
        }
      };

      recognition.start();
    } catch (err) {
      if (!canRecordAudio && onError) onError(err?.message || "speech_error");
    }
  }

  if (canRecordAudio) {
    navigator.mediaDevices
      .getUserMedia({ audio: true })
      .then((stream) => {
        if (stopped) {
          stream.getTracks().forEach((t) => t.stop());
          return;
        }
        mediaStream = stream;
        mediaRecorder = new window.MediaRecorder(stream);
        mediaRecorder.ondataavailable = (ev) => {
          if (ev.data && ev.data.size > 0) audioChunks.push(ev.data);
        };
        mediaRecorder.onstop = async () => {
          stopMedia();
          const blob = new Blob(audioChunks, { type: mediaRecorder.mimeType || "audio/webm" });
          if (blob.size > 0) {
            try {
              const stt = await transcribeWithSarvam(blob, lang);
              if (!stt.fallback) {
                finishWith(stt.transcript || finalTranscript || interimTranscript, stt.confidence || finalConfidence);
                return;
              }
              if (onFallback) onFallback();
            } catch {
              if (onFallback) onFallback();
            }
          }
          finishWith(finalTranscript || interimTranscript, finalConfidence);
        };
        mediaRecorder.start();
      })
      .catch(() => {
        if (onFallback) onFallback();
      });
  } else if (!sarvamEnabled && onFallback) {
    onFallback();
  }

  const stop = () => {
    if (stopped) return;
    stopped = true;
    if (timerId) clearTimeout(timerId);
    try {
      if (recognition) recognition.stop();
    } catch {
      // ignore
    }
    if (mediaRecorder && mediaRecorder.state !== "inactive") {
      try {
        mediaRecorder.stop();
        return;
      } catch {
        stopMedia();
      }
    }
    if (!canRecordAudio) {
      // Give SpeechRecognition a brief tick to emit final result before closing
      setTimeout(() => {
        finishWith(finalTranscript || interimTranscript, finalConfidence);
      }, 220);
    }
  };

  timerId = setTimeout(stop, maxSeconds * 1000);

  return {
    supported: true,
    stop,
  };
}
