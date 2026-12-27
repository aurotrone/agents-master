from collections.abc import AsyncIterator, Awaitable, Callable, Mapping
from typing import Any

import structlog
from fastapi import Depends
from starlette.requests import HTTPConnection

from aakash.forge import app
from aakash.forge.sdk.services.request_principal import (
    get_request_principal,
    pending_route_action,
    pending_stream_authorization,
)
from aakash.forge.sdk.services.request_reads import RequestReads, request_reads

LOG = structlog.get_logger()

EMBER_READ_ACTION = "workflow_copilot.read"
EMBER_MANAGE_ACTION = "workflow_copilot.manage"
EMBER_UPDATE_ACTION = "workflow_copilot.update"
EMBER_SUGGEST_ACTION = "workflow_copilot.suggest"

ROUTE_ACTIONS: Mapping[str, str] = {
    "aakash.forge.api_app.get_openapi_document": "api_schema.read",
    "aakash.forge.sdk.routes.agent_protocol.apply_run_tags": "workflow_run.update",
    "aakash.forge.sdk.routes.agent_protocol.apply_workflow_tags": "workflow.update",
    "aakash.forge.sdk.routes.agent_protocol.batch_get_run_tags": "workflow_run.read",
    "aakash.forge.sdk.routes.agent_protocol.batch_get_run_tags_post": "workflow_run.execute",
    "aakash.forge.sdk.routes.agent_protocol.batch_get_workflow_tags": "tag.read",
    "aakash.forge.sdk.routes.agent_protocol.batch_get_workflow_tags_post": "tag.execute",
    "aakash.forge.sdk.routes.agent_protocol.bulk_cancel_runs": "workflow_run.cancel",
    "aakash.forge.sdk.routes.agent_protocol.cancel_persistent_browser_session_workflow_run": "workflow_run.cancel",
    "aakash.forge.sdk.routes.agent_protocol.cancel_run": "workflow_run.cancel",
    "aakash.forge.sdk.routes.agent_protocol.cancel_task": "task.cancel",
    "aakash.forge.sdk.routes.agent_protocol.cancel_workflow_run": "workflow.cancel",
    "aakash.forge.sdk.routes.agent_protocol.continue_workflow_run": "workflow.continue",
    "aakash.forge.sdk.routes.agent_protocol.convert_curl_to_http": "utility.convert",
    "aakash.forge.sdk.routes.agent_protocol.create_folder": "workflow_folder.create",
    "aakash.forge.sdk.routes.agent_protocol.create_tag_value": "tag.create",
    "aakash.forge.sdk.routes.agent_protocol.create_workflow": "workflow.create",
    "aakash.forge.sdk.routes.agent_protocol.create_workflow_from_prompt": "workflow.create",
    "aakash.forge.sdk.routes.agent_protocol.create_workflow_legacy": "workflow.create",
    "aakash.forge.sdk.routes.agent_protocol.delete_file": "file.delete",
    "aakash.forge.sdk.routes.agent_protocol.delete_folder": "workflow_folder.delete",
    "aakash.forge.sdk.routes.agent_protocol.delete_run_tag": "workflow_run.delete",
    "aakash.forge.sdk.routes.agent_protocol.delete_tag_key": "tag.delete",
    "aakash.forge.sdk.routes.agent_protocol.delete_tag_value": "tag.delete",
    "aakash.forge.sdk.routes.agent_protocol.delete_workflow": "workflow.delete",
    "aakash.forge.sdk.routes.agent_protocol.delete_workflow_tag": "workflow.delete",
    "aakash.forge.sdk.routes.agent_protocol.generate_task": "workflow.execute",
    "aakash.forge.sdk.routes.agent_protocol.get_actions": "task.list",
    "aakash.forge.sdk.routes.agent_protocol.get_agent_step_tools": "workflow.read",
    "aakash.forge.sdk.routes.agent_protocol.get_api_keys": "api_key.list",
    "aakash.forge.sdk.routes.agent_protocol.get_artifact": "artifact.read",
    "aakash.forge.sdk.routes.agent_protocol.get_artifact_content": "artifact.read",
    "aakash.forge.sdk.routes.agent_protocol.get_artifact_signed_url": "artifact.read",
    "aakash.forge.sdk.routes.agent_protocol.get_artifacts": "artifact.list",
    "aakash.forge.sdk.routes.agent_protocol.get_browser_types": "browser_type.list",
    "aakash.forge.sdk.routes.agent_protocol.get_current_organization": "organization.settings.read",
    "aakash.forge.sdk.routes.agent_protocol.get_file_signed_url": "workflow.read",
    "aakash.forge.sdk.routes.agent_protocol.get_folder": "workflow_folder.read",
    "aakash.forge.sdk.routes.agent_protocol.get_folders": "workflow_folder.list",
    "aakash.forge.sdk.routes.agent_protocol.get_organizations": "organization.settings.read",
    "aakash.forge.sdk.routes.agent_protocol.get_run": "workflow_run.read",
    "aakash.forge.sdk.routes.agent_protocol.get_run_artifacts": "workflow_run.list",
    "aakash.forge.sdk.routes.agent_protocol.get_run_tag_history": "workflow_run.read",
    "aakash.forge.sdk.routes.agent_protocol.get_run_tag_suggestions": "workflow_run.list",
    "aakash.forge.sdk.routes.agent_protocol.get_run_tags": "workflow_run.list",
    "aakash.forge.sdk.routes.agent_protocol.get_run_timeline": "workflow_run.read",
    "aakash.forge.sdk.routes.agent_protocol.get_runs": "workflow_run.list",
    "aakash.forge.sdk.routes.agent_protocol.get_runs_v2": "workflow_run.read",
    "aakash.forge.sdk.routes.agent_protocol.get_step_artifacts": "task.list",
    "aakash.forge.sdk.routes.agent_protocol.get_steps": "task.list",
    "aakash.forge.sdk.routes.agent_protocol.get_task_v1": "task.read",
    "aakash.forge.sdk.routes.agent_protocol.get_task_v2": "task.read",
    "aakash.forge.sdk.routes.agent_protocol.export_tasks": "task.list",
    "aakash.forge.sdk.routes.agent_protocol.get_tasks": "task.list",
    "aakash.forge.sdk.routes.agent_protocol.get_version": "version.read",
    "aakash.forge.sdk.routes.agent_protocol.get_workflow": "workflow.read",
    "aakash.forge.sdk.routes.agent_protocol.get_workflow_and_run_from_workflow_run_id": "workflow_run.read",
    "aakash.forge.sdk.routes.agent_protocol.get_workflow_run": "workflow_run.read",
    "aakash.forge.sdk.routes.agent_protocol.get_workflow_run_timeline": "workflow_run.read",
    "aakash.forge.sdk.routes.agent_protocol.get_workflow_run_with_workflow_id": "workflow_run.read",
    "aakash.forge.sdk.routes.agent_protocol.get_workflow_runs": "workflow.list",
    "aakash.forge.sdk.routes.agent_protocol.get_workflow_runs_by_id": "workflow.read",
    "aakash.forge.sdk.routes.agent_protocol.get_workflow_runs_by_id_legacy": "workflow.read",
    "aakash.forge.sdk.routes.agent_protocol.get_workflow_tag_history": "workflow.read",
    "aakash.forge.sdk.routes.agent_protocol.get_workflow_tags": "workflow.list",
    "aakash.forge.sdk.routes.agent_protocol.get_workflow_templates": "workflow.list",
    "aakash.forge.sdk.routes.agent_protocol.get_workflow_versions": "workflow.list",
    "aakash.forge.sdk.routes.agent_protocol.get_workflows": "workflow.list",
    "aakash.forge.sdk.routes.agent_protocol.heartbeat": "health.read",
    "aakash.forge.sdk.routes.agent_protocol.import_workflow_from_pdf": "workflow.create",
    "aakash.forge.sdk.routes.agent_protocol.list_tag_keys": "tag.list",
    "aakash.forge.sdk.routes.agent_protocol.list_tag_values": "tag.list",
    "aakash.forge.sdk.routes.agent_protocol.models": "model.read",
    "aakash.forge.sdk.routes.agent_protocol.rename_tag_value": "tag.update",
    "aakash.forge.sdk.routes.agent_protocol.reset_workflow_browser_profile": "workflow.execute",
    "aakash.forge.sdk.routes.agent_protocol.retry_run_webhook": "workflow_run.retry",
    "aakash.forge.sdk.routes.agent_protocol.retry_webhook": "task.retry",
    "aakash.forge.sdk.routes.agent_protocol.retry_workflow_run": "workflow.retry",
    "aakash.forge.sdk.routes.agent_protocol.run_block": "workflow.run",
    "aakash.forge.sdk.routes.agent_protocol.run_task": "task.run",
    "aakash.forge.sdk.routes.agent_protocol.run_task_v1": "task.run",
    "aakash.forge.sdk.routes.agent_protocol.run_task_v2": "task.run",
    "aakash.forge.sdk.routes.agent_protocol.run_workflow": "workflow.run",
    "aakash.forge.sdk.routes.agent_protocol.run_workflow_legacy": "workflow.run",
    "aakash.forge.sdk.routes.agent_protocol.set_workflow_template_status": "workflow.update",
    "aakash.forge.sdk.routes.agent_protocol.suggest": "workflow.execute",
    "aakash.forge.sdk.routes.agent_protocol.update_folder": "workflow_folder.update",
    "aakash.forge.sdk.routes.agent_protocol.update_organization": "organization.settings.update",
    "aakash.forge.sdk.routes.agent_protocol.update_tag_key": "tag.update",
    "aakash.forge.sdk.routes.agent_protocol.update_tag_value": "tag.update",
    "aakash.forge.sdk.routes.agent_protocol.update_workflow": "workflow.update",
    "aakash.forge.sdk.routes.agent_protocol.update_workflow_folder": "workflow.update",
    "aakash.forge.sdk.routes.agent_protocol.update_workflow_legacy": "workflow.update",
    "aakash.forge.sdk.routes.agent_protocol.upload_file": "file.create",
    "aakash.forge.sdk.routes.agent_protocol.validate_saved_workflow": "workflow.read",
    "aakash.forge.sdk.routes.agent_protocol.validate_saved_workflow_trailing_slash": "workflow.read",
    "aakash.forge.sdk.routes.agent_protocol.validate_workflow": "workflow.read",
    "aakash.forge.sdk.routes.agent_protocol.validate_workflow_trailing_slash": "workflow.read",
    "aakash.forge.sdk.routes.browser_profiles.create_browser_profile": "browser_profile.create",
    "aakash.forge.sdk.routes.browser_profiles.delete_browser_profile": "browser_profile.delete",
    "aakash.forge.sdk.routes.browser_profiles.get_browser_profile": "browser_profile.read",
    "aakash.forge.sdk.routes.browser_profiles.get_browser_profile_usage": "browser_profile.read",
    "aakash.forge.sdk.routes.browser_profiles.list_browser_profiles": "browser_profile.list",
    "aakash.forge.sdk.routes.browser_profiles.update_browser_profile": "browser_profile.update",
    "aakash.forge.sdk.routes.browser_sessions.close_browser_session": "browser_session.execute",
    "aakash.forge.sdk.routes.browser_sessions.create_browser_session": "browser_session.create",
    "aakash.forge.sdk.routes.browser_sessions.create_browser_session_action_logs": "browser_session.create",
    "aakash.forge.sdk.routes.browser_sessions.create_browser_session_embed_token": "browser_session.connect",
    "aakash.forge.sdk.routes.browser_sessions.exchange_browser_session_embed_token": "browser_session.connect",
    "aakash.forge.sdk.routes.browser_sessions.extend_browser_session": "browser_session.execute",
    "aakash.forge.sdk.routes.browser_sessions.get_browser_session": "browser_session.read",
    "aakash.forge.sdk.routes.browser_sessions.get_browser_session_metadata": "browser_session.read",
    "aakash.forge.sdk.routes.browser_sessions.get_browser_session_action_logs": "browser_session.list",
    "aakash.forge.sdk.routes.browser_sessions.get_browser_sessions": "browser_session.list",
    "aakash.forge.sdk.routes.browser_sessions.get_browser_sessions_all": "browser_session.read",
    "aakash.forge.sdk.routes.browser_sessions.get_embed_settings": "organization.settings.read",
    "aakash.forge.sdk.routes.browser_sessions.get_workflow_runs_for_browser_session": "browser_session.read",
    "aakash.forge.sdk.routes.browser_sessions.register_external_browser_session": "browser_session.create",
    "aakash.forge.sdk.routes.browser_sessions.update_browser_session": "browser_session.update",
    "aakash.forge.sdk.routes.browser_sessions.update_embed_settings": "organization.settings.update",
    "aakash.forge.sdk.routes.credentials.cancel_credential_test": "credential.cancel",
    "aakash.forge.sdk.routes.credentials.clear_org_auth_credential": "vault_provider.delete",
    "aakash.forge.sdk.routes.credentials.create_credential": "credential.create",
    "aakash.forge.sdk.routes.credentials.create_credential_folder": "credential_folder.create",
    "aakash.forge.sdk.routes.credentials.delete_credential": "credential.delete",
    "aakash.forge.sdk.routes.credentials.delete_temporary_credential": "credential.temporary.delete",
    "aakash.forge.sdk.routes.credentials.delete_credential_folder": "credential_folder.delete",
    "aakash.forge.sdk.routes.credentials.get_azure_client_secret_credential": "vault_provider.read",
    "aakash.forge.sdk.routes.credentials.get_bitwarden_credential": "vault_provider.status",
    "aakash.forge.sdk.routes.credentials.get_credential": "credential.read",
    "aakash.forge.sdk.routes.credentials.get_credential_folder": "credential_folder.read",
    "aakash.forge.sdk.routes.credentials.get_credential_folders": "credential_folder.list",
    "aakash.forge.sdk.routes.credentials.get_credential_totp_code": "credential.use",
    "aakash.forge.sdk.routes.credentials.get_credentials": "credential.list",
    "aakash.forge.sdk.routes.credentials.get_custom_credential_service_config": "vault_provider.read",
    "aakash.forge.sdk.routes.credentials.get_custom_credential_service_status": "vault_provider.status",
    "aakash.forge.sdk.routes.credentials.get_onepassword_token": "vault_provider.read",
    "aakash.forge.sdk.routes.credentials.get_onepassword_token_status": "vault_provider.status",
    "aakash.forge.sdk.routes.credentials.get_test_credential_status": "credential.list",
    "aakash.forge.sdk.routes.credentials.get_totp_codes": "credential.list",
    "aakash.forge.sdk.routes.credentials.import_onepassword_credentials": "credential.create",
    "aakash.forge.sdk.routes.credentials.list_bitwarden_items": "vault_provider.list",
    "aakash.forge.sdk.routes.credentials.list_onepassword_items": "vault_provider.list",
    "aakash.forge.sdk.routes.credentials.refresh_onepassword_credentials": "credential.update",
    "aakash.forge.sdk.routes.credentials.rename_credential": "credential.update",
    "aakash.forge.sdk.routes.credentials.send_totp_code": "credential.send",
    "aakash.forge.sdk.routes.credentials.test_credential": "credential.test",
    "aakash.forge.sdk.routes.credentials.test_custom_credential_service_connection": "credential.test",
    "aakash.forge.sdk.routes.credentials.test_login": "credential.test",
    "aakash.forge.sdk.routes.credentials.update_azure_client_secret_credential": "vault_provider.update",
    "aakash.forge.sdk.routes.credentials.update_bitwarden_credential": "vault_provider.update",
    "aakash.forge.sdk.routes.credentials.update_credential": "credential.update",
    "aakash.forge.sdk.routes.credentials.update_credential_folder": "credential_folder.update",
    "aakash.forge.sdk.routes.credentials.update_credential_folder_assignment": "credential.move",
    "aakash.forge.sdk.routes.credentials.update_custom_credential_service_config": "vault_provider.update",
    "aakash.forge.sdk.routes.credentials.update_onepassword_token": "vault_provider.update",
    "aakash.forge.sdk.routes.custom_llms.create_custom_llm": "custom_model.create",
    "aakash.forge.sdk.routes.custom_llms.delete_custom_llm": "custom_model.delete",
    "aakash.forge.sdk.routes.custom_llms.list_custom_llms": "custom_model.list",
    "aakash.forge.sdk.routes.custom_llms.update_custom_llm": "custom_model.update",
    "aakash.forge.sdk.routes.debug_sessions.get_block_outputs_for_debug_session": "debug_session.read",
    "aakash.forge.sdk.routes.debug_sessions.get_debug_session_runs": "debug_session.list",
    "aakash.forge.sdk.routes.debug_sessions.get_debug_session_viewer_state": "debug_session.read",
    "aakash.forge.sdk.routes.debug_sessions.get_login_block_compatibility": "debug_session.read",
    "aakash.forge.sdk.routes.debug_sessions.get_or_create_debug_session_by_user_and_workflow_permanent_id": "debug_session.execute",
    "aakash.forge.sdk.routes.debug_sessions.new_debug_session": "debug_session.execute",
    "aakash.forge.sdk.routes.debug_sessions.prewarm_debug_session": "debug_session.execute",
    "aakash.forge.sdk.routes.email_forwarding.create_email_config": "email_forwarding_config.create",
    "aakash.forge.sdk.routes.email_forwarding.create_forwarding_address": "email_forwarding.create",
    "aakash.forge.sdk.routes.email_forwarding.delete_email_config": "email_forwarding_config.delete",
    "aakash.forge.sdk.routes.email_forwarding.disable_forwarding_address": "email_forwarding.update",
    "aakash.forge.sdk.routes.email_forwarding.enable_forwarding_address": "email_forwarding.update",
    "aakash.forge.sdk.routes.email_forwarding.list_email_configs": "email_forwarding_config.list",
    "aakash.forge.sdk.routes.email_forwarding.list_forwarded_emails": "email_forwarding.read",
    "aakash.forge.sdk.routes.email_forwarding.list_forwarding_addresses": "email_forwarding.list",
    "aakash.forge.sdk.routes.email_forwarding.receive_inbound_email": "email.webhook",
    "aakash.forge.sdk.routes.email_forwarding.revoke_forwarding_address": "email_forwarding.delete",
    "aakash.forge.sdk.routes.email_forwarding.rotate_email_config_secret": "email_forwarding_config.rotate_secret",
    "aakash.forge.sdk.routes.email_forwarding.rotate_forwarding_address": "email_forwarding.update",
    "aakash.forge.sdk.routes.feedback.get_run_feedback": "feedback.read",
    "aakash.forge.sdk.routes.feedback.submit_agent_feedback": "feedback.create",
    "aakash.forge.sdk.routes.feedback.submit_run_feedback": "feedback.create",
    "aakash.forge.sdk.routes.google_drive.get_item": "google_drive.list",
    "aakash.forge.sdk.routes.google_drive.list_files": "google_drive.list",
    "aakash.forge.sdk.routes.google_drive.mint_drive_picker_token": "google_oauth.picker_token",
    "aakash.forge.sdk.routes.google_gmail.list_gmail_labels": "google_gmail.list",
    "aakash.forge.sdk.routes.google_oauth.delete_google_oauth_client_config": "google_oauth.delete",
    "aakash.forge.sdk.routes.google_oauth.delete_google_oauth_credential": "google_oauth.delete",
    "aakash.forge.sdk.routes.google_oauth.get_google_oauth_client_config": "google_oauth.read",
    "aakash.forge.sdk.routes.google_oauth.google_oauth_authorize": "google_oauth.authorize",
    "aakash.forge.sdk.routes.google_oauth.google_oauth_callback": "google_oauth.callback",
    "aakash.forge.sdk.routes.google_oauth.list_google_oauth_credentials": "google_oauth.list",
    "aakash.forge.sdk.routes.google_oauth.google_oauth_client_config_impact": "google_oauth.read",
    "aakash.forge.sdk.routes.google_oauth.rename_google_oauth_credential": "google_oauth.update",
    "aakash.forge.sdk.routes.google_oauth.make_google_oauth_credential_personal": "google_oauth.make_personal",
    "aakash.forge.sdk.routes.google_oauth.share_google_oauth_credential": "google_oauth.share",
    "aakash.forge.sdk.routes.google_oauth.update_google_oauth_client_config": "google_oauth.update",
    "aakash.forge.sdk.routes.google_sheets.create_sheet_tab": "google_sheet.create",
    "aakash.forge.sdk.routes.google_sheets.create_spreadsheet": "google_sheet.create",
    "aakash.forge.sdk.routes.google_sheets.get_spreadsheet": "google_sheet.read",
    "aakash.forge.sdk.routes.google_sheets.get_spreadsheet_dimensions": "google_sheet.read",
    "aakash.forge.sdk.routes.google_sheets.get_spreadsheet_headers": "google_sheet.read",
    "aakash.forge.sdk.routes.google_sheets.get_spreadsheet_tabs": "google_sheet.list",
    "aakash.forge.sdk.routes.google_sheets.list_spreadsheets": "google_sheet.list",
    "aakash.forge.sdk.routes.integrations.list_integration_accounts": "integration.list",
    "aakash.forge.sdk.routes.integrations.list_integrations": "integration.list",
    "aakash.forge.sdk.routes.internal_auth.auth_status": "auth_session.read",
    "aakash.forge.sdk.routes.internal_llms.llm_status": "model.read",
    "aakash.forge.sdk.routes.microsoft_oauth.delete_microsoft_oauth_credential": "microsoft_oauth.delete",
    "aakash.forge.sdk.routes.microsoft_oauth.list_microsoft_oauth_credentials": "microsoft_oauth.list",
    "aakash.forge.sdk.routes.microsoft_oauth.make_microsoft_oauth_credential_personal": "microsoft_oauth.make_personal",
    "aakash.forge.sdk.routes.microsoft_oauth.microsoft_oauth_authorize": "microsoft_oauth.authorize",
    "aakash.forge.sdk.routes.microsoft_oauth.microsoft_oauth_callback": "microsoft_oauth.callback",
    "aakash.forge.sdk.routes.microsoft_oauth.rename_microsoft_oauth_credential": "microsoft_oauth.update",
    "aakash.forge.sdk.routes.microsoft_oauth.share_microsoft_oauth_credential": "microsoft_oauth.share",
    "aakash.forge.sdk.routes.prompts.generate_workflow_title": "prompt.execute",
    "aakash.forge.sdk.routes.prompts.improve_prompt": "prompt.execute",
    "aakash.forge.sdk.routes.prompts.summarize_output": "prompt.execute",
    "aakash.forge.sdk.routes.run_blocks.download_files": "workflow_run.execute",
    "aakash.forge.sdk.routes.run_blocks.login": "workflow_run.execute",
    "aakash.forge.sdk.routes.runtime_config.get_runtime_config": "runtime_config.read",
    "aakash.forge.sdk.routes.scripts.clear_workflow_cache": "script.delete",
    "aakash.forge.sdk.routes.scripts.compare_script_versions": "script.read",
    "aakash.forge.sdk.routes.scripts.delete_workflow_cache_key_value": "script.delete",
    "aakash.forge.sdk.routes.scripts.get_fallback_episode": "script.read",
    "aakash.forge.sdk.routes.scripts.get_fallback_episodes": "script.list",
    "aakash.forge.sdk.routes.scripts.get_script": "script.read",
    "aakash.forge.sdk.routes.scripts.get_script_runs": "script.list",
    "aakash.forge.sdk.routes.scripts.get_script_version_code": "script.read",
    "aakash.forge.sdk.routes.scripts.get_script_version_detail": "script.read",
    "aakash.forge.sdk.routes.scripts.get_script_versions": "script.list",
    "aakash.forge.sdk.routes.scripts.get_scripts": "script.list",
    "aakash.forge.sdk.routes.scripts.get_workflow_cache_key_values": "script.list",
    "aakash.forge.sdk.routes.scripts.get_workflow_script_blocks": "script.list",
    "aakash.forge.sdk.routes.scripts.list_workflow_scripts": "script.list",
    "aakash.forge.sdk.routes.scripts.pin_workflow_script": "script.update",
    "aakash.forge.sdk.routes.scripts.review_script_with_instructions": "script.review",
    "aakash.forge.sdk.routes.scripts.unpin_workflow_script": "script.update",
    "aakash.forge.sdk.routes.sdk.run_sdk_action": "sdk.run",
    "aakash.forge.sdk.routes.self_heal.get_run_heal_episodes": "workflow_run.list",
    "aakash.forge.sdk.routes.self_heal.get_runs_heal_summary_route": "workflow_run.read",
    "aakash.forge.sdk.routes.self_heal.get_workflow_heal_episodes": "workflow_run.list",
    "aakash.forge.sdk.routes.self_heal.get_workflow_reliability_route": "workflow_run.read",
    "aakash.forge.sdk.routes.self_heal.get_workflows_reliability_route": "workflow_run.read",
    "aakash.forge.sdk.routes.sms_inbound.receive_inbound_sms": "sms.execute",
    "aakash.forge.sdk.routes.streaming.cdp_input.cdp_input_browser_session_stream": "browser_session.connect",
    "aakash.forge.sdk.routes.streaming.cdp_input.cdp_input_stream": "browser_session.connect",
    "aakash.forge.sdk.routes.streaming.messages.browser_session_messages": "browser_session.connect",
    "aakash.forge.sdk.routes.streaming.messages.workflow_run_messages": "browser_session.connect",
    "aakash.forge.sdk.routes.streaming.screenshot.browser_session_streaming": "stream.connect",
    "aakash.forge.sdk.routes.streaming.screenshot.task_stream": "stream.connect",
    "aakash.forge.sdk.routes.streaming.screenshot.workflow_run_streaming": "stream.connect",
    "aakash.forge.sdk.routes.twilio_integration.create_sms_config": "twilio.create",
    "aakash.forge.sdk.routes.twilio_integration.create_twilio_credential": "twilio.create",
    "aakash.forge.sdk.routes.twilio_integration.delete_sms_config": "twilio.delete",
    "aakash.forge.sdk.routes.twilio_integration.delete_twilio_credential": "credential.delete",
    "aakash.forge.sdk.routes.twilio_integration.disable_twilio_phone_number": "twilio.update",
    "aakash.forge.sdk.routes.twilio_integration.enable_twilio_phone_number": "twilio.update",
    "aakash.forge.sdk.routes.twilio_integration.get_twilio_credential": "twilio.read",
    "aakash.forge.sdk.routes.twilio_integration.list_registered_phone_numbers": "twilio.list",
    "aakash.forge.sdk.routes.twilio_integration.list_sms_configs": "twilio.list",
    "aakash.forge.sdk.routes.twilio_integration.list_twilio_phone_numbers": "twilio.list",
    "aakash.forge.sdk.routes.twilio_integration.register_manual_phone_number": "twilio.execute",
    "aakash.forge.sdk.routes.twilio_integration.rotate_sms_config_token": "twilio.update",
    "aakash.forge.sdk.routes.ui_session.create_ui_session_token": "ui_session.create",
    "aakash.forge.sdk.routes.webhooks.preview_webhook_replay": "webhook.read",
    "aakash.forge.sdk.routes.webhooks.trigger_webhook_replay": "webhook.trigger",
    "aakash.forge.sdk.routes.webhooks.get_webhook_headers": "organization.settings.read",
    "aakash.forge.sdk.routes.webhooks.update_webhook_headers": "organization.settings.update",
    "aakash.forge.sdk.routes.ember.list_ember_chats": EMBER_READ_ACTION,
    "aakash.forge.sdk.routes.ember.ember_apply_proposed_workflow": "workflow.update",
    "aakash.forge.sdk.routes.ember.ember_cancel": EMBER_MANAGE_ACTION,
    "aakash.forge.sdk.routes.ember.ember_chat_audio": EMBER_MANAGE_ACTION,
    "aakash.forge.sdk.routes.ember.ember_chat_history": EMBER_READ_ACTION,
    "aakash.forge.sdk.routes.ember.ember_chat_post": "workflow.update",
    "aakash.forge.sdk.routes.ember.ember_clear_proposed_workflow": EMBER_MANAGE_ACTION,
    "aakash.forge.sdk.routes.ember.ember_convert_yaml_to_blocks": EMBER_MANAGE_ACTION,
    "aakash.forge.sdk.routes.ember.ember_credential_deletion": "credential.delete",
    "aakash.forge.sdk.routes.ember.ember_credential_generate": "credential.create",
    "aakash.forge.sdk.routes.ember.ember_credential_response": EMBER_MANAGE_ACTION,
    "aakash.forge.sdk.routes.ember.ember_demonstration_active": EMBER_MANAGE_ACTION,
    "aakash.forge.sdk.routes.ember.ember_demonstration_control": EMBER_MANAGE_ACTION,
    "aakash.forge.sdk.routes.ember.ember_demonstration_record": EMBER_MANAGE_ACTION,
    "aakash.forge.sdk.routes.ember.ember_demonstration_upload": EMBER_MANAGE_ACTION,
    "aakash.forge.sdk.routes.ember.ember_disable_auto_accept": EMBER_MANAGE_ACTION,
    "aakash.forge.sdk.routes.ember.ember_message_feedback": EMBER_MANAGE_ACTION,
    "aakash.forge.sdk.routes.ember.ember_question_response": EMBER_MANAGE_ACTION,
    "aakash.forge.sdk.routes.ember.ember_run_evidence": "workflow_run.read",
    "aakash.forge.sdk.routes.ember.ember_steer": "workflow.update",
    "aakash.forge.sdk.routes.ember.ember_suggest_goal": EMBER_SUGGEST_ACTION,
    "aakash.forge.sdk.routes.ember.ember_workflow_copy": EMBER_MANAGE_ACTION,
    "aakash.forge.sdk.routes.workflow_run_groups.cancel_workflow_run_group": "workflow_run.cancel",
    "aakash.forge.sdk.routes.workflow_run_groups.get_workflow_run_group": "workflow_run.read",
    "aakash.forge.sdk.routes.workflow_run_groups.submit_workflow_run_group": "workflow.run",
    "aakash.forge.sdk.routes.workflow_schedules.cancel_workflow_schedule": "workflow_schedule.cancel",
    "aakash.forge.sdk.routes.workflow_schedules.create_workflow_schedule": "workflow_schedule.create",
    "aakash.forge.sdk.routes.workflow_schedules.delete_workflow_schedule_route": "workflow_schedule.delete",
    "aakash.forge.sdk.routes.workflow_schedules.disable_workflow_schedule": "workflow_schedule.update",
    "aakash.forge.sdk.routes.workflow_schedules.enable_workflow_schedule": "workflow_schedule.update",
    "aakash.forge.sdk.routes.workflow_schedules.get_workflow_schedule": "workflow_schedule.read",
    "aakash.forge.sdk.routes.workflow_schedules.list_organization_schedules": "workflow_schedule.list",
    "aakash.forge.sdk.routes.workflow_schedules.list_workflow_schedules": "workflow_schedule.list",
    "aakash.forge.sdk.routes.workflow_schedules.update_workflow_schedule": "workflow_schedule.update",
}
_REGISTERED_ROUTE_ACTIONS: dict[str, str] = {}


