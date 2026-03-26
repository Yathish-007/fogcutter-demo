from fogcutter.blackbox.consistency import semantic_consistency_score
from typing import Dict, Any

def score_responses(model_results: Dict[str, Any]) -> Dict[str, Any]:
    """Scores responses using the fogcutter library."""
    scored_results = {}
    
    for model, data in model_results.items():
        if data.get("error"):
            scored_results[model] = {
                "score": None,
                "primary_response": "",
                "status": "ERROR",
                "provider": data["provider"],
                "tier": data["tier"],
                "error": data["error"]
            }
            continue
            
        responses = data.get("responses", [])
        if not responses:
            scored_results[model] = {
                "score": None,
                "primary_response": "",
                "status": "ERROR",
                "provider": data["provider"],
                "tier": data["tier"],
                "error": "No responses found."
            }
            continue
            
        primary = responses[0]
        
        try:
            # Using standard scoring methodology
            score = semantic_consistency_score(responses)
            score = float(score)
            
            if score >= 0.7:
                status = "CONFIDENT"
            elif score >= 0.4:
                status = "UNCERTAIN"
            else:
                status = "HALLUCINATION"
                
            scored_results[model] = {
                "score": score,
                "primary_response": primary,
                "status": status,
                "provider": data["provider"],
                "tier": data["tier"],
                "error": None
            }
        except Exception as e:
            # Fallback when scoring fails
            scored_results[model] = {
                "score": None,
                "primary_response": primary,
                "status": "ERROR",
                "provider": data["provider"],
                "tier": data["tier"],
                "error": f"Scoring failed: {str(e)}"
            }
            
    return scored_results
