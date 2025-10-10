import re
import pandas as pd

def clean_text(text):
    text = text.strip()
    text = re.sub(r'\s+', ' ', text)
    return text

def extract_fields(text):
    name = re.search(r'Name:\s*(.*)', text)
    email = re.search(r'[\w\.-]+@[\w\.-]+', text)
    phone = re.search(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', text)
    city_state = re.search(r'([A-Za-z\s]+,\s*[A-Z]{2})', text)

    return {
        "name": name.group(1) if name else None,
        "email": email.group(0) if email else None,
        "phone": phone.group(0) if phone else None,
        "location": city_state.group(1) if city_state else None,
    }

def process_data(inputs):
    structured = [extract_fields(clean_text(x)) for x in inputs]
    return pd.DataFrame(structured)

raw_data = [
    "Name: Ken Nguyen\nEmail: knguyen589591@gmail.com\nBoston, MA | 857-233-7836"
]

df = process_data(raw_data)
print(df)
df.to_csv("structured_output.csv", index=False)
