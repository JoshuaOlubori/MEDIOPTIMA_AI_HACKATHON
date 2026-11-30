# MEDIOPTIMA AI

## AI-Powered Global Healthcare Intelligence and Resource Optimisation

**10Alytics Global Hackathon 2026**

## Project overview

MEDIOPTIMA AI is a healthcare analytics and decision-support platform. It helps health authorities explore health-system performance, monitor indicators, and consider resource allocation using supplied healthcare data.

## Key features

- **Global health analytics:** Explore healthcare performance indicators across countries.
- **Resource and capacity planning:** Review healthcare resources and hospital capacity.
- **Healthcare workforce analytics:** Examine workforce distribution and trends.
- **Data quality and methodology:** Review dataset coverage, missing values, and analytical methods.
- **Healthcare AI modules:** The project includes laboratory, surveillance, immunisation, maternal and child health, public health, health information, and health education modules.

## Technology

- Python
- Streamlit
- Pandas
- Plotly
- AI integration components

Python dependencies are listed in `requirements.txt`.

## Requirements

- Python 3.10 or later
- The project files and datasets in this repository

## Install and run locally

Open a terminal in the project directory, then create and activate a virtual environment.

### Windows PowerShell

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

If PowerShell prevents environment activation, run the commands directly through the environment's Python executable:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m streamlit run app.py
```

### macOS or Linux

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Streamlit prints a local URL in the terminal, usually <http://localhost:8501>. Keep the terminal open while using the app. Press **Ctrl+C** to stop it.

## Project structure

- `app.py` — Main Streamlit application.
- `global_health_analytics.py` — Global healthcare analytics and data loading.
- `healthcare_ai_engine.py` — Healthcare AI analysis logic.
- `ai_provider.py` — Ollama and OpenAI provider integration.
- `data/` — Healthcare datasets used by the dashboard.
- `modules/` — Specialised healthcare modules.
- `requirements.txt` — Python dependencies.

## Data and methodology

The platform uses healthcare datasets for analytical exploration and decision-support demonstrations. Interpret results in the context of their sources, coverage, and limitations. Some indicators may be historical or simulated; they should not be treated as verified live conditions.

## Intended impact

MEDIOPTIMA AI aims to support better healthcare planning, resource allocation, and data-informed decisions that strengthen healthcare systems globally.

## Hackathon team

**10Alytics Global Hackathon 2026**

- **Team lead:** Edun Joshua
- **Team members:** Edun Joshua, Oyeku Maryam, and Jennifer Ngerem
