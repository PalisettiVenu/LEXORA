
from collections import deque
from threading import Lock
from time import monotonic
from math import ceil


class RateLimiter:

    def __init__(self, limits, window_seconds=60):

        self.limits = limits
        self.window_seconds = window_seconds

        self.requests = {
            endpoint: deque()
            for endpoint in limits
        }

        self.lock = Lock()

    def check(self, endpoint):

        if endpoint not in self.limits:
            return True, 0

        with self.lock:

            now = monotonic()
            history = self.requests[endpoint]

            # Remove expired request records
            while (
                history
                and now - history[0] >= self.window_seconds
            ):
                history.popleft()

            # Reject requests exceeding the limit
            if len(history) >= self.limits[endpoint]:

                retry_after = max(
                    1,
                    ceil(
                        self.window_seconds
                        - (now - history[0])
                    )
                )

                return False, retry_after

            # Record the accepted request
            history.append(now)

            return True, 0
