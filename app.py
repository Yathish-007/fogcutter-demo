import streamlit as st
import asyncio
import os
import pandas as pd
from dotenv import load_dotenv

# App Config MUST be the very first Streamlit command
st.set_page_config(
    page_title="FogCutter  LLM Hallucination Detector",
    page_icon="🌫️",
    layout="wide"
)

from utils.llm_runner import query_all_models
from utils.scorer import score_responses
from components.response_card import render_response_card
from components.confidence_bar import render_confidence_chart

# Cache loading env for single execution
@st.cache_resource
def load_env():
    load_dotenv()

# Custom Styling
st.markdown("""
<style>
    .title-area {
        text-align: center;
        margin-bottom: 2rem;
        padding-top: 1rem;
    }
    .title-area h1 {
        margin-bottom: 0.2rem;
        font-weight: 700;
    }
    .title-area p {
        font-size: 1.25rem;
        color: #6c757d;
        font-weight: 400;
    }
</style>
""", unsafe_allow_html=True)

def main():
    load_env()

    # Apply title formatting
    st.markdown('<div class="title-area"><h1>🌫️ FogCutter — LLM Hallucination Detector</h1><p>Cutting through LLM uncertainty with modern metrics</p></div>', unsafe_allow_html=True)

    # Input Section
    question = st.text_area("Ask any question...", height=120, placeholder="e.g., Explain the fundamentals of string theory.")
    analyze_btn = st.button("🔍 Analyze", type="primary", use_container_width=True)

    # Sidebar setup
    with st.sidebar:
        st.header("⚙️ Settings")
        st.markdown("### Model Selection")
        models = {
            "gpt-4.1": ("OpenAI", "Primary"),
            "gpt-4o-mini": ("OpenAI", "Basic"),
            "gemini-3-flash-preview": ("Google", "Primary"),
            "gemini-2.5-flash": ("Google", "Basic"),
        }
        
        selected_models = []
        for model_id, (provider, tier) in models.items():
            if st.checkbox(f"{model_id} ({provider}, {tier})", value=True):
                selected_models.append(model_id)
                
        st.markdown("---")
        st.markdown("### Scoring")
        threshold = st.slider(
            "Confidence Threshold",
            min_value=0.0,
            max_value=1.0,
            value=0.7,
            step=0.05
        )
        
        st.markdown("---")
        st.header("ℹ️ About")
        st.markdown(
            "FogCutter is a modern uncertainty scoring library for evaluating LLM responses. "
            "[View on PyPI](https://pypi.org/project/fogcutter/)"
        )
        
    # Validation
    openai_key = os.getenv("OPENAI_API_KEY")
    gemini_key = os.getenv("GEMINI_API_KEY")
    
    missing_keys = []
    if not openai_key or openai_key == "your_openai_key_here":
        missing_keys.append("OPENAI_API_KEY")
    if not gemini_key or gemini_key == "your_gemini_key_here":
        missing_keys.append("GEMINI_API_KEY")
        
    if missing_keys:
        st.error(f"⚠️ Missing API keys: {', '.join(missing_keys)}. Please correctly configure your `.env` file first.")
        
    # Process
    if analyze_btn:
        if missing_keys:
            st.warning("Cannot proceed without API keys.")
            return
            
        if not question.strip():
            st.warning("Please type a question to analyze.")
            return
            
        if not selected_models:
            st.warning("Please select at least one LLM model from the sidebar.")
            return

        with st.spinner("🔍 Querying models and scoring uncertainty..."):
            pipeline_status = st.empty()
            with pipeline_status.status("Running LLM Pipeline...", expanded=True) as status:
                st.write("Generating multiple responses from all selected models in parallel...")
                results = asyncio.run(query_all_models(question, selected_models, n=5))
                st.write("Passed generated responses to Fogcutter scoring engine...")
                scored_results = score_responses(results)
                status.update(label="Analysis Configuration Complete", state="complete", expanded=False)
                
        # 4a - Show model cards
        st.markdown("### Results Breakdown")
        columns = st.columns(len(selected_models))
        for col, model in zip(columns, selected_models):
            with col:
                res = scored_results.get(model, {})
                render_response_card(model, res)
                
        # Obtain strictly successful responses for leader calculations
        successful_scores = {m: r for m, r in scored_results.items() if r.get("score") is not None and not r.get("error")}
        
        st.markdown("---")
        
        # 4c - Winner Box Alert
        if successful_scores:
            best_model_name = max(successful_scores, key=lambda m: successful_scores[m]["score"])
            best_entry = successful_scores[best_model_name]
            best_score = best_entry["score"]
            best_response = best_entry["primary_response"]
            
            if best_score < 0.4:
                st.warning("⚠️ **All models show high uncertainty for this question.**\nPlease verify the answer independently.")
            else:
                pct = int(best_score * 100)
                st.success(f"🏆 **Most Reliable Answer: {best_model_name}** ({pct}% confident)")
                st.write(best_response)
        else:
            st.error("No valid responses could be scored by any model.")
            
        st.markdown("---")
        
        # Layout bottom sections
        col_table, col_chart = st.columns([1.5, 1])
        
        with col_table:
            # 4b - Summary Table
            st.markdown("#### Summary Data")
            table_rows = []
            for m in selected_models:
                score_data = scored_results.get(m, {})
                score_val = score_data.get("score")
                response_str = score_data.get("primary_response", "")
                preview = response_str[:100] + "..." if len(response_str) > 100 else response_str
                
                table_rows.append({
                    "Model": m,
                    "Provider": score_data.get("provider", "").title(),
                    "Tier": score_data.get("tier", "").title(),
                    "Confidence": f"{score_val:.2f}" if score_val is not None else "Error",
                    "Status": score_data.get("status", "ERROR"),
                    "Response Preview": preview
                })
                
            df = pd.DataFrame(table_rows)
            # Sorting
            if "Confidence" in df.columns:
                df['sort_val'] = pd.to_numeric(df['Confidence'], errors='coerce').fillna(-1)
                df = df.sort_values('sort_val', ascending=False).drop('sort_val', axis=1)

            def highlight_status(val):
                if val == "CONFIDENT":
                    return "background-color: #d4edda; color: #155724; font-weight: bold;"
                elif val == "UNCERTAIN":
                    return "background-color: #fff3cd; color: #856404; font-weight: bold;"
                elif val == "HALLUCINATION":
                    return "background-color: #f8d7da; color: #721c24; font-weight: bold;"
                return "color: gray;"

            styled_df = df.style.map(highlight_status, subset=['Status'])
            st.dataframe(styled_df, use_container_width=True, hide_index=True)
            
        with col_chart:
            # 4d - Horizontal Conf Chart
            if successful_scores:
                render_confidence_chart(successful_scores)

if __name__ == "__main__":
    main()
