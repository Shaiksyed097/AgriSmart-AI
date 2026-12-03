
import os
import json
from pathlib import Path

import requests
import pandas as pd
import streamlit as st

# ---------------------------------------------------------
# AgriSmart AI — Smart Farming Dashboard
# Backend:
#   GET  /health
#   POST /predict
# ---------------------------------------------------------

st.set_page_config(
    page_title="AgriSmart AI | Smart Farming Dashboard",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)

ROOT_DIR = Path(__file__).resolve().parent.parent
METADATA_PATH = ROOT_DIR / "models" / "model_metadata.json"
FIG_DIR = ROOT_DIR / "reports" / "figures"
DEFAULT_API_URL = os.getenv(
    "AGRISMART_API_URL",
    "http://127.0.0.1:8000"
)

PRESETS = {
    "Custom soil profile": {
        "N": 90.0, "P": 42.0, "K": 43.0,
        "temperature": 20.88, "humidity": 82.0,
        "ph": 6.5, "rainfall": 202.93,
    },
    "Monsoon paddy · Rice": {
        "N": 85.0, "P": 40.0, "K": 40.0,
        "temperature": 23.5, "humidity": 83.0,
        "ph": 6.4, "rainfall": 230.0,
    },
    "Orchard · Grapes": {
        "N": 25.0, "P": 130.0, "K": 200.0,
        "temperature": 24.0, "humidity": 81.0,
        "ph": 6.0, "rainfall": 70.0,
    },
    "Dryland · Chickpea": {
        "N": 40.0, "P": 68.0, "K": 80.0,
        "temperature": 18.8, "humidity": 16.5,
        "ph": 7.3, "rainfall": 80.0,
    },
    "Highland · Coffee": {
        "N": 100.0, "P": 28.0, "K": 30.0,
        "temperature": 25.5, "humidity": 58.0,
        "ph": 6.8, "rainfall": 158.0,
    },
}


