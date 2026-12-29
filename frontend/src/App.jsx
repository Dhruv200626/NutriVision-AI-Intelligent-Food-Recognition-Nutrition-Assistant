import { useEffect, useRef, useState } from "react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";

function App() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState("");
  const [quantity, setQuantity] = useState(1);
  const [size, setSize] = useState("medium");

  const [analysis, setAnalysis] = useState(null);
  const [history, setHistory] = useState([]);
  const [summary, setSummary] = useState(null);

  const [loading, setLoading] = useState(false);
  const [loadingHistory, setLoadingHistory] = useState(false);
  const [error, setError] = useState("");

  const fileInputRef = useRef(null);

  // ----------------------------------------------------------
  // LOAD DASHBOARD DATA
  // ----------------------------------------------------------

  useEffect(() => {
    loadDashboard();
    loadHistory();
  }, []);

  async function loadDashboard() {
    try {
      const response = await fetch(
        `${API_URL}/api/dashboard/today`
      );

      if (!response.ok) {
        throw new Error("Could not load dashboard");
      }

      const data = await response.json();

      setSummary(data.summary);
    } catch (err) {
      console.error(err);
    }
  }

  async function loadHistory() {
    setLoadingHistory(true);

    try {
      const response = await fetch(
        `${API_URL}/api/history`
      );

      if (!response.ok) {
        throw new Error("Could not load history");
      }

      const data = await response.json();

      setHistory(data.history || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoadingHistory(false);
    }
  }

  // ----------------------------------------------------------
  // SELECT IMAGE
  // ----------------------------------------------------------

  function handleFileChange(event) {
    const selectedFile = event.target.files?.[0];

    if (!selectedFile) {
      return;
    }

    if (!selectedFile.type.startsWith("image/")) {
      setError("Please select an image.");
      return;
    }

    setFile(selectedFile);
    setError("");
    setAnalysis(null);

    const imageURL = URL.createObjectURL(
      selectedFile
    );

    setPreview(imageURL);
  }

  // ----------------------------------------------------------
  // ANALYZE FOOD
  // ----------------------------------------------------------

  async function analyzeFood() {
    if (!file) {
      setError("Please select a food image first.");
      return;
    }

    setLoading(true);
    setError("");
    setAnalysis(null);

    try {
      const formData = new FormData();

      formData.append("file", file);
      formData.append(
        "quantity",
        quantity
      );
      formData.append(
        "size",
        size
      );

      const response = await fetch(
        `${API_URL}/api/analyze`,
        {
          method: "POST",
          body: formData,
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail ||
            "Food analysis failed."
        );
      }

      setAnalysis(data);

      // Refresh dashboard
      await loadDashboard();

      // Refresh history
      await loadHistory();

    } catch (err) {
      setError(
        err.message ||
          "Something went wrong."
      );
    } finally {
      setLoading(false);
    }
  }

  // ----------------------------------------------------------
  // DELETE HISTORY ITEM
  // ----------------------------------------------------------

  async function deleteHistory(id) {
    try {
      const response = await fetch(
        `${API_URL}/api/history/${id}`,
        {
          method: "DELETE",
        }
      );

      if (!response.ok) {
        throw new Error(
          "Could not delete history."
        );
      }

      await loadHistory();
      await loadDashboard();

    } catch (err) {
      setError(err.message);
    }
  }

  // ----------------------------------------------------------
  // CLEAR HISTORY
  // ----------------------------------------------------------

  async function clearHistory() {
    const confirmed = window.confirm(
      "Delete all food history?"
    );

    if (!confirmed) {
      return;
    }

    try {
      const response = await fetch(
        `${API_URL}/api/history`,
        {
          method: "DELETE",
        }
      );

      if (!response.ok) {
        throw new Error(
          "Could not clear history."
        );
      }

      setHistory([]);

      await loadDashboard();

    } catch (err) {
      setError(err.message);
    }
  }

  // ----------------------------------------------------------
  // FORMAT DATE
  // ----------------------------------------------------------

  function formatDate(dateString) {
    if (!dateString) {
      return "";
    }

    const date = new Date(dateString);

    return date.toLocaleString(
      "en-IN",
      {
        day: "2-digit",
        month: "short",
        hour: "2-digit",
        minute: "2-digit",
      }
    );
  }

  // ----------------------------------------------------------
  // NUMBER FORMAT
  // ----------------------------------------------------------

  function number(value) {
    return Number(value || 0).toFixed(1);
  }

  // ----------------------------------------------------------
  // RENDER
  // ----------------------------------------------------------

  return (
    <div className="app">

      {/* ================================================== */}
      {/* HEADER */}
      {/* ================================================== */}

      <header className="header">

        <div className="brand">

          <div className="brand-icon">
            N
          </div>

          <div>
            <h1>
              NutriVision AI
            </h1>

            <p>
              Intelligent Food Tracker
            </p>
          </div>

        </div>

        <div className="status">

          <span className="status-dot"></span>

          AI Online

        </div>

      </header>


      {/* ================================================== */}
      {/* MAIN */}
      {/* ================================================== */}

      <main className="container">

        {/* ================================================= */}
        {/* DASHBOARD SUMMARY */}
        {/* ================================================= */}

        <section className="section">

          <div className="section-title">

            <div>
              <p className="eyebrow">
                DAILY OVERVIEW
              </p>

              <h2>
                Today's Nutrition
              </h2>
            </div>

          </div>


          <div className="stats-grid">

            <StatCard
              icon="🔥"
              label="Calories"
              value={
                number(
                  summary?.calories
                )
              }
              unit="kcal"
            />

            <StatCard
              icon="💪"
              label="Protein"
              value={
                number(
                  summary?.protein_g
                )
              }
              unit="g"
            />

            <StatCard
              icon="🍞"
              label="Carbohydrates"
              value={
                number(
                  summary?.carbs_g
                )
              }
              unit="g"
            />

            <StatCard
              icon="🥑"
              label="Fat"
              value={
                number(
                  summary?.fat_g
                )
              }
              unit="g"
            />

          </div>

        </section>


        {/* ================================================= */}
        {/* ANALYZER */}
        {/* ================================================= */}

        <section className="analyzer-card">

          <div className="analyzer-header">

            <div>

              <p className="eyebrow">
                AI FOOD ANALYZER
              </p>

              <h2>
                What did you eat?
              </h2>

              <p>
                Upload a photo and NutriVision AI
                will identify the food and estimate
                its nutrition.
              </p>

            </div>

          </div>


          <div className="analyzer-grid">

            {/* IMAGE AREA */}

            <div className="upload-area">

              {preview ? (

                <div className="preview-container">

                  <img
                    src={preview}
                    alt="Selected food"
                    className="food-preview"
                  />

                  <button
                    className="change-button"
                    onClick={() =>
                      fileInputRef.current?.click()
                    }
                  >
                    Change Image
                  </button>

                </div>

              ) : (

                <button
                  className="upload-box"
                  onClick={() =>
                    fileInputRef.current?.click()
                  }
                >

                  <div className="upload-icon">
                    📷
                  </div>

                  <strong>
                    Upload Food Image
                  </strong>

                  <span>
                    JPG, PNG or WEBP
                  </span>

                </button>

              )}

              <input
                ref={fileInputRef}
                type="file"
                accept="image/*"
                onChange={handleFileChange}
                hidden
              />

            </div>


            {/* CONTROLS */}

            <div className="controls">

              <label>
                Serving Size
              </label>

              <select
                value={size}
                onChange={(event) =>
                  setSize(
                    event.target.value
                  )
                }
              >

                <option value="small">
                  Small
                </option>

                <option value="medium">
                  Medium
                </option>

                <option value="large">
                  Large
                </option>

              </select>


              <label>
                Quantity
              </label>

              <div className="quantity-control">

                <button
                  onClick={() =>
                    setQuantity(
                      Math.max(
                        1,
                        quantity - 1
                      )
                    )
                  }
                >
                  −
                </button>

                <span>
                  {quantity}
                </span>

                <button
                  onClick={() =>
                    setQuantity(
                      quantity + 1
                    )
                  }
                >
                  +
                </button>

              </div>


              <button
                className="analyze-button"
                onClick={analyzeFood}
                disabled={
                  loading ||
                  !file
                }
              >

                {loading
                  ? "Analyzing..."
                  : "Analyze Food →"}

              </button>

            </div>

          </div>


          {/* ERROR */}

          {error && (

            <div className="error">
              {error}
            </div>

          )}

        </section>


        {/* ================================================= */}
        {/* ANALYSIS RESULT */}
        {/* ================================================= */}

        {analysis && (

          <section className="result-card">

            <div className="result-header">

              <div>

                <p className="eyebrow">
                  AI RESULT
                </p>

                <h2>
                  {formatFoodName(
                    analysis.food
                  )}
                </h2>

              </div>

              <div className="confidence">

                <span>
                  AI Confidence
                </span>

                <strong>
                  {number(
                    analysis.confidence
                  )}%
                </strong>

              </div>

            </div>


            <div className="nutrition-grid">

              <NutritionCard
                icon="🔥"
                label="Calories"
                value={
                  analysis.nutrition?.calories
                }
                unit="kcal"
              />

              <NutritionCard
                icon="💪"
                label="Protein"
                value={
                  analysis.nutrition?.protein_g
                }
                unit="g"
              />

              <NutritionCard
                icon="🍞"
                label="Carbs"
                value={
                  analysis.nutrition?.carbs_g
                }
                unit="g"
              />

              <NutritionCard
                icon="🥑"
                label="Fat"
                value={
                  analysis.nutrition?.fat_g
                }
                unit="g"
              />

              <NutritionCard
                icon="🌾"
                label="Fiber"
                value={
                  analysis.nutrition?.fiber_g
                }
                unit="g"
              />

              <NutritionCard
                icon="🍬"
                label="Sugar"
                value={
                  analysis.nutrition?.sugar_g
                }
                unit="g"
              />

              <NutritionCard
                icon="🧂"
                label="Sodium"
                value={
                  analysis.nutrition?.sodium_mg
                }
                unit="mg"
              />

              <NutritionCard
                icon="⚖️"
                label="Weight"
                value={
                  analysis.serving?.weight_g
                }
                unit="g"
              />

            </div>

            {/* =========================================================
    NUTRITION ANALYSIS
========================================================= */}

{analysis.nutrition_analysis && (

  <div className="nutrition-analysis">

    <div className="analysis-header">

      <div>
        <p className="eyebrow">
          NUTRITION ANALYSIS
        </p>

        <h3>
          Health Assessment
        </h3>
      </div>

      <div className="nutrition-score">

        <strong>
          {analysis.nutrition_analysis.score}
        </strong>

        <span>
          / 100
        </span>

        <small>
          {analysis.nutrition_analysis.rating}
        </small>

      </div>

    </div>


    {/* WARNINGS */}

    {analysis.nutrition_analysis.warnings?.length > 0 && (

      <div className="analysis-block">

        <h3>
          ⚠️ Warnings
        </h3>

        {analysis.nutrition_analysis.warnings.map(
          (warning, index) => (

            <div
              className={`warning ${warning.level || ""}`}
              key={index}
            >

              <strong>
                {warning.title}
              </strong>

              <p>
                {warning.message}
              </p>

            </div>

          )
        )}

      </div>

    )}


    {/* TIPS */}

    {analysis.nutrition_analysis.tips?.length > 0 && (

      <div className="analysis-block">

        <h3>
          💡 Nutrition Tips
        </h3>

        {analysis.nutrition_analysis.tips.map(
          (tip, index) => (

            <div
              className="tip"
              key={index}
            >

              <strong>
                {tip.title}
              </strong>

              <p>
                {tip.message}
              </p>

            </div>

          )
        )}

      </div>

    )}


    {/* HEALTHIER ALTERNATIVE */}

    {analysis.nutrition_analysis.healthier_alternative && (

      <div className="alternative">

        <span>
          🥗
        </span>

        <div>

          <strong>
            Healthier Alternative
          </strong>

          <p>
            {
              analysis
                .nutrition_analysis
                .healthier_alternative
            }
          </p>

        </div>

      </div>

    )}

  </div>

)}


            {/* TOP PREDICTIONS */}

            <div className="predictions">

              <h3>
                Top Predictions
              </h3>

              {analysis.top_predictions?.map(
                (prediction, index) => (

                  <div
                    className="prediction-row"
                    key={index}
                  >

                    <span>
                      {index + 1}.
                      {" "}
                      {formatFoodName(
                        prediction.food ||
                        prediction.label
                      )}
                    </span>

                    <strong>
                      {number(
                        prediction.confidence ||
                        prediction.probability ||
                        0
                      )}%
                    </strong>

                  </div>

                )
              )}

            </div>

          </section>

        )}


        {/* ================================================= */}
        {/* HISTORY */}
        {/* ================================================= */}

        <section className="history-section">

          <div className="history-header">

            <div>

              <p className="eyebrow">
                FOOD HISTORY
              </p>

              <h2>
                Recent Meals
              </h2>

            </div>

            {history.length > 0 && (

              <button
                className="clear-button"
                onClick={clearHistory}
              >
                Clear History
              </button>

            )}

          </div>


          {loadingHistory ? (

            <div className="empty">
              Loading history...
            </div>

          ) : history.length === 0 ? (

            <div className="empty">

              <div className="empty-icon">
                🍽️
              </div>

              <h3>
                No meals yet
              </h3>

              <p>
                Upload your first food image
                to start tracking your nutrition.
              </p>

            </div>

          ) : (

            <div className="history-list">

              {history.map((meal) => (

                <div
                  className="history-item"
                  key={meal.id}
                >

                  <div className="meal-icon">
                    {getFoodEmoji(
                      meal.food
                    )}
                  </div>


                  <div className="meal-info">

                    <strong>
                      {formatFoodName(
                        meal.food
                      )}
                    </strong>

                    <span>
                      {meal.quantity} ×{" "}
                      {meal.size}
                      {" • "}
                      {formatDate(
                        meal.created_at
                      )}
                    </span>

                  </div>


                  <div className="meal-calories">

                    <strong>
                      {number(
                        meal.calories
                      )}
                    </strong>

                    <span>
                      kcal
                    </span>

                  </div>


                  <button
                    className="delete-button"
                    onClick={() =>
                      deleteHistory(
                        meal.id
                      )
                    }
                    title="Delete"
                  >
                    ×
                  </button>

                </div>

              ))}

            </div>

          )}

        </section>

      </main>


      {/* ================================================== */}
      {/* FOOTER */}
      {/* ================================================== */}

      <footer>

        <p>
          NutriVision AI •
          Powered by EfficientNet-B0
        </p>

      </footer>

    </div>
  );
}


