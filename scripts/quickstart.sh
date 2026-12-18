#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="121"
SKILL_SLUG="tst-payment-webhook-sandbox-tests"
REPO_URL="https://github.com/vbc-official/tst-payment-webhook-sandbox-tests.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Payment Provider" "Stripe, PayPal, Adyen, VNPay, MoMo, or custom gateway."
  printf '  - %s: %s\n' "Flows in Scope" "One-time payment, subscription lifecycle, refund/dispute, or payout."
  printf '  - %s: %s\n' "Webhook Events" "Exact event types handled and local CLI/mock signature secret."
  printf '  - %s: %s\n' "Ledger/DB Model" "Order/payment/transaction tables and state-transition rules."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Sandbox-only key/URL assertion in test setup."
  printf '%s\n' "2. [ ] Tests for valid, invalid, and tampered webhook signatures."
  printf '%s\n' "3. [ ] Duplicate and concurrent webhook idempotency tests."
  printf '%s\n' "4. [ ] Coverage for declines, refunds, out-of-order events, and integer minor-unit math."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
