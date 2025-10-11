"""Example of async processing with DataDoctor.AI."""
from datadoctor import DataDoctorClient
import time

client = DataDoctorClient(
    api_key="dd_your_api_key_here",
    base_url="http://localhost:8000"
)

# Upload large file
print("Uploading file...")
file_id = client.upload_file("large_crm_data.csv")

# Start async deduplication
print("Starting async deduplication...")
result = client.deduplicate(
    file_id=file_id,
    dedupe_method="blocking",
    threshold=85,
    async_processing=True,  # Run asynchronously
    webhook_url="https://myapp.com/webhook/datadoctor"  # Optional
)

job_id = result["job_id"]
print(f"Job started: {job_id}")

# Method 1: Wait for completion (blocking)
print("Waiting for job to complete...")
completed = client.wait_for_job(job_id, poll_interval=2, max_wait=300)
print(f"Job completed!")
print(f"Duplicates found: {completed['result']['duplicates_found']}")

# Method 2: Poll manually (non-blocking)
# while True:
#     status = client.get_job_status(job_id)
#     print(f"Status: {status['status']}")
#
#     if status['status'] == 'completed':
#         print(f"Done! {status['result']}")
#         break
#     elif status['status'] == 'failed':
#         print(f"Failed: {status['error']}")
#         break
#
#     time.sleep(5)  # Wait 5 seconds before checking again

# Download cleaned file
client.download_cleaned_file(
    file_id=file_id,
    output_path="cleaned_large_data.csv",
    job_id=job_id,
    apply_all=True
)
print("Cleaned file downloaded!")
