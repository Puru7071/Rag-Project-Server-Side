from fastapi import APIRouter , HTTPException
from pydantic import BaseModel
from database import supabase

router = APIRouter(
    tags=["users"]
)

@router.post("/create-user")
async def clerk_webhook(webhook_data: dict):
    try:
        event_type = webhook_data.get("type")
        if event_type != "user.created":
            return {"message": f"Ignored event type: {event_type}"}

        user_data = webhook_data.get("data", {})
        clerk_id = user_data.get("id")

        if not clerk_id:
            raise HTTPException(status_code=400, detail="No user ID in the webhook")

        result = supabase.table("users").insert({
            "clerk_id": clerk_id
        }).execute()

        return {
            "message": "User created successfully",
            "data": result.data[0]
        }
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(status_code=500, detail=f"Webhook processing failed: {error}")
