def user_records_key(user_id: str):
    return f"user:{user_id}:records"

def dashboard_key(user_id: str):
    return f"dashboard:{user_id}"