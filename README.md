# Bank Marketing Campaign Conversion Analysis

**Live Interactive Dashboard:** [View on Streamlit](https://bank-campaign-conversion-analytics-2026.streamlit.app)

## Project Vision
Marketing campaign conversion optimization using the **UCI Bank Marketing dataset** (`45,211` customer interactions, `17` features). The objective is to identify high-converting customer segments, effective outreach channels, and diminishing-returns thresholds in outbound call frequency so telemarketing teams can prioritize high-intent leads instead of untargeted repeat calling.

## Key Insights
- **Baseline Conversion Rate:** 11.70% (5,289 conversions out of 45,211 contacts).
- **Previous Campaign Outcome:** Customers with `poutcome = success` converted at **64.73%** overall, reaching **64.98%** among cellular contacts (`n = 1,385`).
- **Segment & Channel Performance:** Higher conversion rates appeared among `student` (28.68%), `retired` (22.79%), `65+` (42.61%), `18-25` (23.95%), and `cellular` outreach (14.92%), compared to lower conversion in `blue-collar` (7.27%).
- **Call Frequency & Duration:** First-contact conversion was **14.60%**, dropping to **5.81%** at `6+ calls`, while longer calls correlated with higher conversion (48.36% for `10+ min` calls; observed post-call).

## Tech Stack
- **Data Analysis:** Python, `pandas`, `ucimlrepo`
- **Interactive Dashboard:** Streamlit, Plotly

## Project Structure
- `campaign_analysis.py` — Data ingestion, cleaning, and segment-level conversion analysis script.
- `app.py` — Interactive Streamlit dashboard with segment and channel filters.
- `conversion_by_job.csv` — Aggregated conversion summary by occupation.
- `requirements.txt` — Python dependencies for local setup and Streamlit deployment.

## Run Locally
```bash
pip install -r requirements.txt
python campaign_analysis.py
streamlit run app.py
