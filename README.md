<h1 align="center">🥗 NutriVision AI</h1>

<p align="center"><strong>Food recognition and nutrition tracking for everyday meals</strong></p>

<p align="center">
  <img alt="PyTorch" src="https://img.shields.io/badge/PyTorch-EE4C2C?style=flat-square&amp;logo=pytorch&amp;logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-00796B?style=flat-square&amp;logo=fastapi&amp;logoColor=white">
  <img alt="React" src="https://img.shields.io/badge/React-182D40?style=flat-square&amp;logo=react&amp;logoColor=61DAFB">
  <img alt="Vite" src="https://img.shields.io/badge/Vite-6246C8?style=flat-square&amp;logo=vite&amp;logoColor=white">
  <img alt="SQLite" src="https://img.shields.io/badge/SQLite-075985?style=flat-square&amp;logo=sqlite&amp;logoColor=white">
</p>

<p align="center">
  <a href="#meal-example">Meal example</a> ·
  <a href="#model-results">Model results</a> ·
  <a href="#local-setup">Local setup</a> ·
  <a href="#api-reference">API reference</a>
</p>

NutriVision AI turns a food photo and a serving choice into a meal log. **EfficientNet-B0** ranks the three most likely foods. The app then uses the top prediction, serving size and quantity to estimate calories and nutrients. Each successful analysis updates the daily dashboard.

| Test accuracy | Food categories | Labelled images | Test images |
| :---: | :---: | :---: | :---: |
| **90.86%** | **20** | **6,269** | **941** |

## Meal example

A photo of a samosa returned **samosa** as the first prediction with **99.55% confidence**, followed by masala dosa and chapati. The same photo could represent a snack for one person or a plate to share. The serving choice tells the calculator how much to count.

| Serving choice | Estimated weight | Estimated energy |
| --- | ---: | ---: |
| 2 medium samosas | 120 g | 500 kcal |
| 3 medium samosas | 180 g | 750 kcal |
| **One extra samosa** | **+60 g** | **+250 kcal** |

The meal view also shows protein, carbohydrates, fat, fibre, sugar and sodium. Open the history to review individual meals or remove a duplicate entry.

> [!NOTE]
> Confidence describes the model's prediction for a particular image. Portion weight comes from a serving table. Ingredients, cooking methods and actual portion sizes can change the nutrition values.

## How it works

```mermaid
flowchart TD
    A["React · Photo and serving choice"] --> B["FastAPI · Validate upload"]
    B --> C["EfficientNet-B0 · Rank three foods"]
    C -->|Top food| D["Calculate portion and nutrients"]
    E["Serving weights and nutrition tables"] --> D
    D --> F[("SQLite · Meal history")]
    C -->|Predictions| G["React · Meal result"]
    D -->|Nutrients| G
    F --> H["React · Daily totals"]
```

| Component | Where to look | What it does |
| --- | --- | --- |
| Web app | `frontend/` | Preview a photo, choose a serving and review results |
| API | `backend/main.py` | Validate input, run analysis and return a meal record |
| Inference | `ml/src/food_analyzer.py` | Load the classifier, rank foods and calculate nutrition |
| Storage | `backend/database/database.py` | Save meals, retrieve history and calculate daily totals |

## Model results

The evaluation used **941 held-out images** across 20 food categories. The training split contained 4,388 images and the validation split contained 940.

| Metric | Test score |
| --- | ---: |
| Accuracy | **90.86%** |
| Precision | 91.14% |
| Recall | 90.86% |
| F1 score | 90.87% |

These scores measure food classification. The model assigns a single food label to each image, so a clear photo of one dish works best. A mixed plate may contain foods that the top prediction misses. The evaluation did not measure calorie estimation error.

## Local setup

Use Python, Node.js with npm, and Git. The commands below use **Windows PowerShell**. If you already have a local copy, open the project root in VS Code and skip the clone step.

```powershell
git clone https://github.com/Dhruv200626/NutriVision-AI-Intelligent-Food-Recognition-Nutrition-Assistant.git NutriVisionAI
cd NutriVisionAI
```

