from datetime import datetime

from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
import httplib2
from google_auth_httplib2 import AuthorizedHttp

from ..config import SCOPES


def gmail_service():
    creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    http = AuthorizedHttp(creds, http=httplib2.Http())
    return build("gmail", "v1", http=http, cache_discovery=False)


def gmail_query_since(iso_utc: str) -> str:
    ts = int(datetime.fromisoformat(iso_utc).timestamp())
    return f"after:{ts} in:inbox -category:{{social promotions}}"


def _fetch_message_headers(service, message_id):
    message = (
        service.users()
        .messages()
        .get(
            userId="me",
            id=message_id,
            format="metadata",
            metadataHeaders=["From", "Subject", "Date"],
        )
        .execute()
    )
    
    headers = {h["name"]: h["value"] for h in message.get("payload", {}).get("headers", [])}
    return {
        "from": headers.get("From", ""),
        "subject": headers.get("Subject", "(no subject)"),
        "date": headers.get("Date", ""),
    }


def gmail_headers_since(iso_utc: str, maxn: int = 500):
    service = gmail_service()
    query = gmail_query_since(iso_utc)
    results = []
    
    request = (
        service.users()
        .messages()
        .list(userId="me", q=query, includeSpamTrash=False, maxResults=100)
        .execute()
    )

    while True:
        message_ids = request.get("messages", [])
        if not message_ids:
            break
            
        for message in message_ids:
            if len(results) >= maxn:
                return results
                
            header_data = _fetch_message_headers(service, message["id"])
            results.append(header_data)
        
        next_page_token = request.get("nextPageToken")
        if not next_page_token:
            break
            
        request = (
            service.users()
            .messages()
            .list(userId="me", q=query, pageToken=next_page_token)
            .execute()
        )
    
    return results


__all__ = ["gmail_headers_since"]


