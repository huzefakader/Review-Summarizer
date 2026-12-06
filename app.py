import os
import pandas as pd
import streamlit as st
from analyzer import analyze_reviews, summarize_reviews, draft_response
from dotenv import load_dotenv
from google import genai
import json

st.set_page_config(page_title="ReviewMate AI", page_icon="⭐", layout="wide")

load_dotenv()

def get_gemini_client():
    api_key = os.getenv("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY", "")
    if not api_key:
        return None
    return genai.Client(api_key=api_key)

def generate_gemini_review_analysis(results):
    client = get_gemini_client()
    if client is None:
        return None, "Gemini API key not found. Add GEMINI_API_KEY to your local .env file."

    # Limit payload size while keeping a representative sample.
    sample = results.head(150)
    review_lines = []
    for idx, row in sample.iterrows():
        rating = row.get("rating", "")
        rating_text = "" if pd.isna(rating) else str(rating)
        review_lines.append(
            f"Review ID: {idx + 1}\nRating: {rating_text or 'Not provided'}\n"
            f"Rule-based sentiment: {row['sentiment']}\n"
            f"Rule-based theme: {row['theme']}\nReview text: {row['review']}"
        )

    prompt = f"""
You are a careful customer-experience analyst. Analyze only the customer reviews supplied below.
Do not invent customer experiences, statistics, causes, or business facts. Distinguish observed patterns
from possible interpretations. Mention that this is a sample if fewer than the full dataset's reviews
are supplied. Do not claim statistical representativeness.

Return a useful report with these headings:
1. Executive summary
2. What customers appreciate
3. Main pain points
4. Repeated themes and patterns
5. Prioritized improvement actions
6. Limitations and questions to investigate

Use counts only when you can derive them directly from the supplied reviews. Refer to review IDs
(e.g. Review 2, Review 5) as examples. Do not include personal data or identify reviewers.

Total reviews in dataset: {len(results)}
Reviews supplied for this analysis: {len(sample)}

REVIEWS:
{chr(10).join(review_lines)}
"""
    try:
        response = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
            contents=prompt
        )
        if not response.text:
            return None, "Gemini returned an empty response. Try again."
        return response.text, None
    except Exception as exc:
        return None, f"Gemini request failed: {exc}"


st.markdown("""
<style>
.main {background:#f7f9fc;}
.block-container {padding-top:2rem; max-width:1200px;}
.hero {padding:1.5rem 1.7rem; border-radius:18px; background:linear-gradient(120deg,#14213d,#2457a7); color:white; margin-bottom:1.2rem;}
.hero h1 {color:white; margin:0;}
.hero p {color:#e6edff; margin:.4rem 0 0 0;}
.metric-card {background:white; border:1px solid #e4e9f1; border-radius:14px; padding:1rem;}
</style>
<div class="hero">
<h1>⭐ ReviewMate AI</h1>
<p>Turn customer feedback into clear themes, useful insights, and thoughtful response drafts.</p>
</div>
""", unsafe_allow_html=True)

st.sidebar.title("ReviewMate")
st.sidebar.write("**Workflow**")
st.sidebar.write("1. Upload customer reviews")
st.sidebar.write("2. Identify themes and sentiment")
st.sidebar.write("3. Review suggested replies")
st.sidebar.write("4. Approve or edit before use")
st.sidebar.info("Human approval is required. Nothing is published or sent automatically.")

uploaded = st.file_uploader("Upload a CSV of public reviews", type=["csv"])
default_path = os.path.join(os.path.dirname(__file__), "data", "sample_reviews.csv")
if uploaded:
    df = pd.read_csv(uploaded)
    source_label = uploaded.name
else:
    df = pd.read_csv(default_path)
    source_label = "Built-in sample dataset"

required = {"review"}
if not required.issubset(set(df.columns)):
    st.error("Your CSV must contain a column named 'review'. Optional columns: rating, date, reviewer.")
    st.stop()
if "rating" not in df.columns: df["rating"] = None
if "date" not in df.columns: df["date"] = ""
if "reviewer" not in df.columns: df["reviewer"] = "Anonymous"
df["review"] = df["review"].fillna("").astype(str)
df = df[df["review"].str.strip().ne("")].reset_index(drop=True)

