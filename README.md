# ReviewMate AI — Customer Review Summariser

A Python + Streamlit demonstration app that groups public hotel or restaurant reviews into themes, classifies sentiment, summarizes feedback, and drafts polite owner responses. A human must review and approve each response. The app does not publish or send replies.

## Features
- Upload a CSV containing a required `review` column.
- Optional columns: `rating`, `date`, and `reviewer`.
- Theme grouping: Staff & service, Cleanliness, Food & dining, Value & pricing, Location & access, Comfort & facilities, Booking & check-in, and General experience.
- Positive / neutral / negative sentiment classification.
- Aggregate summary and theme counts.
- Editable response drafts with approval checkboxes.
- Export response drafts and approval status to CSV.
- A 25-example evaluation script.

## Run on Windows PowerShell

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL shown in the terminal (usually http://localhost:8501).

## Input CSV format

The only required column is `review`. Optional columns are `rating`, `date`, and `reviewer`.

```csv
review,rating,date,reviewer
"Friendly staff and a clean room",5,2026-01-10,Guest 1
"The room was noisy and the food was cold",2,2026-01-11,Guest 2
```

## Evaluation

Run:

```powershell
python evaluate.py
```

The script reports sentiment accuracy on a small, hand-labelled 25-review test set. It is a demonstration check, not a statistically representative benchmark. Record errors and improve the keyword lists in `analyzer.py`.

## Method and limitations
This starter version uses transparent keyword/rating rules rather than a hosted LLM. It is deliberately usable without an API key. Theme assignment selects the category with the most matching keywords; sentiment uses ratings when available (4–5 positive, 1–2 negative), otherwise simple word matching. Mixed, sarcastic, multilingual, or nuanced reviews may be misclassified. Always inspect source reviews and edit drafts before use.

The included 100-row sample dataset is synthetic demonstration data, not real public customer reviews. Replace it with a properly sourced public review dataset before presenting findings as real-world evidence. Cite the dataset source in your project report.

## Responsible use
- Use only public reviews or data you have permission to process.
- Do not include private customer information.
- Do not auto-publish replies.
- Have a human verify factual claims, tone, and any promised remedy.


## Gemini AI integration

ReviewMate includes an optional Gemini-powered qualitative analysis report. The existing local sentiment and theme classifier still runs without an API key. When configured, Gemini adds an executive summary, customer strengths, pain points, recurring patterns, prioritized improvement actions, and limitations based on the supplied review text.

Gemini receives up to the first 150 reviews from the loaded dataset. The app does not publish replies or contact customers. Reviewers should check AI findings against the original reviews before acting on them.

### Configure Gemini (Windows PowerShell)

1. In the project folder, copy the example environment file:

```powershell
Copy-Item .env.example .env
```

2. Open `.env`:

```powershell
notepad .env
```

3. Replace the placeholder with your own Gemini API key:

```text
GEMINI_API_KEY=your_actual_key_here
GEMINI_MODEL=gemini-2.5-flash
```

Save and close Notepad. Do not share this key or commit `.env` to GitHub. The `.gitignore` excludes `.env`.

4. Install the updated dependencies:

```powershell
py -m pip install -r requirements.txt
```

5. Start the app:

```powershell
py -m streamlit run app.py
```

After clicking **Analyze reviews**, use **Generate Gemini insights** to create the AI report. If the key was added while Streamlit was already running, restart the app.
