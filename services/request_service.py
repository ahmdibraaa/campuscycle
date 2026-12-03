from database.supabase_client import sb

SEL = ("*, items(title,image_path), requester:profiles!requests_requester_id_fkey(full_name), "
       "owner:profiles!requests_owner_id_fkey(full_name)")


def create(uid, item_id, rtype, start=None, due=None, message=""):
    sb().table("requests").insert({
        "item_id": item_id, "requester_id": uid, "owner_id": uid,  # owner/requester ditimpa trigger DB
        "request_type": rtype, "message": message.strip() or None,
        "start_date": start.isoformat() if start else None,
        "due_date": due.isoformat() if due else None}).execute()


def incoming(uid):
    return sb().table("requests").select(SEL).eq("owner_id", uid).order("created_at", desc=True).execute().data


def outgoing(uid):
    return sb().table("requests").select(SEL).eq("requester_id", uid).order("created_at", desc=True).execute().data


def respond(request_id, accept: bool):
    sb().rpc("respond_request", {"p_request": request_id, "p_accept": accept}).execute()


def cancel(request_id):
    sb().rpc("cancel_request", {"p_request": request_id}).execute()
