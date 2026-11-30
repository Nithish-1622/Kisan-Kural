import React, { useEffect, useRef, useState } from "react";
import { detectYesNo, getStrings } from "../i18n/strings";
import { createVoiceListener, playReplyAudio, speakText, stopSpeaking } from "../services/speech";
import {
  AlertIcon,
  CheckIcon,
  CloseIcon,
  LeafIcon,
  MicIcon,
  PhoneIcon,
  SlidersIcon,
  SpeakerIcon,
  SunIcon,
  TrendIcon,
} from "../components/Icons";

export default function AnswerScreen({
  lang,
  result,
  sarvamEnabled,
  fallbackActive,
  embedded = false,
  onFallback,
  onConfirmYes,
  onConfirmNo,
  onSubmitCorrection,
  onRequestCallback,
  onAskAnother,
}) {
  const strings = getStrings(lang);
  const [showTopicPicker, setShowTopicPicker] = useState(false);
  const [phone, setPhone] = useState("");
  const [callbackReply, setCallbackReply] = useState("");
  const [busy, setBusy] = useState(false);
  const [confirmListening, setConfirmListening] = useState(false);
  const confirmListenerRef = useRef(null);

  useEffect(() => {
    setShowTopicPicker(Boolean(result?.needs_correction));
    setCallbackReply("");
    setConfirmListening(false);
    if (confirmListenerRef.current) {
      confirmListenerRef.current.stop();
      confirmListenerRef.current = null;
    }
    if (result?.speech) {
      playReplyAudio(result.speech, lang, { onFallback });
    }
    return () => {
      if (confirmListenerRef.current) confirmListenerRef.current.stop();
      stopSpeaking();
    };
  }, [result]);

  const toggleConfirmVoice = () => {
    if (confirmListening && confirmListenerRef.current) {
      confirmListenerRef.current.stop();
      return;
    }
    stopSpeaking();
    const listener = createVoiceListener({
      lang,
      sarvamEnabled,
      maxSeconds: 8,
      onFallback,
      onInterim: (text) => {
        const yn = detectYesNo(text);
        if (yn === "yes") {
          listener.stop();
          onConfirmYes(result);
        } else if (yn === "no") {
          listener.stop();
          onConfirmNo(result);
        }
      },
      onResult: ({ transcript }) => {
        setConfirmListening(false);
        const yn = detectYesNo(transcript);
        if (yn === "yes") onConfirmYes(result);
        else if (yn === "no") onConfirmNo(result);
      },
      onError: () => setConfirmListening(false),
    });
    if (!listener.supported) return;
    confirmListenerRef.current = listener;
    setConfirmListening(true);
  };

  if (!result) {
    return (
      <section className={embedded ? "answer-embedded" : "screen-narrow"} aria-labelledby="answer-empty">
        <div className="card">
          <p id="answer-empty" className="lead-text">
            {strings.noAnswerYet}
          </p>
          {!embedded && onAskAnother && (
            <button type="button" className="btn-paddy" aria-label={strings.askAnother} onClick={onAskAnother}>
              <MicIcon size={24} />
              <span>{strings.askAnother}</span>
            </button>
          )}
        </div>
      </section>
    );
  }

  const replay = () => {
    if (result.speech) {
      playReplyAudio(result.speech, lang, { onFallback });
    } else {
      speakText(result.answer, lang, { sarvamEnabled, onFallback });
    }
  };

  const handleTopicPick = async (topicId) => {
    if (busy) return;
    setBusy(true);
    try {
      await onSubmitCorrection({
        phrase: result.transcript,
        wrongIntent: result.intent || "unclear",
        correctIntent: topicId,
        queryId: result.query_id,
      });
      setShowTopicPicker(false);
    } finally {
      setBusy(false);
    }
  };

  const handleCallbackSubmit = async (e) => {
    e.preventDefault();
    if (!phone.trim() || busy) return;
    setBusy(true);
    try {
      const resp = await onRequestCallback({
        phoneNumber: phone.trim(),
        reason: result.offer_reminder_callback ? "reminder" : "unclear",
        queryId: result.query_id,
        reminderId: result.reminder?.id || null,
      });
      setCallbackReply(resp.answer);
      if (resp.speech) {
        playReplyAudio(resp.speech, lang, { onFallback });
      }
    } catch (err) {
      setCallbackReply(err.message);
    } finally {
      setBusy(false);
    }
  };

  const mandis = result.data?.mandis || [];
  const days = result.data?.days || [];
  const disease = result.data?.disease_id ? result.data : null;

  return (
    <section className={embedded ? "answer-embedded" : "main-content"} aria-labelledby="answer-text">
      {!embedded && lang === "bho" && strings.bhojpuriNote && (
        <div className="notice-bar" role="status">
          <AlertIcon size={22} />
          <span>{strings.bhojpuriNote}</span>
        </div>
      )}

      {!embedded && fallbackActive && (
        <div className="notice-bar" role="status">
          <AlertIcon size={22} />
          <span>{strings.fallbackNotice}</span>
        </div>
      )}

      {result.safety_alert && (
        <div className="notice-bar notice-bar--safety notice-bar--stack" role="alert">
          <div className="notice-row">
            <AlertIcon size={22} />
            <strong>{strings.safetyHeading}</strong>
          </div>
          <div className="safety-actions">
            <a
              href={`tel:${result.call_center_number || "18001801551"}`}
              className="btn-link btn-chilli btn-full"
              aria-label={`${strings.callCenterLabel} ${result.call_center_number || "1800-180-1551"}`}
            >
              <PhoneIcon size={22} />
              <span>
                {strings.callCenterLabel}: {result.call_center_number || "1800-180-1551"}
              </span>
            </a>
            <a
              href="tel:108"
              className="btn-link btn-quiet btn-full"
              aria-label={strings.ambulanceLabel}
            >
              <AlertIcon size={22} />
              <span>{strings.ambulanceLabel}</span>
            </a>
          </div>
        </div>
      )}

      <div className={embedded ? "answer-embedded-stack" : "answer-grid"}>
        <div className="answer-primary">
          {result.transcript && (
            <div className="transcript-box" aria-label="Transcript">
              <span>“{result.transcript}”</span>
            </div>
          )}

          <div className="answer-card">
            <p id="answer-text" className="answer-text">
              {result.answer}
            </p>

            <button type="button" className="btn-turmeric btn-full" aria-label={strings.speakAgain} onClick={replay}>
              <SpeakerIcon size={26} />
              <span>{strings.speakAgain}</span>
            </button>
          </div>

          {result.needs_confirmation && (
            <div className="field-group">
              <div className="yes-no-row" role="group" aria-label={strings.yesLabel}>
                <button
                  type="button"
                  className="btn-paddy"
                  aria-label={strings.yesLabel}
                  onClick={() => onConfirmYes(result)}
                >
                  <CheckIcon size={22} />
                  <span>{strings.yesLabel}</span>
                </button>
                <button
                  type="button"
                  className="btn-chilli"
                  aria-label={strings.noLabel}
                  onClick={() => onConfirmNo(result)}
                >
                  <CloseIcon size={22} />
                  <span>{strings.noLabel}</span>
                </button>
              </div>
              <button
                type="button"
                className={`mic-small ${confirmListening ? "mic-small--listening" : ""}`}
                aria-label={confirmListening ? strings.listening : strings.tapToSpeak}
                aria-pressed={confirmListening}
                onClick={toggleConfirmVoice}
              >
                <MicIcon size={24} />
                <span>{confirmListening ? strings.listening : `${strings.yesLabel} / ${strings.noLabel}`}</span>
              </button>
            </div>
          )}

          {!embedded && onAskAnother && (
            <button type="button" className="btn-paddy btn-full" aria-label={strings.askAnother} onClick={onAskAnother}>
              <MicIcon size={24} />
              <span>{strings.askAnother}</span>
            </button>
          )}
        </div>

        <div className="answer-secondary">
          {result.demo && (
            <div>
              <span className="demo-badge">
                <AlertIcon size={20} />
                <span>{strings.demoBadge}</span>
              </span>
            </div>
          )}

          {disease && (
            <div className="card">
              <div className="card-header">
                <div className="card-title-group">
                  <span className="icon-badge">
                    <LeafIcon size={20} />
                  </span>
                  <strong className="card-title">{disease.crop_local}</strong>
                </div>
              </div>
              <div>{disease.cause}</div>
              <div>{disease.remedy}</div>
              <div className="muted-text">{disease.check_next}</div>
              <div className="row-title">{disease.label_notice}</div>
            </div>
          )}

          {mandis.length > 0 && (
            <div className="card" aria-label={strings.topics.price}>
              <div className="card-header">
                <div className="card-title-group">
                  <span className="icon-badge">
                    <TrendIcon size={20} />
                  </span>
                  <strong className="card-title">{strings.topics.price}</strong>
                </div>
              </div>
              {mandis.map((m) => (
                <div key={m.mandi} className="mandi-row">
                  <span className="row-title">{m.mandi_local || m.mandi}</span>
                  <span className="price-tag">₹{m.price_per_quintal} / q</span>
                </div>
              ))}
            </div>
          )}

          {days.length > 0 && (
            <div className="card" aria-label={strings.topics.weather}>
              <div className="card-header">
                <div className="card-title-group">
                  <span className="icon-badge icon-badge--warm">
                    <SunIcon size={20} />
                  </span>
                  <strong className="card-title">{strings.topics.weather}</strong>
                </div>
              </div>
              {days.map((d) => (
                <div key={d.date} className="weather-row">
                  <span className="row-title">{d.date}</span>
                  <span className="price-tag">
                    {d.tmin_c}°–{d.tmax_c}°C • {d.rain_mm} mm
                  </span>
                </div>
              ))}
            </div>
          )}

          {(result.offer_callback || result.offer_reminder_callback) && (
            <form className="card" onSubmit={handleCallbackSubmit}>
              <div className="card-header">
                <div className="card-title-group">
                  <span className="icon-badge">
                    <PhoneIcon size={20} />
                  </span>
                  <strong className="card-title">{strings.callbackTitle}</strong>
                </div>
              </div>
              {result.offer_reminder_callback && <span>{strings.callbackReminderPrompt}</span>}
              <input
                type="tel"
                className="field-input"
                value={phone}
                onChange={(e) => setPhone(e.target.value)}
                placeholder={strings.phonePlaceholder}
                aria-label={strings.phonePlaceholder}
              />
              <button type="submit" className="btn-paddy btn-full" disabled={busy} aria-label={strings.requestCallback}>
                <PhoneIcon size={22} />
                <span>{strings.requestCallback}</span>
              </button>
              {callbackReply && <div role="status">{callbackReply}</div>}
            </form>
          )}

          {!result.needs_confirmation && !result.safety_alert && (
            <button
              type="button"
              className="btn-quiet btn-full"
              aria-label={strings.wrongTopic}
              aria-expanded={showTopicPicker}
              onClick={() => setShowTopicPicker((v) => !v)}
            >
              <SlidersIcon size={22} />
              <span>{strings.wrongTopic}</span>
            </button>
          )}

          {showTopicPicker && (
            <div className="card" role="group" aria-label={strings.pickCorrectTopic}>
              <strong>{strings.pickCorrectTopic}</strong>
              <div className="topic-grid">
                {["disease", "price", "weather", "reminder"].map((topicId) => (
                  <button
                    key={topicId}
                    type="button"
                    className="btn-turmeric"
                    disabled={busy}
                    aria-label={strings.topics[topicId]}
                    onClick={() => handleTopicPick(topicId)}
                  >
                    {strings.topics[topicId]}
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </section>
  );
}
