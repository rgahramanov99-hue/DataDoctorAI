import os
import time
import csv
import json
import pandas as pd
from dotenv import load_dotenv
import google.generativeai as genai  # Or OpenAI if using OpenAI API

# -----------------------------
# Load API key
# -----------------------------
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")  # Replace with OPENAI_API_KEY if using OpenAI
if not api_key:
    raise ValueError("❌ API key not found in .env file")
genai.configure(api_key=api_key)

# -----------------------------
# Select AI model
# -----------------------------
available_models = [m.name for m in genai.list_models()]
text_models = [m for m in available_models if "flash" in m or "pro" in m]
if not text_models:
    raise RuntimeError("❌ No suitable text models found")
model = genai.GenerativeModel(text_models[0])
print("Using model:", text_models[0])

# -----------------------------
# Read messy Salesforce CSV
# -----------------------------
input_csv = "messy_salesforce_data.csv"  # replace with your file
df = pd.read_csv(input_csv)

# -----------------------------
# Function: AI cleans a single row
# -----------------------------
def clean_row(row):
    """
    Takes a dictionary row (from pandas) and returns normalized JSON with keys:
    name, email, phone, company, etc.
    """
    raw_text = json.dumps(row.to_dict())  # Convert row to string for AI prompt

    prompt = f"""
You are a data doctor. Clean this CSV row from Salesforce data. Return ONLY valid JSON.
- Standardize keys: name, email, phone, company, title
- Fill missing fields if possible
- Fix formatting
- Remove duplicates or typos

Row:
{raw_text}
"""

    try:
        response = model.generate_content(prompt)
        text = response.text.strip()

        # Remove Markdown code blocks if present
        if text.startswith("```json"):
            text = text.replace("```json", "").replace("```", "").strip()

        data = json.loads(text)

        # Normalize keys
        normalized = {
            "name": data.get("name") or data.get("full_name") or "Unknown",
            "email": data.get("email") or "Unknown",
            "phone": data.get("phone") or "Unknown",
            "company": data.get("company") or "Unknown",
            "title": data.get("title") or "Unknown"
        }
        return normalized

    except json.JSONDecodeError:
        print("⚠️ Failed to parse JSON:", text)
        return {
            "name": "Unknown",
            "email": "Unknown",
            "phone": "Unknown",
            "company": "Unknown",
            "title": "Unknown"
        }
    except Exception as e:
        print("⚠️ API error:", e)
        return {
            "name": "Unknown",
            "email": "Unknown",
            "phone": "Unknown",
            "company": "Unknown",
            "title": "Unknown"
        }

# -----------------------------
# Clean all rows
# -----------------------------
cleaned_data = []
for i, row in df.iterrows():
    print(f"Processing row {i+1}/{len(df)}...")
    cleaned = clean_row(row)
    cleaned_data.append(cleaned)
    time.sleep(1)  # avoid rate limits

# -----------------------------
# Save cleaned CSV
# -----------------------------
output_csv = "cleaned_salesforce_data.csv"
with open(output_csv, "w", newline="") as f:
    fieldnames = ["name", "email", "phone", "company", "title"]
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    for row in cleaned_data:
        writer.writerow(row)

print(f"✅ Done! Cleaned data saved to {output_csv}")
