import streamlit as st
import cv2
import numpy as np
from PIL import Image
from datetime import datetime
import time

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="CivilAI: Next-Gen Structural Health Monitor",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- NEXT-GEN CSS + ANIMATIONS ----------------
st.markdown("""
<style>
    @keyframes fadeSlideUp {
        0% { opacity: 0; transform: translateY(18px); }
        100% { opacity: 1; transform: translateY(0); }
    }
    @keyframes pulseGlow {
        0%, 100% { box-shadow: 0 0 12px rgba(56, 189, 248, 0.25); }
        50% { box-shadow: 0 0 26px rgba(56, 189, 248, 0.65); }
    }
    @keyframes scanLine {
        0% { width: 0%; }
        100% { width: 100%; }
    }

    .stApp {
        background-color: #090e1a;
        background-image:
            linear-gradient(rgba(56, 189, 248, 0.045) 1px, transparent 1px),
            linear-gradient(90deg, rgba(56, 189, 248, 0.045) 1px, transparent 1px);
        background-size: 28px 28px;
        color: #f1f5f9;
    }

    /* Animated Splash Screen */
    .splash-box {
        background: linear-gradient(135deg, rgba(15, 23, 42, 0.96), rgba(30, 41, 59, 0.9));
        border: 1px solid rgba(56, 189, 248, 0.5);
        border-radius: 20px;
        padding: 48px 24px;
        text-align: center;
        margin: 6vh auto;
        max-width: 680px;
        animation: fadeSlideUp 0.6s ease, pulseGlow 2s infinite;
    }
    .splash-title {
        font-size: 2.8rem;
        font-weight: 900;
        background: linear-gradient(90deg, #38bdf8, #818cf8, #2dd4bf);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 8px;
    }
    .splash-bar-bg {
        width: 75%;
        height: 8px;
        background: #1e293b;
        border-radius: 10px;
        margin: 22px auto 0;
        overflow: hidden;
    }
    .splash-bar-fill {
        height: 100%;
        background: linear-gradient(90deg, #38bdf8, #2dd4bf);
        border-radius: 10px;
        animation: scanLine 2.2s ease-out forwards;
    }

    /* Hero Banner */
    .hero-wrap {
        background: linear-gradient(135deg, rgba(15, 23, 42, 0.92), rgba(30, 41, 59, 0.72));
        border: 1px solid rgba(56, 189, 248, 0.35);
        border-radius: 16px;
        padding: 20px 26px;
        margin-bottom: 1.2rem;
        animation: fadeSlideUp 0.6s ease;
    }
    .hero-title {
        font-size: 2.1rem;
        font-weight: 800;
        background: linear-gradient(90deg, #38bdf8, #818cf8, #2dd4bf);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
    }
    .hero-sub {
        color: #94a3b8;
        font-size: 0.95rem;
        margin-top: 5px;
    }

    /* Glass KPI Cards with Hover Lift */
    .kpi-card {
        background: rgba(15, 23, 42, 0.85);
        border: 1px solid rgba(56, 189, 248, 0.25);
        border-radius: 14px;
        padding: 16px 14px;
        text-align: center;
        box-shadow: 0 6px 22px rgba(0, 0, 0, 0.35);
        transition: transform 0.25s ease, border-color 0.25s ease;
        animation: fadeSlideUp 0.6s ease;
    }
    .kpi-card:hover {
        transform: translateY(-4px);
        border-color: rgba(56, 189, 248, 0.75);
    }
    .kpi-label {
        font-size: 0.78rem;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.06em;
    }
    .kpi-val {
        font-size: 1.55rem;
        font-weight: 700;
        color: #38bdf8;
        margin-top: 4px;
    }

    /* Feature Cards on Home Screen */
    .feat-card {
        background: rgba(15, 23, 42, 0.75);
        border: 1px solid rgba(148, 163, 184, 0.2);
        border-radius: 14px;
        padding: 18px;
        height: 100%;
        transition: transform 0.25s ease, border-color 0.25s ease;
        animation: fadeSlideUp 0.7s ease;
    }
    .feat-card:hover {
        transform: translateY(-4px);
        border-color: rgba(45, 212, 191, 0.6);
    }
    .feat-title {
        font-size: 1.05rem;
        font-weight: 700;
        color: #2dd4bf;
        margin-bottom: 6px;
    }
    .feat-desc {
        font-size: 0.88rem;
        color: #cbd5e1;
        line-height: 1.5;
    }

    /* Circular Health Gauge */
    .gauge-card {
        background: rgba(15, 23, 42, 0.88);
        border: 1px solid rgba(148, 163, 184, 0.22);
        border-radius: 14px;
        padding: 16px 20px;
        margin: 14px 0;
        display: flex;
        align-items: center;
        gap: 20px;
        animation: fadeSlideUp 0.7s ease;
    }
    .ring-outer {
        width: 84px;
        height: 84px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }
    .ring-inner {
        width: 66px;
        height: 66px;
        border-radius: 50%;
        background: #0f172a;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 800;
        font-size: 1.15rem;
    }
    .advice-box {
        background: rgba(30, 41, 59, 0.82);
        border-left: 4px solid #38bdf8;
        border-radius: 10px;
        padding: 14px 18px;
        margin-top: 14px;
        font-size: 0.94rem;
        line-height: 1.55;
        animation: fadeSlideUp 0.7s ease;
    }
</style>
""", unsafe_allow_html=True)

