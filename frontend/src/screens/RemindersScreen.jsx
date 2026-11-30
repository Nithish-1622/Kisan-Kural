import React, { useEffect, useRef, useState } from "react";
import { getStrings } from "../i18n/strings";
import {
  createReminder,
  deleteReminder,
  getCallbacks,
  getReminders,
  requestCallback,
} from "../services/api";
import { createVoiceListener, playReplyAudio, stopSpeaking } from "../services/speech";
import {
  AlertIcon,
  BellIcon,
  CheckIcon,
  ClockIcon,
  MicIcon,
  PhoneIcon,
  ShieldIcon,
  TrashIcon,
} from "../components/Icons";

export default function RemindersScreen({ lang, sarvamEnabled = false, onFallback }) {
  const strings = getStrings(lang);
  const [items, setItems] = useState([]);
  const [callbacks, setCallbacks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [reminderText, setReminderText] = useState("");
  const [listening, setListening] = useState(false);
  const [savingReminder, setSavingReminder] = useState(false);
  const [phone, setPhone] = useState("");
  const [callbackMsg, setCallbackMsg] = useState("");
  const [error, setError] = useState("");
  const listenerRef = useRef(null);

  const load = async () => {
    setLoading(true);
    setError("");
    try {
      const [remData, cbData] = await Promise.all([getReminders(), getCallbacks()]);
      setItems(remData.reminders || []);
      setCallbacks(cbData.tickets || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
    return () => {
      if (listenerRef.current) listenerRef.current.stop();
      stopSpeaking();
    };
  }, []);

  const handleAddReminder = async (e) => {
    e.preventDefault();
    const cleaned = reminderText.trim();
    if (!cleaned || savingReminder) return;
    setSavingReminder(true);
    setError("");
    try {
      const resp = await createReminder({ transcript: cleaned, language: lang });
      if (resp.reminder) {
        setItems((prev) => [...prev, resp.reminder]);
      }
      setReminderText("");
    } catch (err) {
      setError(err.message);
    } finally {
      setSavingReminder(false);
    }
  };

  const toggleVoiceReminder = () => {
    if (listening && listenerRef.current) {
      listenerRef.current.stop();
      return;
    }
    setError("");
    const listener = createVoiceListener({
      lang,
      sarvamEnabled,
      maxSeconds: 15,
      onFallback,
      onInterim: (text) => setReminderText(text),
      onResult: ({ transcript }) => {
        setListening(false);
        if (transcript) setReminderText(transcript);
      },
      onError: () => setListening(false),
    });
    if (!listener.supported) {
      setError(strings.micUnsupported);
      return;
    }
    listenerRef.current = listener;
    setListening(true);
  };

  const handleDelete = async (id) => {
    try {
      await deleteReminder(id);
      setItems((prev) => prev.filter((item) => item.id !== id));
    } catch (err) {
      setError(err.message);
    }
  };

  const handleCallback = async (e) => {
    e.preventDefault();
    if (!phone.trim()) return;
    setCallbackMsg("");
    setError("");
    try {
      const resp = await requestCallback({
        phoneNumber: phone.trim(),
        reason: "farmer_request",
        language: lang,
      });
      setCallbackMsg(resp.answer);
      if (resp.ticket) {
        setCallbacks((prev) => [...prev, resp.ticket]);
      }
      setPhone("");
      if (resp.speech) {
        playReplyAudio(resp.speech, lang, { onFallback });
      }
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <section className="main-content" aria-labelledby="reminders-heading">
      <div className="screen-header">
        <h2 id="reminders-heading" className="screen-heading">
          {strings.remindersTitle}
        </h2>
      </div>

      {error && (
        <div className="notice-bar notice-bar--offline" role="alert">
          <AlertIcon size={22} />
          <span>{error}</span>
        </div>
      )}

      <div className="reminders-grid">
        <div className="reminders-col">
          <form className="card" onSubmit={handleAddReminder} aria-labelledby="add-reminder-heading">
            <div className="card-header">
              <div className="card-title-group">
                <span className="icon-badge">
                  <ClockIcon size={20} />
                </span>
                <h3 id="add-reminder-heading" className="card-title">
                  {strings.addReminderTitle}
                </h3>
              </div>
            </div>
            <input
              type="text"
              className="field-input"
              value={reminderText}
              onChange={(e) => setReminderText(e.target.value)}
              placeholder={strings.addReminderPlaceholder}
              aria-label={strings.addReminderPlaceholder}
            />
            <div className="yes-no-row">
              <button
                type="button"
                className={`mic-small ${listening ? "mic-small--listening" : ""}`}
                aria-label={listening ? strings.listening : strings.tapToSpeak}
                aria-pressed={listening}
                onClick={toggleVoiceReminder}
              >
                <MicIcon size={24} />
                <span>{listening ? strings.listening : strings.tapToSpeak}</span>
              </button>
              <button
                type="submit"
                className="btn-paddy"
                disabled={savingReminder || !reminderText.trim()}
                aria-label={strings.saveReminder}
              >
                <CheckIcon size={22} />
                <span>{strings.saveReminder}</span>
              </button>
            </div>
          </form>

          <div className="card">
            <div className="card-header">
              <div className="card-title-group">
                <span className="icon-badge">
                  <BellIcon size={20} />
                </span>
                <strong className="card-title">{strings.remindersTitle}</strong>
              </div>
              <span className="category-pill data-meta">{items.length}</span>
            </div>
            {loading ? (
              <span className="muted-text">{strings.thinking}</span>
            ) : items.length === 0 ? (
              <span className="muted-text">{strings.noReminders}</span>
            ) : (
              items.map((rem) => (
                <div key={rem.id} className="reminder-row">
                  <div>
                    <div className="row-title">{rem.task}</div>
                    <div className="reminder-time-meta">
                      <ClockIcon size={18} />
                      <span>
                        {rem.date_text} • {rem.time_text}
                      </span>
                    </div>
                  </div>
                  <button
                    type="button"
                    className="btn-chilli"
                    aria-label={`${strings.deleteLabel} ${rem.task}`}
                    onClick={() => handleDelete(rem.id)}
                  >
                    <TrashIcon size={22} />
                    <span>{strings.deleteLabel}</span>
                  </button>
                </div>
              ))
            )}
          </div>
        </div>

        <div className="reminders-col">
          <form className="card" onSubmit={handleCallback} aria-labelledby="callback-heading">
            <div className="card-header">
              <div className="card-title-group">
                <span className="icon-badge">
                  <PhoneIcon size={20} />
                </span>
                <h3 id="callback-heading" className="card-title">
                  {strings.callbackTitle}
                </h3>
              </div>
            </div>
            <input
              type="tel"
              className="field-input"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              placeholder={strings.phonePlaceholder}
              aria-label={strings.phonePlaceholder}
            />
            <button type="submit" className="btn-paddy btn-full" aria-label={strings.requestCallback}>
              <PhoneIcon size={22} />
              <span>{strings.requestCallback}</span>
            </button>
            {callbackMsg && <div role="status">{callbackMsg}</div>}
          </form>

          <div className="card" aria-labelledby="saved-callbacks-heading">
            <div className="card-header">
              <div className="card-title-group">
                <span className="icon-badge">
                  <CheckIcon size={20} />
                </span>
                <h3 id="saved-callbacks-heading" className="card-title">
                  {strings.savedCallbacksTitle}
                </h3>
              </div>
              <span className="category-pill data-meta">{callbacks.length}</span>
            </div>
            {callbacks.length === 0 ? (
              <span className="muted-text">{strings.noCallbacks}</span>
            ) : (
              callbacks.map((cb) => (
                <div key={cb.id} className="reminder-row">
                  <div>
                    <div className="row-title data-meta">{cb.phone_number}</div>
                    <div className="muted-text">{cb.reason}</div>
                  </div>
                  <span className="category-pill">{cb.status}</span>
                </div>
              ))
            )}
          </div>

          <div className="card card--straw">
            <div className="card-header">
              <div className="card-title-group">
                <span className="icon-badge icon-badge--alert">
                  <ShieldIcon size={20} />
                </span>
                <h3 className="card-title">{strings.safetyHeading}</h3>
              </div>
            </div>
            <div className="yes-no-row">
              <a href="tel:18001801551" className="btn-link btn-paddy btn-full">
                <PhoneIcon size={22} />
                <span className="data-meta">1800-180-1551</span>
              </a>
              <a href="tel:108" className="btn-link btn-chilli btn-full">
                <AlertIcon size={22} />
                <span>{strings.ambulanceLabel}</span>
              </a>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
