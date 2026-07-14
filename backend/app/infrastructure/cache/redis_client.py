import logging
import redis
from app.core.config import settings

logger = logging.getLogger(__name__)

class CacheManager:
    def __init__(self):
        self.use_redis = False
        self.redis_client = None
        self._in_memory_cache = {}

        try:
            self.redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True, socket_connect_timeout=2)
            self.redis_client.ping()
            self.use_redis = True
            logger.info("Successfully connected to Redis cache cluster.")
        except Exception as e:
            logger.warning(f"Could not connect to Redis: {e}. Falling back to in-memory caching engine.")
            self.use_redis = False

    def get(self, key: str) -> Optional[str]:
        if self.use_redis:
            try:
                return self.redis_client.get(key)
            except Exception as e:
                logger.error(f"Redis get error: {e}")
                return self._in_memory_cache.get(key)
        return self._in_memory_cache.get(key)

    def set(self, key: str, value: str, expire_seconds: Optional[int] = None) -> bool:
        if self.use_redis:
            try:
                if expire_seconds:
                    return bool(self.redis_client.setex(key, expire_seconds, value))
                return bool(self.redis_client.set(key, value))
            except Exception as e:
                logger.error(f"Redis set error: {e}")
                self._in_memory_cache[key] = value
                return True
        else:
            self._in_memory_cache[key] = value
            return True

    def delete(self, key: str) -> bool:
        if self.use_redis:
            try:
                return bool(self.redis_client.delete(key))
            except Exception as e:
                logger.error(f"Redis delete error: {e}")
                if key in self._in_memory_cache:
                    del self._in_memory_cache[key]
                    return True
                return False
        else:
            if key in self._in_memory_cache:
                del self._in_memory_cache[key]
                return True
            return False

    def is_blacklisted(self, token: str) -> bool:
        
        return self.get(f"blacklist:{token}") is not None

    def blacklist_token(self, token: str, expire_seconds: int = 3600) -> bool:
        
        return self.set(f"blacklist:{token}", "true", expire_seconds)

cache_manager = CacheManager()