from __future__ import annotations

from aakash.schemas.credential_type import CredentialType


def test_login_overload_literal_values_match_credential_type_values() -> None:
    assert CredentialType.aakash.value == "aakash"
    assert CredentialType.bitwarden.value == "bitwarden"
    assert CredentialType.onepassword.value == "1password"
    assert CredentialType.azure_vault.value == "azure_vault"
