import httpx
import json
import logging
from ..core.config import settings

logger = logging.getLogger(__name__)


async def send_push_notification(
    fcm_token: str,
    title: str,
    body: str,
    data: dict = {},
) -> bool:
    """
    Send a push notification via Firebase Cloud Messaging HTTP v1 API.
    Returns True on success, False on failure.
    """
    if not settings.FCM_PROJECT_ID or not settings.GOOGLE_APPLICATION_CREDENTIALS:
        logger.warning(
            "FCM not configured. Set FCM_PROJECT_ID and GOOGLE_APPLICATION_CREDENTIALS in .env"
        )
        return False

    try:
        access_token = await _get_access_token()
        url = f"https://fcm.googleapis.com/v1/projects/{settings.FCM_PROJECT_ID}/messages:send"
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        }
        payload = {
            "message": {
                "token": fcm_token,
                "notification": {"title": title, "body": body},
                "data": {k: str(v) for k, v in data.items()},
                "android": {
                    "notification": {
                        "channel_id": "roadbuddy_channel",
                        "priority": "HIGH",
                    }
                },
            }
        }
        async with httpx.AsyncClient() as client:
            response = await client.post(url, headers=headers, json=payload, timeout=10)
            if response.status_code == 200:
                return True
            else:
                logger.error(f"FCM error {response.status_code}: {response.text}")
                return False
    except Exception as e:
        logger.error(f"FCM send failed: {e}")
        return False


async def _get_access_token() -> str:
    """Get OAuth2 access token from service account credentials."""
    import google.auth
    import google.auth.transport.requests
    from google.oauth2 import service_account

    credentials = service_account.Credentials.from_service_account_file(
        settings.GOOGLE_APPLICATION_CREDENTIALS,
        scopes=["https://www.googleapis.com/auth/firebase.messaging"],
    )
    request = google.auth.transport.requests.Request()
    credentials.refresh(request)
    return credentials.token