def register_route_actions(route_actions: Mapping[str, str]) -> None:
    _REGISTERED_ROUTE_ACTIONS.update(route_actions)


def endpoint_action(endpoint: Any) -> str | None:
    handler = f"{endpoint.__module__}.{endpoint.__name__}" if endpoint else ""
    return _REGISTERED_ROUTE_ACTIONS.get(handler) or ROUTE_ACTIONS.get(handler)


def _route_action(connection: HTTPConnection) -> tuple[str | None, dict[str, object]]:
    route = connection.scope.get("route")
    route_path = getattr(route, "path", connection.url.path)
    action = endpoint_action(getattr(route, "endpoint", None))
    resource = {"$route": route_path, **connection.path_params}
    return action, resource


def require_request_actions(actions: frozenset[str], *, always_enforce: bool = False) -> Callable[[], Awaitable[None]]:
    if not actions:
        raise ValueError("require_request_actions needs at least one action")

    async def enforce_request_action() -> None:
        principal = get_request_principal()
        for action in actions:
            if always_enforce:
                await app.AGENT_FUNCTION.enforce_request_authorization(principal, action, always_enforce=True)
            else:
                await app.AGENT_FUNCTION.enforce_request_authorization(principal, action)

    return enforce_request_action


async def _authorize_connection(connection: HTTPConnection) -> None:
    try:
        action, resource = _route_action(connection)
        if action is None:
            return
        decision = await app.AGENT_FUNCTION.authorize_request(get_request_principal(), action, resource)
        connection.state.authz_decision = decision
    except Exception as exc:
        LOG.warning(
            "Request authorization observation failed",
            error_type=type(exc).__name__,
            exc_info=True,
        )


