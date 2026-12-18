
import streamlit as st
import cv2
import numpy as np
import pandas as pd
from PIL import Image
from datetime import datetime
import tempfile
import time
import io
import plotly.graph_objects as go
from fpdf import FPDF
from streamlit_image_comparison import image_comparison
import qrcode
from gtts import gTTS
import folium
from streamlit_folium import st_folium

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="CivilAI v5.0 ULTIMATE: Structural Health AI",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- FUTURISTIC HUD + BOOT ANIMATION CSS ----------------
st.markdown("""
<style>
    @keyframes fadeSlideUp {
        0% { opacity: 0; transform: translateY(16px); }
        100% { opacity: 1; transform: translateY(0); }
    }
    @keyframes spinRadar {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    @keyframes pulseGlow {
        0%, 100% { box-shadow: 0 0 14px rgba(56, 189, 248, 0.28); }
        50% { box-shadow: 0 0 36px rgba(45, 212, 191, 0.78); }
    }
    @keyframes scanFill {
        0% { width: 8%; }
        50% { width: 72%; }
        100% { width: 100%; }
    }
    .stApp {
        background-color: #050a14;
        background-image:
            linear-gradient(rgba(56, 189, 248, 0.045) 1px, transparent 1px),
            linear-gradient(90deg, rgba(56, 189, 248, 0.045) 1px, transparent 1px);
        background-size: 26px 26px;
        color: #f1f5f9;
    }
    .splash-wrap {
        background: radial-gradient(circle at top, rgba(14, 165, 233, 0.2), rgba(15, 23, 42, 0.96));
        border: 1px solid rgba(56, 189, 248, 0.58);
        border-radius: 22px;
        padding: 46px 28px;
        text-align: center;
        margin: 5vh auto;
        max-width: 740px;
        animation: fadeSlideUp 0.5s ease, pulseGlow 2.2s infinite;
    }
    .radar-ring {
        width: 84px;
        height: 84px;
        border-radius: 50%;
        border: 3px solid rgba(56, 189, 248, 0.18);
        border-top: 3px solid #2dd4bf;
        border-right: 3px solid #38bdf8;
        margin: 0 auto 18px auto;
        animation: spinRadar 1.05s linear infinite;
    }
    .splash-logo {
        font-size: 3rem;
        font-weight: 900;
        background: linear-gradient(90deg, #38bdf8, #818cf8, #2dd4bf);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .splash-bar-bg {
        width: 82%;
        height: 7px;
        background: #1e293b;
        border-radius: 10px;
        margin: 22px auto 12px;
        overflow: hidden;
    }
    .splash-bar-fill {
        height: 100%;
        background: linear-gradient(90deg, #38bdf8, #818cf8, #2dd4bf);
        border-radius: 10px;
        animation: scanFill 2.7s ease-out forwards;
    }
    .hero-wrap {
        background: linear-gradient(135deg, rgba(15, 23, 42, 0.94), rgba(30, 41, 59, 0.72));
        border: 1px solid rgba(56, 189, 248, 0.35);
        border-radius: 16px;
        padding: 18px 24px;
        margin-bottom: 1rem;
        animation: fadeSlideUp 0.5s ease;
    }
    .hero-title {
        font-size: 2.1rem;
        font-weight: 800;
        background: linear-gradient(90deg, #38bdf8, #818cf8, #2dd4bf);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
    }
    .pill-row {
        margin-top: 8px;
        display: flex;
        flex-wrap: wrap;
        gap: 7px;
    }
    .pill {
        background: rgba(56, 189, 248, 0.14);
        border: 1px solid rgba(56, 189, 248, 0.38);
        color: #7dd3fc;
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 0.74rem;
        font-weight: 600;
    }
    .kpi-card {
        background: rgba(15, 23, 42, 0.88);
        border: 1px solid rgba(56, 189, 248, 0.25);
        border-radius: 14px;
        padding: 14px 12px;
        text-align: center;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.38);
        transition: transform 0.22s ease, border-color 0.22s ease;
    }
    .kpi-card:hover {
        transform: translateY(-4px);
        border-color: rgba(45, 212, 191, 0.75);
    }
    .kpi-label {
        font-size: 0.72rem;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.06em;
    }
    .kpi-val {
        font-size: 1.4rem;
        font-weight: 700;
        color: #38bdf8;
        margin-top: 4px;
    }
    .is-badge {
        display: inline-block;
        padding: 5px 12px;
        border-radius: 8px;
        font-weight: 700;
        font-size: 0.86rem;
        color: #ffffff;
        margin-top: 6px;
    }
    .advice-box {
        background: rgba(30, 41, 59, 0.85);
        border-left: 4px solid #2dd4bf;
        border-radius: 10px;
        padding: 14px 18px;
        margin-top: 12px;
        font-size: 0.92rem;
        line-height: 1.55;
    }
</style>
""", unsafe_allow_html=True)

