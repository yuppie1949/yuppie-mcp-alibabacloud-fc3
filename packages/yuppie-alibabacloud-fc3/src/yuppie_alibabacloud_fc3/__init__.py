"""阿里云 FC 3.0 OpenAPI 客户端库"""

from .client import AliyunFC3Client
from .config import DEFAULT_QUALIFIER, FC3Config

__version__ = "0.1.0"

__all__ = ["AliyunFC3Client", "DEFAULT_QUALIFIER", "FC3Config", "__version__"]
