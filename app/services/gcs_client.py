import logging
import os

logger = logging.getLogger(__name__)

GCS_BUCKET = os.getenv("GCS_BUCKET_NAME", "my-scion-fabric-demos")


def _get_client():
    from google.cloud import storage
    return storage.Client()


def write_export(demo_id: str, json_data: str, md_data: str) -> str:
    """
    Write JSON and Markdown export files to GCS.
    Returns the gs:// prefix path string.
    Raises RuntimeError on any GCS failure.
    """
    try:
        client = _get_client()
        bucket = client.bucket(GCS_BUCKET)

        json_blob = bucket.blob(f"exports/{demo_id}/scenario.json")
        json_blob.upload_from_string(json_data, content_type="application/json")

        md_blob = bucket.blob(f"exports/{demo_id}/scenario.md")
        md_blob.upload_from_string(md_data, content_type="text/markdown")

        return f"gs://{GCS_BUCKET}/exports/{demo_id}/"
    except Exception as exc:
        logger.error("GCS write failed for demo_id=%s: %s", demo_id, exc)
        raise RuntimeError(f"GCS export failed: {exc}") from exc
