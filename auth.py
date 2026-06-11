import os
from fastapi import HTTPException, Request
from dotenv import load_dotenv
from clerk_backend_api import Clerk, AuthenticateRequestOptions

load_dotenv()

clerk_client = Clerk(bearer_auth=os.getenv("CLERK_SECRET_KEY"))
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")

async def get_current_user(request: Request) -> str:
    try:
        request_state = clerk_client.authenticate_request(
            request,
            AuthenticateRequestOptions(authorized_parties=ALLOWED_ORIGINS),
        )

        if not request_state.is_signed_in:
            raise HTTPException(status_code=401, detail="Not authenticated")

        clerk_id = request_state.payload.get("sub") if request_state.payload else None
        if not clerk_id:
            raise HTTPException(status_code=401, detail="Invalid token")

        return clerk_id
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(status_code=401, detail=f"Authentication failed: {error}")
