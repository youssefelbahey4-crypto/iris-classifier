import os

import requests
import streamlit as st


API_URL = os.getenv("API_URL", "http://localhost:8000").rstrip("/")
SPECIES = {"setosa": "Setosa", "versicolor": "Versicolor", "virginica": "Virginica"}

st.set_page_config(page_title="Iris Classifier", page_icon="🌸")
st.title("Iris Species Classifier")
st.write("Enter the flower measurements in centimetres.")

with st.form("measurements"):
    sepal_length = st.number_input("Sepal length (cm)", min_value=0.0, value=5.1, step=0.1)
    sepal_width = st.number_input("Sepal width (cm)", min_value=0.0, value=3.5, step=0.1)
    petal_length = st.number_input("Petal length (cm)", min_value=0.0, value=1.4, step=0.1)
    petal_width = st.number_input("Petal width (cm)", min_value=0.0, value=0.2, step=0.1)
    submitted = st.form_submit_button("Predict species", type="primary")

if submitted:
    try:
        response = requests.post(
            f"{API_URL}/predict",
            json={"feature_array": [sepal_length, sepal_width, petal_length, petal_width]},
            timeout=10,
        )
        response.raise_for_status()
        result = response.json()["prediction"]
        name = result["class_name"].lower()
        st.success(f"Predicted species: **{SPECIES.get(name, name.title())}**")
    except requests.RequestException as exc:
        st.error(f"Could not reach the classifier API at {API_URL}: {exc}")
    except (KeyError, ValueError) as exc:
        st.error(f"The API returned an unexpected response: {exc}")
