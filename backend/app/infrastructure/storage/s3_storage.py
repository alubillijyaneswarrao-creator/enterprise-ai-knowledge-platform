import os
import logging
from typing import BinaryIO
import boto3
from botocore.exceptions import ClientError
from app.application.interfaces.storage import IStorageService
from app.core.config import settings

logger = logging.getLogger(__name__)

class S3StorageService(IStorageService):
    def __init__(self):
        self.use_s3 = False
        self.s3_client = None
        self.bucket_name = settings.AWS_S3_BUCKET_NAME
        self.local_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "storage")

        # Create local fallback directory if it doesn't exist
        os.makedirs(self.local_dir, exist_ok=True)

        if settings.AWS_ACCESS_KEY_ID and settings.AWS_ACCESS_KEY_ID != "mock_aws_access_key":
            try:
                # Setup boto3 client
                self.s3_client = boto3.client(
                    "s3",
                    aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                    aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                    region_name=settings.AWS_REGION,
                    endpoint_url=settings.AWS_S3_ENDPOINT_URL if settings.AWS_S3_ENDPOINT_URL else None
                )
                
                # Check / Create Bucket
                # In standard setups we assume it exists or create it
                self.s3_client.create_bucket(Bucket=self.bucket_name)
                self.use_s3 = True
                logger.info(f"S3 Storage service initialized. Bucket: {self.bucket_name}")
            except Exception as e:
                logger.warning(f"Could not initialize AWS S3 client: {e}. Using local storage fallback at {self.local_dir}")
                self.use_s3 = False

    async def upload_file(self, file_data: BinaryIO, file_name: str, folder: str = "") -> str:
        """Uploads a file to S3 or saves locally, returning a reference path key."""
        file_key = os.path.join(folder, file_name).replace("\\", "/") if folder else file_name
        
        # Seek to start
        file_data.seek(0)
        
        if self.use_s3 and self.s3_client:
            try:
                # Read stream and upload
                self.s3_client.upload_fileobj(file_data, self.bucket_name, file_key)
                logger.info(f"Uploaded file {file_name} to S3 bucket {self.bucket_name}")
                return file_key
            except ClientError as e:
                logger.error(f"S3 upload failed: {e}. Falling back to local storage.")

        # Local storage fallback
        local_path = os.path.join(self.local_dir, file_key)
        os.makedirs(os.path.dirname(local_path), exist_ok=True)
        
        with open(local_path, "wb") as f:
            f.write(file_data.read())
            
        logger.info(f"Saved file {file_name} locally at {local_path}")
        return local_path

    async def download_file(self, file_key: str) -> bytes:
        """Downloads a file matching a reference path key from S3 or local directory."""
        if self.use_s3 and self.s3_client:
            try:
                from io import BytesIO
                out = BytesIO()
                self.s3_client.download_fileobj(self.bucket_name, file_key, out)
                return out.getvalue()
            except ClientError as e:
                logger.error(f"S3 download failed for key {file_key}: {e}")

        # Local fallback
        # If the file key is already an absolute path (local fallback key), use it directly
        if os.path.isabs(file_key) and os.path.exists(file_key):
            with open(file_key, "rb") as f:
                return f.read()
                
        local_path = os.path.join(self.local_dir, file_key)
        if os.path.exists(local_path):
            with open(local_path, "rb") as f:
                return f.read()
                
        raise FileNotFoundError(f"File key {file_key} could not be resolved in S3 or local storage.")

    async def delete_file(self, file_key: str) -> bool:
        """Deletes a file from S3 or local disk."""
        if self.use_s3 and self.s3_client:
            try:
                self.s3_client.delete_object(Bucket=self.bucket_name, Key=file_key)
                return True
            except ClientError as e:
                logger.error(f"S3 delete failed for key {file_key}: {e}")
                return False

        # Local fallback
        if os.path.isabs(file_key) and os.path.exists(file_key):
            os.remove(file_key)
            return True
            
        local_path = os.path.join(self.local_dir, file_key)
        if os.path.exists(local_path):
            os.remove(local_path)
            return True
            
        return False
