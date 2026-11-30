import React from "react";
import { LANGUAGES, getStrings } from "../i18n/strings";
import {
  ArrowRightIcon,
  BellIcon,
  BrandEmblemIcon,
  GlobeIcon,
  LeafIcon,
  MarketIcon,
  MicIcon,
  PhoneIcon,
  ShieldIcon,
  SparkleIcon,
  SpeakerIcon,
  SproutIcon,
  SunIcon,
} from "../components/Icons";

const FEATURE_ICONS = {
  voice: MicIcon,
  market: MarketIcon,
  organic: LeafIcon,
  reminders: BellIcon,
};

export default function LandingScreen({ lang, onChangeLang, onEnter }) {
  const strings = getStrings(lang);

  return (
    <div className="landing-shell">
      <header className="landing-header">
        <div className="landing-brand">
          <span className="landing-brand-emblem">
            <BrandEmblemIcon size={28} />
          </span>
          <div>
            <div className="brand-title">{strings.appName}</div>
            <div className="muted-text">{strings.landingBadge}</div>
          </div>
        </div>

        <div className="landing-header-actions">
          <div className="topbar-langs" role="group" aria-label={strings.changeLanguage}>
            {LANGUAGES.map((item) => (
              <button
                key={item.code}
                type="button"
                className={`topbar-lang-btn ${lang === item.code ? "topbar-lang-btn--active" : ""}`}
                aria-label={`${item.native} (${item.english})`}
                aria-pressed={lang === item.code}
                onClick={() => onChangeLang(item.code)}
              >
                {item.native}
              </button>
            ))}
          </div>

          <button
            type="button"
            className="btn-paddy"
            aria-label={strings.landingCtaStart}
            onClick={() => onEnter("home")}
          >
            <MicIcon size={22} />
            <span>{strings.landingCtaStart}</span>
            <ArrowRightIcon size={20} />
          </button>
        </div>
      </header>

      <main className="landing-main" role="main">
        <section className="landing-hero" aria-labelledby="landing-headline">
          <div className="landing-hero-copy">
            <span className="category-pill">
              <SparkleIcon size={18} />
              <span>{strings.landingBadge}</span>
            </span>

            <h1 id="landing-headline" className="landing-headline">
              {strings.landingHeadline}
            </h1>

            <p className="landing-subhead">{strings.landingSubhead}</p>

            <div className="landing-cta-row">
              <button
                type="button"
                className="btn-paddy"
                aria-label={strings.landingCtaStart}
                onClick={() => onEnter("home")}
              >
                <MicIcon size={24} />
                <span>{strings.landingCtaStart}</span>
              </button>

              <button
                type="button"
                className="btn-turmeric"
                aria-label={strings.landingCtaOrganic}
                onClick={() => onEnter("organic")}
              >
                <LeafIcon size={22} />
                <span>{strings.landingCtaOrganic}</span>
              </button>

              <button
                type="button"
                className="btn-quiet"
                aria-label={strings.landingCtaMarket}
                onClick={() => onEnter("market")}
              >
                <MarketIcon size={22} />
                <span>{strings.landingCtaMarket}</span>
              </button>
            </div>

            <div className="landing-lang-bar">
              <div className="field-label">
                <GlobeIcon size={20} />
                <span>{strings.landingLangLabel}</span>
              </div>
              <div className="landing-lang-chips" role="group" aria-label={strings.landingLangLabel}>
                {LANGUAGES.map((item) => (
                  <button
                    key={item.code}
                    type="button"
                    className={`chip-btn ${lang === item.code ? "chip-btn--active" : ""}`}
                    aria-pressed={lang === item.code}
                    onClick={() => onChangeLang(item.code)}
                  >
                    {item.native}
                  </button>
                ))}
              </div>
            </div>
          </div>

          <div className="card landing-preview-card" aria-label={strings.landingPreviewTitle}>
            <div className="card-header">
              <div className="card-title-group">
                <span className="icon-badge">
                  <SpeakerIcon size={20} />
                </span>
                <strong className="card-title">{strings.landingPreviewTitle}</strong>
              </div>
              <span className="live-badge">
                <span className="status-dot" aria-hidden="true" />
                <span>{strings.landingPreviewTag}</span>
              </span>
            </div>

            <div className="landing-preview-mic">
              <span className="landing-preview-mic-ring" aria-hidden="true">
                <MicIcon size={30} />
              </span>
              <div className="landing-preview-reply">
                <div className="row-title">{strings.samples[0]}</div>
                <p className="muted-text" style={{ margin: 0 }}>
                  {strings.landingPreviewReply}
                </p>
              </div>
            </div>

            <div className="landing-preview-samples">
              {strings.samples.slice(0, 3).map((sample) => (
                <button
                  key={sample}
                  type="button"
                  className="sample-quick-btn"
                  aria-label={sample}
                  onClick={() => onEnter("home", sample)}
                >
                  <span>{sample}</span>
                  <ArrowRightIcon size={20} />
                </button>
              ))}
            </div>

            <div className="landing-preview-tiles">
              <button type="button" className="landing-tile-btn" onClick={() => onEnter("market")}>
                <span className="icon-badge">
                  <MarketIcon size={20} />
                </span>
                <span>{strings.navMarket}</span>
              </button>
              <button type="button" className="landing-tile-btn" onClick={() => onEnter("market")}>
                <span className="icon-badge icon-badge--warm">
                  <SunIcon size={20} />
                </span>
                <span>{strings.topics.weather}</span>
              </button>
              <button type="button" className="landing-tile-btn" onClick={() => onEnter("organic")}>
                <span className="icon-badge">
                  <SproutIcon size={20} />
                </span>
                <span>{strings.navOrganic}</span>
              </button>
            </div>
          </div>
        </section>

        <section className="landing-section" aria-labelledby="landing-features-title">
          <h2 id="landing-features-title" className="screen-heading">
            {strings.landingFeaturesTitle}
          </h2>
          <div className="landing-features-grid">
            {strings.landingFeatures.map((feat) => {
              const Icon = FEATURE_ICONS[feat.id] || LeafIcon;
              return (
                <button
                  key={feat.id}
                  type="button"
                  className="card landing-feature-card"
                  onClick={() => onEnter(feat.target)}
                >
                  <div className="card-header" style={{ width: "100%" }}>
                    <div className="card-title-group">
                      <span className="icon-badge">
                        <Icon size={22} />
                      </span>
                      <span className="card-title">{feat.title}</span>
                    </div>
                    <ArrowRightIcon size={20} />
                  </div>
                  <p className="muted-text" style={{ margin: 0, textAlign: "left" }}>
                    {feat.desc}
                  </p>
                </button>
              );
            })}
          </div>
        </section>

        <section className="landing-section" aria-labelledby="landing-steps-title">
          <h2 id="landing-steps-title" className="screen-heading">
            {strings.landingStepsTitle}
          </h2>
          <div className="landing-steps-grid">
            {strings.landingSteps.map((step) => (
              <div key={step.num} className="card card--straw landing-step-card">
                <div className="landing-step-top">
                  <span className="landing-step-num data-meta">{step.num}</span>
                  <strong className="card-title">{step.title}</strong>
                </div>
                <p className="muted-text" style={{ margin: 0 }}>
                  {step.desc}
                </p>
              </div>
            ))}
          </div>
        </section>

        <section className="card landing-footer" aria-label={strings.landingFooterTitle}>
          <div className="landing-footer-copy">
            <div className="card-title-group">
              <span className="icon-badge icon-badge--alert">
                <ShieldIcon size={22} />
              </span>
              <strong className="card-title">{strings.landingFooterTitle}</strong>
            </div>
            <div className="muted-text data-meta">{strings.landingFooterSub}</div>
          </div>

          <div className="landing-footer-actions">
            <a href="tel:18001801551" className="btn-link btn-quiet">
              <PhoneIcon size={22} />
              <span className="data-meta">1800-180-1551</span>
            </a>
            <button
              type="button"
              className="btn-paddy"
              onClick={() => onEnter("home")}
            >
              <MicIcon size={22} />
              <span>{strings.landingCtaStart}</span>
              <ArrowRightIcon size={20} />
            </button>
          </div>
        </section>
      </main>
    </div>
  );
}
