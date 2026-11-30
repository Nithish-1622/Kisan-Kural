import React, { useEffect, useState } from "react";
import { getStrings } from "../i18n/strings";
import { getMandiPrices, getWeather } from "../services/api";
import { speakText, stopSpeaking } from "../services/speech";
import {
  AlertIcon,
  CloudIcon,
  MapPinIcon,
  RainIcon,
  SpeakerIcon,
  SproutIcon,
  SunIcon,
  TrendIcon,
} from "../components/Icons";

const DISTRICTS = [
  "Coimbatore",
  "Erode",
  "Salem",
  "Chennai",
  "Madurai",
  "Tiruchirappalli",
  "Thanjavur",
  "Vellore",
  "Tirunelveli",
  "Nashik",
  "Pune",
  "Nagpur",
  "Kolhapur",
  "Patna",
  "Muzaffarpur",
  "Gaya",
  "Bhagalpur",
];

const CROPS = [
  "tomato",
  "onion",
  "potato",
  "brinjal",
  "chilli",
  "paddy",
  "banana",
  "carrot",
  "cabbage",
  "garlic",
  "coconut",
  "turmeric",
];

function WeatherIcon({ condition }) {
  if (condition === "heavy_rain" || condition === "light_rain") return <RainIcon size={22} />;
  if (condition === "cloudy") return <CloudIcon size={22} />;
  return <SunIcon size={22} />;
}

