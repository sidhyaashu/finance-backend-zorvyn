"""
Application-wide constants.

Centralising literals here prevents magic strings from scattering across
the codebase and makes future changes a single-file edit.
"""

# ---------------------------------------------------------------------------
# Role identifiers  (must match the values stored in User.role)
# ---------------------------------------------------------------------------
ROLE_VIEWER = "viewer"
ROLE_ANALYST = "analyst"
ROLE_ADMIN = "admin"

VALID_ROLES = {ROLE_VIEWER, ROLE_ANALYST, ROLE_ADMIN}

# ---------------------------------------------------------------------------
# Record types  (must match the values stored in Record.type)
# ---------------------------------------------------------------------------
RECORD_TYPE_INCOME = "income"
RECORD_TYPE_EXPENSE = "expense"

VALID_RECORD_TYPES = {RECORD_TYPE_INCOME, RECORD_TYPE_EXPENSE}

# ---------------------------------------------------------------------------
# Pagination defaults
# ---------------------------------------------------------------------------
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100

# ---------------------------------------------------------------------------
# Cache TTLs (seconds)
# ---------------------------------------------------------------------------
DASHBOARD_CACHE_TTL = 120   # 2 minutes

# ---------------------------------------------------------------------------
# Rate limiting
# ---------------------------------------------------------------------------
RATE_LIMIT_REQUESTS = 100   # requests allowed per window
RATE_LIMIT_WINDOW = 60      # window size in seconds
