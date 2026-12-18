import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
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
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