export default function MarketWeatherScreen({ lang, sarvamEnabled, onFallback }) {
  const strings = getStrings(lang);
  const [district, setDistrict] = useState(
    lang === "mr" ? "Nashik" : lang === "hi" ? "Patna" : lang === "bho" ? "Muzaffarpur" : "Coimbatore"
  );
  const [crop, setCrop] = useState("tomato");
  const [mandis, setMandis] = useState([]);
  const [weatherDays, setWeatherDays] = useState([]);
  const [isDemo, setIsDemo] = useState(false);
  const [cropLabel, setCropLabel] = useState("tomato");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");
    Promise.all([
      getMandiPrices({ crop, district, lang }),
      getWeather({ district, days: 2 }),
    ])
      .then(([mRes, wRes]) => {
        if (!active) return;
        setMandis(mRes.mandis || []);
        setWeatherDays(wRes.days || []);
        setIsDemo(Boolean(mRes.demo || wRes.demo));
        setCropLabel(mRes.crop_labels?.[lang] || crop);
      })
      .catch((err) => {
        if (active) setError(err.message);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
      stopSpeaking();
    };
  }, [district, crop, lang]);

  const hasRainAlert = weatherDays.some((d) => (d.alerts || []).includes("heavy_rain"));
  const hasHeatAlert = weatherDays.some((d) => (d.alerts || []).includes("heat"));

  const handleReadAloud = () => {
    const mandiPart = mandis.length
      ? mandis.map((m) => `${m.mandi_local || m.mandi} ₹${m.price_per_quintal}`).join(", ")
      : strings.noMandiToday;
    const weatherPart = weatherDays
      .map((d) => `${d.date}: ${d.condition}, ${d.tmax_c}°C, ${d.rain_mm} mm`)
      .join(". ");
    speakText(`${district} ${cropLabel}: ${mandiPart}. ${weatherPart}`, lang, {
      sarvamEnabled,
      onFallback,
    });
  };

  return (
    <section className="main-content" aria-labelledby="market-heading">
      <div className="screen-header">
        <h2 id="market-heading" className="screen-heading">
          {strings.marketTitle}
        </h2>
        <span className={isDemo ? "demo-badge" : "live-badge"}>
          {isDemo ? <AlertIcon size={20} /> : <span className="status-dot" aria-hidden="true" />}
          <span>{isDemo ? strings.demoBadge : strings.liveDataBadge}</span>
        </span>
      </div>

      {error && (
        <div className="notice-bar notice-bar--offline" role="alert">
          <AlertIcon size={22} />
          <span>{error}</span>
        </div>
      )}

      {hasRainAlert && (
        <div className="notice-bar notice-bar--safety" role="alert">
          <AlertIcon size={22} />
          <span>{strings.rainAlertText}</span>
        </div>
      )}

      {hasHeatAlert && (
        <div className="notice-bar notice-bar--safety" role="alert">
          <AlertIcon size={22} />
          <span>{strings.heatAlertText}</span>
        </div>
      )}

      <div className="card">
        <div className="market-toolbar">
          <div className="field-group">
            <label htmlFor="market-district" className="field-label">
              <MapPinIcon size={20} />
              <span>{strings.districtLabel}</span>
            </label>
            <select
              id="market-district"
              className="field-select"
              value={district}
              onChange={(e) => setDistrict(e.target.value)}
              aria-label={strings.districtLabel}
            >
              {DISTRICTS.map((d) => (
                <option key={d} value={d}>
                  {d}
                </option>
              ))}
            </select>
          </div>

          <div className="field-group">
            <label htmlFor="market-crop" className="field-label">
              <SproutIcon size={20} />
              <span>{strings.cropLabel}</span>
            </label>
            <select
              id="market-crop"
              className="field-select"
              value={crop}
              onChange={(e) => setCrop(e.target.value)}
              aria-label={strings.cropLabel}
            >
              {CROPS.map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </select>
          </div>

          <button
            type="button"
            className="btn-turmeric"
            aria-label={strings.readAloudMarket}
            onClick={handleReadAloud}
          >
            <SpeakerIcon size={24} />
            <span>{strings.readAloudMarket}</span>
          </button>
        </div>

        <div className="district-chips" role="group" aria-label={strings.districtLabel}>
          {["Coimbatore", "Erode", "Salem", "Nashik", "Patna", "Muzaffarpur"].map((d) => (
            <button
              key={d}
              type="button"
              className={`chip-btn ${district === d ? "chip-btn--active" : ""}`}
              aria-pressed={district === d}
              onClick={() => setDistrict(d)}
            >
              {d}
            </button>
          ))}
        </div>
      </div>

      <div className="demo-data-grid">
        <div className="card" aria-label={strings.topics.price}>
          <div className="card-header">
            <div className="card-title-group">
              <span className="icon-badge">
                <TrendIcon size={20} />
              </span>
              <h3 className="card-title">
                {strings.topics.price} ({cropLabel})
              </h3>
            </div>
          </div>
          {loading ? (
            <span className="muted-text">{strings.thinking}</span>
          ) : mandis.length === 0 ? (
            <span className="muted-text">{strings.noMandiToday}</span>
          ) : (
            mandis.map((m) => (
              <div key={`${m.mandi}-${m.district}`} className="mandi-row">
                <div>
                  <div className="row-title">{m.mandi_local || m.mandi}</div>
                  {m.min_price && m.max_price && (
                    <div className="muted-text data-meta">
                      ₹{m.min_price}–₹{m.max_price}
                    </div>
                  )}
                </div>
                <span className="price-tag">₹{m.price_per_quintal} / q</span>
              </div>
            ))
          )}
        </div>

        <div className="card" aria-label={strings.topics.weather}>
          <div className="card-header">
            <div className="card-title-group">
              <span className="icon-badge icon-badge--warm">
                <SunIcon size={20} />
              </span>
              <h3 className="card-title">
                {strings.topics.weather} ({district})
              </h3>
            </div>
          </div>
          {loading ? (
            <span className="muted-text">{strings.thinking}</span>
          ) : (
            weatherDays.map((d) => (
              <div key={d.date} className="weather-row">
                <div className="weather-info">
                  <span className="icon-badge">
                    <WeatherIcon condition={d.condition} />
                  </span>
                  <div>
                    <div className="row-title data-meta">{d.date}</div>
                    <div className="muted-text">{d.condition}</div>
                  </div>
                </div>
                <span className="price-tag">
                  {d.tmin_c}°–{d.tmax_c}°C • {d.rain_mm} mm
                </span>
              </div>
            ))
          )}
        </div>
      </div>
    </section>
  );
}
