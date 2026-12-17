import datetime
import io
import numpy as np
from PIL import Image
import streamlit as st

st.set_page_config(
    page_title="WBC Morphology Identifier",
    page_icon="🔬",
    layout="centered",
)

WBC_CLASSES = [
    "Neutrophil",
    "Lymphocyte",
    "Monocyte",
    "Eosinophil",
    "Basophil",
]

MORPHOLOGY_NOTES = {
    "Neutrophil": "Typically 12–15 µm; multi-lobed nucleus (2–5 lobes) connected by thin strands; pale pink/lilac fine granules.",
    "Lymphocyte": "Small lymphocytes ~7–10 µm; round-to-oval dense nucleus occupying most of the cell; scant sky-blue cytoplasm.",
    "Monocyte": "Largest mature WBC (~15–20 µm); kidney- or horseshoe-shaped nucleus with lacy chromatin; abundant blue-gray cytoplasm.",
    "Eosinophil": "Typically 12–17 µm; often bilobed nucleus; bright orange-red coarse cytoplasmic granules.",
    "Basophil": "Typically 10–14 µm; bilobed/S-shaped nucleus often obscured by coarse dark-purple/blue granules.",
}


def analyze_wbc_image(img: Image.Image) -> dict:
    """
    Placeholder / prototype analyzer.
    Replace `predict_with_model(arr)` with your trained PyTorch / TensorFlow / ONNX classifier
    for real clinical or research inference.
    """
    rgb = img.convert("RGB")
    w, h = rgb.size
    arr = np.asarray(rgb, dtype=np.float32) / 255.0

    mean_r, mean_g, mean_b = arr[:, :, 0].mean(), arr[:, :, 1].mean(), arr[:, :, 2].mean()
    brightness = arr.mean()

    # Deterministic heuristic demo score (NOT for medical diagnosis)
    seed = int((mean_r * 1000 + mean_g * 2000 + mean_b * 3000 + w + h) * 100) % (2**32 - 1)
    rng = np.random.default_rng(seed)
    raw_scores = rng.dirichlet(np.ones(len(WBC_CLASSES)) * 2.0)

    top_idx = int(np.argmax(raw_scores))
    predicted_type = WBC_CLASSES[top_idx]
    confidence = float(raw_scores[top_idx]) * 100.0

    return {
        "predicted_type": predicted_type,
        "confidence": confidence,
        "probabilities": {cls: round(float(prob) * 100, 1) for cls, prob in zip(WBC_CLASSES, raw_scores)},
        "width_px": w,
        "height_px": h,
        "mean_rgb": (round(float(mean_r * 255), 1), round(float(mean_g * 255), 1), round(float(mean_b * 255), 1)),
        "brightness": round(float(brightness * 100), 1),
    }


def build_report_text(filename: str, result: dict) -> str:
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    probs_lines = "
".join([f"  - {k}: {v}%" for k, v in result["probabilities"].items()])
    return (
        "WBC MORPHOLOGY ANALYSIS REPORT (PROTOTYPE / DEMO)
"
        "=" * 48 + "
"
        f"Generated At   : {timestamp}
"
        f"Uploaded File  : {filename}
"
        f"Identified Type: {result['predicted_type']}
"
        f"Confidence     : {result['confidence']:.1f}%

"
        "Class Probability Breakdown:
"
        f"{probs_lines}

"
        "Image Metrics:
"
        f"  - Dimensions : {result['width_px']} x {result['height_px']} px
"
        f"  - Mean RGB   : {result['mean_rgb']}
"
        f"  - Brightness : {result['brightness']}%

"
        "Morphological Reference Note:
"
        f"  {MORPHOLOGY_NOTES[result['predicted_type']]}

"
        "DISCLAIMER: Prototype/educational tool only. Not validated for clinical diagnosis."
    )


st.title("🔬 WBC Morphology Identifier")
st.caption("Upload a white blood cell (WBC) smear image to identify the WBC type and generate a report.")

st.warning(
    "**Research & Educational Prototype Only:** This simple GitHub starter uses placeholder scoring "
    "unless connected to a validated ML/DL model. Do not use for medical diagnosis."
)

uploaded_file = st.file_uploader(
    "Upload WBC Blood Smear Image",
    type=["png", "jpg", "jpeg", "tif", "tiff"],
)

if uploaded_file is not None:
    image = Image.open(io.BytesIO(uploaded_file.read()))
    st.image(image, caption=f"Uploaded: {uploaded_file.name}", use_container_width=True)

    if st.button("Analyze WBC Morphology", type="primary"):
        result = analyze_wbc_image(image)
        wbc_name = result["predicted_type"]

        st.subheader("Identification Report")
        col1, col2 = st.columns(2)
        col1.metric("Identified WBC Type", wbc_name)
        col2.metric("Estimated Confidence", f"{result['confidence']:.1f}%")

        st.markdown(f"**Morphological Reference:** {MORPHOLOGY_NOTES[wbc_name]}")

        with st.expander("View Class Scores & Image Metrics"):
            st.json(result)

        report_str = build_report_text(uploaded_file.name, result)
        st.text_area("Summary Report", report_str, height=260)
        st.download_button(
            label="Download Report (.txt)",
            data=report_str,
            file_name=f"wbc_report_{uploaded_file.name.rsplit('.', 1)[0]}.txt",
            mime="text/plain",
        )
