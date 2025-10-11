"""hubspot_connector.py

Lightweight HubSpot connector skeleton. This file provides helper functions to:
- fetch contacts/leads from HubSpot using API key or OAuth (here we show API key for simplicity)
- map HubSpot properties to our CSV schema

This is a minimal example; in production use OAuth and proper rate-limit/backoff handling.
"""
import os
import requests
from typing import List, Dict, Any
from dotenv import load_dotenv

load_dotenv()
HUBSPOT_API_KEY = os.getenv("HUBSPOT_API_KEY")

BASE = "https://api.hubapi.com"


def fetch_contacts(limit: int = 100, after: str = None) -> Dict[str, Any]:
    """Fetch a page of contacts. Returns JSON from HubSpot.

    For simplicity this uses the v3/contacts endpoint and API key parameter. In real usage, use OAuth.
    """
    if not HUBSPOT_API_KEY:
        raise RuntimeError("HUBSPOT_API_KEY not set in .env")
    url = f"{BASE}/crm/v3/objects/contacts"
    params = {"hapikey": HUBSPOT_API_KEY, "limit": limit}
    if after:
        params["after"] = after
    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    return r.json()


def map_contact_to_row(contact: Dict[str, Any]) -> Dict[str, Any]:
    props = contact.get("properties", {})
    return {
        "first_name": props.get("firstname") or "",
        "last_name": props.get("lastname") or "",
        "email": props.get("email") or "",
        "phone": props.get("phone") or "",
        "company": props.get("company") or "",
        "title": props.get("jobtitle") or "",
    }
