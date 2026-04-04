def paginate(skip: int, limit: int, page: int | None = None):
    """Convert page/page_size to skip/limit or pass-through.
    
    Usage:
        GET /records/?page=2&page_size=10
    Maps to skip=10, limit=10.
    """
    if page is not None and page > 0:
        skip = (page - 1) * limit
    return skip, limit
