import os
import pandas as pd
import streamlit as st
from analyzer import analyze_reviews, summarize_reviews, draft_response

st.set_page_config(page_title="ReviewMate AI", page_icon="⭐", layout="wide")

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
        st.markdown("**AI summary**")
        st.write(summarize_reviews(results))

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
