"""Deterministic, filesystem-safe case naming."""

import hashlib
import json
import re


_UNSAFE = re.compile(r"[^a-z0-9]+")
_ABAQUS_UNSAFE = re.compile(r"[^A-Za-z0-9_]+")


def slugify(value):
    """Convert text to a lowercase ASCII case-name component."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Case name must be a non-empty string")
    slug = _UNSAFE.sub("-", value.lower()).strip("-")
    if not slug:
        raise ValueError("Case name contains no filesystem-safe characters")
    return slug


def canonical_json(config):
    """Serialize config deterministically for hashing and run manifests."""
    return json.dumps(
        config,
        ensure_ascii=True,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    )


def config_digest(config, length=10):
    """Return a short SHA-256 digest for a configuration mapping."""
    if not isinstance(length, int) or not 8 <= length <= 64:
        raise ValueError("Digest length must be an integer in [8, 64]")
    payload = canonical_json(config).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()[:length]


def build_case_name(config, digest_length=10):
    """Build `<slug>-<digest>` from a baseline config or loaded bundle."""
    case_config = config.get("case_config", config)
    prefix = case_config["case"]["name"]
    return "{}-{}".format(slugify(prefix), config_digest(config, digest_length))


def abaqus_name(value, maximum=80):
    """Return an Abaqus-safe identifier with a deterministic suffix if truncated."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Abaqus name must be a non-empty string")
    cleaned = _ABAQUS_UNSAFE.sub("_", value).strip("_")
    if not cleaned or not cleaned[0].isalpha():
        cleaned = "M_" + cleaned
    if len(cleaned) <= maximum:
        return cleaned
    suffix = hashlib.sha256(cleaned.encode("utf-8")).hexdigest()[:8]
    return cleaned[: maximum - 9] + "_" + suffix


def build_model_name(bundle):
    return abaqus_name(bundle["case_config"]["model"]["name"])


def build_job_name(bundle):
    case = build_case_name(bundle)
    prefix = bundle["case_config"]["job"]["name_prefix"]
    return abaqus_name("{}_{}".format(prefix, case), maximum=80)
