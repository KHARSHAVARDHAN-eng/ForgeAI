import time
import logging
from typing import Callable, Any, Optional

logger = logging.getLogger(__name__)

class RetryEngine:
    def __init__(
        self,
        max_retries: int = 3,
        initial_backoff: float = 1.0,
        backoff_factor: float = 2.0
    ):
        self.max_retries = max_retries
        self.initial_backoff = initial_backoff
        self.backoff_factor = backoff_factor

    def execute_with_retry(
        self,
        func: Callable[[], Any],
        fallback_func: Optional[Callable[[], Any]] = None,
        alternative_model_hook: Optional[Callable[[], Any]] = None
    ) -> Any:
        backoff = self.initial_backoff
        last_exception: Optional[Exception] = None
        
        for attempt in range(self.max_retries + 1):
            try:
                if attempt > 0 and alternative_model_hook is not None:
                    alternative_model_hook()
                return func()
            except Exception as e:
                last_exception = e
                logger.warning(
                    "RetryEngine: Attempt %d failed. Error: %s",
                    attempt + 1,
                    str(e)
                )
                if attempt < self.max_retries:
                    sleep_time = backoff * (self.backoff_factor ** (attempt))
                    logger.info("RetryEngine: Backing off for %.2f seconds...", sleep_time)
                    time.sleep(sleep_time)
                
        if fallback_func is not None:
            logger.info("RetryEngine: Executing fallback logic...")
            try:
                return fallback_func()
            except Exception as fe:
                logger.error("RetryEngine: Fallback execution also failed: %s", str(fe))
                raise fe
                
        if last_exception is not None:
            raise last_exception
        raise Exception("RetryEngine: Unexpected failure state with no exception recorded")
