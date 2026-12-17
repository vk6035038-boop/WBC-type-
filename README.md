# WBC Morphology Identifier (Simple GitHub Starter)

A minimal **Streamlit** web app for uploading a white blood cell (WBC) image, identifying the WBC type (`Neutrophil`, `Lymphocyte`, `Monocyte`, `Eosinophil`, `Basophil`), displaying a morphological reference note, and exporting a text report.

## Quick Start

```bash
git clone <your-repo-url>
cd wbc_morphology_identifier
pip install -r requirements.txt
streamlit run app.py
```

## Plugging In a Real Model

Update `analyze_wbc_image()` in `app.py` to load your trained model weights (e.g., PyTorch, TensorFlow/Keras, or ONNX) on datasets such as BCCD or Raabin-WBC.

## Disclaimer

This starter template is for learning, prototyping, and software demonstration purposes only and is **not** intended for clinical or diagnostic use.
