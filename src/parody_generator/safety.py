from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class VoiceAuthorization(StrEnum):
    SELF = "self"
    CONSENTED = "consented"
    LICENSED = "licensed"
    PUBLIC_DOMAIN = "public-domain"


@dataclass(frozen=True, slots=True)
class VoiceAsset:
    name: str
    authorization: VoiceAuthorization
    subject: str
    evidence: str
    permits_impersonation: bool = False


class VoiceAuthorizationError(ValueError):
    pass


def validate_voice_asset(asset: VoiceAsset, *, requested_identity: str | None = None) -> None:
    """Fail closed when a voice model lacks a documented permission basis."""

    if not asset.evidence.strip():
        raise VoiceAuthorizationError("voice asset requires consent or license evidence")
    if requested_identity and requested_identity.casefold() != asset.subject.casefold():
        raise VoiceAuthorizationError("requested identity does not match the authorized subject")
    if requested_identity and not asset.permits_impersonation and asset.authorization != VoiceAuthorization.SELF:
        raise VoiceAuthorizationError("the authorization does not permit identity impersonation")
