# Implementation

| File / folder | What it is |
|---|---|
| `segmentation_aware_recommender.ipynb` | Full experiment (Colab: Runtime > Run all) |
| `outputs/` | Tables, charts, checks and `artefacts.json` from the last run |
| `paper` | papers contains important literature review papers |
| `dataset` | It contains the dataset used in this application |
| `diagrams` | It contains all the draw.io images,results images and other diagrams |
| `streamlit/` | Streamlit app (`pip install -r requirements.txt`, `streamlit run app.py`) |
| `api.py` | FastAPI service (`uvicorn api:app`), reads `outputs/artefacts.json` |
| `recmetrics.py` | Metric functions |
| `test_recmetrics.py`, `test_api.py`, `test_app.py` | Unit, API and app tests (`pytest`) |
| `benchmark_api.py` | Response time over 1,000 API requests |

The notebook downloads the dataset from UCI. If that fails, upload `Online Retail.xlsx` to the Colab session.
After re-running the notebook, copy `outputs/artefacts.json` and the CSV files into `streamlit/data/`.

## How to run

1. Open `segmentation_aware_recommender.ipynb` in Google Colab and run **Runtime > Run all**. Download the `outputs/` folder it produces into this `implementation/` folder.
2. Copy `outputs/artefacts.json` and the CSV files from `outputs/` into `streamlit/data/`.

Steps 3 to 6 run in a terminal opened inside this `implementation/` folder.

3. Install the packages:
   ```
   pip install -r requirements.txt
   ```
4. Run the tests:
   ```
   pytest
   ```
5. Run the API benchmark (1,000 requests, prints median, p95 and max response time):
   ```
   python benchmark_api.py
   ```
6. Start the API, then open http://localhost:8000/docs in a browser to try `/recommend/{customer_id}`. Press Ctrl+C to stop it.
   ```
   uvicorn api:app
   ```
7. Start the Streamlit app (it opens at http://localhost:8501):
   ```
   cd streamlit
   streamlit run app.py
   ```
