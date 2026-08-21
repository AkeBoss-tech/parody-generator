import pytest

from parody_generator.safety import (
    VoiceAsset,
    VoiceAuthorization,
    VoiceAuthorizationError,
    validate_voice_asset,
)


def test_self_voice_with_evidence_is_allowed() -> None:
    validate_voice_asset(
        VoiceAsset("my voice", VoiceAuthorization.SELF, "Akash", "recorded enrollment"),
        requested_identity="Akash",
    )


def test_missing_authorization_evidence_is_rejected() -> None:
    with pytest.raises(VoiceAuthorizationError):
        validate_voice_asset(VoiceAsset("unknown", VoiceAuthorization.CONSENTED, "Singer", ""))


def test_identity_mismatch_is_rejected() -> None:
    asset = VoiceAsset("licensed A", VoiceAuthorization.LICENSED, "Singer A", "license-123", True)
    with pytest.raises(VoiceAuthorizationError):
        validate_voice_asset(asset, requested_identity="Singer B")
