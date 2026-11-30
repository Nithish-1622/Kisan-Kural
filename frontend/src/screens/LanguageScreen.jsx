import React, { useEffect, useRef, useState } from "react";
import { LANGUAGES, detectSpokenLanguage, getStrings } from "../i18n/strings";
import { createVoiceListener, speakText, stopSpeaking } from "../services/speech";
import { saveLanguage } from "../services/storage";
import {
  AlertIcon,
  CheckIcon,
  GlobeIcon,
  MicIcon,
  SpeakerIcon,
} from "../components/Icons";

export default function LanguageScreen({ currentLang, sarvamEnabled, onSelect, onFallback }) {
  const [listening, setListening] = useState(false);
  const [heard, setHeard] = useState("");
  const [statusNote, setStatusNote] = useState("");
  const listenerRef = useRef(null);
  const strings = getStrings(currentLang || "ta");

  useEffect(() => {
    speakText(strings.pickLanguagePrompt, currentLang || "ta", {
      sarvamEnabled,
      onFallback,
    });
    return () => {
      if (listenerRef.current) listenerRef.current.stop();
      stopSpeaking();
    };
  }, []);

  const choose = (code) => {
    if (listenerRef.current) listenerRef.current.stop();
    stopSpeaking();
    saveLanguage(code);
    onSelect(code);
  };

  const toggleVoicePick = () => {
    if (listening && listenerRef.current) {
      listenerRef.current.stop();
      return;
    }
    setHeard("");
    setStatusNote("");
    stopSpeaking();
    const listener = createVoiceListener({
      lang: currentLang || "hi",
      sarvamEnabled,
      maxSeconds: 10,
      onFallback,
      onInterim: (text) => {
        setHeard(text);
        const match = detectSpokenLanguage(text);
        if (match) {
          listener.stop();
          choose(match);
        }
      },
      onResult: ({ transcript }) => {
        setListening(false);
        setHeard(transcript);
        const match = detectSpokenLanguage(transcript);
        if (match) {
          choose(match);
        } else if (transcript) {
          setStatusNote(transcript);
        }
      },
      onError: () => {
        setListening(false);
        setStatusNote(strings.micUnsupported);
      },
    });
    if (!listener.supported) {
      setStatusNote(strings.micUnsupported);
      return;
    }
    listenerRef.current = listener;
    setListening(true);
  };

  return (
    <section className="main-content" aria-labelledby="lang-heading">
      <div className="language-layout">
        <div className="card">
          <div className="card-header">
            <div className="card-title-group">
              <span className="icon-badge">
                <GlobeIcon size={24} />
              </span>
              <h2 id="lang-heading" className="screen-heading">
                {strings.pickLanguageTitle}
              </h2>
            </div>
          </div>
          <p className="lead-text">{strings.pickLanguagePrompt}</p>

          <div className="lang-grid" role="group" aria-label={strings.pickLanguageTitle}>
            {LANGUAGES.map((item) => {
              const active = currentLang === item.code;
              return (
                <button
                  key={item.code}
                  type="button"
                  className={`lang-btn ${active ? "lang-btn--active" : ""}`}
                  aria-label={`${item.native} (${item.english})`}
                  aria-pressed={active}
                  onClick={() => choose(item.code)}
                >
                  <span className="lang-btn-info">
                    <span className="lang-btn-native">{item.native}</span>
                    <span className="lang-btn-sub">{item.english}</span>
                  </span>
                  {active ? (
                    <span className="lang-check" aria-hidden="true">
                      <CheckIcon size={22} />
                    </span>
                  ) : (
                    <span className="lang-code-pill">{item.code}</span>
                  )}
                </button>
              );
            })}
          </div>

          {currentLang === "bho" && (
            <div className="notice-bar" role="status">
              <AlertIcon size={22} />
              <span>{getStrings("bho").bhojpuriNote}</span>
            </div>
          )}
        </div>

        <div className="card card--straw">
          <div className="card-header">
            <div className="card-title-group">
              <span className="icon-badge">
                <MicIcon size={22} />
              </span>
              <h3 className="card-title">{strings.speakLanguage}</h3>
            </div>
          </div>
          <button
            type="button"
            className={`mic-small ${listening ? "mic-small--listening" : ""}`}
            aria-label={listening ? strings.listening : strings.speakLanguage}
            aria-pressed={listening}
            onClick={toggleVoicePick}
          >
            <MicIcon size={26} />
            <span>{listening ? strings.listening : strings.speakLanguage}</span>
          </button>

          <button
            type="button"
            className="btn-quiet btn-full"
            aria-label={strings.speakAgain}
            onClick={() =>
              speakText(strings.pickLanguagePrompt, currentLang || "ta", {
                sarvamEnabled,
                onFallback,
              })
            }
          >
            <SpeakerIcon size={24} />
            <span>{strings.speakAgain}</span>
          </button>

          {(heard || statusNote) && (
            <div className="transcript-box" aria-live="polite">
              {heard || statusNote}
            </div>
          )}
        </div>
      </div>
    </section>
  );
}
