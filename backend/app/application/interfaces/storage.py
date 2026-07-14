from abc import ABC, abstractmethod
from typing import BinaryIO

class IStorageService(ABC):
    @abstractmethod
    async def upload_file(self, file_data: BinaryIO, file_name: str, folder: str = "") -> str:
        
        pass

    @abstractmethod
    async def download_file(self, file_key: str) -> bytes:
        
        pass

    @abstractmethod
    async def delete_file(self, file_key: str) -> bool:
        
        pass