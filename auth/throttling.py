import time

from fastapi import HTTPException
from starlette import status

GLOBAL_RATE_LIMIT = 3
GLOBAL_TIME_WINDOW_SECONDS = 60

user_requests = {}


def apply_rate_limit(user_id : str)->bool:
    current_time = time.time()
    rate_limit = GLOBAL_RATE_LIMIT
    time_window = GLOBAL_TIME_WINDOW_SECONDS

    if user_id not in user_requests:
        user_requests[user_id] = []

    user_requests[user_id] = [
        t for t  in user_requests[user_id] if t > current_time - time_window
    ]

    if len(user_requests[user_id]) >= rate_limit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many requests.Try again later."
        )
    user_requests[user_id].append(current_time)
    return True
