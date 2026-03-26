import streamlit as st
from typing import Dict, Any

def render_response_card(model_name: str, result: Dict[str, Any]):
    """Renders a card UI for an individual LLM response with custom styles."""
    provider = result.get("provider", "unknown")
    tier = result.get("tier", "basic")
    score = result.get("score")
    status = result.get("status", "ERROR")
    error = result.get("error")
    primary_response = result.get("primary_response", "")

    border_color = "#0066FF" if provider == "openai" else "#34A853"
    tier_badge = "PRIMARY 🔵" if tier == "primary" else "BASIC ⚪"
    
    if status == "CONFIDENT":
        status_bg = "#28a745"
        status_label = "✅ CONFIDENT"
    elif status == "UNCERTAIN":
        status_bg = "#fd7e14"
        status_label = "⚠️ UNCERTAIN"
    elif status == "HALLUCINATION":
        status_bg = "#dc3545"
        status_label = "❌ HALLUCINATION"
    else:
        status_bg = "#6c757d"
        status_label = "⚠️ ERROR"

    # We use join to keep the string flat and avoid indentation that triggers MD code blocks
    html_header = "".join([
        f'<div style="border-left: 5px solid {border_color}; ',
        'padding: 15px; border-radius: 6px; ',
        'background-color: var(--secondary-background-color); ',
        'box-shadow: 0 4px 6px rgba(0,0,0,0.05); ',
        'margin-bottom: 15px; min-height: 140px;">',
        f'<h4 style="margin: 0 0 5px 0; font-weight: 600;">{model_name}</h4>',
        f'<div style="font-size: 0.8rem; margin-bottom: 12px; opacity: 0.8;">{tier_badge}</div>'
    ])
    
    if error:
        html_error = html_header + "".join([
            f'<div style="background-color: rgba(220, 53, 69, 0.1); padding: 10px; ',
            'border-radius: 4px; border-left: 3px solid #dc3545; color: #dc3545; ',
            f'font-size: 0.9em;">{error}</div>',
            '</div>'
        ])
        st.markdown(html_error, unsafe_allow_html=True)
        if primary_response:
             with st.expander("View Raw Response"):
                 st.write(primary_response)
        return

    percentage = int(score * 100) if score is not None else 0
    
    html_content = html_header + "".join([
        '<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 5px;">',
        f'<span style="font-weight: 500;">{percentage}% Confident</span>',
        f'<span style="background-color: {status_bg}; color: white; padding: 2px 8px; ',
        f'border-radius: 12px; font-size: 11px; font-weight: bold; letter-spacing: 0.5px;">',
        f'{status_label}</span>',
        '</div>',
        '</div>'
    ])
    
    st.markdown(html_content, unsafe_allow_html=True)
    
    if score is not None:
        st.progress(score)
        
    with st.expander("View Response"):
        st.write(primary_response)

