# 🇰🇪 Kenya Institutions Mapping Dashboard

An interactive Streamlit dashboard mapping training institutions (Universities, TVETs, and Colleges) across all 47 counties of Kenya.

---

## ✨ Features

| Feature | Description |
|---|---|
| KPI Cards | Total institutions, counties covered, universities, TVETs, colleges |
| Interactive Map | Clustered Folium map with colour-coded markers by institution type |
| Heat Map | Geographic density heat map on a dark tile layer |
| County Analysis | Top/bottom 10 bar charts, type pie chart |
| Contact Directory | Searchable, filterable table with CSV export |
| Data Quality Report | Missing data counts and completeness visualisations |
| Institution Details | Per-institution page with mini location map |
| Sidebar Filters | County, type, name search — all filters update every view instantly |
| Sample Data | 100 realistic institutions auto-generated if CSV is absent |

---

## 🚀 Quick Start

```bash
# 1. Clone or download the project
git clone <your-repo-url>
cd kenya_dashboard

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
streamlit run app.py
```

The app will open at `http://localhost:8501`.

---

## 📁 Project Structure

```
kenya_dashboard/
├── app.py                        # Main dashboard (multi-tab layout)
├── requirements.txt
├── README.md
├── data/
│   └── institutions.csv          # Your data file (auto-generated if absent)
├── pages/
│   └── institution_details.py    # Institution detail sub-page
└── utils/
    ├── __init__.py
    ├── data_loader.py            # CSV loading, sample generation, KPI stats
    └── map_utils.py              # Folium map builders
```

---

## 📊 CSV Format

Place your data at `data/institutions.csv` with these columns:

```
institution_name, institution_type, county, sub_county,
contact_person, phone, email, website, latitude, longitude
```

`institution_type` should be one of: `University`, `TVET`, `College`.

If the file is missing, 100 sample institutions are generated automatically and saved.

---

## ☁️ Deployment

### Streamlit Community Cloud (free)

1. Push this folder to a public GitHub repository.
2. Go to [share.streamlit.io](https://share.streamlit.io) → **New app**.
3. Select your repo, branch, and set the main file to `app.py`.
4. Click **Deploy** – done!

> Add secrets or environment variables via the **Advanced settings** panel if needed.

### Render

1. Create a new **Web Service** on [render.com](https://render.com).
2. Connect your GitHub repo.
3. Set:
   - **Build command:** `pip install -r requirements.txt`
   - **Start command:** `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`
4. Add environment variable `PORT=10000` (Render sets this automatically).
5. Click **Deploy**.

### Railway

1. Create a new project on [railway.app](https://railway.app).
2. Connect your GitHub repo.
3. Set the **Start command:**
   ```
   streamlit run app.py --server.port $PORT --server.address 0.0.0.0
   ```
4. Railway auto-detects `requirements.txt` and installs dependencies.
5. Click **Deploy** → visit the provided URL.

---

## 🖌️ Colour Scheme

| Element | Colour |
|---|---|
| Universities | `#1565C0` (deep blue) |
| TVETs | `#2E7D32` (forest green) |
| Colleges | `#E65100` (burnt orange) |
| Dashboard accent | `#006600` (Kenya green) |

---

## 📄 Licence

MIT – free to use, adapt, and deploy.
