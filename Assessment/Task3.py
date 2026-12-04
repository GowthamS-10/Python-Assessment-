import hashlib
import hmac
import os
from pathlib import Path

import requests
from dotenv import load_dotenv
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("API_KEY")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")
if not API_KEY or not WEBHOOK_SECRET:
    raise RuntimeError("Set API_KEY and WEBHOOK_SECRET in the project .env file")

NOT_AVAILABLE = "Not Available"


def verify_signature(payload: bytes, signature: str, secret: str) -> bool:
    """Verify an HMAC-SHA256 webhook signature (hex or sha256=<hex>)."""
    expected = hmac.new(
        secret.encode("utf-8"), payload, hashlib.sha256
    ).hexdigest()
    supplied = signature.removeprefix("sha256=")
    return hmac.compare_digest(expected, supplied)


def main() -> None:
    retry = Retry(
        total=3,
        backoff_factor=1,
        status_forcelist=[500, 502, 503, 504],
        allowed_methods=frozenset({"GET"}),
    )
    adapter = HTTPAdapter(max_retries=retry)

    with requests.Session() as session:
        session.mount("https://", adapter)
        response = session.get(
            "https://jsonplaceholder.typicode.com/users", timeout=20
        )
        response.raise_for_status()
        users = response.json()

    for user in users[:5]:
        print(
            f"{user.get('id', NOT_AVAILABLE)} - "
            f"{user.get('name', NOT_AVAILABLE)} - "
            f"{user.get('email', NOT_AVAILABLE)}"
        )

    if users:
        first_user = users[0]
        address = first_user.get("address") or {}
        geo = address.get("geo") or {}
        company = first_user.get("company") or {}

        city = address.get("city") or NOT_AVAILABLE
        latitude = geo.get("lat") or NOT_AVAILABLE
        zip_code = address.get("zipcode") or NOT_AVAILABLE
        company_name = company.get("name") or NOT_AVAILABLE

        print(
            f"City: {city} | Latitude: {latitude} | "
            f"Zip: {zip_code} | Company: {company_name}"
        )

    payload = b'{"event":"payment.received"}'
    valid_signature = hmac.new(
        WEBHOOK_SECRET.encode("utf-8"), payload, hashlib.sha256
    ).hexdigest()

    valid = verify_signature(payload, valid_signature, WEBHOOK_SECRET)
    tampered = verify_signature(payload + b" ", valid_signature, WEBHOOK_SECRET)
    wrong_secret = verify_signature(
        payload, valid_signature, WEBHOOK_SECRET + "-wrong"
    )
    print(
        f"Valid: {valid} | Tampered: {tampered} | "
        f"Wrong secret: {wrong_secret}"
    )


if __name__ == "__main__":
    main()
