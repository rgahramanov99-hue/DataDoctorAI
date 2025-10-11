"""DataDoctor.AI - AI-powered CRM data cleaning and deduplication API."""

__version__ = "1.0.0"
__author__ = "DataDoctor.AI Team"
__all__ = ["CRMCleaner", "DataDoctorClient"]

from datadoctor.core.cleaner import CRMCleaner
from datadoctor.sdk.client import DataDoctorClient
