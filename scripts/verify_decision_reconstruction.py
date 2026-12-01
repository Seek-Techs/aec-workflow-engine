#!/usr/bin/env python3
"""Offline verifier for an exported AEC decision-reconstruction package.

Uses only the Python standard library. It does not connect to Django,
PostgreSQL, EvidenceAsset, EvidenceLink or any other live application service.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path


PACKAGE_TYPE = "aec-workflow.decision-reconstruction"
PACKAGE_VERSION = "1.0"


def canonical_sha256(payload):
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def verify_package(package):
    errors = []
    if not isinstance(package, dict):
        return False, ["The package root must be a JSON object."], {}

    if package.get("package_type") != PACKAGE_TYPE:
        errors.append("Unsupported or missing package_type.")
    if package.get("package_version") != PACKAGE_VERSION:
        errors.append("Unsupported or missing package_version.")

    basis = package.get("basis")
    decision = package.get("decision")
    package_integrity = package.get("package_integrity")
    snapshot_integrity = package.get("snapshot_integrity")
    if not isinstance(basis, dict) or not isinstance(decision, dict):
        errors.append("The package must contain decision and basis objects.")
        return False, errors, {}

    if decision.get("decision_id") != basis.get("decision_id"):
        errors.append("Decision identity does not match the basis decision_id.")

    items = basis.get("items")
    if not isinstance(items, list) or not items:
        errors.append("The basis must contain at least one item.")
        items = []

    sequences = []
    hash_items = []
    for item in items:
        if not isinstance(item, dict):
            errors.append("Every basis item must be a JSON object.")
            continue
        sequence = item.get("sequence")
        sequences.append(sequence)
        asset_id = item.get("evidence_asset_id")
        captured = item.get("captured_state")
        if not isinstance(captured, dict):
            errors.append("A basis item is missing its captured_state object.")
            captured = {}
        if captured.get("evidence_asset_id") != asset_id:
            errors.append("Basis item asset identity differs from its captured state.")
        link_id = item.get("evidence_link_id")
        captured_link = captured.get("evidence_link")
        if link_id is None and captured_link is not None:
            errors.append("An unlinked basis item contains a captured EvidenceLink.")
        if link_id is not None:
            if not isinstance(captured_link, dict) or captured_link.get("evidence_link_id") != link_id:
                errors.append("Basis item link identity differs from its captured EvidenceLink.")
        if captured.get("disposition") != item.get("disposition"):
            errors.append("Basis item disposition differs from its captured state.")
        if captured.get("disposition_reason", "") != item.get("disposition_reason", ""):
            errors.append("Basis item disposition reason differs from its captured state.")
        hash_items.append({
            "sequence": sequence,
            "evidence_asset_id": asset_id,
            "evidence_link_id": link_id,
            "disposition": item.get("disposition"),
            "disposition_reason": item.get("disposition_reason", ""),
            "snapshot_data": captured,
        })

    if sequences != list(range(1, len(items) + 1)):
        errors.append("Basis item sequence must be contiguous and start at 1.")

    snapshot_payload = {
        "decision": decision,
        "items": hash_items,
        "captured_by_id": basis.get("captured_by_id"),
        "captured_at": basis.get("captured_at"),
    }
    calculated_snapshot_hash = canonical_sha256(snapshot_payload)
    expected_snapshot_hash = basis.get("snapshot_hash")
    if calculated_snapshot_hash != expected_snapshot_hash:
        errors.append("Snapshot SHA-256 does not match the frozen decision basis.")
    if not isinstance(snapshot_integrity, dict):
        errors.append("snapshot_integrity metadata is missing.")
    else:
        if snapshot_integrity.get("algorithm") != "SHA-256":
            errors.append("Unsupported snapshot integrity algorithm.")
        if snapshot_integrity.get("expected") != expected_snapshot_hash:
            errors.append("Snapshot integrity expected hash differs from basis snapshot_hash.")
        if snapshot_integrity.get("calculated") != calculated_snapshot_hash:
            errors.append("Snapshot integrity calculated hash does not match recomputation.")
        if snapshot_integrity.get("status") != "verified":
            errors.append("The exported snapshot was not verified at export time.")

    package_payload = dict(package)
    package_payload.pop("package_integrity", None)
    calculated_package_hash = canonical_sha256(package_payload)
    if not isinstance(package_integrity, dict):
        errors.append("package_integrity metadata is missing.")
    else:
        if package_integrity.get("algorithm") != "SHA-256":
            errors.append("Unsupported package integrity algorithm.")
        if package_integrity.get("sha256") != calculated_package_hash:
            errors.append("Package SHA-256 does not match the exported package content.")

    summary = {
        "decision": decision,
        "items": items,
        "basis_item_count": len(items),
        "snapshot_sha256": calculated_snapshot_hash,
        "package_sha256": calculated_package_hash,
    }
    return not errors, errors, summary


def main():
    parser = argparse.ArgumentParser(
        description="Verify and summarise an AEC decision-reconstruction JSON package."
    )
    parser.add_argument("package", type=Path, help="Path to the exported JSON package")
    args = parser.parse_args()
    try:
        with args.package.open("r", encoding="utf-8") as stream:
            package = json.load(stream)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Cannot read package: {exc}", file=sys.stderr)
        return 2

    valid, errors, summary = verify_package(package)
    if not valid:
        print("RECONSTRUCTION PACKAGE: INVALID")
        for error in errors:
            print(f"- {error}")
        return 1

    decision = summary["decision"]
    print("RECONSTRUCTION PACKAGE: VERIFIED")
    print(f"Decision ID: {decision.get('decision_id')}")
    print(f"Project ID: {decision.get('project_id')}")
    print(
        "Target: "
        f"{decision.get('target_type')} / {decision.get('target_record_id')} "
        f"/ revision {decision.get('target_revision_id')}"
    )
    print(f"Decision: {decision.get('decision_kind')} — {decision.get('outcome')}")
    print(f"Decided by user ID: {decision.get('decided_by_id')}")
    print(f"Occurred at: {decision.get('occurred_at')}")
    print(f"Recorded at: {decision.get('recorded_at')}")
    if decision.get("conditions"):
        print(f"Conditions: {decision['conditions']}")
    if decision.get("comments"):
        print(f"Comments: {decision['comments']}")
    print(f"Evidence-basis items: {summary['basis_item_count']}")
    for item in summary["items"]:
        captured = item["captured_state"]
        integrity = captured.get("integrity_at_capture") or {}
        link = captured.get("evidence_link") or {}
        print(
            f"  {item['sequence']}. {captured.get('file_name')} "
            f"[{item.get('disposition')}]"
        )
        print(f"     EvidenceAsset: {item.get('evidence_asset_id')}")
        print(f"     SHA-256: {captured.get('content_hash')}")
        print(
            "     Integrity at capture: "
            f"{integrity.get('status')} (matches={integrity.get('matches')})"
        )
        print(f"     Link at capture: {captured.get('link_status_at_capture')}")
        if link:
            print(
                f"     Link purpose/target: {link.get('purpose')} / "
                f"{link.get('target_type')} / {link.get('target_record_id')} "
                f"/ revision {link.get('target_revision_id')}"
            )
        if item.get("disposition_reason"):
            print(f"     Disposition reason: {item['disposition_reason']}")
    print(f"Snapshot SHA-256: {summary['snapshot_sha256']}")
    print(f"Package SHA-256: {summary['package_sha256']}")
    print("Verification used only the exported JSON package; no live application records were queried.")
    print("Original evidence file bytes are not included; obtain source files separately to inspect them.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
