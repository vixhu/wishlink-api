import logging
import uuid
from pathlib import Path
from fastapi import HTTPException
from app.config import settings

ALLOWED_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp",
    "image/gif",
}
MAX_IMAGE_BYTES = 5 * 1024 * 1024

class MediaService:
    def upload(self, purpose: str, body: bytes, content_type: str, filename: str) -> str:
        if not body:
            raise HTTPException(status_code=422, detail="Empty file")
        if len(body) > MAX_IMAGE_BYTES:
            raise HTTPException(status_code=422, detail="Image must be at most 5 MB")
        content_type = (content_type or "").split(";")[0].strip().lower()
        if content_type not in ALLOWED_TYPES:
            raise HTTPException(status_code=422, detail="Unsupported content type")
        ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else "bin"
        object_key = f"{purpose}/{uuid.uuid4().hex}.{ext}"
        if settings.s3_bucket and settings.aws_access_key_id:
            try:
                import boto3
                client = boto3.client(
                    "s3",
                    region_name=settings.s3_region or None,
                    endpoint_url=settings.s3_endpoint_url or None,
                    aws_access_key_id=settings.aws_access_key_id,
                    aws_secret_access_key=settings.aws_secret_access_key,
                )
                client.put_object(
                    Bucket=settings.s3_bucket,
                    Key=object_key,
                    Body=body,
                    ContentType=content_type,
                )
            except Exception:
                logging.exception("S3 upload failed")
                raise HTTPException(status_code=502, detail="Storage upload failed")
        else:
            dest = Path("uploads") / object_key
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(body)
        return f"{settings.media_public_base_url.rstrip('/')}/{object_key}"

def get_media_service():
    return MediaService()
