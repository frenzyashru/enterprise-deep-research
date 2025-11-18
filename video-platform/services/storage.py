"""Storage service for managing video files."""

import os
import shutil
import logging
from typing import Optional
from pathlib import Path
import aiofiles

logger = logging.getLogger(__name__)


class StorageService:
    """
    Service for managing file storage operations.
    Handles upload, retrieval, and cleanup of video files.
    """

    def __init__(
        self,
        upload_dir: str = "./uploads",
        output_dir: str = "./outputs",
        thumbnail_dir: str = "./thumbnails",
        temp_dir: str = "./temp",
    ):
        self.upload_dir = upload_dir
        self.output_dir = output_dir
        self.thumbnail_dir = thumbnail_dir
        self.temp_dir = temp_dir

        # Create directories if they don't exist
        self._ensure_directories()

    def _ensure_directories(self):
        """Ensure all storage directories exist."""
        for directory in [
            self.upload_dir,
            self.output_dir,
            self.thumbnail_dir,
            self.temp_dir,
        ]:
            os.makedirs(directory, exist_ok=True)
            logger.info(f"Storage directory ready: {directory}")

    async def save_upload(
        self, file_content: bytes, filename: str, video_id: str
    ) -> str:
        """
        Save an uploaded video file.

        Args:
            file_content: File content bytes
            filename: Original filename
            video_id: Video identifier

        Returns:
            Path to saved file
        """
        # Create safe filename
        file_extension = Path(filename).suffix
        safe_filename = f"{video_id}{file_extension}"
        file_path = os.path.join(self.upload_dir, safe_filename)

        # Save file
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(file_content)

        logger.info(f"Saved uploaded file: {file_path}")
        return file_path

    async def get_file(self, file_path: str) -> Optional[bytes]:
        """
        Retrieve a file from storage.

        Args:
            file_path: Path to file

        Returns:
            File content bytes or None if not found
        """
        if not os.path.exists(file_path):
            logger.warning(f"File not found: {file_path}")
            return None

        async with aiofiles.open(file_path, 'rb') as f:
            content = await f.read()

        return content

    def delete_file(self, file_path: str) -> bool:
        """
        Delete a file from storage.

        Args:
            file_path: Path to file

        Returns:
            True if deleted successfully, False otherwise
        """
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Deleted file: {file_path}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error deleting file {file_path}: {str(e)}")
            return False

    def cleanup_job_files(
        self,
        source_path: Optional[str] = None,
        output_path: Optional[str] = None,
        thumbnail_path: Optional[str] = None,
    ) -> bool:
        """
        Clean up files associated with a job.

        Args:
            source_path: Path to source file
            output_path: Path to output file
            thumbnail_path: Path to thumbnail file

        Returns:
            True if all files deleted successfully
        """
        success = True

        for path in [source_path, output_path, thumbnail_path]:
            if path:
                if not self.delete_file(path):
                    success = False

        return success

    def get_file_size(self, file_path: str) -> Optional[int]:
        """
        Get file size in bytes.

        Args:
            file_path: Path to file

        Returns:
            File size in bytes or None if not found
        """
        if os.path.exists(file_path):
            return os.path.getsize(file_path)
        return None

    def get_storage_stats(self) -> dict:
        """
        Get storage statistics.

        Returns:
            Dictionary with storage statistics
        """
        stats = {}

        for name, directory in [
            ("uploads", self.upload_dir),
            ("outputs", self.output_dir),
            ("thumbnails", self.thumbnail_dir),
            ("temp", self.temp_dir),
        ]:
            if os.path.exists(directory):
                total_size = sum(
                    os.path.getsize(os.path.join(directory, f))
                    for f in os.listdir(directory)
                    if os.path.isfile(os.path.join(directory, f))
                )
                file_count = len([
                    f for f in os.listdir(directory)
                    if os.path.isfile(os.path.join(directory, f))
                ])

                stats[name] = {
                    "total_size_mb": round(total_size / (1024 * 1024), 2),
                    "file_count": file_count,
                    "path": directory,
                }

        return stats
