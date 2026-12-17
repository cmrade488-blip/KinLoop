"""shared/contracts/signing-vectors.json: server and Android must agree byte for byte."""

import base64
import json
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec

from app.services.signing import canonical_string, verify_signature

VECTORS = Path(__file__).resolve().parents[2] / "shared" / "contracts" / "signing-vectors.json"


def _load() -> dict:
    with VECTORS.open(encoding="utf-8") as handle:
        return json.load(handle)


def test_vectors_file_exists() -> None:
    assert VECTORS.is_file(), "signing vectors are the cross-platform contract"


def test_canonical_string_matches_the_contract() -> None:
    doc = _load()
    assert doc["vectors"], "at least one vector is required"
    for vector in doc["vectors"]:
        built = canonical_string(
            vector["method"],
            vector["pathWithQuery"],
            vector["timestamp"],
            vector["nonce"],
            vector["body"].encode(),
        )
        assert built.decode() == vector["canonicalString"], vector["name"]
        assert vector["bodySha256"] in vector["canonicalString"], vector["name"]


def test_vector_signatures_verify_with_the_contract_key() -> None:
    doc = _load()
    for vector in doc["vectors"]:
        message = vector["canonicalString"].encode()
        assert verify_signature(doc["publicKeyBase64"], vector["signatureBase64"], message), vector[
            "name"
        ]


def test_tampered_message_does_not_verify() -> None:
    doc = _load()
    vector = doc["vectors"][0]
    message = vector["canonicalString"].encode() + b"\nextra"
    assert not verify_signature(doc["publicKeyBase64"], vector["signatureBase64"], message)


def test_signature_from_another_key_does_not_verify() -> None:
    doc = _load()
    vector = doc["vectors"][0]
    other = (
        ec.generate_private_key(ec.SECP256R1())
        .public_key()
        .public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    )
    assert not verify_signature(
        base64.b64encode(other).decode(),
        vector["signatureBase64"],
        vector["canonicalString"].encode(),
    )
