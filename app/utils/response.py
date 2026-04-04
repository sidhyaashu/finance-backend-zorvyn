"""
response.py — Standardised HTTP response helpers.

All list/paginated endpoints already return the same shape manually.
These helpers let services and endpoints produce that shape consistently
without repeating the dict literal everywhere.
"""

from typing import Any


def paginated_response(
    items: list[Any],
    total: int,
    page: int,
    page_size: int,
) -> dict:
    """Return the standard paginated envelope used by all list endpoints.

    Shape:
        {
            "total": <int>,
            "page": <int>,
            "page_size": <int>,
            "items": [...]
        }
    """
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": items,
    }


def success_response(message: str, data: Any = None) -> dict:
    """Return a simple success envelope for non-list responses.

    Shape:
        { "message": "...", "data": ... }   # data omitted if None
    """
    resp: dict = {"message": message}
    if data is not None:
        resp["data"] = data
    return resp
