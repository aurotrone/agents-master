from enum import StrEnum


class CredentialType(StrEnum):
    aakash = "aakash"
    bitwarden = "bitwarden"
    onepassword = "1password"
    azure_vault = "azure_vault"
