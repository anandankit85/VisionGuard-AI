import requests
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="VisionGuard AI", page_icon="📹", layout="wide")
st.title("VisionGuard AI | Smart Video Event Explorer")
st.caption("Portfolio demo — upload consented or openly licensed sample footage only.")
api = st.sidebar.text_input("API URL", "http://localhost:8000").rstrip("/")

with st.sidebar:
    st.subheader("Process a video")
    upload = st.file_uploader("MP4 / AVI / MOV / MKV", type=["mp4", "avi", "mov", "mkv"])
    if st.button("Run detection", disabled=upload is None, use_container_width=True):
        with st.spinner("Running object detection. First run may download model weights..."):
            try:
                response = requests.post(f"{api}/videos/process", files={"file": (upload.name, upload.getvalue(), upload.type or "video/mp4")}, timeout=900)
                response.raise_for_status()
                st.session_state["last_result"] = response.json()
            except Exception as exc:
                st.error(f"Could not process video: {exc}")

if "last_result" in st.session_state:
    result = st.session_state["last_result"]
    st.success(f"Processed {result['video_name']} — {result['events_detected']} detections")

col1, col2 = st.columns([2, 1])
with col1:
    st.subheader("Search recorded events")
    query = st.text_input("Try: person near the entrance, dog, vehicle")
    if query:
        try:
            data = requests.get(f"{api}/events/search", params={"q": query}, timeout=120).json()
            st.caption(f"Search mode: {data['mode']}")
            st.dataframe(pd.DataFrame(data["results"]), use_container_width=True)
        except Exception as exc:
            st.error(f"Search failed: {exc}")
with col2:
    st.subheader("API status")
    try:
        health = requests.get(f"{api}/health", timeout=5).json()
        st.metric("Service", health["status"].upper())
    except Exception:
        st.warning("API not reachable. Start FastAPI first.")

st.subheader("Detection overview")
try:
    rows = requests.get(f"{api}/events", timeout=10).json()
    df = pd.DataFrame(rows)
    if df.empty:
        st.info("No events yet. Upload a sample video from the sidebar to begin.")
    else:
        a, b, c = st.columns(3)
        a.metric("Events stored", len(df))
        b.metric("Object categories", df["label"].nunique())
        c.metric("Videos analysed", df["video_name"].nunique())
        counts = df["label"].value_counts().rename_axis("object").reset_index(name="detections")
        st.plotly_chart(px.bar(counts, x="object", y="detections", title="Detections by class"), use_container_width=True)
        st.dataframe(df, use_container_width=True)
except Exception:
    st.info("Start the API to view detection metrics.")