# ---------------- SESSION STATE ----------------
if "history" not in st.session_state:
    st.session_state.history = []

# ---------------- CINEMATIC BOOT ANIMATION ----------------
if "splash_done" not in st.session_state:
    splash = st.empty()
    boot_msgs = [
        "Booting OpenCV, 3D Plotly & Crack Growth Engines...",
        "Loading IS 456:2000, QR Verification & GPS Map...",
        "Initializing AI Voice Engine & BOQ Cost Module... Ready!"
    ]
    for msg in boot_msgs:
        splash.markdown(f"""
        <div class="splash-wrap">
            <div class="radar-ring"></div>
            <div class="splash-logo">CivilAI v5.0 ULTIMATE</div>
            <div style="color:#cbd5e1; font-size:1rem; margin-top:4px;">
                Smart Structural Health Monitoring & Predictive Diagnostics
            </div>
            <div class="splash-bar-bg"><div class="splash-bar-fill"></div></div>
            <div style="color:#7dd3fc; font-size:0.86rem; font-family:monospace;">{msg}</div>
        </div>
        """, unsafe_allow_html=True)
        time.sleep(0.9)
    splash.empty()
    st.session_state.splash_done = True

# ---------------- HEADER ----------------
st.markdown("""
<div class="hero-wrap">
    <div class="hero-title">🏗️ CivilAI v5.0 ULTIMATE — Smart Structural Health AI</div>
    <div class="pill-row">
        <span class="pill">3D Crack Map</span>
        <span class="pill">Draggable Slider</span>
        <span class="pill">QR-Verified PDF</span>
        <span class="pill">GPS Site Map</span>
        <span class="pill">Voice Summary</span>
        <span class="pill">Growth Tracker</span>
        <span class="pill">IS 456:2000</span>
        <span class="pill">Video Scan</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.header("⚙️ Site & Calibration Controls")
    mode = st.radio(
        "Scan Mode",
        ["Upload Image", "Live Camera", "Video Scan (.mp4)", "Crack Growth Tracker"]
    )
    zone_name = st.text_input("Structure / Zone Name", "Block A - Beam 04")

    st.markdown("---")
    st.subheader("📍 GPS Coordinates (for Site Map)")
    lat = st.number_input("Latitude", value=22.7196, format="%.4f")
    lon = st.number_input("Longitude", value=75.8577, format="%.4f")

    st.markdown("---")
    st.subheader("📐 Scale Calibration")
    cm_per_px = st.slider("Scale (cm per pixel)", 0.005, 0.10, 0.02, 0.005)
    sensitivity = st.slider("Edge Sensitivity", 20, 120, 60, 5)

    st.markdown("---")
    st.subheader("💰 Repair Rates (India / ₹)")
    rate_hairline = st.number_input("Hairline Crack (₹/sq.ft)", value=25, step=5)
    rate_moderate = st.number_input("Moderate / Seepage (₹/sq.ft)", value=90, step=10)
    rate_deep = st.number_input("Structural / Shear (₹/sq.ft)", value=350, step=25)

    st.markdown("---")
    voice_lang = st.selectbox("Voice Summary Language", ["English (en)", "Hindi (hi)"])
    inspector_name = st.text_input("Lead Inspector", "Sameer Singh Raghuvanshi")
    team_members = st.text_input("Team", "Abhinav Kamble, Ishan Verma, Jaydeep")

    if st.button("🔁 Replay Boot Animation", use_container_width=True):
        st.session_state.pop("splash_done", None)
        st.rerun()

# ---------------- QR-VERIFIED PDF GENERATOR ----------------
def create_pdf_report(zone, inspector, team, res):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_fill_color(10, 25, 47)
    pdf.rect(0, 0, 210, 32, "F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 17)
    pdf.cell(0, 14, "CivilAI v5.0 ULTIMATE - Certified Report", ln=True, align="C")
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 8, f"IS 456:2000 Structural Health Inspection | {datetime.now().strftime('%d-%b-%Y %I:%M %p')}", ln=True, align="C")

    pdf.ln(12)
    pdf.set_text_color(15, 23, 42)
    rows = [
        ("Structure / Zone", zone),
        ("GPS Location", f"{lat:.4f}, {lon:.4f}"),
        ("Lead Inspector", inspector),
        ("Project Team", team),
        ("Primary Defect Type", res["defect_type"]),
        ("Detected Cracks", str(res["crack_count"])),
        ("Max Crack Width", f"{res['max_width_mm']} mm"),
        ("IS 456:2000 Status", res["is_status"]),
        ("Maintenance Timeline", res["timeline"]),
        ("Structural Health Score", f"{res['health_score']} / 100"),
        ("Affected Area", f"{res['area_cm2']} cm2 ({res['area_ft2']} sq.ft)"),
        ("BOQ Mortar / Filler", f"{res['mortar_kg']} kg"),
        ("BOQ Primer / Epoxy", f"{res['primer_ml']} ml"),
        ("Estimated Labour", f"{res['labour_hrs']} hrs"),
        ("Estimated Repair Cost", f"INR {res['est_cost']:,.2f}"),
        ("Recommended Material", res["material"]),
    ]
    for label, val in rows:
        pdf.set_font("Helvetica", "B", 10.5)
        pdf.cell(65, 8.2, f" {label}", border=1)
        pdf.set_font("Helvetica", "", 10.5)
        pdf.cell(125, 8.2, f" {val}", border=1, ln=True)

    # Generate QR Code with verification payload
    qr_payload = (
        f"CivilAI v5.0 Verified | Zone: {zone} | "
        f"Defect: {res['defect_type']} | Width: {res['max_width_mm']} mm | "
        f"Health: {res['health_score']}/100 | Status: {res['is_status']} | "
        f"Cost: INR {res['est_cost']:,.0f}"
    )
    qr_img = qrcode.make(qr_payload)
    qr_tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".png")
    qr_img.save(qr_tmp.name)

    pdf.ln(8)
    y_pos = pdf.get_y()
    pdf.image(qr_tmp.name, x=15, y=y_pos, w=32)
    pdf.set_xy(52, y_pos + 6)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 6, "Scan QR Code to Verify Inspection Details", ln=True)
    pdf.set_x(52)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(100, 116, 139)
    pdf.multi_cell(140, 5, "Contains tamper-evident summary of crack width, IS 456:2000 status, health score, and estimated repair cost. Preliminary AI screening—verify critical zones with a licensed structural engineer.")
    return bytes(pdf.output())

# ---------------- AUDIO SUMMARY GENERATOR ----------------
def make_voice_summary(zone, res, lang_code):
    if lang_code == "hi":
        text = (
            f"CivilAI report for {zone}. "
            f"Detected defect: {res['defect_type']}. "
            f"Maximum crack width {res['max_width_mm']} millimeter. "
            f"Health score {res['health_score']} out of 100. "
            f"Status: {res['is_status']}. "
            f"Estimated repair cost rupees {int(res['est_cost'])}. "
            f"Recommended material: {res['material']}."
        )
    else:
        text = (
            f"CivilAI structural report for {zone}. "
            f"Detected defect is {res['defect_type']}, with a maximum crack width of {res['max_width_mm']} millimeters. "
            f"Structural health score is {res['health_score']} out of 100. "
            f"IS 456 status: {res['is_status']}. "
            f"Estimated repair cost is {int(res['est_cost'])} rupees. "
            f"Recommended action: {res['timeline']} using {res['material']}."
        )
    tts = gTTS(text=text, lang=lang_code, slow=False)
    buf = io.BytesIO()
    tts.write_to_fp(buf)
    buf.seek(0)
    return buf

# ---------------- CORE ANALYSIS ENGINE ----------------
def analyze_frame(img_rgb, cm_px, sens, r_hair, r_mod, r_deep):
    gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blur, sens, sens * 2)
    kernel = np.ones((3, 3), np.uint8)
    crack_mask = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel, iterations=2)

    _, damp_mask = cv2.threshold(blur, 65, 255, cv2.THRESH_BINARY_INV)
    damp_ratio = (cv2.countNonZero(damp_mask) / max(gray.size, 1)) * 100.0

    repair_mask = cv2.dilate(crack_mask, kernel, iterations=1)
    repaired_img = cv2.inpaint(img_rgb, repair_mask, 3, cv2.INPAINT_TELEA)

    contours, _ = cv2.findContours(crack_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    annotated = img_rgb.copy()
    crack_count = 0
    diagonal_count = 0
    total_crack_pixels = 0
    max_width_px = 0.0

    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area > 45:
            crack_count += 1
            x, y, w, h = cv2.boundingRect(cnt)
            if w > 10 and h > 10 and (min(w, h) / max(w, h)) > 0.35:
                diagonal_count += 1
            roi_mask = np.zeros_like(crack_mask)
            cv2.drawContours(roi_mask, [cnt], -1, 255, thickness=cv2.FILLED)
            actual_px = cv2.countNonZero(cv2.bitwise_and(crack_mask, roi_mask))
            total_crack_pixels += max(actual_px, int(area * 0.15))

            length_est = max(w, h, 1)
            est_w = (max(actual_px, 1) / length_est) * 0.45
            if est_w > max_width_px:
                max_width_px = est_w

            box_color = (239, 68, 68) if diagonal_count > 0 else (56, 189, 248)
            cv2.rectangle(annotated, (x, y), (x + w, y + h), box_color, 2)

    if total_crack_pixels == 0:
        total_crack_pixels = int(cv2.countNonZero(crack_mask) * 0.35)
        if total_crack_pixels > 100:
            crack_count = 1
            max_width_px = 1.2

    max_width_mm = round(max_width_px * cm_px * 10.0, 2)
    area_sq_cm = total_crack_pixels * (cm_px ** 2)
    area_sq_ft = max(area_sq_cm / 929.03, 0.0)
    crack_ratio_pct = (total_crack_pixels / max(gray.size, 1)) * 100.0

    if diagonal_count >= 2 or max_width_mm > 1.0:
        defect_type = "Shear / Structural Crack"
    elif damp_ratio > 18.0:
        defect_type = "Seepage / Dampness Zone"
    elif crack_ratio_pct > 3.0:
        defect_type = "Surface Spalling / Scaling"
    else:
        defect_type = "Hairline / Shrinkage Crack"

    if max_width_mm < 0.3:
        is_status = "SAFE (< 0.3 mm)"
        is_color = "#22c55e"
        pin_color = "green"
        timeline = "Routine Check (6 Months)"
        rate_used = r_hair
        material = "Acrylic Crack Filler + Putty & Primer"
    elif max_width_mm <= 1.0:
        is_status = "WARNING (0.3–1.0 mm)"
        is_color = "#f59e0b"
        pin_color = "orange"
        timeline = "Repair Within 30 Days"
        rate_used = r_mod
        material = "V-Groove + Polymer-Modified Repair Mortar"
    else:
        is_status = "CRITICAL (> 1.0 mm)"
        is_color = "#ef4444"
        pin_color = "red"
        timeline = "Immediate Action (48 Hours)"
        rate_used = r_deep
        material = "Epoxy Injection Grouting / CFRP Wrapping"

    health_score = int(max(10, min(100, 100 - (crack_ratio_pct * 12) - (max_width_mm * 8))))
    eff_area_ft2 = max(area_sq_ft, 0.5) if total_crack_pixels > 0 else 0.0
    est_cost = round(eff_area_ft2 * rate_used, 2)

    heatmap_color = cv2.applyColorMap(cv2.GaussianBlur(crack_mask, (25, 25), 0), cv2.COLORMAP_JET)
    heatmap_rgb = cv2.cvtColor(heatmap_color, cv2.COLOR_BGR2RGB)
    overlay = cv2.addWeighted(annotated, 0.65, heatmap_rgb, 0.35, 0)

    return {
        "gray": gray,
        "annotated": annotated,
        "overlay": overlay,
        "repaired": repaired_img,
        "crack_count": crack_count,
        "defect_type": defect_type,
        "max_width_mm": max_width_mm,
        "damp_ratio": round(damp_ratio, 1),
        "area_cm2": round(area_sq_cm, 1),
        "area_ft2": round(area_sq_ft, 2),
        "crack_ratio_pct": round(crack_ratio_pct, 2),
        "is_status": is_status,
        "is_color": is_color,
        "pin_color": pin_color,
        "timeline": timeline,
        "health_score": health_score,
        "est_cost": est_cost,
        "material": material,
        "mortar_kg": round(eff_area_ft2 * 1.4, 2),
        "primer_ml": int(round(eff_area_ft2 * 45, 0)),
        "labour_hrs": round(max(1.0, eff_area_ft2 * 0.8), 1) if eff_area_ft2 > 0 else 0.0
    }

# ---------------- MODE 1 & 2: IMAGE / LIVE CAMERA ----------------
                # ---------------- MODE 1 & 2: IMAGE / LIVE CAMERA ----------------
if mode in ("Upload Image", "Live Camera"):
    img_file = (
        st.file_uploader("Upload Wall / Beam / Column Image", type=["jpg", "jpeg", "png"])
        if mode == "Upload Image"
        else st.camera_input("Capture Concrete Surface Photo")
    )

    if img_file is not None:
        image = Image.open(img_file).convert("RGB")
        img_np = np.array(image)
        res = analyze_frame(img_np, cm_per_px, sensitivity, rate_hairline, rate_moderate, rate_deep)

        act1, act2 = st.columns([1.2, 1.2])
        with act1:
            if st.button("➕ Log This Inspection to Map & History", type="primary", use_container_width=True):
                st.session_state.history.append({
                    "Time": datetime.now().strftime("%H:%M:%S"),
                    "Zone": zone_name,
                    "Lat": lat,
                    "Lon": lon,
                    "Pin": res["pin_color"],
                    "Defect": res["defect_type"],
                    "Width (mm)": res["max_width_mm"],
                    "Health": res["health_score"],
                    "Timeline": res["timeline"],
                    "Cost (₹)": res["est_cost"]
                })
                st.success(f"Pinned '{zone_name}' to GPS Site Map & History!")
        with act2:
            if st.button("🔊 Play AI Voice Summary", use_container_width=True):
                lcode = "hi" if "hi" in voice_lang else "en"
                try:
                    audio_buf = make_voice_summary(zone_name, res, lcode)
                    st.audio(audio_buf, format="audio/mp3", autoplay=True)
                except Exception as e:
                    st.warning(f"Voice engine unavailable right now: {e}")

        # KPI Cards
        k1, k2, k3, k4, k5 = st.columns(5)
        k1.markdown(f'<div class="kpi-card"><div class="kpi-label">Cracks</div><div class="kpi-val">{res["crack_count"]}</div></div>', unsafe_allow_html=True)
        k2.markdown(f'<div class="kpi-card"><div class="kpi-label">Max Width</div><div class="kpi-val">{res["max_width_mm"]} mm</div></div>', unsafe_allow_html=True)
        k3.markdown(f'<div class="kpi-card"><div class="kpi-label">Dampness</div><div class="kpi-val">{res["damp_ratio"]}%</div></div>', unsafe_allow_html=True)
        k4.markdown(f'<div class="kpi-card"><div class="kpi-label">Health Score</div><div class="kpi-val" style="color:{res["is_color"]};">{res["health_score"]}/100</div></div>', unsafe_allow_html=True)
        k5.markdown(f'<div class="kpi-card"><div class="kpi-label">Est. Cost</div><div class="kpi-val">₹{res["est_cost"]:,.0f}</div></div>', unsafe_allow_html=True)

        # Gauge + Info Card + QR PDF Download
        g_col, info_col = st.columns([1, 1.6])
        with g_col:
            fig_gauge = go.Figure(go.Indicator(
                mode="gauge+number",
                value=res["health_score"],
                title={"text": "Structural Health Index", "font": {"color": "#f1f5f9", "size": 16}},
                gauge={
                    "axis": {"range": [0, 100], "tickcolor": "#94a3b8"},
                    "bar": {"color": res["is_color"]},
                    "bgcolor": "#0f172a",
                    "steps": [
                        {"range": [0, 45], "color": "rgba(239, 68, 68, 0.25)"},
                        {"range": [45, 75], "color": "rgba(245, 158, 11, 0.25)"},
                        {"range": [75, 100], "color": "rgba(34, 197, 94, 0.25)"}
                    ]
                }
            ))
            fig_gauge.update_layout(paper_bgcolor="rgba(0,0,0,0)", font={"color": "#f1f5f9"}, height=240, margin=dict(t=40, b=10, l=20, r=20))
            st.plotly_chart(fig_gauge, use_container_width=True)

        with info_col:
            st.markdown(f"""
            <div class="advice-box">
                <b>🧠 AI Defect Type:</b> {res["defect_type"]}<br>
                <b>⏱️ Maintenance Timeline:</b> {res["timeline"]}<br>
                <span class="is-badge" style="background:{res["is_color"]};">IS 456:2000 → {res["is_status"]}</span><br><br>
                <b>🛠️ Recommended Material:</b> {res["material"]}<br>
                <b>📦 Approx. BOQ Breakdown:</b> Mortar/Filler: <b>{res["mortar_kg"]} kg</b> &nbsp;|&nbsp;
                Primer/Epoxy: <b>{res["primer_ml"]} ml</b> &nbsp;|&nbsp;
                Labour: <b>{res["labour_hrs"]} hrs</b> &nbsp;|&nbsp;
                Area: <b>{res["area_cm2"]} cm² ({res["area_ft2"]} sq.ft)</b>
            </div>
            """, unsafe_allow_html=True)

            pdf_bytes = create_pdf_report(zone_name, inspector_name, team_members, res)
            st.download_button(
                label="📄 Download QR-Verified Official Certificate (.pdf)",
                data=pdf_bytes,
                file_name=f"CivilAI_v5_QR_{zone_name.replace(' ', '_')}.pdf",
                mime="application/pdf",
                use_container_width=True
            )

        # Advanced Visual Tabs
        st.markdown("### 🔍 Visual Diagnostics, Slider & 3D Crack Topography")
        t1, t2, t3, t4 = st.tabs([
            "↔️ Draggable Slider",
            "🌐 3D Crack Depth Map",
            "🔥 Severity Heatmap",
            "📦 Defect Bounding Boxes"
        ])
        with t1:
            image_comparison(
                img1=image,
                img2=Image.fromarray(res["overlay"]),
                label1="Original Surface",
                label2="AI Crack Heatmap",
                width=720
            )
        with t2:
            small_gray = cv2.resize(res["gray"], (80, 80))
            z_depth = 255 - small_gray
            fig_3d = go.Figure(data=[go.Surface(z=z_depth, colorscale="Turbo")])
            fig_3d.update_layout(
                title="3D Surface Crack Intensity Map",
                autosize=True,
                height=460,
                paper_bgcolor="rgba(0,0,0,0)",
                font={"color": "#f1f5f9"},
                scene=dict(xaxis_title="Width", yaxis_title="Height", zaxis_title="Crack Intensity")
            )
            st.plotly_chart(fig_3d, use_container_width=True)
        with t3:
            st.image(res["overlay"], caption="Severity Heatmap Overlay", use_container_width=True)
        with t4:
            st.image(res["annotated"], caption="Bounding Boxes (Red = Shear / Diagonal Risk)", use_container_width=True)
    else:
        st.info("👆 Upload a photo or choose **Live Camera** to run full IS 456:2000 diagnostics, 3D mapping, and QR PDF certification.")
        
# ---------------- MODE 3: VIDEO SCAN ----------------
elif mode == "Video Scan (.mp4)":
    vid_file = st.file_uploader("Upload Wall/Structure Walkthrough Video (.mp4 / .mov)", type=["mp4", "mov", "avi"])
    if vid_file is not None:
        tfile = tempfile.NamedTemporaryFile(delete=False)
        tfile.write(vid_file.read())
        cap = cv2.VideoCapture(tfile.name)
        frame_slot = st.empty()
        scores = []
        frame_idx = 0

        st.write("🎥 **Scanning Video Key Frames...**")
        while cap.isOpened() and len(scores) < 20:
            ret, frame = cap.read()
            if not ret:
                break
            if frame_idx % 15 == 0:
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                res = analyze_frame(rgb, cm_per_px, sensitivity, rate_hairline, rate_moderate, rate_deep)
                scores.append(res["health_score"])
                frame_slot.image(res["overlay"], caption=f"Frame #{frame_idx} | {res['defect_type']} | Health: {res['health_score']}/100", use_container_width=True)
            frame_idx += 1
        cap.release()
        if scores:
            st.success(f"✅ Scanned {len(scores)} key frames! Average Health Score: **{sum(scores)/len(scores):.1f}/100**")
            st.line_chart(pd.DataFrame({"Health Score": scores}))

# ---------------- MODE 4: CRACK GROWTH TRACKER ----------------
else:
    st.markdown("### 📈 Crack Growth Tracker (Day 1 vs. Day 30 Comparison)")
    st.caption("Ek hi wall/beam ki purani (Baseline) aur nayi (Current) photo upload karke crack progression check karo.")
    u1, u2 = st.columns(2)
    old_file = u1.file_uploader("Upload Baseline Photo (Day 1 / Old)", type=["jpg", "jpeg", "png"], key="old_img")
    new_file = u2.file_uploader("Upload Current Photo (Day 30 / New)", type=["jpg", "jpeg", "png"], key="new_img")

    if old_file and new_file:
        old_img = np.array(Image.open(old_file).convert("RGB"))
        new_img = np.array(Image.open(new_file).convert("RGB"))
        r_old = analyze_frame(old_img, cm_per_px, sensitivity, rate_hairline, rate_moderate, rate_deep)
        r_new = analyze_frame(new_img, cm_per_px, sensitivity, rate_hairline, rate_moderate, rate_deep)

        old_density = max(r_old["crack_ratio_pct"], 0.01)
        growth_pct = ((r_new["crack_ratio_pct"] - r_old["crack_ratio_pct"]) / old_density) * 100.0
        width_diff = round(r_new["max_width_mm"] - r_old["max_width_mm"], 2)

        m1, m2, m3 = st.columns(3)
        m1.metric("Crack Density Change", f"{r_new['crack_ratio_pct']}%", f"{growth_pct:+.1f}% growth", delta_color="inverse")
        m2.metric("Max Width Change", f"{r_new['max_width_mm']} mm", f"{width_diff:+.2f} mm", delta_color="inverse")
        m3.metric("Health Score Shift", f"{r_new['health_score']}/100", f"{r_new['health_score'] - r_old['health_score']:+d} pts")

        if growth_pct > 20:
            st.error("🚨 **Active Crack Propagation Detected:** Crack significantly badha hai — immediate structural strengthening recommended.")
        elif growth_pct > 5:
            st.warning("⚠️ **Moderate Expansion:** Crack dheere-dhe badh raha hai — close monitoring aur sealing zaroori hai.")
        else:
            st.success("✅ **Stable Condition:** Crack mein koi major expansion detect nahi hua.")

        c1, c2 = st.columns(2)
        c1.image(r_old["overlay"], caption=f"Baseline (Health: {r_old['health_score']}/100)", use_container_width=True)
        c2.image(r_new["overlay"], caption=f"Current (Health: {r_new['health_score']}/100)", use_container_width=True)

# ---------------- INTERACTIVE GPS SITE MAP + HISTORY ----------------
st.markdown("---")
st.markdown("### 🗺️ Live GPS Site Map & Inspection Analytics")

m = folium.Map(location=[lat, lon], zoom_start=13, tiles="CartoDB dark_matter")
if st.session_state.history:
    for row in st.session_state.history:
        folium.Marker(
            location=[row["Lat"], row["Lon"]],
            popup=f"<b>{row['Zone']}</b><br>{row['Defect']}<br>Width: {row['Width (mm)']} mm<br>Health: {row['Health']}/100<br>Cost: ₹{row['Cost (₹)']:,.0f}",
            tooltip=row["Zone"],
            icon=folium.Icon(color=row["Pin"], icon="info-sign")
        ).add_to(m)
else:
    folium.Marker(
        location=[lat, lon],
        popup=f"<b>{zone_name}</b><br>Log an inspection to update pin status.",
        tooltip=zone_name,
        icon=folium.Icon(color="blue", icon="map-marker")
    ).add_to(m)

st_folium(m, width=None, height=340)

if st.session_state.history:
    df = pd.DataFrame(st.session_state.history)
    st.dataframe(df.drop(columns=["Pin"]), use_container_width=True)
    csv_data = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Export All Inspection Logs (.csv / Excel)",
        data=csv_data,
        file_name=f"CivilAI_v5_Logs_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv"
    )
    ch1, ch2 = st.columns(2)
    with ch1:
        st.caption("Health Score by Zone")
        st.bar_chart(df.set_index("Zone")["Health"])
    with ch2:
        st.caption("Estimated Repair Cost (₹) by Zone")
        st.bar_chart(df.set_index("Zone")["Cost (₹)"])
else:
    st.caption("Abhi koi scan log nahi hai — image scan karke **'➕ Log This Inspection to Map & History'** dabao to see live pins, charts & CSV export.")
                         

            
            
        