# ---------------------------------------------------------
# STYLING
# ---------------------------------------------------------

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@400;500;600;700;800&display=swap');

    :root {
        color-scheme: light;
        --green: #16804b;
        --green-dark: #103d2b;
        --green-soft: #e5f3e9;
        --ink: #17271e;
        --muted: #52665a;
        --line: #dce8df;
        --surface: #ffffff;
        --canvas: #f1f5ef;
    }

    /* Main application */

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp,
    [data-testid="stAppViewContainer"] {
        background: #f1f5ef !important;
        color: #17271e !important;
    }

    [data-testid="stHeader"] {
        background: rgba(241,245,239,0.96) !important;
    }

    .block-container {
        padding-top: 1.6rem;
        padding-bottom: 3rem;
        max-width: 1440px;
    }

    /* Main text - no global span color override */

    [data-testid="stMarkdownContainer"] {
        color: #263a2e;
    }

    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li {
        color: #263a2e;
    }

    h1, h2, h3, h4, h5, h6 {
        color: #142b1e !important;
    }

    [data-testid="stMarkdownContainer"] strong {
        color: #173b28;
    }

    label,
    [data-testid="stWidgetLabel"] p {
        color: #263a2e !important;
    }

    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] p {
        color: #52665a !important;
    }

    [data-testid="stToolbar"] {
        right: 1rem;
    }

    [data-testid="stVerticalBlock"] {
        color: #263a2e;
    }

    /* Sidebar */

    [data-testid="stSidebar"] {
        background: #103b29 !important;
        border-right: 1px solid #24583d;
    }

    [data-testid="stSidebar"] * {
        color: #edf7f0 !important;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] strong,
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"],
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p,
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
        color: #edf7f0 !important;
    }

    [data-testid="stSidebar"] input {
        background: #ffffff !important;
        color: #173b28 !important;
        -webkit-text-fill-color: #173b28 !important;
        border: 1px solid #a9c8b3 !important;
    }

    [data-testid="stSidebar"] input::placeholder {
        color: #718078 !important;
        -webkit-text-fill-color: #718078 !important;
    }

    [data-testid="stSidebar"] .stRadio label {
        padding: 9px 12px;
        border-radius: 10px;
    }

    [data-testid="stSidebar"] .stRadio label:hover {
        background: #24583d;
    }

    [data-testid="stSidebar"] [aria-checked="true"] {
        background: #286344 !important;
        border-radius: 10px;
    }

    [data-testid="stSidebar"] hr {
        border-color: #315542;
    }

    /* Brand */

    .brand-row {
        display: flex;
        align-items: center;
        gap: 12px;
        margin: 8px 0 28px;
    }

    .brand-mark {
        width: 43px;
        height: 43px;
        border-radius: 14px;
        display: flex;
        align-items: center;
        justify-content: center;
        background: #d8f3df;
        color: #145b38;
        font-size: 23px;
    }

    .brand-name {
        font-family: 'Manrope', sans-serif;
        font-size: 20px;
        font-weight: 800;
        color: white;
        line-height: 1.1;
    }

    .brand-sub {
        font-size: 11px;
        color: #a8c7b4;
        margin-top: 4px;
        letter-spacing: .5px;
    }

    /* Page headings */

    .eyebrow {
        color: #16804b !important;
        font-weight: 800;
        font-size: 11px;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        margin-bottom: 8px;
    }

    .hero-title {
        font-family: 'Manrope', sans-serif;
        font-size: 32px;
        font-weight: 800;
        letter-spacing: -1px;
        color: #142b1e !important;
        margin: 0 0 7px;
    }

    .hero-sub {
        color: #52665a !important;
        font-size: 14px;
        margin-bottom: 22px;
    }

    .section-title {
        font-family: 'Manrope', sans-serif;
        font-size: 18px;
        font-weight: 800;
        color: #173b28 !important;
        margin: 8px 0 4px;
    }

    .section-sub {
        color: #52665a !important;
        font-size: 12px;
        margin-bottom: 15px;
    }

    /* Panels */

    .panel {
        background: #ffffff;
        border: 1px solid #dce8df;
        border-radius: 17px;
        padding: 20px 21px;
        box-shadow: 0 5px 20px rgba(25,61,39,.06);
        margin-bottom: 16px;
    }

    /* Metric cards */

    .metric-card {
        background: #ffffff;
        border: 1px solid #dce8df;
        border-radius: 16px;
        padding: 17px 18px;
        min-height: 112px;
        box-shadow: 0 5px 20px rgba(25,61,39,.06);
    }

    .metric-label {
        color: #52665a !important;
        font-size: 12px;
        font-weight: 700;
    }

    .metric-value {
        color: #153d29 !important;
        font-family: 'Manrope', sans-serif;
        font-size: 25px;
        font-weight: 800;
        margin-top: 7px;
    }

    .metric-note {
        color: #52665a !important;
        font-size: 11px;
        margin-top: 3px;
    }

    /* Prediction result */

    .result-banner {
        background: linear-gradient(120deg,#145d3a,#218653);
        border-radius: 18px;
        padding: 24px 26px;
        color: #ffffff !important;
        box-shadow: 0 10px 28px rgba(22,121,75,.16);
        margin: 12px 0 18px;
    }

    .result-kicker {
        color: #e0f4e7 !important;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.3px;
        text-transform: uppercase;
    }

    .result-crop {
        color: #ffffff !important;
        font-family: 'Manrope', sans-serif;
        font-size: 30px;
        font-weight: 800;
        margin: 5px 0;
        text-transform: capitalize;
    }

    .result-confidence {
        color: #ffffff !important;
        font-size: 13px;
    }

    .result-banner b {
        color: #ffffff !important;
    }

    /* Buttons */

    .stButton > button,
    .stFormSubmitButton > button {
        border-radius: 10px;
        border: 0;
        font-weight: 700;
        min-height: 43px;
        background: #16794b !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        transition: all .18s ease;
    }

    .stButton > button:hover,
    .stFormSubmitButton > button:hover {
        background: #105c39 !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        transform: translateY(-1px);
        box-shadow: 0 6px 15px rgba(22,121,75,.16);
    }

    .stDownloadButton > button {
        border-radius: 10px;
        border: 1px solid #cfe2d5;
        color: #176640 !important;
        background: #f2faf4 !important;
        font-weight: 700;
    }

    /* Inputs and select boxes */

    div[data-baseweb="input"] > div,
    div[data-baseweb="select"] > div {
        border-radius: 9px;
        border-color: #cbd8ce !important;
        background: #ffffff !important;
    }

    input,
    textarea {
        color: #17271e !important;
        -webkit-text-fill-color: #17271e !important;
        background: #ffffff !important;
    }

    [data-baseweb="select"] * {
        color: #17271e !important;
    }

    /* Metrics */

    [data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid var(--line);
        padding: 15px;
        border-radius: 14px;
    }

    [data-testid="stMetricLabel"] {
        color: #52665a !important;
    }

    [data-testid="stMetricValue"] {
        color: #176640 !important;
    }

    /* Tabs */

    [data-testid="stTabs"] [role="tab"] {
        font-weight: 700;
        color: #263a2e !important;
    }

    [data-testid="stTabs"] [aria-selected="true"] {
        color: #16794b !important;
        border-bottom-color: #16794b !important;
    }

    /* Tables */

    [data-testid="stDataFrame"] {
        border: 1px solid #dce8df;
        border-radius: 12px;
        overflow: hidden;
        background: #ffffff;
    }

    [data-testid="stTable"] {
        background: #ffffff;
        color: #263a2e !important;
    }

    /* File uploader */

    /* =========================================
   FILE UPLOADER - HIGH CONTRAST DESIGN
========================================= */

[data-testid="stFileUploader"] {
    background: #ffffff !important;
    border: 1px solid #cbded0 !important;
    border-radius: 14px !important;
    padding: 16px !important;
}

/* Upload area */

[data-testid="stFileUploader"] section {
    background: #f0f8f2 !important;
    border: 2px dashed #62a77b !important;
    border-radius: 12px !important;
    padding: 20px !important;
}

/* Upload instructions */

[data-testid="stFileUploaderDropzoneInstructions"],
[data-testid="stFileUploaderDropzoneInstructions"] *,
[data-testid="stFileUploader"] small,
[data-testid="stFileUploader"] small span {
    color: #244b34 !important;
    -webkit-text-fill-color: #244b34 !important;
    font-weight: 600 !important;
}

/* Upload button */

[data-testid="stFileUploader"] button {
    background: #176b45 !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 700 !important;
}

/* Button hover */

[data-testid="stFileUploader"] button:hover {
    background: #105536 !important;
    color: #ffffff !important;
}

/* File information */

[data-testid="stFileUploader"] [data-testid="stMarkdownContainer"],
[data-testid="stFileUploader"] [data-testid="stMarkdownContainer"] p {
    color: #244b34 !important;
}

/* Uploaded file name */

[data-testid="stFileUploaderFileName"] {
    color: #173b28 !important;
    font-weight: 700 !important;
}

    /* Expander */

    [data-testid="stExpander"] {
        background: #ffffff;
        border: 1px solid #dce8df;
        border-radius: 10px;
    }

    [data-testid="stExpander"] summary {
        color: #173b28 !important;
        font-weight: 600;
    }

    /* Alerts */

    [data-testid="stAlert"] {
        border-radius: 10px;
    }

    /* Status and footer */

    .status-pill {
        display: inline-block;
        border-radius: 30px;
        padding: 5px 10px;
        background: #d9f0df;
        color: #105c39 !important;
        font-size: 11px;
        font-weight: 800;
    }

    .footer-note {
        color: #52665a !important;
        font-size: 11px;
        text-align: center;
        padding: 24px 0 5px;
    }

    hr {
        border-color: #dce5de !important;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# HELPERS
# ---------------------------------------------------------

def get_health(api_url):
    try:
        response = requests.get(
            f"{api_url}/health",
            timeout=3
        )

        if response.status_code == 200:
            return response.json(), None

        return {}, f"Health endpoint returned HTTP {response.status_code}"

    except requests.exceptions.RequestException as exc:
        return {}, str(exc)


def call_prediction(api_url, payload):
    response = requests.post(
        f"{api_url}/predict",
        json=payload,
        timeout=20
    )

    if response.status_code != 200:
        raise RuntimeError(
            f"API returned HTTP {response.status_code}: {response.text}"
        )

    return response.json()


def metric_card(label, value, note=""):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def show_prediction(result):

    crop = str(result.get("recommended_crop", "Unknown"))
    confidence = result.get("confidence_pct", 0)

    st.markdown(
        f"""
        <div class="result-banner">
            <div class="result-kicker">Your recommended crop</div>
            <div class="result-crop">🌱 {crop}</div>
            <div class="result-confidence">
                Model confidence: <b>{confidence}%</b>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    left, right = st.columns([1.15, 1])

    with left:

        st.markdown("#### Top crop recommendations")

        top3 = result.get("top_3_recommendations", [])

        if top3:

            top_df = pd.DataFrame(top3)

            rename_map = {
                "rank": "Rank",
                "crop": "Crop",
                "probability": "Probability",
                "confidence_pct": "Confidence (%)",
            }

            st.dataframe(
                top_df.rename(columns=rename_map),
                use_container_width=True,
                hide_index=True,
            )

            if (
                "confidence_pct" in top_df.columns
                and "crop" in top_df.columns
            ):
                st.bar_chart(
                    top_df.set_index("crop")["confidence_pct"]
                )

        else:
            st.info("The API did not return a top-three ranking.")

    with right:

        st.markdown("#### Soil & climate indicators")

        engineered = result.get("engineered_summary", {})

        if engineered:

            items = [
                ("Total NPK", engineered.get("NPK_total", "—")),
                ("N : P ratio", engineered.get("N_to_P_ratio", "—")),
                (
                    "Temperature-humidity index",
                    engineered.get("temp_humidity_index", "—")
                ),
                (
                    "Moisture supply index",
                    engineered.get("moisture_supply_index", "—")
                ),
            ]

            for label, value in items:

                st.markdown(
                    f"""
                    <div class="panel"
                         style="padding:12px 15px;margin-bottom:9px">
                        <span style="color:#52665a;font-size:12px">
                            {label}
                        </span>
                        <div style="font-size:19px;
                                    font-weight:800;
                                    color:#176640">
                            {value}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        else:
            st.info("No engineered feature summary was returned.")

    with st.expander("View raw API response"):
        st.json(result)


# ---------------------------------------------------------
# NAVIGATION CALLBACK
# ---------------------------------------------------------

def open_crop_recommendation():
    st.session_state["nav_page"] = "Crop recommendation"


# ---------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------

with st.sidebar:

    st.markdown(
        """
        <div class="brand-row">
            <div class="brand-mark">🌱</div>
            <div>
                <div class="brand-name">AgriSmart AI</div>
                <div class="brand-sub">INTELLIGENT FARMING</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("**WORKSPACE**")

    page = st.radio(
        "Navigation",
        [
            "Overview",
            "Crop recommendation",
            "Batch analysis",
            "Model insights",
            "Project details",
        ],
        key="nav_page",
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.markdown("**BACKEND CONNECTION**")

    api_url = st.text_input(
        "FastAPI URL",
        value=DEFAULT_API_URL
    ).strip().rstrip("/")

    health_data, health_error = get_health(api_url)

    api_online = bool(health_data.get("model_loaded", False))

    if api_online:

        st.success("● API connected")

        st.caption(
            f"Model: {health_data.get('model_name', 'Stacking Classifier')}"
        )

        st.caption(
            f"Version: {health_data.get('model_version', '1.0.0')}"
        )

    else:

        st.error("● API offline / model unavailable")
        st.caption("Start the FastAPI backend on port 8000.")

    st.markdown("---")
    st.caption("CSE305 · Machine Learning CA4")
    st.caption("AgriSmart AI · Crop Recommendation")


# ---------------------------------------------------------
# HEADER
# ---------------------------------------------------------

st.markdown(
    '<div class="eyebrow">SMART AGRICULTURE PLATFORM</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="hero-title">Grow smarter with data.</div>',
    unsafe_allow_html=True
)

st.markdown(
    """
    <div class="hero-sub">
        Analyze soil and climate conditions to discover suitable crops
        with machine learning.
    </div>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# OVERVIEW
# ---------------------------------------------------------

if page == "Overview":

    st.markdown(
        '<div class="section-title">Farm intelligence overview</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-sub">Your crop recommendation workspace at a glance.</div>',
        unsafe_allow_html=True
    )

    metadata = {}

    if METADATA_PATH.exists():

        try:
            metadata = json.loads(
                METADATA_PATH.read_text(encoding="utf-8")
            )

        except (json.JSONDecodeError, OSError):
            metadata = {}

    metrics = metadata.get("metrics", {})

    accuracy = metrics.get("test_accuracy")
    f1 = metrics.get("test_macro_f1")

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card(
            "Backend status",
            "Online" if api_online else "Offline",
            "FastAPI connection"
        )

    with c2:
        metric_card(
            "Test accuracy",
            f"{accuracy * 100:.2f}%" if isinstance(accuracy, (int, float)) else "—",
            "Model evaluation"
        )

    with c3:
        metric_card(
            "Macro F1 score",
            f"{f1 * 100:.2f}%" if isinstance(f1, (int, float)) else "—",
            "Balanced performance"
        )

    with c4:
        metric_card(
            "Prediction features",
            "07",
            "Soil and climate inputs"
        )

    st.markdown("")

    left, right = st.columns([1.35, 1])

    with left:

        st.markdown('<div class="panel">', unsafe_allow_html=True)

        st.markdown("#### Start a crop analysis")

        st.write(
            "Enter seven soil and weather measurements and let "
            "the trained model recommend a suitable crop."
        )

        st.button(
            "Open crop recommendation →",
            use_container_width=True,
            type="primary",
            on_click=open_crop_recommendation,
        )

        st.markdown("</div>", unsafe_allow_html=True)

    with right:

        st.markdown('<div class="panel">', unsafe_allow_html=True)

        st.markdown("#### Platform status")

        st.markdown(
            f"""
            <span class="status-pill">
                {'MODEL READY' if api_online else 'BACKEND DISCONNECTED'}
            </span>
            """,
            unsafe_allow_html=True,
        )

        st.write(
            "The dashboard sends prediction requests to your "
            "existing FastAPI service."
        )

        st.markdown("</div>", unsafe_allow_html=True)

    if "leaderboard" in metadata:

        st.markdown("#### Model comparison")

        st.dataframe(
            pd.DataFrame(metadata["leaderboard"]),
            use_container_width=True,
            hide_index=True
        )


# ---------------------------------------------------------
# SINGLE CROP PREDICTION
# ---------------------------------------------------------

elif page == "Crop recommendation":

    st.markdown(
        '<div class="section-title">Crop recommendation</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="section-sub">
            Provide the current field conditions. All values are sent
            to your trained model through FastAPI.
        </div>
        """,
        unsafe_allow_html=True
    )

    selected_preset = st.selectbox(
        "Quick-start soil profile",
        list(PRESETS.keys())
    )

    defaults = PRESETS[selected_preset]

    with st.form("crop_prediction_form"):

        st.markdown('<div class="panel">', unsafe_allow_html=True)

        st.markdown("#### 01 · Soil nutrients")

        n1, n2, n3 = st.columns(3)

        with n1:
            N = st.number_input(
                "Nitrogen · N (kg/ha)",
                0.0, 300.0,
                float(defaults["N"]), 1.0
            )

        with n2:
            P = st.number_input(
                "Phosphorus · P (kg/ha)",
                0.0, 300.0,
                float(defaults["P"]), 1.0
            )

        with n3:
            K = st.number_input(
                "Potassium · K (kg/ha)",
                0.0, 300.0,
                float(defaults["K"]), 1.0
            )

        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="panel">', unsafe_allow_html=True)

        st.markdown("#### 02 · Climate conditions")

        t1, t2 = st.columns(2)

        with t1:

            temperature = st.number_input(
                "Temperature (°C)",
                -5.0, 60.0,
                float(defaults["temperature"]), 0.5
            )

            humidity = st.number_input(
                "Relative humidity (%)",
                0.0, 100.0,
                float(defaults["humidity"]), 1.0
            )

        with t2:

            rainfall = st.number_input(
                "Seasonal rainfall (mm)",
                0.0, 1000.0,
                float(defaults["rainfall"]), 5.0
            )

            ph = st.number_input(
                "Soil pH",
                0.0, 14.0,
                float(defaults["ph"]), 0.1
            )

        st.markdown("</div>", unsafe_allow_html=True)

        submitted = st.form_submit_button(
            "🌱  Generate crop recommendation",
            use_container_width=True,
            type="primary"
        )

    if submitted:

        payload = {
            "N": N,
            "P": P,
            "K": K,
            "temperature": temperature,
            "humidity": humidity,
            "ph": ph,
            "rainfall": rainfall,
        }

        if not api_online:

            st.error(
                "The FastAPI backend is not connected. "
                "Start it first, then try again."
            )

        else:

            with st.spinner("Analyzing soil and climate data..."):

                try:

                    result = call_prediction(api_url, payload)

                    st.session_state["last_prediction"] = result
                    st.session_state["last_payload"] = payload

                except requests.exceptions.RequestException as exc:

                    st.error(f"Could not reach the backend: {exc}")

                except Exception as exc:

                    st.error(str(exc))

    if st.session_state.get("last_prediction"):

        st.markdown("---")

        show_prediction(
            st.session_state["last_prediction"]
        )


# ---------------------------------------------------------
# BATCH ANALYSIS
# ---------------------------------------------------------

elif page == "Batch analysis":

    st.markdown(
        '<div class="section-title">Batch soil analysis</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="section-sub">
            Upload a CSV to generate crop recommendations
            for multiple soil samples.
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown('<div class="panel">', unsafe_allow_html=True)

    st.markdown("#### Upload field data")

    st.write(
        "Required columns: "
        "`N, P, K, temperature, humidity, ph, rainfall`"
    )

    uploaded_csv = st.file_uploader(
        "Choose soil dataset",
        type=["csv"]
    )

    st.markdown("</div>", unsafe_allow_html=True)

    required_cols = [
        "N", "P", "K",
        "temperature", "humidity",
        "ph", "rainfall"
    ]

    if uploaded_csv is not None:

        try:

            batch_df = pd.read_csv(uploaded_csv)

            missing = [
                column
                for column in required_cols
                if column not in batch_df.columns
            ]

            if missing:

                st.error(
                    f"Missing required columns: {', '.join(missing)}"
                )

            elif batch_df.empty:

                st.warning("The uploaded CSV has no rows.")

            else:

                st.markdown("#### Preview")

                st.dataframe(
                    batch_df.head(10),
                    use_container_width=True,
                    hide_index=True
                )

                if st.button(
                    "Run batch recommendations",
                    type="primary",
                    disabled=not api_online
                ):

                    predictions = []
                    confidences = []

                    progress = st.progress(0)
                    status = st.empty()
                    failed = []

                    for position, (_, row) in enumerate(
                        batch_df[required_cols].iterrows(),
                        start=1
                    ):

                        try:

                            result = call_prediction(
                                api_url,
                                row.to_dict()
                            )

                            predictions.append(
                                result.get("recommended_crop", "Unknown")
                            )

                            confidences.append(
                                result.get("confidence_pct", 0)
                            )

                        except Exception as exc:

                            predictions.append("ERROR")
                            confidences.append(0.0)

                            failed.append(
                                f"Row {position}: {exc}"
                            )

                        progress.progress(
                            position / len(batch_df)
                        )

                        status.caption(
                            f"Analyzed {position} of {len(batch_df)} rows"
                        )

                    output = batch_df.copy()

                    output["Recommended_Crop"] = predictions
                    output["Confidence_Pct"] = confidences

                    st.session_state["batch_output"] = output

                    if failed:

                        st.warning(
                            f"{len(failed)} row(s) could not be processed."
                        )

                        with st.expander("Show row errors"):

                            for error in failed:
                                st.write(error)

                    else:

                        st.success(
                            "Batch analysis completed successfully."
                        )

        except Exception as exc:

            st.error(f"Unable to read this CSV: {exc}")

    if st.session_state.get("batch_output") is not None:

        output = st.session_state["batch_output"]

        st.markdown("#### Recommendation results")

        st.dataframe(
            output,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download results as CSV",
            data=output.to_csv(index=False).encode("utf-8"),
            file_name="agrismart_crop_recommendations.csv",
            mime="text/csv",
            use_container_width=True,
        )


# ---------------------------------------------------------
# MODEL INSIGHTS
# ---------------------------------------------------------

elif page == "Model insights":

    st.markdown(
        '<div class="section-title">Model performance & explainability</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="section-sub">
            Evaluation metrics and experiment visualizations
            from the training pipeline.
        </div>
        """,
        unsafe_allow_html=True
    )

    if METADATA_PATH.exists():

        try:

            metadata = json.loads(
                METADATA_PATH.read_text(encoding="utf-8")
            )

            metrics = metadata.get("metrics", {})

            a, b, c, d = st.columns(4)

            with a:
                metric_card(
                    "Test accuracy",
                    f"{metrics.get('test_accuracy', 0) * 100:.2f}%",
                    "Held-out test set"
                )

            with b:
                metric_card(
                    "Macro F1",
                    f"{metrics.get('test_macro_f1', 0) * 100:.2f}%",
                    "Classification balance"
                )

            with c:
                metric_card(
                    "Macro ROC-AUC",
                    f"{metrics.get('test_macro_roc_auc', 0):.4f}",
                    "One-vs-rest"
                )

            with d:
                metric_card(
                    "Macro PR-AUC",
                    f"{metrics.get('test_macro_pr_auc', 0):.4f}",
                    "Precision-recall"
                )

            if "leaderboard" in metadata:

                st.markdown("#### Validation leaderboard")

                st.dataframe(
                    pd.DataFrame(metadata["leaderboard"]),
                    use_container_width=True,
                    hide_index=True
                )

        except Exception as exc:

            st.error(
                f"Could not read model metadata: {exc}"
            )

    else:

        st.info(
            "Model metadata file was not found in the models folder."
        )

    figures = [
        (
            "08_full_model_leaderboard.png",
            "Model leaderboard"
        ),
        (
            "13_test_confusion_matrix.png",
            "Test-set confusion matrix"
        ),
        (
            "12_shap_global_importance.png",
            "Global SHAP feature importance"
        ),
        (
            "06_domain_agroclimatic_map.png",
            "Agro-climatic niche map"
        ),
    ]

    available = [
        (filename, title)
        for filename, title in figures
        if (FIG_DIR / filename).exists()
    ]

    if available:

        st.markdown("#### Training visualizations")

        for start in range(0, len(available), 2):

            cols = st.columns(2)

            for col, (filename, title) in zip(
                cols,
                available[start:start + 2]
            ):

                with col:

                    st.image(
                        str(FIG_DIR / filename),
                        caption=title,
                        use_container_width=True
                    )

    else:

        st.info(
            "No saved figures were found in reports/figures."
        )


# ---------------------------------------------------------
# PROJECT DETAILS
# ---------------------------------------------------------

elif page == "Project details":

    st.markdown(
        '<div class="section-title">About AgriSmart AI</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="section-sub">
            Project overview, model pipeline, and application architecture.
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="panel">
            <h3 style="margin-top:0;color:#173b28">
                🌾 Intelligent Crop Recommendation System
            </h3>
            <p style="color:#52665a">
                AgriSmart AI uses soil nutrient values and climate
                conditions to recommend a suitable crop using a
                trained machine-learning pipeline.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    details = [
        ("Student", "Shaik Syed Basha"),
        ("Course", "CSE305 — Machine Learning Fundamentals"),
        (
            "Dataset",
            "Crop Recommendation Dataset · 2,200 records · "
            "7 numerical features · 22 crop classes"
        ),
        ("Model artifact", "models/model_pipeline.joblib"),
        (
            "ML pipeline",
            "AgronomicFeatureEngineer + StackingClassifier"
        ),
        (
            "Base estimators",
            "Tuned Random Forest, RBF-SVM, and Gradient Boosting"
        ),
        ("Backend", "FastAPI · GET /health · POST /predict"),
        (
            "Frontend",
            "Streamlit dashboard consuming the REST API"
        ),
    ]

    for label, value in details:

        st.markdown(
            f"""
            <div class="panel"
                 style="padding:14px 18px;margin-bottom:9px">
                <div style="
                    color:#52665a;
                    font-size:11px;
                    font-weight:700;
                    text-transform:uppercase;
                    letter-spacing:.7px">
                    {label}
                </div>
                <div style="
                    color:#173b28;
                    font-size:14px;
                    font-weight:600;
                    margin-top:4px">
                    {value}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------

st.markdown(
    """
    <div class="footer-note">
        AgriSmart AI · Smart agriculture powered by machine learning
    </div>
    """,
    unsafe_allow_html=True,
)
