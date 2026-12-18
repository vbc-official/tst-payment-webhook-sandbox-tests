#!/usr/bin/env python3
"""Python runner and input validator for tst-payment-webhook-sandbox-tests."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "121",
  "slug": "tst-payment-webhook-sandbox-tests",
  "title": "Testing Payment Flows, Refunds, and Webhook Edge Cases Safely",
  "description": "Safely tests payment intents, 3DS/SCA challenges, refunds, idempotency keys, and signed webhook deliveries in sandbox/mocked environments without ever touching live funds.",
  "category": "Testing, Debugging & Quality",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Payment Provider",
      "detail": "Stripe, PayPal, Adyen, VNPay, MoMo, or custom gateway."
    },
    {
      "field": "Flows in Scope",
      "detail": "One-time payment, subscription lifecycle, refund/dispute, or payout."
    },
    {
      "field": "Webhook Events",
      "detail": "Exact event types handled and local CLI/mock signature secret."
    },
    {
      "field": "Ledger/DB Model",
      "detail": "Order/payment/transaction tables and state-transition rules."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Enforce Sandbox Isolation Guardrails",
      "actions": [
        "Assert at test startup that payment keys and endpoints point strictly to sandbox/test mode (fail immediately if live keys are detected).",
        "Use provider-documented test card numbers or local webhook fixtures."
      ]
    },
    {
      "stepTitle": "Test Webhook Signature and Raw-Body Verification",
      "actions": [
        "Write tests sending valid signed payloads (200 OK), invalid signatures (400/401), tampered bodies, and expired timestamps.",
        "Confirm signature verification uses the exact raw HTTP body bytes before JSON middleware alters whitespace."
      ]
    },
    {
      "stepTitle": "Verify Idempotency and Concurrency Safety",
      "actions": [
        "Replay the exact same webhook event ID twice (sequentially and concurrently) and assert the order/ledger is updated only once.",
        "Verify payment creation sends a deterministic idempotency key so client retries cannot double-charge."
      ]
    },
    {
      "stepTitle": "Test State Transitions, Out-of-Order Events, and Failures",
      "actions": [
        "Test card decline, insufficient funds, expired session, partial/full refund, and dispute/chargeback transitions.",
        "Verify out-of-order events do not regress a `paid` or `refunded` order back to `pending`."
      ]
    },
    {
      "stepTitle": "Validate Monetary Precision and Currency Rules",
      "actions": [
        "Test integer minor-unit math (cents/VND) and zero-decimal currencies (JPY/VND) to ensure zero floating-point rounding bugs.",
        "Confirm refund totals cannot exceed captured payment amounts."
      ]
    }
  ],
  "rules": [
    "Live-Key Guardrail: Automated tests must abort if `STRIPE_SECRET_KEY` starts with `sk_live_` or production gateway URL is set.",
    "Integer Minor-Unit Rule: Store and compute money in integer minor units (e.g., cents), never IEEE-754 floats.",
    "Monotonic State Machine: Payment/order states must only advance forward (`pending -> paid -> refunded`), never backward on late webhooks."
  ],
  "pitfalls": [
    "Parsing JSON with `express.json()` before Stripe/HMAC signature verification, causing valid webhooks to fail signature checks.",
    "Crediting a user's balance on the client redirect URL instead of waiting for the verified server-side webhook.",
    "Allowing duplicate webhook deliveries to credit an account or send confirmation emails twice."
  ],
  "checklist": [
    "Sandbox-only key/URL assertion in test setup.",
    "Tests for valid, invalid, and tampered webhook signatures.",
    "Duplicate and concurrent webhook idempotency tests.",
    "Coverage for declines, refunds, out-of-order events, and integer minor-unit math."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def export_markdown_report(payload: Dict[str, Any], out_path: Path) -> None:
    """Write a complete Markdown audit and checklist report to disk."""
    validation = validate_payload(payload)
    sections = [
        render_runbook(payload),
        "",
        "## Readiness Assessment",
        f"- Ready: {validation['ready']}",
        f"- Readiness Score: {validation['readinessPercent']}%",
        f"- Missing Fields: {', '.join(validation['missingFields']) or 'None'}",
        "",
        "## Key Rules & Guardrails",
    ]
    for rule in SKILL_SPEC["rules"]:
        sections.append(f"- {rule}")
    sections.append("")
    sections.append("## Common Pitfalls")
    for pitfall in SKILL_SPEC["pitfalls"]:
        sections.append(f"- {pitfall}")
    out_path.write_text("\n".join(sections) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
