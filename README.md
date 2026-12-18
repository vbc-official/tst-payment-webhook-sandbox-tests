# Testing Payment Flows, Refunds, and Webhook Edge Cases Safely (Kiểm thử luồng thanh toán, hoàn tiền và Webhook trong Sandbox)

> **Category / Danh mục:** Testing, Debugging & Quality | **Repository:** `vbc-official/tst-payment-webhook-sandbox-tests` | **License:** MIT

- **EN:** Safely tests payment intents, 3DS/SCA challenges, refunds, idempotency keys, and signed webhook deliveries in sandbox/mocked environments without ever touching live funds.
- **VI:** **Kiểm thử luồng thanh toán, hoàn tiền và Webhook trong Sandbox** - Kiểm thử an toàn payment intent, xác thực 3DS/SCA, hoàn tiền, khóa idempotency và chữ ký webhook trong môi trường sandbox giả lập mà không chạm tiền thật.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Testing Payment Flows, Refunds, and Webhook Edge Cases Safely** (**Kiểm thử luồng thanh toán, hoàn tiền và Webhook trong Sandbox**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- Implementing or modifying checkout, subscription billing, refunds, or payment webhook handlers.
- Verifying signature verification, duplicate webhook delivery (idempotency), and out-of-order events.
- Testing declined cards, insufficient funds, network timeouts, and partial refunds safely.

**Sample Prompts (EN / VI):**
- *"Use `tst-payment-webhook-sandbox-tests` to execute Testing Payment Flows, Refunds, and Webhook Edge Cases Safely for my current project."*
- *"Áp dụng skill `tst-payment-webhook-sandbox-tests` (Kiểm thử luồng thanh toán, hoàn tiền và Webhook trong Sandbox) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Testing Payment Flows, Refunds, and Webhook Edge Cases Safely."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Never use live API keys or real card numbers in automated tests; enforce test/sandbox key prefixes (`sk_test_`, sandbox endpoints).
- Always verify webhook HMAC signatures against the raw request body before parsing JSON or mutating state.
- Make webhook handlers and charge endpoints strictly idempotent using provider event IDs and idempotency keys.
- Test out-of-order webhook arrival (e.g., `charge.succeeded` arriving before or after `checkout.session.completed`).

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **Payment Provider** | Stripe, PayPal, Adyen, VNPay, MoMo, or custom gateway. |
| **Flows in Scope** | One-time payment, subscription lifecycle, refund/dispute, or payout. |
| **Webhook Events** | Exact event types handled and local CLI/mock signature secret. |
| **Ledger/DB Model** | Order/payment/transaction tables and state-transition rules. |

**Sample JSON Payload (`input.json`):**
```json
{
  "Payment Provider": "<Stripe, PayPal, Adyen, VNPay, MoMo, or custom ga>",
  "Flows in Scope": "<One-time payment, subscription lifecycle, refund>",
  "Webhook Events": "<Exact event types handled and local CLI/mock sig>",
  "Ledger/DB Model": "<Order/payment/transaction tables and state-trans>"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

### Step 1: Enforce Sandbox Isolation Guardrails
  - Assert at test startup that payment keys and endpoints point strictly to sandbox/test mode (fail immediately if live keys are detected).
  - Use provider-documented test card numbers or local webhook fixtures.

### Step 2: Test Webhook Signature and Raw-Body Verification
  - Write tests sending valid signed payloads (200 OK), invalid signatures (400/401), tampered bodies, and expired timestamps.
  - Confirm signature verification uses the exact raw HTTP body bytes before JSON middleware alters whitespace.

### Step 3: Verify Idempotency and Concurrency Safety
  - Replay the exact same webhook event ID twice (sequentially and concurrently) and assert the order/ledger is updated only once.
  - Verify payment creation sends a deterministic idempotency key so client retries cannot double-charge.

### Step 4: Test State Transitions, Out-of-Order Events, and Failures
  - Test card decline, insufficient funds, expired session, partial/full refund, and dispute/chargeback transitions.
  - Verify out-of-order events do not regress a `paid` or `refunded` order back to `pending`.

### Step 5: Validate Monetary Precision and Currency Rules
  - Test integer minor-unit math (cents/VND) and zero-decimal currencies (JPY/VND) to ensure zero floating-point rounding bugs.
  - Confirm refund totals cannot exceed captured payment amounts.

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- Live-Key Guardrail: Automated tests must abort if `STRIPE_SECRET_KEY` starts with `sk_live_` or production gateway URL is set.
- Integer Minor-Unit Rule: Store and compute money in integer minor units (e.g., cents), never IEEE-754 floats.
- Monotonic State Machine: Payment/order states must only advance forward (`pending -> paid -> refunded`), never backward on late webhooks.

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Parsing JSON with `express.json()` before Stripe/HMAC signature verification, causing valid webhooks to fail signature checks.
- [!] Crediting a user's balance on the client redirect URL instead of waiting for the verified server-side webhook.
- [!] Allowing duplicate webhook deliveries to credit an account or send confirmation emails twice.

### Verification Checklist
- [ ] Sandbox-only key/URL assertion in test setup.
- [ ] Tests for valid, invalid, and tampered webhook signatures.
- [ ] Duplicate and concurrent webhook idempotency tests.
- [ ] Coverage for declines, refunds, out-of-order events, and integer minor-unit math.

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/tst-payment-webhook-sandbox-tests.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\tst-payment-webhook-sandbox-tests` (Windows) or `~/.gemini/config/plugins/tst-payment-webhook-sandbox-tests` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/tst-payment-webhook-sandbox-tests/` into `.agents/skills/tst-payment-webhook-sandbox-tests` or `.claude/skills/tst-payment-webhook-sandbox-tests`.

### Repository Layout / Cấu trúc tệp
```text
tst-payment-webhook-sandbox-tests/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/tst-payment-webhook-sandbox-tests/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
