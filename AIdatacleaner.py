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

from rapidfuzz import fuzz, process

def find_duplicates(data, key="email", threshold=85):
    """
    Returns a list of indices of duplicates based on a similarity threshold
    """
    seen = {}
    duplicates = []
    for i, item in enumerate(data):
        value = item.get(key, "").lower()
        if not value:
            continue
        match = process.extractOne(value, seen.keys(), scorer=fuzz.token_sort_ratio)
        if match and match[1] >= threshold:
            duplicates.append((i, seen[match[0]]))  # (current_index, original_index)
        else:
            seen[value] = i
    return duplicates
def merge_records(data, duplicates):
    """
    Merge duplicates: keep non-empty fields from the first record
    """
    for dup_index, orig_index in duplicates:
        for key in data[dup_index]:
            if not data[orig_index].get(key) and data[dup_index].get(key):
                data[orig_index][key] = data[dup_index][key]
        data[dup_index]["_remove"] = True
    return [d for d in data if not d.get("_remove")]

def fill_missing_fields(row):
    missing_keys = [k for k, v in row.items() if v in (None, "", "Unknown")]
    if not missing_keys:
        return row

    prompt = f"""
You are a data doctor. Fill in missing CRM fields if possible.
Row: {json.dumps(row)}
Only provide JSON with the missing fields filled if predictable.
"""
    response = model.generate_content(prompt)
    text = response.text.strip().replace("```json", "").replace("```", "").strip()
    try:
        filled = json.loads(text)
        row.update(filled)
    except:
        pass
    return row

# 1. Clean all rows with AI
cleaned_data = [clean_row(row) for _, row in df.iterrows()]

# 2. Detect duplicates
dupes = find_duplicates(cleaned_data, key="email")
cleaned_data = merge_records(cleaned_data, dupes)

# 3. Fill missing fields with AI
cleaned_data = [fill_missing_fields(row) for row in cleaned_data]

# 4. Save final cleaned CSV
pd.DataFrame(cleaned_data).to_csv("final_cleaned_salesforce.csv", index=False)
print("✅ Done! Final cleaned CSV saved.")