# ---------------- ANIMATED OPENING SPLASH SCREEN ----------------
if "splash_done" not in st.session_state:
    splash = st.empty()
    splash.markdown("""
    <div class="splash-box">
        <div style="font-size: 3rem;">🏗️</div>
        <div class="splash-title">CivilAI</div>
        <div style="color: #cbd5e1; font-size: 1.05rem; letter-spacing: 0.04em;">
            Next-Gen Structural Health Monitoring System
        </div>
        <div style="color: #94a3b8; font-size: 0.85rem; margin-top: 10px;">
            Initializing Computer Vision Engine & Cost Calibration Module...
        </div>
        <div class="splash-bar-bg">
            <div class="splash-bar-fill"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    time.sleep(2.4)
    splash.empty()
    st.session_state.splash_done = True

# ---------------- HEADER ----------------
st.markdown("""
<div class="hero-wrap">
    <div class="hero-title">🏗️ CivilAI: Next-Gen Structural Health Monitor</div>
    <div class="hero-sub">AI Crack Detection • Severity Heatmap • Structural Health Gauge • Realistic Indian Repair Cost & Certificate</div>
</div>
""", unsafe_allow_html=True)

# ---------------- SIDEBAR CONTROLS ----------------
with st.sidebar:
    st.header("⚙️ Inspection Controls")
    input_mode = st.radio("Input Source", ["Upload Image", "Live Camera"])

    st.markdown("---")
    st.subheader("📐 Scale Calibration")
    cm_per_px = st.slider(
        "Scale (cm per pixel)",
        min_value=0.005,
        max_value=0.10,
        value=0.02,
        step=0.005,
        help="Close-up phone photos ke liye 0.01–0.02 cm/px best rehta hai."
    )
    sensitivity = st.slider("Crack Sensitivity", 20, 120, 60, 5)

    st.markdown("---")
    st.subheader("💰 Repair Rates (India / ₹)")
    rate_hairline = st.number_input("Hairline Crack (₹ / sq.ft)", value=25, step=5)
    rate_moderate = st.number_input("Moderate Plaster (₹ / sq.ft)", value=90, step=10)
    rate_deep = st.number_input("Deep Structural (₹ / sq.ft)", value=350, step=25)

    st.markdown("---")
    st.subheader("👥 Project Metadata")
    inspector_name = st.text_input("Lead / Inspector", "Sameer Singh Raghuvanshi")
    team_members = st.text_input("Team Members", "Abhinav Kamble, Ishan Verma, Jaydeep")

    if st.button("🔁 Replay Intro Animation", use_container_width=True):
        st.session_state.pop("splash_done", None)
        st.rerun()

# ---------------- IMAGE INPUT ----------------
img_file = None
if input_mode == "Upload Image":
    img_file = st.file_uploader("Upload Wall / Beam / Concrete Surface Image", type=["jpg", "jpeg", "png"])
else:
    img_file = st.camera_input("Capture Concrete Surface Photo")

# ---------------- ANALYSIS FUNCTION ----------------
def analyze_concrete(image_pil, cm_px, sens, r_hair, r_mod, r_deep):
    img_rgb = np.array(image_pil.convert("RGB"))
    gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)

    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blur, sens, sens * 2)

    kernel = np.ones((3, 3), np.uint8)
    crack_mask = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel, iterations=2)

    contours, _ = cv2.findContours(crack_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    annotated = img_rgb.copy()
    crack_count = 0
    total_crack_pixels = 0

    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area > 40:
            crack_count += 1
            x, y, w, h = cv2.boundingRect(cnt)
            roi_mask = np.zeros_like(crack_mask)
            cv2.drawContours(roi_mask, [cnt], -1, 255, thickness=cv2.FILLED)
            actual_px = cv2.countNonZero(cv2.bitwise_and(crack_mask, roi_mask))
            total_crack_pixels += max(actual_px, int(area * 0.15))
            cv2.rectangle(annotated, (x, y), (x + w, y + h), (56, 189, 248), 2)

    if total_crack_pixels == 0:
        total_crack_pixels = int(cv2.countNonZero(crack_mask) * 0.35)
        if total_crack_pixels > 100:
            crack_count = max(crack_count, 1)

    heatmap_color = cv2.applyColorMap(cv2.GaussianBlur(crack_mask, (25, 25), 0), cv2.COLORMAP_JET)
    heatmap_rgb = cv2.cvtColor(heatmap_color, cv2.COLOR_BGR2RGB)
    overlay = cv2.addWeighted(annotated, 0.65, heatmap_rgb, 0.35, 0)

    img_total_px = img_rgb.shape[0] * img_rgb.shape[1]
    crack_ratio_pct = (total_crack_pixels / max(img_total_px, 1)) * 100.0

    area_sq_cm = total_crack_pixels * (cm_px ** 2)
    area_sq_ft = max(area_sq_cm / 929.03, 0.0)

    health_score = int(max(10, min(100, 100 - (crack_ratio_pct * 12))))

    if health_score >= 80:
        severity = "Low (Hairline)"
        color = "#22c55e"
        rate_used = r_hair
        material = "Acrylic Crack Filler + Putty & Primer Touch-up"
        action = "Routine cosmetic filling; structure is safe."
    elif health_score >= 50:
        severity = "Moderate (Plaster)"
        color = "#f59e0b"
        rate_used = r_mod
        material = "V-Groove Cutting + Polymer-Modified Repair Mortar"
        action = "Preventive maintenance recommended within 1–2 months."
    else:
        severity = "Critical (Structural)"
        color = "#ef4444"
        rate_used = r_deep
        material = "Epoxy Injection Grouting / Structural CFRP Wrapping"
        action = "Immediate inspection by a certified structural engineer advised."

    est_cost = round(max(area_sq_ft, 0.5) * rate_used, 2) if total_crack_pixels > 0 else 0.0

    return annotated, overlay, crack_count, area_sq_cm, area_sq_ft, health_score, severity, color, est_cost, material, action, crack_ratio_pct

# ---------------- MAIN DISPLAY ----------------
if img_file is not None:
    image = Image.open(img_file)
    # Animated scanning progress bar
    prog = st.progress(0, text="🔍 Scanning concrete surface...")
    for p in (25, 55, 85, 100):
        time.sleep(0.18)
        prog.progress(p, text="🔍 Analyzing crack geometry, heatmap & repair cost..." if p < 100 else "✅ Diagnostics Complete!")
    time.sleep(0.15)
    prog.empty()

    annotated, overlay, count, area_cm2, area_ft2, score, sev, sev_color, cost, material, action, ratio_pct = analyze_concrete(
        image, cm_per_px, sensitivity, rate_hairline, rate_moderate, rate_deep
    )

    # KPI Row
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f'<div class="kpi-card"><div class="kpi-label">Detected Cracks</div><div class="kpi-val">{count}</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="kpi-card"><div class="kpi-label">Affected Area</div><div class="kpi-val">{area_cm2:.1f} cm²</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="kpi-card"><div class="kpi-label">Crack Density</div><div class="kpi-val">{ratio_pct:.2f}%</div></div>', unsafe_allow_html=True)
    with c4:
        st.markdown(f'<div class="kpi-card"><div class="kpi-label">Est. Repair Cost</div><div class="kpi-val">₹{cost:,.0f}</div></div>', unsafe_allow_html=True)

    # Circular Health Gauge Card
    st.markdown(f"""
    <div class="gauge-card">
        <div class="ring-outer" style="background: conic-gradient({sev_color} {score * 3.6}deg, #1e293b 0deg);">
            <div class="ring-inner" style="color:{sev_color};">{score}</div>
        </div>
        <div>
            <div style="font-size:1.15rem; font-weight:700;">Structural Health Status: <span style="color:{sev_color};">{sev}</span></div>
            <div style="color:#94a3b8; font-size:0.9rem; margin-top:4px;">Calibrated Strip Area: {area_ft2:.2f} sq.ft &nbsp;|&nbsp; Scale: {cm_per_px} cm/px</div>
            <div style="color:#cbd5e1; font-size:0.92rem; margin-top:6px;"><b>Recommended Action:</b> {action}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Interactive Visual Tabs
    st.markdown("### 🔍 Visual Diagnostics")
    tab1, tab2, tab3 = st.tabs(["🔥 Severity Heatmap", "📦 Crack Bounding Boxes", "↔️ Side-by-Side Comparison"])
    with tab1:
        st.image(overlay, caption="AI Crack Detection + Severity Heatmap Overlay", use_container_width=True)
    with tab2:
        st.image(annotated, caption="Detected Crack Bounding Boxes", use_container_width=True)
    with tab3:
        col_l, col_r = st.columns(2)
        with col_l:
            st.image(image, caption="Original Surface", use_container_width=True)
        with col_r:
            st.image(overlay, caption="AI Heatmap Overlay", use_container_width=True)

    # Repair Material Advisor
    st.markdown(f"""
    <div class="advice-box">
        <b>🛠️ Engineer's Repair Material Advisor:</b> {material}<br>
        <b>💰 Estimated Repair Budget (India):</b> ₹{cost:,.2f} (based on calibrated area & realistic local rates)
    </div>
    """, unsafe_allow_html=True)

    # Downloadable Reports (TXT + Print-Ready HTML/PDF Certificate)
    now_str = datetime.now().strftime("%d-%b-%Y %I:%M %p")
    txt_report = f"""CivilAI - Structural Health Inspection Report
=============================================
Date & Time      : {now_str}
Inspector        : {inspector_name}
Team Members     : {team_members}
Scale Used       : {cm_per_px} cm/px
Detected Cracks  : {count}
Crack Density    : {ratio_pct:.2f}%
Affected Area    : {area_cm2:.2f} cm² ({area_ft2:.2f} sq.ft)
Health Score     : {score}/100 ({sev})
Estimated Cost   : INR {cost:,.2f}
Repair Material  : {material}
Action Needed    : {action}
"""

    html_cert = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>CivilAI Inspection Certificate</title>
<style>
  body {{ font-family: Arial, sans-serif; background: #f8fafc; color: #0f172a; padding: 32px; }}
  .cert {{ max-width: 720px; margin: auto; background: #fff; border: 2px solid #0284c7; border-radius: 12px; padding: 28px; }}
  h1 {{ color: #0284c7; margin-bottom: 4px; }}
  .sub {{ color: #64748b; margin-bottom: 20px; font-size: 14px; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 16px; }}
  td {{ padding: 10px 12px; border-bottom: 1px solid #e2e8f0; }}
  .lbl {{ font-weight: bold; width: 40%; color: #334155; }}
  .badge {{ display: inline-block; padding: 4px 10px; border-radius: 6px; color: #fff; background: {sev_color}; font-weight: bold; }}
</style>
</head>
<body>
  <div class="cert">
    <h1>CivilAI Inspection Certificate</h1>
    <div class="sub">Structural Health Monitoring Report • Generated on {now_str}</div>
    <table>
      <tr><td class="lbl">Lead Inspector</td><td>{inspector_name}</td></tr>
      <tr><td class="lbl">Team Members</td><td>{team_members}</td></tr>
      <tr><td class="lbl">Detected Cracks</td><td>{count}</td></tr>
      <tr><td class="lbl">Affected Area</td><td>{area_cm2:.2f} cm² ({area_ft2:.2f} sq.ft)</td></tr>
      <tr><td class="lbl">Health Score</td><td><b>{score}/100</b> &nbsp;<span class="badge">{sev}</span></td></tr>
      <tr><td class="lbl">Estimated Repair Cost</td><td><b>₹{cost:,.2f}</b></td></tr>
      <tr><td class="lbl">Recommended Material</td><td>{material}</td></tr>
      <tr><td class="lbl">Suggested Action</td><td>{action}</td></tr>
    </table>
    <p style="margin-top:24px; font-size:12px; color:#64748b;">Tip: Print this page (Ctrl+P / Cmd+P) and choose "Save as PDF" for submission.</p>
  </div>
</body>
</html>"""

    st.markdown("### 📄 Download Inspection Reports")
    dl1, dl2 = st.columns(2)
    with dl1:
        st.download_button(
            label="⬇️ Download Certificate (.html / Print PDF)",
            data=html_cert,
            file_name=f"CivilAI_Certificate_{datetime.now().strftime('%Y%m%d_%H%M')}.html",
            mime="text/html",
            use_container_width=True
        )
    with dl2:
        st.download_button(
            label="⬇️ Download Summary (.txt)",
            data=txt_report,
            file_name=f"CivilAI_Report_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
            mime="text/plain",
            use_container_width=True
        )
else:
    # Attractive Animated Welcome / Landing View before image upload
    st.markdown("### ✨ System Capabilities")
    f1, f2, f3 = st.columns(3)
    with f1:
        st.markdown("""
        <div class="feat-card">
            <div class="feat-title">🔥 AI Crack & Heatmap Engine</div>
            <div class="feat-desc">Concrete walls, beams, aur columns ke micro-cracks aur severity zones ko real-time heatmap overlay ke saath detect karta hai.</div>
        </div>
        """, unsafe_allow_html=True)
    with f2:
        st.markdown("""
        <div class="feat-card">
            <div class="feat-title">₹ Realistic Cost Estimator</div>
            <div class="feat-desc">Calibrated pixel-to-cm scale aur Indian market rates (₹25 / ₹90 / ₹350 per sq.ft) ke hisaab se accurate repair budget nikalta hai.</div>
        </div>
        """, unsafe_allow_html=True)
    with f3:
        st.markdown("""
        <div class="feat-card">
            <div class="feat-title">📄 Auto PDF Certificate</div>
            <div class="feat-desc">Inspection ke turant baad branded HTML/Print-PDF certificate aur material recommendation report generate karta hai.</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("")
    st.info("👆 Upar se kisi wall, beam, ya concrete surface ki photo upload karo (ya **Live Camera** chuno) — aur agar viva ke time intro animation dubara dikhana ho toh sidebar mein **🔁 Replay Intro Animation** dabao!")
        
