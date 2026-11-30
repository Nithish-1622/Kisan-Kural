import React, { useEffect, useState } from "react";
import { getStrings } from "../i18n/strings";
import { getOrganicGuide } from "../services/api";
import { speakText, stopSpeaking } from "../services/speech";
import {
  AlertIcon,
  DropletIcon,
  LeafIcon,
  MicIcon,
  ShieldIcon,
  SpeakerIcon,
  SproutIcon,
} from "../components/Icons";

export default function OrganicScreen({ lang, sarvamEnabled, onFallback, onAskQuestion }) {
  const strings = getStrings(lang);
  const [category, setCategory] = useState("all");
  const [recipes, setRecipes] = useState([]);
  const [companions, setCompanions] = useState([]);
  const [selectedCrop, setSelectedCrop] = useState("tomato");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");
    getOrganicGuide({ lang, category })
      .then((data) => {
        if (!active) return;
        setRecipes(data.recipes || []);
        if (data.companions?.length) {
          setCompanions(data.companions);
        }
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
  }, [lang, category]);

  const activeCompanion =
    companions.find((c) => c.crop === selectedCrop) || companions[0] || null;

  const filters = [
    { id: "all", label: strings.organicAll, Icon: LeafIcon },
    { id: "soil", label: strings.organicSoil, Icon: SproutIcon },
    { id: "pest", label: strings.organicPest, Icon: ShieldIcon },
    { id: "fungal", label: strings.organicFungal, Icon: LeafIcon },
  ];

  const categoryLabel = (cat) => {
    const found = filters.find((f) => f.id === cat);
    return found ? found.label : cat;
  };

  const speakRecipe = (r) => {
    const text = `${r.title}. ${r.best_for} ${strings.ingredientsLabel}: ${r.ingredients}. ${strings.stepsLabel}: ${r.steps}`;
    speakText(text, lang, { sarvamEnabled, onFallback });
  };

  const speakCompanion = (c) => {
    const text = `${c.crop_name}. ${strings.companionCropLabel}: ${c.companion_crop}. ${strings.organicManureLabel}: ${c.organic_manure}. ${strings.wateringTipLabel}: ${c.watering_tip} ${strings.naturalDefenseLabel}: ${c.natural_defense}`;
    speakText(text, lang, { sarvamEnabled, onFallback });
  };

  return (
    <section className="main-content" aria-labelledby="organic-heading">
      <div className="screen-header">
        <h2 id="organic-heading" className="screen-heading">
          {strings.organicTitle}
        </h2>
        <div className="filter-row" role="group" aria-label={strings.organicTitle}>
          {filters.map(({ id, label, Icon }) => (
            <button
              key={id}
              type="button"
              className={category === id ? "btn-turmeric" : "btn-quiet"}
              aria-pressed={category === id}
              onClick={() => setCategory(id)}
            >
              <Icon size={20} />
              <span>{label}</span>
            </button>
          ))}
        </div>
      </div>

      {error && (
        <div className="notice-bar notice-bar--offline" role="alert">
          <AlertIcon size={22} />
          <span>{error}</span>
        </div>
      )}

      <div className="organic-grid">
        <div className="recipe-cards-grid">
          {loading ? (
            <div className="card">
              <span className="muted-text">{strings.thinking}</span>
            </div>
          ) : (
            recipes.map((r) => (
              <article key={r.id} className="card recipe-card">
                <div className="recipe-card-body">
                  <div className="card-header">
                    <div className="card-title-group">
                      <h3 className="card-title">{r.title}</h3>
                    </div>
                    <span className="category-pill">
                      <LeafIcon size={18} />
                      <span>{categoryLabel(r.category)}</span>
                    </span>
                  </div>
                  <p className="recipe-summary">{r.best_for}</p>
                  <div className="recipe-specs">
                    <div className="recipe-spec-box">
                      <strong>{strings.ingredientsLabel}</strong>
                      <span>{r.ingredients}</span>
                    </div>
                    <div className="recipe-spec-box">
                      <strong>{strings.stepsLabel}</strong>
                      <span>{r.steps}</span>
                    </div>
                  </div>
                </div>
                <div className="yes-no-row">
                  <button
                    type="button"
                    className="btn-turmeric"
                    aria-label={`${strings.listenRecipe}: ${r.title}`}
                    onClick={() => speakRecipe(r)}
                  >
                    <SpeakerIcon size={22} />
                    <span>{strings.listenRecipe}</span>
                  </button>
                  <button
                    type="button"
                    className="btn-paddy"
                    aria-label={`${strings.askAboutThis}: ${r.title}`}
                    onClick={() => onAskQuestion(r.ask_prompt)}
                  >
                    <MicIcon size={22} />
                    <span>{strings.askAboutThis}</span>
                  </button>
                </div>
              </article>
            ))
          )}
        </div>

        <div className="planner-sticky">
          <div className="card card--straw" aria-labelledby="companion-heading">
            <div className="card-header">
              <div className="card-title-group">
                <span className="icon-badge">
                  <SproutIcon size={20} />
                </span>
                <h3 id="companion-heading" className="card-title">
                  {strings.companionPlannerTitle}
                </h3>
              </div>
            </div>

            <div className="field-group">
              <label htmlFor="organic-crop-select" className="field-label">
                <LeafIcon size={18} />
                <span>{strings.cropLabel}</span>
              </label>
              <select
                id="organic-crop-select"
                className="field-select"
                value={selectedCrop}
                onChange={(e) => setSelectedCrop(e.target.value)}
                aria-label={strings.cropLabel}
              >
                {companions.map((c) => (
                  <option key={c.crop} value={c.crop}>
                    {c.crop_name}
                  </option>
                ))}
              </select>
            </div>

            {activeCompanion && (
              <>
                <div className="companion-item">
                  <span className="icon-badge">
                    <SproutIcon size={18} />
                  </span>
                  <div className="companion-item-body">
                    <strong>{strings.companionCropLabel}</strong>
                    <span>{activeCompanion.companion_crop}</span>
                  </div>
                </div>
                <div className="companion-item">
                  <span className="icon-badge">
                    <LeafIcon size={18} />
                  </span>
                  <div className="companion-item-body">
                    <strong>{strings.organicManureLabel}</strong>
                    <span>{activeCompanion.organic_manure}</span>
                  </div>
                </div>
                <div className="companion-item">
                  <span className="icon-badge icon-badge--warm">
                    <DropletIcon size={18} />
                  </span>
                  <div className="companion-item-body">
                    <strong>{strings.wateringTipLabel}</strong>
                    <span>{activeCompanion.watering_tip}</span>
                  </div>
                </div>
                <div className="companion-item">
                  <span className="icon-badge">
                    <ShieldIcon size={18} />
                  </span>
                  <div className="companion-item-body">
                    <strong>{strings.naturalDefenseLabel}</strong>
                    <span>{activeCompanion.natural_defense}</span>
                  </div>
                </div>

                <button
                  type="button"
                  className="btn-turmeric btn-full"
                  aria-label={`${strings.listenRecipe}: ${activeCompanion.crop_name}`}
                  onClick={() => speakCompanion(activeCompanion)}
                >
                  <SpeakerIcon size={24} />
                  <span>{strings.listenRecipe}</span>
                </button>
              </>
            )}
          </div>
        </div>
      </div>
    </section>
  );
}
