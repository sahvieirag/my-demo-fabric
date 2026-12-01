import logging
import os

logger = logging.getLogger(__name__)

COLLECTION = os.getenv("FIRESTORE_COLLECTION", "demo_scenarios")


def _get_client():
    from google.cloud import firestore

    return firestore.Client()


def save_demo(demo_id: str, data: dict) -> None:
    client = _get_client()
    client.collection(COLLECTION).document(demo_id).set(data)


def get_demo(demo_id: str) -> dict | None:
    client = _get_client()
    doc = client.collection(COLLECTION).document(demo_id).get()
    if not doc.exists:
        return None
    return doc.to_dict()


def list_demos(limit: int = 50) -> list[dict]:
    client = _get_client()
    docs = client.collection(COLLECTION).limit(limit).stream()
    return [d.to_dict() for d in docs]
