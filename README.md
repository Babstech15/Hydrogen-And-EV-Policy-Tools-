# SSA EV & Hydrogen Policy Tools

Interactive Streamlit application for:
- EV total cost of ownership (EV vs ICE)
- Hydrogen feasibility index (HFI)
- Country comparison dashboard

## Local run

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Free web deployment

### Option 1: Streamlit Community Cloud
1. Create a GitHub repository.
2. Upload `app.py`, `requirements.txt`, and this README.
3. Connect the repo at Streamlit Community Cloud.
4. Deploy the app.

### Option 2: Hugging Face Spaces
1. Create a new Space.
2. Choose Streamlit as the SDK.
3. Upload the same files.
4. Launch the Space.

## Data approach
- The app ships with starter SSA country defaults.
- Replace those with official country datasets as you collect them.
- The country table can be expanded to all SSA countries through CSV upload or direct editing.

## Policy logic
The app reflects the guide’s:
- EV TCO input structure
- 20-year cumulative cost comparison
- Break-even analysis
- Sensitivity testing
- Hydrogen feasibility scoring
- Results dashboard and country comparison

## Notes
This is a policy-screening tool, not a substitute for legal, engineering, or investment due diligence.
