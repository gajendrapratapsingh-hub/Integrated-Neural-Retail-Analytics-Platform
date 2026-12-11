from pathlib import Path

import joblib
import pandas as pd
import streamlit as st


# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="NeuralRetail Model Viewer",
    page_icon="🤖",
    layout="wide",
)


# ---------------------------------------------------------
# PROJECT PATHS
# ---------------------------------------------------------
# This file is inside the pages folder, so parent.parent
# points to the main NeuralRetail project directory.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_DIR = PROJECT_ROOT / "models"


# ---------------------------------------------------------
# AVAILABLE MODEL / ANALYTICS FILES
# ---------------------------------------------------------
MODEL_FILES = [
    "churn_model.pkl",
    "inventory_model.pkl",
    "kmeans_model.pkl",
    "price_optimization_model.pkl",
    "recommendation_rules.pkl",
    "sales_forecasting_model.pkl",
]


# ---------------------------------------------------------
# PAGE HEADER
# ---------------------------------------------------------
st.title("🤖 NeuralRetail – Model Viewer")
st.caption("Inspect the saved machine-learning and analytics objects used by NeuralRetail.")

st.info(
    "Select a saved file to inspect its object type, parameters, features, "
    "and stored data where available. This page inspects files; it does not train models."
)


# ---------------------------------------------------------
# CHECK MODEL DIRECTORY
# ---------------------------------------------------------
if not MODEL_DIR.exists():
    st.error(f"Models folder not found: {MODEL_DIR}")
    st.write("Create a **models** folder in your main project directory and place your .pkl files inside it.")
    st.stop()


available_files = [name for name in MODEL_FILES if (MODEL_DIR / name).is_file()]
missing_files = [name for name in MODEL_FILES if name not in available_files]

if missing_files:
    with st.expander("Files not found in the models folder"):
        for name in missing_files:
            st.warning(name)

if not available_files:
    st.error(f"No expected .pkl files were found in: {MODEL_DIR}")
    st.stop()


# ---------------------------------------------------------
# SELECT AND LOAD FILE
# ---------------------------------------------------------
selected_model = st.selectbox("Select a model or analytics file", available_files)
model_path = MODEL_DIR / selected_model

if st.button("Load selected file", type="primary"):
    st.session_state["selected_model_to_inspect"] = selected_model

if st.session_state.get("selected_model_to_inspect"):
    selected_name = st.session_state["selected_model_to_inspect"]
    selected_path = MODEL_DIR / selected_name

    if not selected_path.is_file():
        st.error(f"File not found: {selected_path}")
    else:
        try:
            # Only load pickle/joblib files that you trust and created yourself.
            loaded_object = joblib.load(selected_path)
            st.success("File loaded successfully!")

            st.subheader("File Information")
            info_col1, info_col2, info_col3 = st.columns(3)
            info_col1.metric("File name", selected_name)
            info_col2.metric("Object type", type(loaded_object).__name__)
            info_col3.metric("File size", f"{selected_path.stat().st_size / 1024:.1f} KB")

            st.subheader("Object Details")

            if isinstance(loaded_object, pd.DataFrame):
                st.write("This file contains a Pandas DataFrame.")
                metric1, metric2 = st.columns(2)
                metric1.metric("Rows", f"{loaded_object.shape[0]:,}")
                metric2.metric("Columns", f"{loaded_object.shape[1]:,}")
                st.write("**Column names:**", list(loaded_object.columns))
                st.dataframe(loaded_object.head(20), use_container_width=True)

            elif isinstance(loaded_object, dict):
                st.write("This file contains a Python dictionary.")
                st.json(loaded_object, expanded=True)

            elif isinstance(loaded_object, (list, tuple)):
                st.write(f"This file contains a {type(loaded_object).__name__}.")
                st.write(loaded_object)

            else:
                st.code(str(loaded_object))

            if hasattr(loaded_object, "get_params"):
                st.subheader("Model Parameters")
                st.json(loaded_object.get_params())

            if hasattr(loaded_object, "feature_names_in_"):
                st.subheader("Input Features")
                st.write(list(loaded_object.feature_names_in_))

            if hasattr(loaded_object, "n_features_in_"):
                st.metric("Number of Input Features", int(loaded_object.n_features_in_))

            if hasattr(loaded_object, "cluster_centers_"):
                st.subheader("K-Means Cluster Centers")
                centers = pd.DataFrame(loaded_object.cluster_centers_)
                st.dataframe(centers, use_container_width=True)

            if hasattr(loaded_object, "classes_"):
                st.subheader("Model Classes")
                st.write(loaded_object.classes_.tolist())

        except Exception as error:
            st.error(f"Unable to load this file: {error}")
            st.caption("Check that the file was created with a compatible Python and library version.")


# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------
st.divider()
st.caption("NeuralRetail – AI-Based Retail Analytics and Decision Support System")
