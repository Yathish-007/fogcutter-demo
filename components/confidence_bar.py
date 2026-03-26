import streamlit as st
import pandas as pd
import plotly.express as px
from typing import Dict, Any

def render_confidence_chart(scored_results: Dict[str, Any]):
    """Renders a horizontal bar chart comparing confidence scores using plotly."""
    data = []
    
    for model, res in scored_results.items():
        score = res.get("score")
        if score is not None:
            provider = res.get("provider", "unknown")
            color = "#0066FF" if provider == "openai" else "#34A853"
            data.append({
                "Model": model,
                "Confidence": score,
                "Provider": provider,
                "Color": color
            })
            
    if not data:
        st.info("No confidence scores available for comparison.")
        return
        
    df = pd.DataFrame(data)
    
    # Render chart
    st.markdown("#### Confidence Score Comparison")
    
    fig = px.bar(
        df,
        x="Confidence",
        y="Model",
        orientation="h",
        color="Provider",
        color_discrete_map={"openai": "#0066FF", "gemini": "#34A853"},
        range_x=[0, 1]
    )
    
    fig.update_layout(
        xaxis_title="Confidence Score",
        yaxis_title="",
        showlegend=False,
        height=300,
        margin=dict(l=0, r=0, t=20, b=0)
    )
    
    st.plotly_chart(fig, use_container_width=True)
