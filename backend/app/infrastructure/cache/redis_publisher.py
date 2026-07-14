import json
import logging
from typing import Optional
from app.core.config import settings
from app.infrastructure.cache.redis_client import cache_manager

logger = logging.getLogger(__name__)

async def publish_notification(user_id: Optional[str], event: str, data: dict) -> bool:
    
    payload = {
        "user_id": user_id,
        "event": event,
        "data": data
    }
    
    serialized = json.dumps(payload)
    
    if cache_manager.use_redis and cache_manager.redis_client:
        try:
            import asyncio
            loop = asyncio.get_running_loop()
            await loop.run_in_executor(
                None, 
                cache_manager.redis_client.publish, 
                settings.REDIS_PUB_SUB_CHANNEL, 
                serialized
            )
            logger.info(f"Published event '{event}' to channel '{settings.REDIS_PUB_SUB_CHANNEL}' for User: {user_id}")
            return True
        except Exception as e:
            logger.error(f"Error publishing notification packet to Redis: {e}")
            return False
            
    logger.warning(f"Redis is inactive. Did not publish event '{event}' (in-memory mode log): {payload}")
    return False