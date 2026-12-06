"""Small, transparent evaluation set for the sentiment classifier."""
import pandas as pd
from analyzer import classify_sentiment

CASES = [
("Wonderful stay, the staff were friendly and the room was clean.", "Positive"),
("The food was delicious and breakfast was excellent.", "Positive"),
("Great location and comfortable bed. I recommend it.", "Positive"),
("Amazing service and a beautiful view.", "Positive"),
("Very pleasant visit, quick check-in and helpful team.", "Positive"),
("The room was dirty and smelled bad.", "Negative"),
("Terrible service. The staff were rude.", "Negative"),
("Overpriced meal and disappointing food.", "Negative"),
("The bed was uncomfortable and the room was noisy.", "Negative"),
("Broken air conditioning and slow response.", "Negative"),
("It was okay, nothing special.", "Neutral"),
("Average experience overall.", "Neutral"),
("The place is fine for a short visit.", "Neutral"),
("There were good parts and some things to improve.", "Neutral"),
("An ordinary stay.", "Neutral"),
("Excellent breakfast and friendly staff.", "Positive"),
("The bathroom was dirty and the wifi was broken.", "Negative"),
("Helpful reception and quick check-in.", "Positive"),
("The bill was expensive and the meal was cold.", "Negative"),
("No major issues during the visit.", "Neutral"),
("Beautiful location, peaceful room.", "Positive"),
("Long queue at check-in and rude staff.", "Negative"),
("The menu was okay and the prices were reasonable.", "Neutral"),
("Clean room, fresh sheets, and great service.", "Positive"),
("Very disappointing: noisy room and poor service.", "Negative"),
]

def main():
    rows = [{"review": text, "expected": expected,
             "predicted": classify_sentiment(text)} for text, expected in CASES]
    df = pd.DataFrame(rows)
    accuracy = (df["expected"] == df["predicted"]).mean()
    print(df.to_string(index=False))
    print(f"\\nSentiment accuracy: {accuracy:.1%} ({(df['expected']==df['predicted']).sum()}/{len(df)})")
    print("Note: this is a small demonstration test set, not a statistically representative benchmark.")

if __name__ == "__main__":
    main()