c1,c2,c3 = st.columns(3)
c1.metric("Reviews loaded", len(df))
c2.metric("Average rating", f"{pd.to_numeric(df['rating'], errors='coerce').mean():.1f}/5" if pd.to_numeric(df['rating'], errors='coerce').notna().any() else "Not provided")
c3.metric("Source", "Uploaded CSV" if uploaded else "Sample data")

st.subheader("Customer feedback")
with st.expander("Preview reviews", expanded=False):
    st.dataframe(df, use_container_width=True, hide_index=True)

if st.button("Analyze reviews", type="primary", use_container_width=True):
    with st.spinner("Analyzing reviews..."):
        results = analyze_reviews(df)
        st.session_state["review_results"] = results
        st.session_state["review_source"] = source_label

results = st.session_state.get("review_results")
if results is not None:
    st.divider()
    st.subheader("1. Theme and sentiment overview")
    counts = results["sentiment"].value_counts()
    a,b,c = st.columns(3)
    a.metric("Positive", int(counts.get("Positive", 0)))
    b.metric("Neutral", int(counts.get("Neutral", 0)))
    c.metric("Negative", int(counts.get("Negative", 0)))

    theme_counts = results["theme"].value_counts().rename_axis("Theme").reset_index(name="Reviews")
    left,right = st.columns([1,1])
    with left:
        st.markdown("**Most mentioned themes**")
        st.bar_chart(theme_counts.set_index("Theme"))
    with right:
        st.markdown("**Baseline summary**")
        st.write(summarize_reviews(results))

    st.divider()
    st.subheader("✨ Gemini-powered customer insight report")
    st.caption("Gemini analyzes the review text to produce a richer qualitative report. The original rule-based sentiment and theme counts remain visible above.")
    if not (os.getenv("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY", "")):
        st.info("Add your Gemini API key in a local .env file to enable AI insights.")
    if st.button("Generate Gemini insights", type="primary", use_container_width=True):
        with st.spinner("Gemini is reviewing the customer feedback..."):
            ai_report, ai_error = generate_gemini_review_analysis(results)
            if ai_error:
                st.error(ai_error)
            else:
                st.session_state["gemini_review_report"] = ai_report
                st.success("Gemini report generated. Check the findings against the original reviews.")
    if st.session_state.get("gemini_review_report"):
        st.markdown(st.session_state["gemini_review_report"])
        st.download_button(
            "Download Gemini insight report",
            st.session_state["gemini_review_report"].encode("utf-8"),
            file_name="reviewmate_gemini_insights.md",
            mime="text/markdown",
            use_container_width=True,
        )

    st.subheader("2. Review-by-review response drafts")
    st.caption("Edit the draft if needed, then mark it approved. Approval is a review step only; this app does not publish replies.")
    if "approvals" not in st.session_state:
        st.session_state["approvals"] = {}
    for i, row in results.iterrows():
        key = f"reply_{i}"
        with st.container(border=True):
            top1,top2,top3 = st.columns([5,1,1])
            top1.markdown(f"**Review {i+1} — {row['sentiment']} / {row['theme']}**")
            top2.write(f"Rating: {row['rating'] if pd.notna(row['rating']) else 'N/A'}")
            approved = st.session_state["approvals"].get(i, False)
            top3.checkbox("Approved", value=approved, key=f"approved_{i}",
                          on_change=lambda idx=i: st.session_state["approvals"].update({idx: st.session_state[f"approved_{idx}"]}))
            st.write(row["review"])
            draft = st.text_area("Suggested response (editable)", value=draft_response(row), key=key, height=100)
            st.session_state[f"edited_{i}"] = draft

    approved_count = sum(bool(st.session_state["approvals"].get(i, False)) for i in range(len(results)))
    st.info(f"{approved_count} of {len(results)} responses marked approved.")
    export_rows = []
    for i,row in results.iterrows():
        export_rows.append({"review":row["review"],"sentiment":row["sentiment"],"theme":row["theme"],
                            "draft_response":st.session_state.get(f"edited_{i}", draft_response(row)),
                            "approved":bool(st.session_state["approvals"].get(i,False))})
    out = pd.DataFrame(export_rows).to_csv(index=False).encode("utf-8")
    st.download_button("Download response drafts and approval status", out,
                       file_name="reviewmate_response_drafts.csv", mime="text/csv")

st.divider()
st.caption("ReviewMate AI • Demonstration project. Check facts, tone, and policy before using any response.")
