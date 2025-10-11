import streamlit as st
import pandas as pd
import os
import openai

# -----------------------------
# Streamlit page setup
# -----------------------------
st.set_page_config(
    page_title="DataDoctor.AI - CRM Cleaner",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------
# Configure OpenAI API
# -----------------------------
openai.api_key = os.getenv("GEMINI_API_KEY")  # Set your key in env variables

# -----------------------------
# Cleaning Functions
# -----------------------------
def merge_duplicates(data, key="email"):
    """Merge duplicate rows based on a key (email by default)."""
    seen = {}
    for row in data:
        k = row.get(key, "").lower()
        if k in seen:
            # merge non-empty fields
            for field in row:
                if not seen[k].get(field) and row.get(field):
                    seen[k][field] = row[field]
        else:
            seen[k] = row
    return list(seen.values())

def ai_fill_missing(row):
    """Fill missing fields using default values (can replace with OpenAI API call later)."""
    for field in ["email", "phone"]:
        if not row.get(field):
            row[field] = f"Unknown_{field}"
    return row

def clean_csv(df):
    """Main cleaning pipeline."""
    data = df.to_dict(orient="records")
    data = merge_duplicates(data, key="email")
    cleaned_data = [ai_fill_missing(row) for row in data]
    return cleaned_data

# -----------------------------
# Streamlit UI
# -----------------------------
st.title("🩺 DataDoctor.AI - CRM Cleaner")

uploaded_file = st.file_uploader("Upload your Salesforce CSV", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)  # No PyArrow needed
    st.write("✅ Uploaded CSV:")
    st.dataframe(df.head())

    if st.button("Clean CSV"):
        with st.spinner("Cleaning data..."):
            cleaned_data = clean_csv(df)
            cleaned_df = pd.DataFrame(cleaned_data)

        st.success("✅ Data cleaned!")
        st.dataframe(cleaned_df.head())

        csv = cleaned_df.to_csv(index=False)  # CSV export works without PyArrow
        st.download_button(
            label="Download Cleaned CSV",
            data=csv,
            file_name="cleaned_salesforce.csv",
            mime="text/csv"
        )
