import React, { useEffect, useState } from "react";
import { LANGUAGES, detectSpokenLanguage, getStrings } from "./i18n/strings";
import {
  getHealth,
  requestCallback,
  sendQuery,
  submitCorrection,
} from "./services/api";
import { speakText } from "./services/speech";
import {
  getLastAnswer,
  getSavedDistrict,
  getSavedLanguage,
  saveDistrict,
  saveLanguage,
  saveLastAnswer,
} from "./services/storage";
import LandingScreen from "./screens/LandingScreen";
import LanguageScreen from "./screens/LanguageScreen";
import HomeScreen from "./screens/HomeScreen";
import RemindersScreen from "./screens/RemindersScreen";
import MarketWeatherScreen from "./screens/MarketWeatherScreen";
import OrganicScreen from "./screens/OrganicScreen";
import NatureBackdrop from "./components/NatureBackdrop";
import {
  AlertIcon,
  BellIcon,
  BrandEmblemIcon,
  GlobeIcon,
  HomeIcon,
  LeafIcon,
  MarketIcon,
  PhoneIcon,
  SpeakerIcon,
} from "./components/Icons";

export default function App() {
  const initialSavedLang = getSavedLanguage();
  const [lang, setLang] = useState(initialSavedLang || "ta");
  const [hasSavedLang, setHasSavedLang] = useState(Boolean(initialSavedLang));
  const [screen, setScreen] = useState("landing");
  const [sarvamEnabled, setSarvamEnabled] = useState(false);
  const [healthReady, setHealthReady] = useState(false);
  const [fallbackActive, setFallbackActive] = useState(false);
  const [isOffline, setIsOffline] = useState(
    typeof navigator !== "undefined" ? !navigator.onLine : false
  );
  const [loading, setLoading] = useState(false);
  const [attempt, setAttempt] = useState(1);
  const [greetOnMount, setGreetOnMount] = useState(Boolean(initialSavedLang));
  const [answerResult, setAnswerResult] = useState(null);
  const [lastSubstantiveQuery, setLastSubstantiveQuery] = useState(null);
  const [lastCachedAnswer, setLastCachedAnswer] = useState(() => getLastAnswer());
  const [district, setDistrict] = useState(() => getSavedDistrict());
  const [errorMsg, setErrorMsg] = useState("");

  const strings = getStrings(lang);

  useEffect(() => {
    document.documentElement.lang = lang === "bho" ? "hi" : lang;
  }, [lang]);

  useEffect(() => {
    getHealth()
      .then((data) => {
        const enabled = Boolean(data.sarvam_enabled);
        setSarvamEnabled(enabled);
        setFallbackActive(!enabled);
        setHealthReady(true);
      })
      .catch(() => {
        setFallbackActive(true);
        setHealthReady(true);
      });

    const handleOnline = () => setIsOffline(false);
    const handleOffline = () => setIsOffline(true);
    window.addEventListener("online", handleOnline);
    window.addEventListener("offline", handleOffline);
    return () => {
      window.removeEventListener("online", handleOnline);
      window.removeEventListener("offline", handleOffline);
    };
  }, []);

  const handleSelectLanguage = (code) => {
    saveLanguage(code);
    setLang(code);
    setHasSavedLang(true);
    setGreetOnMount(true);
    setScreen("home");
  };

  const handleLandingLangChange = (code) => {
    saveLanguage(code);
    setLang(code);
    setHasSavedLang(true);
  };

  const handleQuerySubmit = async ({
    transcript = "",
    confidence = 1.0,
    photo = null,
    confirmed = false,
    forcedIntent = null,
    districtOverride = "",
    attemptOverride = null,
  }) => {
    if (!hasSavedLang && !photo) {
      const spokenLang = detectSpokenLanguage(transcript);
      if (spokenLang) {
        handleSelectLanguage(spokenLang);
        return;
      }
    }

    setLoading(true);
    setErrorMsg("");
    const currentAttempt = attemptOverride ?? attempt;
    try {
      const data = await sendQuery({
        transcript,
        confidence,
        language: lang,
        district: districtOverride || district,
        photo,
        confirmed,
        attempt: currentAttempt,
        forcedIntent,
      });
      if (data.speech) {
        setFallbackActive(Boolean(data.speech.tts_fallback));
      }
      if (data.district) {
        setDistrict(data.district);
        saveDistrict(data.district);
      }
      setAnswerResult(data);
      if (data.status !== "ask_correction" && data.transcript) {
        setLastSubstantiveQuery(data);
      }
      saveLastAnswer(data);
      setLastCachedAnswer(data);
      if (data.status === "answered") {
        setAttempt(1);
      }
      setScreen("home");
    } catch (err) {
      setErrorMsg(err.message || strings.offlineNotice);
      if (lastCachedAnswer && !navigator.onLine) {
        setIsOffline(true);
      }
    } finally {
      setLoading(false);
    }
  };

  const handleEnterApp = (targetScreen = "home", initialQuestion = "") => {
    saveLanguage(lang);
    setHasSavedLang(true);
    setScreen(targetScreen);
    if (initialQuestion) {
      setGreetOnMount(false);
      handleQuerySubmit({
        transcript: initialQuestion,
        confidence: 1.0,
        attemptOverride: 1,
      });
    } else if (targetScreen === "home") {
      setGreetOnMount(true);
    }
  };

  const handleConfirmYes = (prevResult) => {
    handleQuerySubmit({
      transcript: prevResult.transcript,
      confidence: 1.0,
      confirmed: true,
      attempt: 1,
    });
  };

  const handleConfirmNo = (prevResult) => {
    const nextAttempt = attempt + 1;
    setAttempt(nextAttempt);
    if (nextAttempt >= 2) {
      handleQuerySubmit({
        transcript: prevResult.transcript,
        confidence: 0.3,
        confirmed: false,
        attempt: 2,
      });
    } else {
      setAnswerResult(null);
      setScreen("home");
    }
  };

  const handleSubmitCorrection = async ({ phrase, wrongIntent, correctIntent, queryId }) => {
    const usePrev = answerResult?.needs_correction && lastSubstantiveQuery?.transcript;
    const targetPhrase = usePrev ? lastSubstantiveQuery.transcript : phrase;
    const targetWrongIntent = usePrev ? lastSubstantiveQuery.intent || "unclear" : wrongIntent;
    const targetQueryId = usePrev ? lastSubstantiveQuery.query_id : queryId;
    const resp = await submitCorrection({
      phrase: targetPhrase,
      wrongIntent: targetWrongIntent,
      correctIntent,
      language: lang,
      queryId: targetQueryId,
    });
    if (resp.reanswered) {
      setAnswerResult(resp.reanswered);
      saveLastAnswer(resp.reanswered);
      setLastCachedAnswer(resp.reanswered);
    } else {
      setAnswerResult((prev) => (prev ? { ...prev, answer: resp.confirmation, speech: resp.speech } : prev));
    }
  };

  const handleRequestCallback = (payload) => {
    return requestCallback({ ...payload, language: lang });
  };

  const currentLangMeta = LANGUAGES.find((l) => l.code === lang) || LANGUAGES[0];
  const navItems = [
    { id: "home", label: strings.navHome, Icon: HomeIcon },
    { id: "market", label: strings.navMarket, Icon: MarketIcon },
    { id: "organic", label: strings.navOrganic, Icon: LeafIcon },
    { id: "reminders", label: strings.navReminders, Icon: BellIcon },
    { id: "language", label: strings.changeLanguage, Icon: GlobeIcon },
  ];
  const mobileNavItems = navItems.slice(0, 4);

  const screenTitles = {
    home: strings.navHome,
    market: strings.marketTitle,
    organic: strings.organicTitle,
    reminders: strings.remindersTitle,
    language: strings.pickLanguageTitle,
  };

  const activeNavItem = navItems.find((item) => item.id === screen) || navItems[0];
  const TopbarIcon = activeNavItem.Icon;

  if (screen === "landing") {
    return (
      <div className="landing-page-root">
        <NatureBackdrop />
        <LandingScreen
          lang={lang}
          onChangeLang={handleLandingLangChange}
          onEnter={handleEnterApp}
        />
      </div>
    );
  }

  return (
    <div className="app-shell">
      <NatureBackdrop />

      <aside className="desktop-sidebar" aria-label="Sidebar">
        <div>
          <button
            type="button"
            className="sidebar-brand-card sidebar-brand-btn"
            aria-label={strings.landingHomeLink}
            onClick={() => setScreen("landing")}
          >
            <div className="sidebar-brand-emblem">
              <BrandEmblemIcon size={28} />
            </div>
            <div style={{ textAlign: "left" }}>
              <h1 className="brand-title">{strings.appName}</h1>
              <span className="brand-sub">{currentLangMeta.native}</span>
            </div>
          </button>

          <nav className="sidebar-nav" aria-label="Primary navigation">
            {navItems.map(({ id, label, Icon }) => (
              <button
                key={id}
                type="button"
                className={`sidebar-btn ${screen === id ? "sidebar-btn--active" : ""}`}
                aria-label={label}
                aria-current={screen === id ? "page" : undefined}
                onClick={() => setScreen(id)}
              >
                <Icon size={24} />
                <span>{label}</span>
              </button>
            ))}
          </nav>
        </div>

        <div className="sidebar-footer">
          {fallbackActive && (
            <div className="notice-bar sidebar-notice" role="status">
              <AlertIcon size={20} />
              <span>{strings.fallbackNotice}</span>
            </div>
          )}

          {lastCachedAnswer && (
            <button
              type="button"
              className="btn-quiet btn-full"
              aria-label={strings.replayLastAnswer}
              onClick={() => {
                setAnswerResult(lastCachedAnswer);
                setScreen("home");
              }}
            >
              <SpeakerIcon size={24} />
              <span>{strings.replayLastAnswer}</span>
            </button>
          )}

          <div className="helpline-mini">
            <div className="helpline-header">
              <PhoneIcon size={20} />
              <span>{strings.callCenterLabel}</span>
            </div>
            <a href="tel:18001801551" className="helpline-number">
              1800-180-1551
            </a>
          </div>
        </div>
      </aside>

      <div className="workspace-col">
        <header className="desktop-topbar">
          <div className="topbar-title-group">
            <span className="icon-badge">
              <TopbarIcon size={22} />
            </span>
            <h2 className="topbar-title">{screenTitles[screen] || strings.appName}</h2>
          </div>
          <div className="topbar-langs" role="group" aria-label={strings.changeLanguage}>
            {LANGUAGES.map((item) => (
              <button
                key={item.code}
                type="button"
                className={`topbar-lang-btn ${lang === item.code ? "topbar-lang-btn--active" : ""}`}
                aria-label={`${item.native} (${item.english})`}
                aria-pressed={lang === item.code}
                onClick={() => handleSelectLanguage(item.code)}
              >
                {item.native}
              </button>
            ))}
          </div>
        </header>

        <header className="mobile-header">
          <button
            type="button"
            className="mobile-brand-btn"
            aria-label={strings.landingHomeLink}
            onClick={() => setScreen("landing")}
          >
            <span className="icon-badge">
              <BrandEmblemIcon size={22} />
            </span>
            <span className="brand-title">{strings.appName}</span>
          </button>
          <button
            type="button"
            className="lang-pill"
            aria-label={`${strings.changeLanguage}: ${currentLangMeta.native}`}
            onClick={() => setScreen("language")}
          >
            <GlobeIcon size={20} />
            <span>{currentLangMeta.native}</span>
          </button>
        </header>

        <nav className="tablet-nav" aria-label="Tablet navigation">
          {navItems.map(({ id, label, Icon }) => (
            <button
              key={id}
              type="button"
              className={`tablet-nav-btn ${screen === id ? "tablet-nav-btn--active" : ""}`}
              aria-label={label}
              aria-current={screen === id ? "page" : undefined}
              onClick={() => setScreen(id)}
            >
              <Icon size={22} />
              <span>{label}</span>
            </button>
          ))}
        </nav>

        {!hasSavedLang && screen === "home" && (
          <div className="workspace-banner-wrap">
            <div className="card card--straw" role="region" aria-label={strings.pickLanguageTitle}>
              <div className="card-header">
                <div className="card-title-group">
                  <span className="icon-badge">
                    <GlobeIcon size={20} />
                  </span>
                  <strong className="card-title">{strings.pickLanguageTitle}</strong>
                </div>
                <button
                  type="button"
                  className="btn-quiet"
                  aria-label={strings.speakAgain}
                  onClick={() =>
                    speakText(strings.pickLanguagePrompt, lang, {
                      sarvamEnabled,
                      onFallback: () => setFallbackActive(true),
                    })
                  }
                >
                  <SpeakerIcon size={24} />
                </button>
              </div>
              <div className="topic-grid">
                {LANGUAGES.map((item) => (
                  <button
                    key={item.code}
                    type="button"
                    className="btn-turmeric"
                    aria-label={`${item.native} (${item.english})`}
                    onClick={() => handleSelectLanguage(item.code)}
                  >
                    {item.native}
                  </button>
                ))}
              </div>
            </div>
          </div>
        )}

        {errorMsg && (
          <div className="workspace-banner-wrap">
            <div className="notice-bar notice-bar--offline" role="alert">
              <AlertIcon size={22} />
              <span>{errorMsg}</span>
            </div>
          </div>
        )}

        <main className="workspace-main">
          {screen === "language" && (
            <LanguageScreen
              currentLang={lang}
              sarvamEnabled={sarvamEnabled}
              onSelect={handleSelectLanguage}
              onFallback={() => setFallbackActive(true)}
            />
          )}

          {screen === "home" && (
            <HomeScreen
              lang={lang}
              sarvamEnabled={sarvamEnabled}
              fallbackActive={fallbackActive}
              isOffline={isOffline}
              lastCachedAnswer={lastCachedAnswer}
              answerResult={answerResult}
              loading={loading}
              greetOnMount={greetOnMount && healthReady}
              onGreeted={() => setGreetOnMount(false)}
              onSubmitQuery={handleQuerySubmit}
              onOpenLastCached={() => {
                if (lastCachedAnswer) {
                  setAnswerResult(lastCachedAnswer);
                }
              }}
              onConfirmYes={handleConfirmYes}
              onConfirmNo={handleConfirmNo}
              onSubmitCorrection={handleSubmitCorrection}
              onRequestCallback={handleRequestCallback}
              onFallback={() => setFallbackActive(true)}
            />
          )}

          {screen === "reminders" && (
            <RemindersScreen
              lang={lang}
              sarvamEnabled={sarvamEnabled}
              onFallback={() => setFallbackActive(true)}
            />
          )}

          {screen === "market" && (
            <MarketWeatherScreen
              lang={lang}
              sarvamEnabled={sarvamEnabled}
              onFallback={() => setFallbackActive(true)}
            />
          )}

          {screen === "organic" && (
            <OrganicScreen
              lang={lang}
              sarvamEnabled={sarvamEnabled}
              onFallback={() => setFallbackActive(true)}
              onAskQuestion={(questionText) =>
                handleQuerySubmit({
                  transcript: questionText,
                  confidence: 1.0,
                  attemptOverride: 1,
                })
              }
            />
          )}
        </main>
      </div>

      <nav className="bottom-nav" aria-label="Mobile navigation">
        {mobileNavItems.map(({ id, label, Icon }) => (
          <button
            key={id}
            type="button"
            className={`nav-btn ${screen === id ? "nav-btn--active" : ""}`}
            aria-label={label}
            aria-current={screen === id ? "page" : undefined}
            onClick={() => setScreen(id)}
          >
            <Icon size={24} />
            <span>{label}</span>
          </button>
        ))}
      </nav>
    </div>
  );
}
