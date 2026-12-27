"""Streamlit UI for compressing uploaded PDFs."""

from __future__ import annotations

import hashlib
import tempfile
from pathlib import Path

import pymupdf
import streamlit as st

from compress_pdf import compress_pdf


st.set_page_config(
    page_title="PDF Compressor",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    html, body, [class*="css"] { font-family: Inter, ui-sans-serif, system-ui, sans-serif; }
    .stApp {
        background:
            radial-gradient(ellipse at 0% 0%, rgba(102, 156, 255, .12), transparent 32%),
            radial-gradient(ellipse at 100% 8%, rgba(151, 118, 255, .10), transparent 30%),
            #f6f8fc;
        color: #17243a;
    }
    [data-testid="stHeader"] { background: transparent; }
    .block-container { max-width: 1060px; padding-top: 1.7rem; padding-bottom: 3.5rem; }
    .hero {
        position: relative;
        overflow: hidden;
        padding: 1.55rem 2.1rem 1.8rem;
        border: 1px solid rgba(255, 255, 255, .18);
        border-radius: 26px;
        background: linear-gradient(118deg, #111d35 0%, #1e3761 55%, #5149a5 100%);
        box-shadow: 0 22px 55px rgba(22, 37, 68, .18);
        color: white;
        margin-bottom: 1.35rem;
    }
    .hero:after {
        content: '';
        position: absolute;
        width: 320px;
        height: 320px;
        right: -80px;
        top: -150px;
        border: 1px solid rgba(255, 255, 255, .12);
        border-radius: 50%;
        box-shadow: 0 0 0 34px rgba(255,255,255,.025), 0 0 0 72px rgba(255,255,255,.02);
        pointer-events: none;
    }
    .hero-top, .hero-bottom, .brand-lockup { display: flex; align-items: center; }
    .hero-top, .hero-bottom { justify-content: space-between; position: relative; z-index: 1; }
    .brand-lockup { gap: .65rem; color: #e6edff; font-size: .76rem; font-weight: 700; letter-spacing: .12em; }
    .brand-icon {
        display: grid;
        width: 2rem;
        height: 2rem;
        place-items: center;
        border: 1px solid rgba(255,255,255,.22);
        border-radius: 9px;
        background: rgba(255,255,255,.12);
        font-size: .72rem;
        letter-spacing: -.04em;
    }
    .privacy-pill {
        padding: .4rem .72rem;
        border: 1px solid rgba(255,255,255,.18);
        border-radius: 999px;
        background: rgba(255,255,255,.08);
        color: #e6edff;
        font-size: .78rem;
    }
    .hero-copy { position: relative; z-index: 1; padding: 1.35rem 0 1.45rem; }
    .hero h1 {
        color: white;
        font-family: Inter, ui-sans-serif, system-ui, sans-serif;
        font-size: clamp(2.3rem, 5vw, 3.35rem);
        font-weight: 800;
        letter-spacing: -.055em;
        line-height: 1.08;
        margin: 0 0 .7rem;
    }
    .hero h1 span { color: #aabaff; }
    .hero p { color: #c7d3eb; font-size: 1rem; max-width: 590px; line-height: 1.65; margin: 0; }
    .hero-bottom { justify-content: flex-start; gap: .65rem; color: #c4cfe5; font-size: .76rem; }
    .hero-bottom span { padding: .35rem .65rem; border-radius: 999px; background: rgba(255,255,255,.07); }
    .step-title { color: #192942; font-size: 1.05rem; font-weight: 750; letter-spacing: -.02em; margin: .15rem 0 .2rem; }
    .step-copy { color: #77849a; font-size: .86rem; margin: 0 0 1rem; }
    [data-testid="stVerticalBlockBorderWrapper"] {
        border-color: #e7ebf3;
        border-radius: 19px;
        background: rgba(255,255,255,.86);
        box-shadow: 0 8px 25px rgba(30, 49, 82, .045);
    }
    [data-testid="stFileUploader"] section {
        border: 1.5px dashed #bec9dc;
        border-radius: 15px;
        background: #f9fbff;
        transition: border-color .18s ease, background .18s ease;
    }
    [data-testid="stFileUploader"] section:hover { border-color: #7a8ee0; background: #f4f6ff; }
    [data-testid="stFileUploader"] p,
    [data-testid="stFileUploader"] span,
    [data-testid="stFileUploader"] small,
    [data-testid="stFileUploader"] label {
        color: #52627c !important;
    }
    [data-testid="stFileUploader"] button {
        border: 1px solid #d4dff5 !important;
        border-radius: 9px !important;
        background: #eaf0ff !important;
        color: #294b91 !important;
    }
    [data-testid="stFileUploader"] button:hover { background: #dce7ff !important; }
    [data-testid="stNumberInput"] label,
    [data-testid="stNumberInput"] label p {
        color: #34445f !important;
        font-weight: 650;
    }
    [data-testid="stNumberInput"] input {
        border: 1px solid #cbd5e5 !important;
        border-radius: 10px !important;
        background: #ffffff !important;
        color: #20314d !important;
        caret-color: #315db8;
    }
    [data-testid="stNumberInput"] button {
        border-color: #cbd5e5 !important;
        background: #f1f4fa !important;
        color: #34445f !important;
    }
    [data-testid="stNumberInput"] button:hover { background: #e4eaf5 !important; }
    [data-testid="stMetric"] {
        padding: .85rem 1rem;
        border: 1px solid #e8edf5;
        border-radius: 15px;
        background: #fbfcff;
    }
    [data-testid="stMetricLabel"] { color: #758198; }
    [data-testid="stMetricValue"] { color: #1b2c49; font-family: Inter, ui-sans-serif, system-ui, sans-serif; }
    [data-testid="stDownloadButton"] button {
        min-height: 3.15rem;
        border: 0;
        border-radius: 12px;
        background: linear-gradient(100deg, #315db8, #654fc2);
        color: white;
        font-weight: 700;
        box-shadow: 0 9px 20px rgba(64, 83, 171, .17);
    }
    [data-testid="stDownloadButton"] button:hover { border: 0; filter: brightness(1.07); }
    div.stButton > button[kind="primary"] {
        min-height: 3.2rem;
        border: 0;
        border-radius: 12px;
        background: linear-gradient(100deg, #315db8, #654fc2);
        color: white;
        font-weight: 700;
        box-shadow: 0 9px 20px rgba(64, 83, 171, .17);
        transition: transform .18s ease, filter .18s ease;
    }
    div.stButton > button[kind="primary"]:hover { border: 0; filter: brightness(1.06); transform: translateY(-1px); }
    div.stButton > button[kind="primary"]:disabled { background: #c8d0df; color: #fff; box-shadow: none; }
    .privacy-note {
        padding: .8rem 1rem;
        border: 1px solid #e5eaf2;
        border-radius: 13px;
        background: rgba(255,255,255,.65);
        color: #69768d;
        font-size: .82rem;
        text-align: center;
    }
    @media (max-width: 700px) {
        .block-container { padding: 1rem 1rem 2rem; }
        .hero { padding: 1.25rem 1.2rem 1.4rem; border-radius: 20px; }
        .privacy-pill { font-size: .68rem; }
        .hero-bottom { flex-wrap: wrap; gap: .4rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
        <div class="hero-top">
            <div class="brand-lockup"><span class="brand-icon">PDF</span> PAPERLIGHT</div>
            <span class="privacy-pill">✦ &nbsp; Files stay temporary</span>
        </div>
        <div class="hero-copy">
            <h1>Less weight.<br><span>Same pages.</span></h1>
            <p>Compress your PDF to the size you need. Your finished file is ready to download when you are.</p>
        </div>
        <div class="hero-bottom">
            <span>01 &nbsp; Upload</span><span>02 &nbsp; Set a limit</span><span>03 &nbsp; Download</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

upload_column, settings_column = st.columns([1.2, 0.8], gap="medium")
with upload_column:
    with st.container(border=True):
        st.markdown('<div class="step-title">01 &nbsp; Add your PDF</div>', unsafe_allow_html=True)
        st.markdown('<div class="step-copy">Choose a file from your device to get started.</div>', unsafe_allow_html=True)
        uploaded_pdf = st.file_uploader(
            "Upload a PDF",
            type=["pdf"],
            accept_multiple_files=False,
            label_visibility="collapsed",
        )
        if uploaded_pdf is not None:
            st.caption(f"Selected · {uploaded_pdf.name} · {uploaded_pdf.size / 1024:.1f} KB")

uploaded_data = uploaded_pdf.getvalue() if uploaded_pdf is not None else None
upload_fingerprint = (
    hashlib.sha256(uploaded_data).hexdigest()
    if uploaded_data is not None
    else "no-file"
)

with settings_column:
    with st.container(border=True):
        st.markdown('<div class="step-title">02 &nbsp; Set your limit</div>', unsafe_allow_html=True)
        st.markdown('<div class="step-copy">Set a limit below the size of your original PDF.</div>', unsafe_allow_html=True)
        if uploaded_pdf is not None:
            maximum_target_kb = max((uploaded_pdf.size - 1) / 1024, 0.001)
            default_target_kb = min(500.0, maximum_target_kb)
            target_kb = st.number_input(
                "Maximum size (KB)",
                min_value=0.001,
                max_value=maximum_target_kb,
                value=default_target_kb,
                step=50.0,
                format="%.3f",
                key=f"target_kb_{upload_fingerprint}",
                help="This limit is capped just below your original PDF size.",
            )
            st.caption(
                f"Original · {uploaded_pdf.size / 1024:.1f} KB  ·  "
                f"Target must be smaller than the original"
            )
        else:
            target_kb = st.number_input(
                "Maximum size (KB)",
                min_value=1.0,
                value=500.0,
                step=50.0,
                disabled=True,
                help="Upload a PDF to set a maximum below its current size.",
            )
            st.caption("Upload a PDF to set its compression target.")

st.markdown(
    '<div class="privacy-note">🔒 &nbsp; Compressed files are held temporarily and only returned when you click download.</div>',
    unsafe_allow_html=True,
)
st.write("")

selection_key = (
    f"{uploaded_pdf.name}|{upload_fingerprint}|{target_kb:g}"
    if uploaded_pdf is not None and uploaded_data is not None
    else None
)
if st.session_state.get("selection_key") != selection_key:
    st.session_state.pop("compression_result", None)
    st.session_state["selection_key"] = selection_key

if st.button(
    "Compress PDF",
    type="primary",
    use_container_width=True,
    disabled=uploaded_pdf is None,
):
    if uploaded_pdf is None:
        st.warning("Upload a PDF before starting compression.")
    elif uploaded_data is None or not uploaded_data.lstrip().startswith(b"%PDF-"):
        st.error("This file does not appear to contain a valid PDF.")
    elif target_kb * 1024 >= uploaded_pdf.size:
        st.error("The target size must be smaller than the uploaded PDF.")
    else:
        try:
            with tempfile.TemporaryDirectory(prefix="pdf_compress_") as temporary_directory:
                input_name = Path(uploaded_pdf.name).name
                input_path = Path(temporary_directory) / input_name
                output_name = f"{input_path.stem}_compressed_{target_kb:g}kb.pdf"
                output_path = Path(temporary_directory) / output_name
                input_path.write_bytes(uploaded_data)

                with st.spinner("Compressing your PDF… larger files may take a moment."):
                    success = compress_pdf(input_path, output_path, target_kb)
                output_data = output_path.read_bytes() if success else None

            if success:
                st.session_state["compression_result"] = {
                    "data": output_data,
                    "name": output_name,
                    "input_size": uploaded_pdf.size,
                    "target_kb": target_kb,
                }
            else:
                st.session_state.pop("compression_result", None)
                st.error(
                    f"Could not reduce this PDF to {target_kb:g} KB. "
                    "No oversized output was saved. Try a larger target size."
                )
        except (FileNotFoundError, ValueError, OSError, RuntimeError, pymupdf.FileDataError) as exc:
            st.session_state.pop("compression_result", None)
            st.error(f"Compression failed: {exc}")

result = st.session_state.get("compression_result")
if result:
    output_data = result["data"]
    output_size_kb = len(output_data) / 1024
    st.markdown("---")
    with st.container(border=True):
        st.markdown('<div class="step-title">Your compressed PDF is ready</div>', unsafe_allow_html=True)
        st.markdown('<div class="step-copy">Review the result, then download it to your device.</div>', unsafe_allow_html=True)
        metric_columns = st.columns(3)
        metric_columns[0].metric("Original", f"{result['input_size'] / 1024:.1f} KB")
        metric_columns[1].metric("Compressed", f"{output_size_kb:.1f} KB")
        metric_columns[2].metric("Target", f"{result['target_kb']:g} KB")
        st.write("")
        st.download_button(
            "Download compressed PDF",
            data=output_data,
            file_name=result["name"],
            mime="application/pdf",
            type="primary",
            use_container_width=True,
        )

st.markdown("---")
st.caption(
    "Note: Compression rasterizes each page. Text will not be searchable or selectable, "
    "and interactive content such as forms and links is not preserved. Keep your original PDF."
)
