# 🌫️ FogCutter Demo — LLM Hallucination Detector

## What is FogCutter?
FogCutter is a modern library designed to cut through LLM uncertainty. By evaluating multiple responses from the same model, it calculates consistency metrics and confidence scores to effectively detect when an LLM is hallucinating or uncertain.

## Setup
1. Clone the repo
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and fill in your actual API keys:
   ```bash
   cp .env.example .env
   ```
4. Run the Streamlit application:
   ```bash
   python -m streamlit run app.py
   ```

## How It Works
1. **User Input:** Enter any question in the main dashboard or adjust model parameters in the settings.
2. **LLM Querying:** The app queries all selected models in parallel (5 times each at temperature=0.7) to generate a diverse set of responses.
3. **Fogcutter Scoring:** Responses are passed to the `fogcutter` library to compute a rigorous uncertainty and confidence score.
4. **Dashboard Display:** You get visual cards, summary tables, and charts highlighting which models are confident (✅) versus hallucinating (❌).

## Models Used
| Model ID              | Provider | Tier    |
|-----------------------|----------|---------|
| gpt-4.1               | OpenAI   | Primary |
| gpt-4o-mini           | OpenAI   | Basic   |
| gemini-2.5-pro        | Google   | Primary |
| gemini-2.5-flash      | Google   | Basic   |