### 1. Prepare the model and nutrition data

Before starting FastAPI, check the paths in `load_model()` and `load_database()` in `ml/src/food_analyzer.py`.

- Place the trained EfficientNet-B0 checkpoint at `ml/models/nutrivision_food_classifier.pth` if the loader uses the default project layout.
- Use the same 20 class labels in the same order as training.
- Make sure the nutrition and serving tables are available to the loader. The project layout uses `ml/nutrition/` for nutrition data.

A source-only clone may omit the checkpoint. If it is missing, provide a compatible trained model or train one before starting the API.

### 2. Start the backend

Run these commands from the project root. The fallback installs the core runtime packages when no requirements file is present.

```powershell
python -m venv .venv
$py = ".\.venv\Scripts\python.exe"
if (Test-Path .\requirements.txt) {
    & $py -m pip install -r .\requirements.txt
} elseif (Test-Path .\backend\requirements.txt) {
    & $py -m pip install -r .\backend\requirements.txt
} else {
    & $py -m pip install fastapi uvicorn python-multipart torch torchvision pillow numpy
}
& $py -m uvicorn backend.main:app --reload
```

Open [the health endpoint](http://127.0.0.1:8000/health). With the model and nutrition tables loaded, the response should include these fields.

```json
{
  "status": "healthy",
  "model_loaded": true,
  "nutrition_loaded": true,
  "database": "SQLite",
  "classes": 20
}
```

### 3. Start the frontend

Open a second terminal at the project root. Keep the API running in the first terminal.

```powershell
cd frontend
npm install
npm run dev
```

Open the local URL printed by Vite. Select a JPG, PNG or WebP photo, choose the serving size and quantity, then analyse the meal. Check that the new entry appears in the history.

## API reference

Open [Swagger UI](http://127.0.0.1:8000/docs) to try the endpoints while the backend is running.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/health` | Check the model, nutrition data and class count |
| GET | `/api/serving-sizes/{food}` | Look up portion sizes for a food |
| POST | `/api/analyze` | Analyse a photo and save the meal |
| GET | `/api/history` | List saved meals |
| GET | `/api/dashboard/today` | Get today's nutrition totals |
| DELETE | `/api/history/{food_id}` | Remove one meal |
| DELETE | `/api/history` | Clear all meal records |

### Try a photo from PowerShell

Place a photo named `samosa.jpg` in the current folder. This request saves a meal, so repeated requests will add more entries.

```powershell
curl.exe -F "file=@samosa.jpg;type=image/jpeg" -F "size=medium" -F "quantity=2" http://127.0.0.1:8000/api/analyze
```

The request uses `multipart/form-data`. The image is required. The optional `size` field accepts `small`, `medium` or `large` and defaults to `medium`. The optional `quantity` field takes an integer of at least 1 and defaults to 1.

<details>
<summary><strong>Training and evaluation scripts</strong></summary>

Run the scripts from `ml/` with the training dependencies installed. Check the dataset paths and output locations before preparing a split or training a new model. Keep a copy of any checkpoint you want to preserve.

| Command | Purpose |
| --- | --- |
| `python src/check_dataset.py` | Inspect the image dataset |
| `python src/prepare_dataset.py` | Prepare training, validation and test splits |
| `python src/train.py` | Train the classifier |
| `python src/evaluate.py` | Evaluate a checkpoint against the test split |
| `python src/predict.py` | Run a single-image prediction |

</details>

<details>
<summary><strong>Troubleshooting and local data</strong></summary>

- **API fails during startup** — Check the model file, class mapping and nutrition data paths first.
- **Python cannot import the backend** — Run Uvicorn from the directory containing both `backend/` and `ml/`.
- **The dashboard cannot reach the API** — Open `http://127.0.0.1:8000/health` and make sure the frontend uses the same API address.
- **Before sharing the project** — The backend writes photos to `backend/uploads/` and stores meal history in SQLite. Keep personal photos, database files, credentials and local environments out of Git.

</details>

---

Built by **[Dhruv Gosavi](https://github.com/Dhruv200626)** · See [LICENSE](LICENSE) for the repository's terms.
