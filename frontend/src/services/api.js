import { getDeviceId } from "./storage";

async function requestJson(url, options = {}) {
  const resp = await fetch(url, options);
  const data = await resp.json().catch(() => ({}));
  if (!resp.ok) {
    throw new Error(data.error || `Request failed (${resp.status})`);
  }
  return data;
}

export function getHealth() {
  return requestJson("/api/health");
}

export function sendQuery({
  transcript = "",
  confidence = 1.0,
  language = "ta",
  district = "",
  photo = null,
  confirmed = false,
  attempt = 1,
  forcedIntent = null,
}) {
  const deviceId = getDeviceId();
  if (photo) {
    const form = new FormData();
    form.append("transcript", transcript);
    form.append("confidence", String(confidence));
    form.append("language", language);
    form.append("district", district);
    form.append("device_id", deviceId);
    form.append("confirmed", confirmed ? "true" : "false");
    form.append("attempt", String(attempt));
    if (forcedIntent) form.append("forced_intent", forcedIntent);
    form.append("photo", photo);
    return requestJson("/api/query", { method: "POST", body: form });
  }

  return requestJson("/api/query", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      transcript,
      confidence,
      language,
      district,
      device_id: deviceId,
      confirmed,
      attempt,
      forced_intent: forcedIntent,
    }),
  });
}

export async function transcribeWithSarvam(audioBlob, language) {
  const form = new FormData();
  form.append("audio", audioBlob, "speech.webm");
  form.append("language", language);
  return requestJson("/api/speech/stt", { method: "POST", body: form });
}

export function speakWithSarvam(text, language) {
  return requestJson("/api/speech/tts", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text, language }),
  });
}

export function getMandiPrices({ crop = "tomato", district = "", lang = "ta" } = {}) {
  const params = new URLSearchParams({ crop, lang });
  if (district) params.set("district", district);
  return requestJson(`/api/mandi-prices?${params.toString()}`);
}

export function getWeather({ district = "Coimbatore", days = 2 } = {}) {
  const params = new URLSearchParams({ district, days: String(days) });
  return requestJson(`/api/weather?${params.toString()}`);
}

export function getOrganicGuide({ lang = "ta", category = "all" } = {}) {
  const params = new URLSearchParams({ lang });
  if (category && category !== "all") params.set("category", category);
  return requestJson(`/api/organic-guide?${params.toString()}`);
}

export function getReminders() {
  const params = new URLSearchParams({ device_id: getDeviceId() });
  return requestJson(`/api/reminders?${params.toString()}`);
}

export function createReminder({ transcript, language = "ta" }) {
  return requestJson("/api/reminders", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      transcript,
      language,
      device_id: getDeviceId(),
    }),
  });
}

export function deleteReminder(id) {
  return requestJson(`/api/reminders/${id}`, { method: "DELETE" });
}

export function getCallbacks() {
  return requestJson("/api/callback");
}

export function submitCorrection({ phrase, wrongIntent, correctIntent, language, queryId }) {
  return requestJson("/api/corrections", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      phrase,
      wrong_intent: wrongIntent,
      correct_intent: correctIntent,
      language,
      query_id: queryId,
      device_id: getDeviceId(),
      reanswer: true,
    }),
  });
}

export function requestCallback({ phoneNumber, reason = "unclear", note = "", queryId = null, reminderId = null, language = "ta" }) {
  return requestJson("/api/callback", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      phone_number: phoneNumber,
      reason,
      note,
      query_id: queryId,
      reminder_id: reminderId,
      language,
      device_id: getDeviceId(),
    }),
  });
}