async def _record_request_reads(connection: HTTPConnection, reads: RequestReads) -> None:
    if connection.scope.get("type") != "http":
        return
    try:
        principal = get_request_principal()
        if not reads.artifacts and not (principal and principal.impersonator_user_id):
            return
        action, resource = _route_action(connection)
        await app.AGENT_FUNCTION.record_request_reads(
            principal,
            method=connection.scope.get("method", ""),
            action=action,
            resource=resource,
            reads=reads,
        )
    except Exception as exc:
        LOG.warning("Request read recording failed", error_type=type(exc).__name__, exc_info=True)


async def observe_request_authorization(connection: HTTPConnection) -> AsyncIterator[None]:
    try:
        action, _ = _route_action(connection)
    except Exception:  # noqa: BLE001 - observation failures are logged after the handler, never raised here.
        action = None
    token = pending_route_action.set(action)
    endpoint = getattr(connection.scope.get("route"), "endpoint", None)
    # Task screenshots keep the ordinary role check at connect.
    task_screenshot = (
        getattr(endpoint, "__module__", None) == "aakash.forge.sdk.routes.streaming.screenshot"
        and getattr(endpoint, "__name__", None) == "task_stream"
    )
    stream_token = pending_stream_authorization.set(
        connection.scope.get("type") == "websocket"
        and action in {"browser_session.connect", "stream.connect"}
        and not task_screenshot
    )
    reads = RequestReads()
    reads_token = request_reads.set(reads)
    handler_returned = False
    try:
        yield
        handler_returned = True
    finally:
        request_reads.reset(reads_token)
        pending_stream_authorization.reset(stream_token)
        pending_route_action.reset(token)
        await _authorize_connection(connection)
        if handler_returned:
            await _record_request_reads(connection, reads)


ROUTE_AUTHORIZATION_DEPENDENCY = Depends(observe_request_authorization, scope="function")
