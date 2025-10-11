#!/usr/bin/env python
"""Quick start script for DataDoctor.AI

This script helps you get started quickly with DataDoctor.AI by:
1. Checking if the API server is running
2. Creating a test API key
3. Running a sample deduplication
"""
import os
import sys
import time
import requests
from pathlib import Path

# Colors for terminal output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

def print_header(text):
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}{text:^60}{RESET}")
    print(f"{BLUE}{'='*60}{RESET}\n")

def print_success(text):
    print(f"{GREEN}✓ {text}{RESET}")

def print_error(text):
    print(f"{RED}✗ {text}{RESET}")

def print_info(text):
    print(f"{YELLOW}ℹ {text}{RESET}")

def check_api_server(base_url="http://localhost:8000"):
    """Check if API server is running."""
    print_info(f"Checking API server at {base_url}...")
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            print_success("API server is running!")
            return True
        else:
            print_error(f"API server returned status {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print_error(f"Cannot connect to API server: {e}")
        print_info("Start the server with: datadoctor-server")
        print_info("Or using Docker: docker-compose up -d")
        return False

def create_api_key(base_url, master_key):
    """Create a test API key."""
    print_info("Creating test API key...")
    try:
        response = requests.post(
            f"{base_url}/v1/admin/api-keys",
            headers={"X-API-Key": master_key},
            json={"user_id": "quickstart_user", "name": "QuickStart Test Key"}
        )
        if response.status_code == 200:
            data = response.json()
            api_key = data["api_key"]
            print_success(f"API key created: {api_key}")
            return api_key
        else:
            print_error(f"Failed to create API key: {response.text}")
            return None
    except Exception as e:
        print_error(f"Error creating API key: {e}")
        return None

def run_sample_dedup(base_url, api_key):
    """Run a sample deduplication."""
    print_info("Running sample deduplication...")

    # Check if sample data exists
    sample_file = Path("messy_salesforce_data.csv")
    if not sample_file.exists():
        print_error("Sample file 'messy_salesforce_data.csv' not found")
        print_info("Creating sample data...")
        # Create sample data
        import pandas as pd
        sample_data = pd.DataFrame({
            'name': ['John Doe', 'Jon Doe', 'Jane Smith', 'Jane Smith', 'Bob Johnson'],
            'email': ['john@example.com', 'john@example.com', 'jane@company.com',
                     'jane.smith@company.com', 'bob@test.com'],
            'phone': ['555-1234', '555-1234', '555-5678', '555-5678', '555-9999'],
            'company': ['Acme Inc', 'Acme', 'TechCorp', 'TechCorp', 'DevCo']
        })
        sample_data.to_csv(sample_file, index=False)
        print_success("Sample data created!")

    try:
        # Upload file
        print_info("Uploading file...")
        with open(sample_file, 'rb') as f:
            response = requests.post(
                f"{base_url}/v1/upload",
                headers={"X-API-Key": api_key},
                files={"file": ("sample.csv", f, "text/csv")}
            )

        if response.status_code != 200:
            print_error(f"Upload failed: {response.text}")
            return

        file_id = response.json()["file_id"]
        print_success(f"File uploaded! ID: {file_id}")

        # Analyze quality
        print_info("Analyzing data quality...")
        response = requests.post(
            f"{base_url}/v1/analyze",
            headers={"X-API-Key": api_key},
            json={"file_id": file_id}
        )

        if response.status_code == 200:
            quality = response.json()
            avg_score = quality["data_quality_summary"]["average_score"]
            print_success(f"Average data quality score: {avg_score:.1f}/100")
            print_info(f"  Clean: {quality['data_quality_summary']['clean']}")
            print_info(f"  Needs fix: {quality['data_quality_summary']['needs_fix']}")
            print_info(f"  Poor: {quality['data_quality_summary']['poor']}")

        # Run deduplication
        print_info("Running deduplication...")
        response = requests.post(
            f"{base_url}/v1/deduplicate",
            headers={"X-API-Key": api_key},
            json={
                "file_id": file_id,
                "dedupe_method": "blocking",
                "threshold": 85
            }
        )

        if response.status_code != 200:
            print_error(f"Deduplication failed: {response.text}")
            return

        result = response.json()
        duplicates = result.get("result", {}).get("duplicates_found", 0)
        print_success(f"Found {duplicates} duplicate pairs!")

        # Download cleaned file
        print_info("Downloading cleaned file...")
        job_id = result["job_id"]
        response = requests.post(
            f"{base_url}/v1/apply",
            headers={"X-API-Key": api_key},
            json={
                "file_id": file_id,
                "job_id": job_id,
                "apply_all": True
            }
        )

        if response.status_code == 200:
            output_file = "cleaned_quickstart.csv"
            with open(output_file, 'wb') as f:
                f.write(response.content)
            print_success(f"Cleaned file saved to: {output_file}")
        else:
            print_error(f"Download failed: {response.text}")

    except Exception as e:
        print_error(f"Error during deduplication: {e}")

def main():
    print_header("DataDoctor.AI QuickStart")

    # Configuration
    BASE_URL = os.getenv("DATADOCTOR_API_URL", "http://localhost:8000")
    MASTER_KEY = os.getenv("MASTER_API_KEY", "dd_your_master_api_key_here")

    # Step 1: Check server
    if not check_api_server(BASE_URL):
        print_error("Cannot proceed without running API server")
        sys.exit(1)

    # Step 2: Create API key
    print_info(f"Using master key: {MASTER_KEY[:20]}...")
    api_key = create_api_key(BASE_URL, MASTER_KEY)
    if not api_key:
        print_error("Cannot proceed without API key")
        print_info("Make sure MASTER_API_KEY is set correctly in .env")
        sys.exit(1)

    # Step 3: Run sample
    run_sample_dedup(BASE_URL, api_key)

    # Success!
    print_header("QuickStart Complete!")
    print_success("DataDoctor.AI is ready to use!")
    print_info("\nNext steps:")
    print(f"  • API Documentation: {BASE_URL}/docs")
    print(f"  • Your API key: {api_key}")
    print(f"  • Integration guide: docs/INTEGRATION_GUIDE.md")
    print(f"  • Examples: examples/")
    print("\nHappy cleaning!")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{YELLOW}QuickStart cancelled{RESET}")
        sys.exit(0)
