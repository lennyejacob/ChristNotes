# CHRISTNOTES — Study Material Sharing Analytics

A Streamlit analytics dashboard built using only Streamlit, Pandas, NumPy and Matplotlib.

## Files
- `app.py` — Streamlit dashboard
- `christnotes_data.csv` — synthetic demonstration dataset
- `requirements.txt` — Python dependencies

## Run locally
1. Install Python.
2. Open a terminal in this project folder.
3. Install the libraries:

   ```bash
   pip install -r requirements.txt
   ```

4. Start the dashboard:

   ```bash
   streamlit run app.py
   ```

5. Streamlit will open the dashboard in your browser.

## Dataset note
The CSV contains 1,200 synthetic records generated for demonstration and coursework.
It does not contain real student information or actual CHRIST University upload records.
The dashboard treats April, May and November as assumed exam-period months for
illustrative trend analysis; these are not official university calendar dates.

## Deployment
Upload `app.py`, `christnotes_data.csv` and `requirements.txt` to the same GitHub
repository. In Streamlit Community Cloud, deploy the repository and select `app.py`
as the main file.
