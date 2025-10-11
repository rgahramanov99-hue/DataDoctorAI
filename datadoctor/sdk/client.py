"""DataDoctor.AI Python SDK for easy API integration."""
import requests
from typing import Optional, List, Dict, Any, Union
from pathlib import Path
import time
import json


class DataDoctorException(Exception):
    """Base exception for DataDoctor SDK."""
    pass


class APIError(DataDoctorException):
    """API request error."""

    def __init__(self, status_code: int, message: str, detail: Any = None):
        self.status_code = status_code
        self.message = message
        self.detail = detail
        super().__init__(f"API Error {status_code}: {message}")


class DataDoctorClient:
    """Python client for DataDoctor.AI API.

    Example usage:
        ```python
        from datadoctor import DataDoctorClient

        # Initialize client
        client = DataDoctorClient(
            api_key="dd_your_api_key",
            base_url="http://localhost:8000"
        )

        # Upload file
        file_id = client.upload_file("messy_data.csv")

        # Run deduplication
        result = client.deduplicate(file_id, threshold=85)

        # Download cleaned file
        client.download_cleaned_file(file_id, "cleaned_data.csv")
        ```
    """

    def __init__(
        self,
        api_key: str,
        base_url: str = "http://localhost:8000",
        timeout: int = 300,
        verify_ssl: bool = True
    ):
        """Initialize DataDoctor API client.

        Args:
            api_key: Your DataDoctor API key
            base_url: API base URL (default: http://localhost:8000)
            timeout: Request timeout in seconds (default: 300)
            verify_ssl: Verify SSL certificates (default: True)
        """
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.verify_ssl = verify_ssl
        self.session = requests.Session()
        self.session.headers.update({
            "X-API-Key": self.api_key,
            "User-Agent": "DataDoctor-Python-SDK/1.0.0"
        })

    def _request(
        self,
        method: str,
        endpoint: str,
        **kwargs
    ) -> Union[Dict, bytes]:
        """Make HTTP request to API.

        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint
            **kwargs: Additional arguments for requests

        Returns:
            Response data (dict or bytes)

        Raises:
            APIError: If request fails
        """
        url = f"{self.base_url}{endpoint}"

        # Set defaults
        kwargs.setdefault("timeout", self.timeout)
        kwargs.setdefault("verify", self.verify_ssl)

        try:
            response = self.session.request(method, url, **kwargs)

            # Handle non-JSON responses (like file downloads)
            if response.headers.get("content-type", "").startswith("application/json"):
                data = response.json()
            elif response.headers.get("content-type", "").startswith("text/csv"):
                return response.content
            else:
                data = response.text

            # Check for errors
            if response.status_code >= 400:
                error_msg = data.get("detail", "Unknown error") if isinstance(data, dict) else str(data)
                raise APIError(
                    status_code=response.status_code,
                    message=error_msg,
                    detail=data
                )

            return data

        except requests.exceptions.RequestException as e:
            raise DataDoctorException(f"Request failed: {str(e)}")

    def health_check(self) -> Dict[str, Any]:
        """Check API health status.

        Returns:
            Health status information
        """
        return self._request("GET", "/health")

    def get_rate_limit_status(self) -> Dict[str, int]:
        """Get current rate limit usage.

        Returns:
            Rate limit information including remaining requests
        """
        return self._request("GET", "/v1/rate-limit")

    def upload_file(self, file_path: Union[str, Path]) -> str:
        """Upload a CSV file for processing.

        Args:
            file_path: Path to CSV file to upload

        Returns:
            file_id: Unique identifier for the uploaded file

        Raises:
            FileNotFoundError: If file doesn't exist
            APIError: If upload fails
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        with open(file_path, "rb") as f:
            files = {"file": (file_path.name, f, "text/csv")}
            response = self._request("POST", "/v1/upload", files=files)

        return response["file_id"]

    def analyze_data_quality(
        self,
        file_id: str,
        important_fields: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Analyze data quality of uploaded file.

        Args:
            file_id: File ID from upload_file()
            important_fields: List of important field names to analyze

        Returns:
            Data quality analysis results
        """
        payload = {
            "file_id": file_id,
            "important_fields": important_fields
        }
        return self._request("POST", "/v1/analyze", json=payload)

    def deduplicate(
        self,
        file_id: str,
        dedupe_method: str = "blocking",
        threshold: int = 85,
        fields_for_dedupe: Optional[List[str]] = None,
        async_processing: bool = False,
        webhook_url: Optional[str] = None
    ) -> Dict[str, Any]:
        """Run duplicate detection on uploaded file.

        Args:
            file_id: File ID from upload_file()
            dedupe_method: Method to use (pairwise, blocking, or embedding)
            threshold: Similarity threshold 0-100 (default: 85)
            fields_for_dedupe: Specific fields to use for matching
            async_processing: Run asynchronously (default: False)
            webhook_url: Webhook URL for async completion notification

        Returns:
            Deduplication results including job_id and merge plan
        """
        payload = {
            "file_id": file_id,
            "dedupe_method": dedupe_method,
            "threshold": threshold,
            "fields_for_dedupe": fields_for_dedupe,
            "async_processing": async_processing,
            "webhook_url": webhook_url
        }
        return self._request("POST", "/v1/deduplicate", json=payload)

    def apply_merges(
        self,
        file_id: str,
        job_id: Optional[str] = None,
        approved_pairs: Optional[List[List[int]]] = None,
        apply_all: bool = False,
        output_format: str = "csv"
    ) -> bytes:
        """Apply approved merges and download cleaned file.

        Args:
            file_id: File ID from upload_file()
            job_id: Job ID from deduplicate() (optional)
            approved_pairs: List of [i, j] index pairs to merge
            apply_all: Apply all suggested merges (default: False)
            output_format: Output format (csv or json)

        Returns:
            Cleaned file content as bytes
        """
        payload = {
            "file_id": file_id,
            "job_id": job_id,
            "approved_pairs": approved_pairs,
            "apply_all": apply_all,
            "output_format": output_format
        }
        return self._request("POST", "/v1/apply", json=payload)

    def get_job_status(self, job_id: str) -> Dict[str, Any]:
        """Get status of a processing job.

        Args:
            job_id: Job ID from async operation

        Returns:
            Job status and results
        """
        return self._request("GET", f"/v1/jobs/{job_id}")

    def wait_for_job(
        self,
        job_id: str,
        poll_interval: int = 2,
        max_wait: int = 300
    ) -> Dict[str, Any]:
        """Wait for async job to complete.

        Args:
            job_id: Job ID to wait for
            poll_interval: Seconds between status checks (default: 2)
            max_wait: Maximum seconds to wait (default: 300)

        Returns:
            Completed job status

        Raises:
            TimeoutError: If job doesn't complete within max_wait
            APIError: If job fails
        """
        start_time = time.time()

        while True:
            elapsed = time.time() - start_time
            if elapsed > max_wait:
                raise TimeoutError(f"Job {job_id} did not complete within {max_wait} seconds")

            status = self.get_job_status(job_id)

            if status["status"] == "completed":
                return status
            elif status["status"] == "failed":
                raise APIError(
                    status_code=500,
                    message=f"Job failed: {status.get('error', 'Unknown error')}",
                    detail=status
                )

            time.sleep(poll_interval)

    def download_cleaned_file(
        self,
        file_id: str,
        output_path: Union[str, Path],
        job_id: Optional[str] = None,
        apply_all: bool = True
    ) -> Path:
        """Download cleaned file after deduplication.

        Args:
            file_id: File ID from upload_file()
            output_path: Where to save the cleaned file
            job_id: Job ID from deduplicate() (optional)
            apply_all: Apply all suggested merges (default: True)

        Returns:
            Path to downloaded file
        """
        output_path = Path(output_path)

        content = self.apply_merges(
            file_id=file_id,
            job_id=job_id,
            apply_all=apply_all,
            output_format="csv"
        )

        with open(output_path, "wb") as f:
            f.write(content)

        return output_path

    # High-level convenience methods
    def clean_file(
        self,
        input_path: Union[str, Path],
        output_path: Union[str, Path],
        dedupe_method: str = "blocking",
        threshold: int = 85,
        apply_all: bool = True,
        show_progress: bool = True
    ) -> Dict[str, Any]:
        """Complete workflow: upload, deduplicate, and download cleaned file.

        Args:
            input_path: Path to input CSV file
            output_path: Path for cleaned output file
            dedupe_method: Deduplication method (pairwise, blocking, embedding)
            threshold: Similarity threshold 0-100 (default: 85)
            apply_all: Apply all suggested merges (default: True)
            show_progress: Print progress messages (default: True)

        Returns:
            Summary of cleaning results
        """
        if show_progress:
            print(f"Uploading {input_path}...")

        file_id = self.upload_file(input_path)

        if show_progress:
            print(f"Running deduplication (method={dedupe_method}, threshold={threshold})...")

        result = self.deduplicate(
            file_id=file_id,
            dedupe_method=dedupe_method,
            threshold=threshold
        )

        if show_progress:
            duplicates = result.get("result", {}).get("duplicates_found", 0)
            print(f"Found {duplicates} duplicate pairs")
            print(f"Downloading cleaned file to {output_path}...")

        self.download_cleaned_file(
            file_id=file_id,
            output_path=output_path,
            job_id=result.get("job_id"),
            apply_all=apply_all
        )

        if show_progress:
            print("Done!")

        return result

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.session.close()

    def close(self):
        """Close the HTTP session."""
        self.session.close()