// ============================================================
// STAT CARD
// ============================================================

function StatCard({
  icon,
  label,
  value,
  unit,
}) {

  return (

    <div className="stat-card">

      <div className="stat-icon">
        {icon}
      </div>

      <div>

        <span className="stat-label">
          {label}
        </span>

        <div className="stat-value">

          {value}

          <small>
            {unit}
          </small>

        </div>

      </div>

    </div>
  );
}


// ============================================================
// NUTRITION CARD
// ============================================================

function NutritionCard({
  icon,
  label,
  value,
  unit,
}) {

  return (

    <div className="nutrition-card">

      <span className="nutrition-icon">
        {icon}
      </span>

      <span className="nutrition-label">
        {label}
      </span>

      <strong>
        {Number(
          value || 0
        ).toFixed(1)}
      </strong>

      <small>
        {unit}
      </small>

    </div>
  );
}


// ============================================================
// FOOD NAME
// ============================================================

function formatFoodName(food) {

  if (!food) {
    return "Unknown Food";
  }

  return food
    .replaceAll("_", " ")
    .replace(/\b\w/g, (letter) =>
      letter.toUpperCase()
    );
}


// ============================================================
// FOOD EMOJI
// ============================================================

function getFoodEmoji(food) {

  const emojis = {

    samosa: "🥟",

    pizza: "🍕",

    burger: "🍔",

    chai: "☕",

    chapati: "🫓",

    idli: "🍚",

    jalebi: "🍩",

    momos: "🥟",

    "fried_rice": "🍚",

    "masala_dosa": "🥞",

    "pav_bhaji": "🍛",

    "chole_bhature": "🍛",

    "dal_makhani": "🍛",

    "kadai_paneer": "🍛",

    "butter_naan": "🫓",

    dhokla: "🍰",

    kulfi: "🍨",

    pakode: "🥨",

    "paani_puri": "🥣",

    "kaathi_rolls": "🌯",
  };

  return (
    emojis[food] || "🍽️"
  );
}


export default App;