import json
from datetime import datetime

def score_company(company_id: str, news_items: list, stock_snapshot: dict) -> dict:
    """
    Analyzes news and stock data to generate momentum, attention, and risk signals.
    Rule-based heuristic scoring for V1.
    """
    
    # 1. Attention Score (0-100)
    # Simple heuristic: base 20 + 10 points per news item, max 100.
    num_news = len(news_items)
    attention_score = min(100, 20 + (num_news * 10))
    
    # 2. Momentum
    # Simple heuristic:
    # Elevated: 4+ news items
    # Stable: 1-3 news items
    # Declining: 0 news items
    if num_news >= 4:
        momentum = "elevated"
    elif num_news >= 1:
        momentum = "stable"
    else:
        momentum = "declining"
        attention_score = max(0, attention_score - 20) # Reduce attention if no news

    # 3. Risk Indicators
    risk_keywords = ["lawsuit", "regulation", "competition", "failure", "delay", "decline", "investigation", "controversy"]
    found_risks = []
    
    combined_text = " ".join([
        (item.get("headline") or "") + " " + (item.get("summary") or "")
        for item in news_items
    ]).lower()
    
    for kw in risk_keywords:
        if kw in combined_text:
            found_risks.append(f"Mention of {kw}")
            
    if not found_risks:
        found_risks.append("No immediate structural risks identified in recent news")

    # 4. Explanation
    if num_news > 0:
        latest_source = news_items[0].get("source_name", "various sources")
        explanation = f"Analysis based on {num_news} recent developments from {latest_source} and other sources. Momentum is {momentum} with an attention score of {attention_score}."
    else:
        explanation = "Limited recent news activity for this company in the tracked sub-area. Signal reflects low relative momentum."

    # 5. Source URL
    source_url = "N/A"
    if news_items:
        source_url = news_items[0].get("source_url", "N/A")

    return {
        "company_id": company_id,
        "momentum": momentum,
        "attention_score": attention_score,
        "risk_indicators": found_risks,
        "explanation": explanation,
        "source_url": source_url,
        "generated_at": datetime.now().isoformat()
    }

if __name__ == "__main__":
    # Quick test for Task 7 verification
    mock_news = [
        {"headline": "New AI Agent Breakthrough", "summary": "Company X announces a major breakthrough in autonomous agents.", "source_url": "http://example.com/1", "source_name": "TechDaily"},
        {"headline": "Regulatory concerns over AI", "summary": "New regulations might affect AI deployment.", "source_url": "http://example.com/2", "source_name": "NewsHub"}
    ]
    mock_stock = {"ticker": "TEST", "price": 150.0, "fetched_at": datetime.now().isoformat()}
    
    signal = score_company("TEST", mock_news, mock_stock)
    print(json.dumps(signal, indent=2))
