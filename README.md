# Lung Disease Data Explorer

A Streamlit dashboard for exploring lung-disease data. It starts with 500 synthetic demo records and lets you upload your own CSV to view charts and a data preview. The demo data is artificial and must not be used for medical decisions.

## Deploy on Streamlit Community Cloud

1. Sign in at [share.streamlit.io](https://share.streamlit.io/).
2. Choose **Create app** and select this repository (`ayyan0675/diseases`) and the `main` branch.
3. Set **Main file path** to `app.py`, then choose **Deploy**.
4. Streamlit installs the packages listed in `requirements.txt` automatically.

## Run locally on Windows

Open PowerShell in this project folder and run:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## CSV format

The uploaded CSV must include these columns:

`Age`, `Gender`, `Smoking Status`, `Lung Capacity`, `Disease Type`, `Treatment Type`, `Hospital Visits`, `Recovered`

`Age`, `Lung Capacity`, and `Hospital Visits` must be numeric. Blank or invalid required values are rejected with an error message.

## Privacy and intended use

The built-in dataset is generated sample data, not real patient information. Do not commit real patient records or secrets to this public repository. Before uploading sensitive health data to a deployed app, review the app's visibility, hosting, and data-handling requirements. This tool is for data exploration only, not diagnosis or treatment.
