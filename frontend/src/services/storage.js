const KEYS = {
  language: "kk_language",
  district: "kk_district",
  deviceId: "kk_device_id",
  lastAnswer: "kk_last_answer",
};

export function getSavedLanguage() {
  try {
    return window.localStorage.getItem(KEYS.language) || "";
  } catch {
    return "";
  }
}

export function saveLanguage(lang) {
  try {
    window.localStorage.setItem(KEYS.language, lang);
  } catch {
    // ignore storage errors
  }
}

export function getSavedDistrict() {
  try {
    return window.localStorage.getItem(KEYS.district) || "";
  } catch {
    return "";
  }
}

export function saveDistrict(district) {
  try {
    window.localStorage.setItem(KEYS.district, district);
  } catch {
    // ignore
  }
}

export function getDeviceId() {
  try {
    let id = window.localStorage.getItem(KEYS.deviceId);
    if (!id) {
      id = `farmer-${Math.random().toString(36).slice(2, 10)}${Date.now().toString(36)}`;
      window.localStorage.setItem(KEYS.deviceId, id);
    }
    return id;
  } catch {
    return "farmer-local";
  }
}

export function saveLastAnswer(payload) {
  try {
    if (!payload) return;
    // Strip large base64 audio before caching in localStorage
    const light = {
      ...payload,
      speech: payload.speech
        ? {
            speak_text: payload.speech.speak_text,
            speech_language: payload.speech.speech_language,
            tts_fallback: true,
          }
        : null,
    };
    window.localStorage.setItem(KEYS.lastAnswer, JSON.stringify(light));
  } catch {
    // quota full or disabled
  }
}

export function getLastAnswer() {
  try {
    const raw = window.localStorage.getItem(KEYS.lastAnswer);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}
