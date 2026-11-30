import React, { useEffect, useRef, useState } from "react";
import { getStrings } from "../i18n/strings";
import { createVoiceListener, speakText, stopSpeaking } from "../services/speech";
import {
  AlertIcon,
  ArrowRightIcon,
  CameraIcon,
  KeyboardIcon,
  MessageIcon,
  MicIcon,
  SendIcon,
  SparkleIcon,
  SpeakerIcon,
  TrashIcon,
} from "../components/Icons";
import AnswerScreen from "./AnswerScreen";

export default function HomeScreen({
  lang,
  sarvamEnabled,
  fallbackActive,
  isOffline,
  lastCachedAnswer,
  answerResult,
  loading,
  greetOnMount,
  onGreeted,
  onSubmitQuery,
  onOpenLastCached,
  onConfirmYes,
  onConfirmNo,
  onSubmitCorrection,
  onRequestCallback,
  onFallback,
}) {
  const strings = getStrings(lang);
  const [listening, setListening] = useState(false);
  const [secondsLeft, setSecondsLeft] = useState(30);
  const [transcript, setTranscript] = useState("");
  const [photoFile, setPhotoFile] = useState(null);
  const [photoPreview, setPhotoPreview] = useState("");
  const [showTextBox, setShowTextBox] = useState(() =>
    typeof window !== "undefined" ? window.innerWidth >= 1024 : true
  );
  const [typedText, setTypedText] = useState("");
  const [micNote, setMicNote] = useState("");
  const listenerRef = useRef(null);
  const countdownRef = useRef(null);
  const fileInputRef = useRef(null);
  const responsePaneRef = useRef(null);
  const photoRef = useRef(null);
  photoRef.current = photoFile;

  useEffect(() => {
    if (greetOnMount) {
      speakText(strings.greeting, lang, { sarvamEnabled, onFallback });
      if (onGreeted) onGreeted();
    }
    return () => {
      if (listenerRef.current) listenerRef.current.stop();
      if (countdownRef.current) clearInterval(countdownRef.current);
      stopSpeaking();
    };
  }, [lang, greetOnMount]);

  useEffect(() => {
    if (!photoFile) {
      setPhotoPreview("");
      return;
    }
    const url = URL.createObjectURL(photoFile);
    setPhotoPreview(url);
    return () => URL.revokeObjectURL(url);
  }, [photoFile]);

  useEffect(() => {
    if (answerResult?.transcript) {
      setTranscript(answerResult.transcript);
    }
    if (answerResult && typeof window !== "undefined" && window.innerWidth < 1024) {
      responsePaneRef.current?.scrollIntoView?.({ behavior: "smooth", block: "start" });
    }
  }, [answerResult]);

  const stopCountdown = () => {
    if (countdownRef.current) {
      clearInterval(countdownRef.current);
      countdownRef.current = null;
    }
  };

  const toggleMic = () => {
    if (loading) return;
    if (listening && listenerRef.current) {
      stopCountdown();
      listenerRef.current.stop();
      return;
    }
    setMicNote("");
    setTranscript("");
    setSecondsLeft(30);
    stopSpeaking();

    const listener = createVoiceListener({
      lang,
      sarvamEnabled,
      maxSeconds: 30,
      onFallback,
      onInterim: (text) => setTranscript(text),
      onResult: ({ transcript: finalText, confidence }) => {
        stopCountdown();
        setListening(false);
        setTranscript(finalText);
        onSubmitQuery({
          transcript: finalText,
          confidence,
          photo: photoRef.current,
        });
      },
      onError: () => {
        stopCountdown();
        setListening(false);
        setMicNote(strings.micUnsupported);
        setShowTextBox(true);
      },
    });

    if (!listener.supported) {
      setMicNote(strings.micUnsupported);
      setShowTextBox(true);
      return;
    }

    listenerRef.current = listener;
    setListening(true);
    countdownRef.current = setInterval(() => {
      setSecondsLeft((s) => (s > 1 ? s - 1 : 0));
    }, 1000);
  };

  const handlePhotoChange = (event) => {
    const file = event.target.files?.[0];
    if (file) {
      setPhotoFile(file);
    }
  };

  const handleTypedSubmit = (event) => {
    event.preventDefault();
    const cleaned = typedText.trim();
    if (!cleaned && !photoFile) return;
    setTranscript(cleaned);
    onSubmitQuery({
      transcript: cleaned,
      confidence: 1.0,
      photo: photoFile,
    });
    setTypedText("");
  };

  return (
    <section className="main-content" aria-labelledby="home-greeting">
      {lang === "bho" && strings.bhojpuriNote && (
        <div className="notice-bar" role="status">
          <AlertIcon size={22} />
          <span>{strings.bhojpuriNote}</span>
        </div>
      )}

      {fallbackActive && (
        <div className="notice-bar" role="status">
          <AlertIcon size={22} />
          <span>{strings.fallbackNotice}</span>
        </div>
      )}

      {isOffline && (
        <div className="notice-bar notice-bar--offline notice-bar--stack" role="alert">
          <div className="notice-row">
            <AlertIcon size={22} />
            <span>{strings.offlineNotice}</span>
          </div>
          {lastCachedAnswer && (
            <button
              type="button"
              className="btn-turmeric btn-full"
              aria-label={strings.replayLastAnswer}
              onClick={onOpenLastCached}
            >
              <SpeakerIcon size={24} />
              <span>{strings.replayLastAnswer}</span>
            </button>
          )}
        </div>
      )}

      <div className="home-grid">
        <div className="home-ask-pane">
          <div className="home-hero-pane">
            <div className="greeting-row">
              <div className="greeting-title-group">
                <span className="icon-badge">
                  <SparkleIcon size={20} />
                </span>
                <p id="home-greeting" className="greeting-text">
                  {strings.greeting}
                </p>
              </div>
              <button
                type="button"
                className="btn-quiet"
                aria-label={strings.replayGreeting}
                onClick={() => speakText(strings.greeting, lang, { sarvamEnabled, onFallback })}
              >
                <SpeakerIcon size={24} />
              </button>
            </div>

            <div className="mic-wrap">
              <button
                type="button"
                className={`mic-hero ${listening ? "mic-hero--listening" : ""}`}
                aria-label={listening ? strings.listening : strings.tapToSpeak}
                aria-pressed={listening}
                disabled={loading}
                onClick={toggleMic}
              >
                <MicIcon size={58} />
                <span className={listening ? "mic-timer" : undefined}>
                  {listening ? `${secondsLeft}s` : strings.tapToSpeak}
                </span>
              </button>
              {listening && (
                <div aria-live="polite" className="row-title">
                  {strings.listening}
                </div>
              )}
              {loading && (
                <div className="thinking-dots" role="status" aria-live="polite">
                  {strings.thinking}
                </div>
              )}
            </div>

            <div className="transcript-box" aria-live="polite" aria-label={strings.transcriptHint}>
              {transcript || strings.transcriptHint}
            </div>
          </div>

          {micNote && (
            <div className="notice-bar" role="status">
              <AlertIcon size={22} />
              <span>{micNote}</span>
            </div>
          )}

          <div className="card ask-tools-card">
            <div className="quiet-actions">
              <input
                ref={fileInputRef}
                type="file"
                accept="image/*"
                capture="environment"
                style={{ display: "none" }}
                aria-label={strings.cameraLabel}
                onChange={handlePhotoChange}
              />
              <button
                type="button"
                className="btn-quiet"
                aria-label={strings.cameraLabel}
                onClick={() => fileInputRef.current?.click()}
              >
                <CameraIcon size={24} />
                <span>{strings.cameraLabel}</span>
              </button>

              <button
                type="button"
                className="btn-quiet"
                aria-label={strings.typeToggle}
                aria-expanded={showTextBox}
                onClick={() => setShowTextBox((v) => !v)}
              >
                <KeyboardIcon size={24} />
                <span>{strings.typeToggle}</span>
              </button>
            </div>

            {photoPreview && (
              <div className="photo-preview">
                <div className="photo-preview-info">
                  <img src={photoPreview} alt={strings.photoSelected} className="photo-thumb" />
                  <span>{strings.photoSelected}</span>
                </div>
                <button
                  type="button"
                  className="btn-chilli"
                  aria-label={strings.removePhoto}
                  onClick={() => {
                    setPhotoFile(null);
                    if (fileInputRef.current) fileInputRef.current.value = "";
                  }}
                >
                  <TrashIcon size={20} />
                  <span>{strings.removePhoto}</span>
                </button>
              </div>
            )}

            {showTextBox && (
              <form className="inline-ask-form" onSubmit={handleTypedSubmit}>
                <input
                  type="text"
                  className="field-input"
                  value={typedText}
                  onChange={(e) => setTypedText(e.target.value)}
                  placeholder={strings.typePlaceholder}
                  aria-label={strings.typePlaceholder}
                />
                <button
                  type="submit"
                  className="btn-paddy"
                  disabled={loading || (!typedText.trim() && !photoFile)}
                  aria-label={strings.sendText}
                >
                  <SendIcon size={22} />
                  <span>{strings.sendText}</span>
                </button>
              </form>
            )}
          </div>
        </div>

        <div ref={responsePaneRef} className="home-response-pane" aria-label={strings.responseHeading}>
          <div className="card home-response-card">
            <div className="card-header">
              <div className="card-title-group">
                <span className="icon-badge">
                  <MessageIcon size={20} />
                </span>
                <h3 className="card-title">{strings.responseHeading}</h3>
              </div>
              {sarvamEnabled && !fallbackActive && (
                <span className="category-pill">
                  <SparkleIcon size={18} />
                  <span>Sarvam AI</span>
                </span>
              )}
            </div>

            {answerResult ? (
              <AnswerScreen
                key={answerResult.query_id || answerResult.transcript || "answer"}
                lang={lang}
                result={answerResult}
                sarvamEnabled={sarvamEnabled}
                fallbackActive={fallbackActive}
                embedded
                onFallback={onFallback}
                onConfirmYes={onConfirmYes}
                onConfirmNo={onConfirmNo}
                onSubmitCorrection={onSubmitCorrection}
                onRequestCallback={onRequestCallback}
              />
            ) : (
              <div className="response-empty-body">
                <div className="field-group">
                  <p className="lead-text">{strings.noAnswerYet}</p>
                  {lastCachedAnswer && (
                    <button
                      type="button"
                      className="btn-turmeric btn-full"
                      aria-label={strings.replayLastAnswer}
                      onClick={onOpenLastCached}
                    >
                      <SpeakerIcon size={24} />
                      <span>{strings.replayLastAnswer}</span>
                    </button>
                  )}
                </div>

                <div className="sample-section">
                  <strong>{strings.sampleQuestionsTitle}</strong>
                  <div className="sample-quick-grid">
                    {strings.samples.map((sample) => (
                      <button
                        key={sample}
                        type="button"
                        className="sample-quick-btn"
                        aria-label={sample}
                        disabled={loading}
                        onClick={() => onSubmitQuery({ transcript: sample, confidence: 1.0 })}
                      >
                        <span>{sample}</span>
                        <ArrowRightIcon size={20} />
                      </button>
                    ))}
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </section>
  );
}
