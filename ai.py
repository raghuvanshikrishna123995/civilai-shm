import streamlit as st
from ultralytics import YOLO
import cv2
import numpy as np
from PIL import Image
import pandas as pd
from datetime import datetime
import os
import shutil

st.set_page_config(page_title="CivilAI: Crack Inspection", layout="wide")

st.markdown("""
    <h1 style='text-align: center; color: #1E73BE;'>🏗️ CivilAI: Structural Health & Crack Inspection</h1>
    <p style='text-align: center; color: gray;'>AI-Powered Automated Surface Crack Detection, Severity Heatmap & Cost Estimation</p>
    <hr>
""", unsafe_allow_html=True)

@st.cache_resource
def load_model():
    for fname in os.listdir("."):
        if fname.startswith("Document from Sameer") and not fname.endswith(".pt"):
            shutil.copy(fname, "crack.pt")
            break
    if os.path.exists("crack.pt"):
        try:
            return YOLO("crack.pt")
        except Exception:
            return YOLO("yolov8n.pt")
    return YOLO("yolov8n.pt")

model = load_model()

# Sidebar Controls
st.sidebar.header("⚙️ Inspection Controls")
input_mode = st.sidebar.radio("Input Source:", ["Upload Image", "Live Camera"])
conf_thresh = st.sidebar.slider("AI Confidence Threshold", 0.10, 0.90, 0.25, 0.05)
scale_cm_px = st.sidebar.number_input("Scale Calibration (cm per pixel)", min_value=0.01, max_value=5.0, value=0.05, step=0.01)
repair_rate = st.sidebar.number_input("Repair Rate (₹ per sq. cm)", min_value=5, max_value=500, value=45, step=5)
show_heatmap = st.sidebar.checkbox("Enable Damage Severity Heatmap", value=True)
structure_id = st.sidebar.text_input("Structure / Site ID", value="SITE-IND-01")

def generate_heatmap(image_np, boxes):
    heatmap = np.zeros((image_np.shape[0], image_np.shape[1]), dtype=np.float32)
    for box in boxes:
        x1, y1, x2, y2 = map(int, box)
        heatmap[y1:y2, x1:x2] += 1.0
    if np.max(heatmap) > 0:
        heatmap = cv2.GaussianBlur(heatmap, (51, 51), 0)
        heatmap = np.uint8(255 * heatmap / np.max(heatmap))
        colored_map = cv2.applyColorMap(heatmap, cv2.COLORMAP_JET)
        colored_map = cv2.cvtColor(colored_map, cv2.COLOR_BGR2RGB)
        return cv2.addWeighted(image_np, 0.65, colored_map, 0.35, 0)
    return image_np

def analyze_image(pil_img):
    img_np = np.array(pil_img.convert("RGB"))
    results = model.predict(img_np, conf=conf_thresh)
    res = results[0]

    annotated_bgr = res.plot()
    annotated_rgb = cv2.cvtColor(annotated_bgr, cv2.COLOR_BGR2RGB)

    boxes = res.boxes.xyxy.cpu().numpy() if res.boxes is not None else np.array([])
    confs = res.boxes.conf.cpu().numpy() if res.boxes is not None else np.array([])

    if show_heatmap and len(boxes) > 0:
        final_visual = generate_heatmap(annotated_rgb, boxes)
    else:
        final_visual = annotated_rgb

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("📷 Original Surface Image")
        st.image(img_np, use_container_width=True)
    with col2:
        st.subheader("🔍 AI Detection & Severity Overlay")
        st.image(final_visual, use_container_width=True)

    st.markdown("---")
    telemetry_rows = []
    total_area_cm2 = 0.0

    for i, (box, conf) in enumerate(zip(boxes, confs), start=1):
        x1, y1, x2, y2 = box
        w_px = x2 - x1
        h_px = y2 - y1
        length_cm = round(max(w_px, h_px) * scale_cm_px, 2)
        width_mm = round(min(w_px, h_px) * scale_cm_px * 10, 2)
        area_cm2 = round((w_px * scale_cm_px) * (h_px * scale_cm_px), 2)
        total_area_cm2 += area_cm2

        if width_mm >= 3.0 or area_cm2 >= 25.0:
            severity = "High (Critical)"
        elif width_mm >= 1.0 or area_cm2 >= 8.0:
            severity = "Moderate"
        else:
            severity = "Low (Hairline)"

        telemetry_rows.append({
            "Crack ID": f"CRK-{i:02d}",
            "Confidence": f"{round(float(conf) * 100, 1)}%",
            "Est. Length (cm)": length_cm,
            "Est. Width (mm)": width_mm,
            "Damaged Area (cm²)": area_cm2,
            "Severity": severity
        })

    total_cost = round(total_area_cm2 * repair_rate, 2)
    crack_count = len(telemetry_rows)

    if crack_count == 0:
        overall_status = "SAFE / NO CRACKS"
    elif any("High" in r["Severity"] for r in telemetry_rows):
        overall_status = "CRITICAL - IMMEDIATE REPAIR"
    else:
        overall_status = "MODERATE - MONITOR"

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Detected Cracks", crack_count)
    m2.metric("Total Damaged Area", f"{round(total_area_cm2, 2)} cm²")
    m3.metric("Est. Repair Cost", f"₹ {total_cost:,.2f}")
    m4.metric("Structural Status", overall_status)

    if crack_count > 0:
        st.subheader("📊 Crack Telemetry & Severity Breakdown")
        df = pd.DataFrame(telemetry_rows)
        st.dataframe(df, use_container_width=True)

        st.subheader("📈 Damaged Area per Crack (cm²)")
        st.bar_chart(df.set_index("Crack ID")["Damaged Area (cm²)"])
    else:
        st.success("No structural cracks detected above the selected confidence threshold.")

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    report_lines = [
        "====================================================",
        "       CIVILAI STRUCTURAL INSPECTION REPORT         ",
        "====================================================",
        f"Structure / Site ID : {structure_id}",
        f"Inspection Date     : {timestamp}",
        f"AI Confidence Thresh: {conf_thresh}",
        f"Scale Calibration   : {scale_cm_px} cm/px",
        f"Repair Rate Applied : INR {repair_rate} / sq.cm",
        "----------------------------------------------------",
        f"Total Cracks Found  : {crack_count}",
        f"Total Damaged Area  : {round(total_area_cm2, 2)} sq.cm",
        f"Estimated Cost      : INR {total_cost:,.2f}",
        f"Overall Assessment  : {overall_status}",
        "----------------------------------------------------",
        "DETAILED TELEMETRY:"
    ]

    if crack_count > 0:
        for r in telemetry_rows:
            report_lines.append(
                f"{r['Crack ID']} | Conf: {r['Confidence']} | Len: {r['Est. Length (cm)']} cm | "
                f"Width: {r['Est. Width (mm)']} mm | Area: {r['Damaged Area (cm²)']} sq.cm | {r['Severity']}"
            )
    else:
        report_lines.append("No cracks detected.")

    report_lines.append("====================================================")
    report_text = "\n".join(report_lines)

    st.download_button(
        label="📄 Download Official Inspection Report (.txt)",
        data=report_text,
        file_name=f"{structure_id}_Inspection_Report.txt",
        mime="text/plain"
    )

if input_mode == "Upload Image":
    uploaded_file = st.file_uploader("Upload Wall / Beam / Concrete Surface Image", type=["jpg", "jpeg", "png"])
    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        analyze_image(image)
else:
    cam_file = st.camera_input("Capture Surface Image")
    if cam_file is not None:
        image = Image.open(cam_file)
        analyze_image(image)
