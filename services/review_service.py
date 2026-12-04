from database.supabase_client import sb

SEL = "*, reviewer:profiles!reviews_reviewer_id_fkey(full_name)"


def completed_without_review(uid: str) -> list:
    """Request COMPLETED milik user ini yang belum diberi review."""
    reqs = sb().table("requests").select("id, items(title), owner_id") \
        .eq("requester_id", uid).eq("status", "COMPLETED").execute().data
    reviewed_ids = {r["request_id"] for r in
                    sb().table("reviews").select("request_id").eq("reviewer_id", uid).execute().data}
    return [r for r in reqs if r["id"] not in reviewed_ids]


def submit(uid: str, request_id: str, reviewee_id: str, rating: int, comment: str):
    sb().table("reviews").insert({
        "request_id": request_id, "reviewer_id": uid, "reviewee_id": reviewee_id,
        "rating": rating, "comment": comment.strip() or None}).execute()


def for_user(user_id: str) -> list:
    return sb().table("reviews").select(SEL).eq("reviewee_id", user_id) \
        .order("created_at", desc=True).execute().data


def average_rating(user_id: str):
    rows = sb().table("reviews").select("rating").eq("reviewee_id", user_id).execute().data
    if not rows:
        return None
    return round(sum(r["rating"] for r in rows) / len(rows), 1)