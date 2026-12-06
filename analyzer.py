import os
import re
import pandas as pd

THEMES = {
    "Staff & service": ["staff", "service", "friendly", "rude", "helpful", "reception", "waiter", "manager", "team"],
    "Cleanliness": ["clean", "dirty", "hygiene", "smell", "bathroom", "room", "sheets", "dust"],
    "Food & dining": ["food", "breakfast", "dinner", "lunch", "menu", "taste", "meal", "restaurant", "coffee"],
    "Value & pricing": ["price", "expensive", "value", "cost", "worth", "bill", "charge", "overpriced"],
    "Location & access": ["location", "near", "walk", "parking", "traffic", "accessible", "transport", "view"],
    "Comfort & facilities": ["bed", "noise", "quiet", "wifi", " wi-fi", "pool", "air conditioning", "ac", "facility"],
    "Booking & check-in": ["booking", "reservation", "check-in", "checkout", "check out", "wait", "queue", "payment"],
}

POSITIVE = {"excellent","great","good","lovely","friendly","clean","comfortable","delicious","helpful","beautiful","quick","recommend","amazing","perfect","pleasant","fresh","peaceful","fantastic"}
NEGATIVE = {"bad","poor","rude","dirty","slow","noisy","broken","expensive","overpriced","disappointing","cold","late","worst","unhelpful","uncomfortable","small","problem","issue","disgusting"}

def classify_theme(review):
    text = str(review).lower()
    scores = {theme: sum(1 for word in words if word in text) for theme, words in THEMES.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "General experience"

def classify_sentiment(review, rating=None):
    if rating is not None and pd.notna(rating):
        try:
            r = float(rating)
            if r >= 4: return "Positive"
            if r <= 2: return "Negative"
        except (TypeError, ValueError):
            pass
    words = re.findall(r"[a-z']+", str(review).lower())
    pos = sum(w in POSITIVE for w in words)
    neg = sum(w in NEGATIVE for w in words)
    if pos > neg: return "Positive"
    if neg > pos: return "Negative"
    return "Neutral"

def analyze_reviews(df):
    result = df.copy()
    result["theme"] = result.apply(lambda r: classify_theme(r["review"]), axis=1)
    result["sentiment"] = result.apply(lambda r: classify_sentiment(r["review"], r.get("rating")), axis=1)
    return result

def summarize_reviews(results):
    total = len(results)
    if total == 0: return "No reviews were available to summarize."
    sentiments = results["sentiment"].value_counts()
    themes = results["theme"].value_counts()
    top = ", ".join(f"{name} ({count})" for name,count in themes.head(3).items())
    return (f"Analyzed {total} reviews. {sentiments.get('Positive',0)} were classified positive, "
            f"{sentiments.get('Neutral',0)} neutral, and {sentiments.get('Negative',0)} negative. "
            f"The most discussed themes were {top}. Review the individual comments before drawing conclusions.")

def draft_response(row):
    sentiment = row["sentiment"]
    theme = row["theme"]
    if sentiment == "Positive":
        return (f"Thank you for sharing your feedback. We're glad you had a positive experience with us, "
                f"especially regarding {theme.lower()}. We appreciate your visit and hope to welcome you again.")
    if sentiment == "Negative":
        return (f"Thank you for bringing this to our attention. We're sorry that your experience did not meet "
                f"expectations, particularly regarding {theme.lower()}. We will share your feedback with the "
                f"relevant team and review how we can improve. Please contact our team directly so we can understand "
                f"the details and assist you.")
    return (f"Thank you for taking the time to leave feedback. We appreciate you choosing us and will share "
            f"your comments about {theme.lower()} with our team as we continue improving the guest experience.")
