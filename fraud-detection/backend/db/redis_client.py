import redis
from config import settings
import logging

logger = logging.getLogger(__name__)

redis_client = None

if settings.REDIS_URL:
    try:
        redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
        # Test connection
        redis_client.ping()
        logger.info("Connected to Redis successfully")
    except Exception as e:
        logger.error(f"Failed to connect to Redis: {e}")
        redis_client = None
else:
    logger.warning("REDIS_URL not found in environment variables. Redis functionality will be disabled.")

def get_redis():
    return redis_client
