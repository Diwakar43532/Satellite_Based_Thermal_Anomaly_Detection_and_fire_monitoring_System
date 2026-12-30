# Jharia Coalfield Thermal Anomaly & Mine Fire Monitor (BCCL)

Spatio-temporal thermal anomaly detection, subsurface/surface coal fire classification, and colliery-level risk analytics dashboard built for **Bharat Coking Coal Limited (BCCL), Dhanbad**.

## Build & Run From Scratch

1. **Create & activate a virtual environment:**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Linux/macOS:
   source venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Authenticate Google Earth Engine (Optional — required only for live GEE mode):**
   ```bash
   earthengine authenticate
   ```
   *(Built-in Winter Demo and Live Open STAC work out of the box without GEE credentials.)*

4. **Launch the Streamlit Dashboard:**
   ```bash
   streamlit run app.py
   ```
