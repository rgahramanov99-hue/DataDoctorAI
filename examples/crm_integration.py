"""Example: Integrate DataDoctor.AI with Salesforce."""
import pandas as pd
from datadoctor import DataDoctorClient

# This example shows how to:
# 1. Export data from Salesforce (or any CRM)
# 2. Clean it with DataDoctor
# 3. Re-import cleaned data

# Step 1: Export from Salesforce (pseudo-code)
# from simple_salesforce import Salesforce
# sf = Salesforce(username='...', password='...', security_token='...')
# contacts = sf.query_all("SELECT Id, FirstName, LastName, Email, Phone FROM Contact")
# df = pd.DataFrame(contacts['records'])
# df.to_csv('salesforce_contacts.csv', index=False)

# For this example, we'll use a sample CSV
print("Exporting CRM data...")
# Simulating export
sample_data = pd.DataFrame({
    'Id': ['001', '002', '003', '004'],
    'FirstName': ['John', 'Jon', 'Jane', 'Jane'],
    'LastName': ['Doe', 'Doe', 'Smith', 'Smith'],
    'Email': ['john@example.com', 'john@example.com', 'jane@example.com', 'jane.smith@example.com'],
    'Phone': ['555-1234', '555-1234', '555-5678', '555-5678']
})
sample_data.to_csv('crm_contacts.csv', index=False)

# Step 2: Clean with DataDoctor
print("Cleaning data with DataDoctor.AI...")
client = DataDoctorClient(
    api_key="dd_your_api_key_here",
    base_url="http://localhost:8000"
)

# Analyze quality first
file_id = client.upload_file('crm_contacts.csv')
quality = client.analyze_data_quality(file_id)
print(f"Data Quality Score: {quality['data_quality_summary']['average_score']:.1f}/100")

# Run deduplication
result = client.deduplicate(
    file_id=file_id,
    threshold=85,
    fields_for_dedupe=['FirstName', 'LastName', 'Email']  # Focus on these fields
)
print(f"Found {result['result']['duplicates_found']} duplicate contacts")

# Download cleaned data
client.download_cleaned_file(
    file_id=file_id,
    output_path='crm_contacts_cleaned.csv',
    job_id=result['job_id'],
    apply_all=True
)

# Step 3: Process cleaned data
print("Processing cleaned data...")
cleaned_df = pd.read_csv('crm_contacts_cleaned.csv')
print(f"Original records: {len(sample_data)}")
print(f"Cleaned records: {len(cleaned_df)}")
print(f"Duplicates removed: {len(sample_data) - len(cleaned_df)}")

# Step 4: Re-import to CRM (pseudo-code)
# for index, row in cleaned_df.iterrows():
#     sf.Contact.update(row['Id'], {
#         'FirstName': row['FirstName'],
#         'LastName': row['LastName'],
#         'Email': row['Email'],
#         'Phone': row['Phone']
#     })

print("Done! Cleaned data ready for CRM import.")
