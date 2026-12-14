import streamlit as st
from ultralytics import YOLO
import cv2
import numpy as np
from PIL import Image
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="CivilAI: Crack Inspector", page_icon="🏗️", layout="wide")

st.markdown("""
    <h1 style='text-align: center; color: #1E73BE;'>🏗️ CivilAI: Building & Road Crack Inspector</h1>
    <p style='text-align: center; color: gray;'>AI-Powered Crack Detection, Damage Severity Heatmap & Repair Cost Estimator</p>
    <hr>
""", unsafe_allow_html=True)

@st.cache_resource
def load_model():
    return YOLO("crack.pt")

model = load_model()

# Sidebar Controls
st.sidebar.header("⚙️ Inspection Controls")
input_mode = st.sidebar.radio("Input Source:", ["Upload Photo", "Live Camera"])
conf_thresh = st.sidebar.slider("AI Confidence Threshold", 0.10, 1.00, 0.25, 0.05)
scale_cm_px = st.sidebar.number_input("Scale Calibration (cm per pixel)", min_value=0.01, max_value=5.0, value=0.05, step=0.01)
repair_rate = st.sidebar.number_input("Repair Rate (₹ per sq.ft)", min_value=50, max_value=5000, value=250, step=25)

img_file = None
if input_mode == "Upload Photo":
    img_file = st.file_uploader("Upload Wall, Concrete, or Road Image", type=["jpg", "jpeg", "png"])
else:
    img_file = st.camera_input("Capture Live Structural Photo")

if img_file is not None:
    pil_img = Image.open(img_file).convert("RGB")
    img_np = np.array(pil_img)

    results = model.predict(img_np, conf=conf_thresh)
    res = results[0]
    annotated_bgr = res.plot()
    annotated_rgb = cv2.cvtColor(annotated_bgr, cv2.COLOR_BGR2RGB)

    # Generate Damage Severity Heatmap
    h, w, _ = img_np.shape
    heatmap_mask = np.zeros((h, w), dtype=np.float32)

    crack_records = []
    total_area_sq_cm = 0.0
    max_len_cm = 0.0

    for idx, box in enumerate(res.boxes):
        x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
        conf = float(box.conf[0])

        heatmap_mask[y1:y2, x1:x2] += conf * 255

        box_w_cm = (x2 - x1) * scale_cm_px
        box_h_cm = (y2 - y1) * scale_cm_px
        diag_cm = float(np.sqrt(box_w_cm**2 + box_h_cm**2))
        area_sq_cm = box_w_cm * box_h_cm

        total_area_sq_cm += area_sq_cm
        if diag_cm > max_len_cm:
            max_len_cm = diag_cm

        crack_records.append({
            "Crack ID": f"CRK-{idx+1}",
            "Confidence (%)": round(conf * 100, 1),
            "Length (cm)": round(diag_cm, 2),
            "Area (sq.cm)": round(area_sq_cm, 2)
        })

    if np.max(heatmap_mask) > 0:
        heatmap_blur = cv2.GaussianBlur(heatmap_mask, (51, 51), 0)
        heatmap_norm = cv2.normalize(heatmap_blur, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
        heatmap_color = cv2.applyColorMap(heatmap_norm, cv2.COLORMAP_JET)
        heatmap_rgb = cv2.cvtColor(heatmap_color, cv2.COLOR_BGR2RGB)
        overlay_img = cv2.addWeighted(img_np, 0.55, heatmap_rgb, 0.45, 0)
    else:
        overlay_img = img_np.copy()

    # 3-Panel Visual Comparison
    col1, col2, col3 = st.columns(3)
    with col1:
        st.image(img_np, caption="1. Original Input Image", use_container_width=True)
    with col2:
        st.image(annotated_rgb, caption="2. AI Crack Detection", use_container_width=True)
    with col3:
        st.image(overlay_img, caption="3. Damage Severity Heatmap", use_container_width=True)

    st.markdown("---")
    num_cracks = len(crack_records)
    area_sqft = total_area_sq_cm / 929.03
    est_cost = area_sqft * repair_rate

    if num_cracks == 0:
        severity = "SAFE 🟢"
    elif max_len_cm < 15 and num_cracks <= 2:
        severity = "MEDIUM 🟡"
    else:
        severity = "HIGH 🔴"

    # 5 Engineering KPI Metrics
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Cracks Detected", num_cracks)
    m2.metric("Max Length (cm)", f"{max_len_cm:.1f} cm")
    m3.metric("Affected Area", f"{area_sqft:.3f} sq.ft")
    m4.metric("Est. Repair Cost", f"₹ {est_cost:,.0f}")
    m5.metric("Severity Status", severity)

    if num_cracks > 0:
        df = pd.DataFrame(crack_records)
        c_left, c_right = st.columns([1.2, 1])
        with c_left:
            st.subheader("📋 Crack Telemetry Data")
            st.dataframe(df, use_container_width=True)
        with c_right:
            st.subheader("📊 Confidence Levels (%)")
            st.bar_chart(df.set_index("Crack ID")["Confidence (%)"])

        report_text = (
            f"CIVILAI STRUCTURAL CRACK INSPECTION REPORT\n"
            f"Generated On: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"Team: Sameer Singh Raghuvanshi, Abhinav Kamble, Ishan Verma, Jaydeep (CDGI Indore)\n"
            f"{'-'*55}\n"
            f"Total Cracks Detected : {num_cracks}\n"
            f"Max Crack Length      : {max_len_cm:.2f} cm\n"
            f"Affected Area         : {area_sqft:.4f} sq.ft\n"
            f"Estimated Repair Cost : INR {est_cost:,.2f}\n"
            f"Overall Risk Status   : {severity}\n"
            f"{'-'*55}\n"
            f"{df.to_string(index=False)}\n"
        )
        st.download_button(
            label="📥 Download Inspection Report (.txt)",
            data=report_text,
            file_name="Crack_Inspection_Report.txt",
            mime="text/plain"
        )
    else:
        st.success("✅ No structural cracks detected above the selected confidence threshold.")
  
