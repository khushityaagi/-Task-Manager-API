import json
from copy import deepcopy
from functools import wraps
from threading import RLock

from rest_framework.response import Response
from .errors import error_response


# Module-level in-memory store
idempotency_store = {}

lock = RLock()


def idempotent(func):

    @wraps(func)
    def wrapper(self, request, *args, **kwargs):

        key = request.headers.get("Idempotency-Key")

        # Normal request without an idempotency key
        if not key:
            return func(self, request, *args, **kwargs)

        body = json.dumps(request.data, sort_keys=True)
        path = request.path

        with lock:

            # Check whether the key already exists
            if key in idempotency_store:

                stored = idempotency_store[key]

                # Same key but different request
                if stored["body"] != body or stored["path"] != path:
                    return error_response(
                        "IDEMPOTENCY_CONFLICT",
                        "Idempotency key already used for a different request",
                        [],
                        422
                    )

                # Return the previously stored response
                return Response(
                    deepcopy(stored["response"]),
                    status=stored["status"]
                )

            # Execute the original API function
            response = func(self, request, *args, **kwargs)

            # Store only successful responses
            if 200 <= response.status_code < 300:

                idempotency_store[key] = {
                    "body": body,
                    "path": path,
                    "response": deepcopy(response.data),
                    "status": response.status_code
                }

            return response

    return wrapper
