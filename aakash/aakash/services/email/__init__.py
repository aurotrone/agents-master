from aakash.services.email import gmail, outlook
from aakash.services.email.gmail_client import GmailAPIError
from aakash.services.email.inbox import (
    EmailMatchResult,
    download_attachment,
    judge_email,
    list_folder_messages,
    match_email,
    match_emails,
)
from aakash.services.email.outlook import OutlookAPIError
from aakash.services.email.types import EmailAttachment, EmailMessage

__all__ = [
    "EmailAttachment",
    "EmailMatchResult",
    "EmailMessage",
    "GmailAPIError",
    "OutlookAPIError",
    "download_attachment",
    "gmail",
    "judge_email",
    "list_folder_messages",
    "match_email",
    "match_emails",
    "outlook",
]
