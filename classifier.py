# classifier.py
def classify_candidate(fit_score: float, excellence_score: float, resume_text: str):
    boost = 0
    IMPACT_TERMS = ["increased","reduced","improved","%","achieved","published","users","led","optimized","built","deployed","managed"]
    if any(kw in resume_text.lower() for kw in IMPACT_TERMS):
        boost = 5

    final_score = round((0.7*fit_score) + (0.2*excellence_score*100) + boost,2)
    confidence = round((0.6*(fit_score/100)) + (0.4*excellence_score),2)

    if confidence >= 0.8:
        classification = "✅ Strong Match"
    elif 0.6 <= confidence < 0.8:
        classification = "⚙️ Standard Fit"
    elif 0.5 <= confidence < 0.6:
        classification = "⭐ Hidden Gem"
    else:
        classification = "❌ Low Match"

    return {
        "fit_score": fit_score,
        "excellence_score": excellence_score,
        "final_score": final_score,
        "classification": classification,
        "boost": boost,
        "confidence": confidence,
        "recommended_action": _get_action(classification)
    }

def _get_action(classification: str):
    if "Strong Match" in classification: return "Shortlist for review"
    elif "Standard Fit" in classification: return "Consider for screening"
    elif "Hidden Gem" in classification: return "Flag for senior review"
    else: return "Reject or archive"
