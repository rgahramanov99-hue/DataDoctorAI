"""Basic usage example for DataDoctor.AI Python SDK."""
from datadoctor import DataDoctorClient

# Initialize client
client = DataDoctorClient(
    api_key="dd_your_api_key_here",
    base_url="http://localhost:8000"
)

# Check API health
health = client.health_check()
print(f"API Status: {health['status']}")

# One-line file cleaning (easiest method)
print("\n=== Method 1: One-line cleaning ===")
result = client.clean_file(
    input_path="messy_salesforce_data.csv",
    output_path="cleaned_data.csv",
    threshold=85,
    show_progress=True
)
print(f"Duplicates found: {result.get('result', {}).get('duplicates_found', 0)}")

# Or step-by-step with more control
print("\n=== Method 2: Step-by-step ===")

# 1. Upload file
file_id = client.upload_file("messy_salesforce_data.csv")
print(f"Uploaded file: {file_id}")

# 2. Analyze data quality
quality = client.analyze_data_quality(file_id)
print(f"Data Quality Summary:")
print(f"  Clean: {quality['data_quality_summary']['clean']}")
print(f"  Needs Fix: {quality['data_quality_summary']['needs_fix']}")
print(f"  Poor: {quality['data_quality_summary']['poor']}")

# 3. Run deduplication
dedupe_result = client.deduplicate(
    file_id=file_id,
    dedupe_method="blocking",
    threshold=85
)
print(f"Found {dedupe_result['result']['duplicates_found']} duplicate pairs")

# 4. Download cleaned file
cleaned_path = client.download_cleaned_file(
    file_id=file_id,
    output_path="cleaned_data_v2.csv",
    job_id=dedupe_result["job_id"],
    apply_all=True
)
print(f"Cleaned file saved to: {cleaned_path}")

# Check rate limits
rate_limit = client.get_rate_limit_status()
print(f"\nRate Limit Status:")
print(f"  Remaining this minute: {rate_limit['minute_remaining']}/{rate_limit['limit_per_minute']}")
print(f"  Remaining this hour: {rate_limit['hour_remaining']}/{rate_limit['limit_per_hour']}")
