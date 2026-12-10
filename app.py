from __future__ import annotations

from io import BytesIO

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st


REQUIRED_COLUMNS = (
    "Age",
    "Gender",
    "Smoking Status",
    "Lung Capacity",
    "Disease Type",
    "Treatment Type",
    "Hospital Visits",
    "Recovered",
)
NUMERIC_COLUMNS = ("Age", "Lung Capacity", "Hospital Visits")
CHARTS = (
    "Age Distribution",
    "Disease Type Count",
    "Lung Capacity across Disease Types",
    "Recovery Status by Smoking Habit",
)


@st.cache_data
def make_demo_data() -> pd.DataFrame:
    rng = np.random.default_rng(42)
    return pd.DataFrame(
        {
            "Age": rng.integers(20, 90, size=500),
            "Gender": rng.choice(["Male", "Female"], size=500),
            "Smoking Status": rng.choice(["Yes", "No"], size=500),
            "Lung Capacity": np.round(rng.uniform(1.0, 6.0, size=500), 2),
            "Disease Type": rng.choice(
                ["COPD", "Bronchitis", "Asthma", "Lung Cancer", "Pneumonia"],
                size=500,
            ),
            "Treatment Type": rng.choice(
                ["Therapy", "Surgery", "Medication"], size=500
            ),
            "Hospital Visits": rng.integers(1, 15, size=500),
            "Recovered": rng.choice(["Yes", "No"], size=500),
        }
    )


def validate_data(data: pd.DataFrame) -> tuple[pd.DataFrame | None, str | None]:
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in data]
    if missing_columns:
        return None, "Missing required columns: " + ", ".join(missing_columns)
    if data.empty:
        return None, "The CSV has headers but no data rows."

    cleaned = data.loc[:, REQUIRED_COLUMNS].copy()
    invalid_rows = pd.Series(False, index=cleaned.index)
    for column in NUMERIC_COLUMNS:
        numeric_values = pd.to_numeric(cleaned[column], errors="coerce")
        invalid_rows |= numeric_values.isna() | ~np.isfinite(numeric_values)
        cleaned[column] = numeric_values

    categorical_columns = [
        column for column in REQUIRED_COLUMNS if column not in NUMERIC_COLUMNS
    ]
    for column in categorical_columns:
        cleaned[column] = cleaned[column].astype("string").str.strip()
        invalid_rows |= cleaned[column].isna() | cleaned[column].eq("")

    if invalid_rows.any():
        return (
            None,
            f"{int(invalid_rows.sum())} row(s) have blank or invalid values in "
            "required columns.",
        )
    return cleaned, None


def load_uploaded_data(uploaded_file: BytesIO) -> tuple[pd.DataFrame | None, str | None]:
    try:
        data = pd.read_csv(uploaded_file)
    except (UnicodeDecodeError, pd.errors.ParserError, ValueError) as error:
        return None, f"Could not read this CSV: {error}"
    return validate_data(data)


def create_chart(data: pd.DataFrame, chart_type: str) -> plt.Figure:
    figure, axis = plt.subplots(figsize=(10, 5))

    if chart_type == "Age Distribution":
        axis.hist(data["Age"], bins=20, color="skyblue", edgecolor="white")
        axis.set(title="Age Distribution of Patients", xlabel="Age", ylabel="Count")
    elif chart_type == "Disease Type Count":
        counts = data["Disease Type"].value_counts()
        axis.bar(counts.index.astype(str), counts.values, color="#77bfa3")
        axis.set(
            title="Number of Patients by Disease Type",
            xlabel="Disease Type",
            ylabel="Count",
        )
        axis.tick_params(axis="x", labelrotation=25)
    elif chart_type == "Lung Capacity across Disease Types":
        disease_groups = [
            (str(name), group["Lung Capacity"].to_numpy())
            for name, group in data.groupby("Disease Type", sort=True)
        ]
        grouped = [values for _, values in disease_groups]
        labels = [name for name, _ in disease_groups]
        axis.boxplot(grouped, tick_labels=labels)
        axis.set(
            title="Lung Capacity across Disease Types",
            xlabel="Disease Type",
            ylabel="Lung Capacity",
        )
        axis.tick_params(axis="x", labelrotation=25)
    else:
        counts = pd.crosstab(data["Smoking Status"], data["Recovered"])
        colors = plt.get_cmap("Set1")(np.linspace(0, 1, len(counts.columns)))
        counts.plot(kind="bar", ax=axis, color=colors)
        axis.set(
            title="Recovery Status by Smoking Habit",
            xlabel="Smoking Status",
            ylabel="Count",
        )
        axis.tick_params(axis="x", labelrotation=0)

    figure.tight_layout()
    return figure


def main() -> None:
    st.set_page_config(page_title="Lung Disease Data Explorer", page_icon="🫁")
    st.title("Lung Disease Data Explorer")
    st.write("Explore patient records with charts and a searchable data preview.")
    st.warning(
        "The default dataset is randomly generated demo data, not real patient "
        "information and not suitable for medical decisions."
    )

    uploaded_file = st.sidebar.file_uploader("Upload a CSV file", type=["csv"])
    if uploaded_file is None:
        data = make_demo_data()
        st.sidebar.info("Showing synthetic demo data.")
    else:
        data, error = load_uploaded_data(uploaded_file)
        if error:
            st.error(error)
            st.caption("Required columns: " + ", ".join(REQUIRED_COLUMNS))
            st.stop()
        st.sidebar.success(f"Loaded {len(data):,} rows from your CSV.")

    chart_type = st.sidebar.selectbox("Select a chart", CHARTS)
    st.pyplot(create_chart(data, chart_type), clear_figure=True)

    st.subheader("Data preview")
    row_count = st.slider(
        "Number of rows to display",
        min_value=1,
        max_value=min(100, len(data)),
        value=min(5, len(data)),
    )
    st.dataframe(data.head(row_count), width="stretch")
    st.caption(f"{len(data):,} rows · {len(data.columns)} columns")


if __name__ == "__main__":
    main()
