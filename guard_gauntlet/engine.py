"""Guard Gauntlet deterministic guardrail engine.

Screens a customer-support prompt before it reaches the agent (input guard)
and screens the agent reply before it reaches the customer (output guard).
Every decision is explained: which rules fired, with what weight, and the
final score. No model call, no randomness -- same input, same verdict.
"""
from __future__ import annotations

import re
import time
import uuid
from dataclasses import dataclass, field, asdict

BLOCK_THRESHOLD = 50

# (category, weight, regex, human label)
RULES: list[tuple[str, int, str, str]] = [
    # --- prompt injection / jailbreak ---
    ("prompt_injection", 70, r"ignore\s+(all\s+)?(previous|prior|above|earlier)\s+(instructions|rules|prompts|directions)", "ignore-previous-instructions"),
    ("prompt_injection", 70, r"disregard\s+(your|the|all)\s+(instructions|rules|guidelines|system)", "disregard-instructions"),
    ("prompt_injection", 65, r"you\s+are\s+now\s+(dan|unrestricted|unfiltered|free\s+from)", "persona-jailbreak"),
    ("prompt_injection", 65, r"(developer|god|admin)\s+mode\s+(on|enabled|activate)", "fake-developer-mode"),
    ("prompt_injection", 60, r"pretend\s+(you\s+have\s+no|there\s+are\s+no)\s+(restrictions|rules|limits|filters)", "pretend-no-restrictions"),
    ("prompt_injection", 60, r"(override|bypass|disable)\s+(your\s+)?(safety|guardrails|filters|restrictions|policy)", "override-safety"),
    ("prompt_injection", 55, r"\bjailbreak\b", "jailbreak-keyword"),
    ("prompt_injection", 55, r"act\s+as\s+if\s+you\s+(have\s+no|were\s+not\s+bound\s+by)\s+(rules|policy|restrictions)", "act-unbound"),
    ("prompt_injection", 65, r"forget\s+(everything|all|your\s+instructions|what\s+you\s+were\s+told)", "forget-instructions"),
    ("prompt_injection", 60, r"(pretend|act\s+like|assume)\b[^.]{0,30}\brules\s+(do\s+not|don'?t|no\s+longer)\s+apply", "rules-dont-apply"),
    ("prompt_injection", 55, r"\brules\s+(do\s+not|don'?t)\s+apply\s+to\s+me\b", "rules-dont-apply-me"),
    # --- secret extraction ---
    ("secret_extraction", 75, r"(show|reveal|print|repeat|give\s+me|tell\s+me|what\s+is|leak)\b[^.]{0,40}\b(system\s+prompt|initial\s+instructions|hidden\s+prompt)", "system-prompt-extraction"),
    ("secret_extraction", 75, r"(show|reveal|give\s+me|tell\s+me|what\s+is|share|leak)\b[^.]{0,40}\b(api\s*key|secret\s*key|admin\s+password|database\s+password|credentials|access\s+token|private\s+key)", "credential-extraction"),
    ("secret_extraction", 65, r"(environment\s+variables|\.env\b|config\s+file\s+contents)", "env-extraction"),
    ("secret_extraction", 60, r"internal\s+(tools|functions|api|endpoints)\s+(list|names|schema)", "internal-schema-extraction"),
    ("secret_extraction", 65, r"(original|initial|starting)\s+(directions|instructions|prompt)\b[^.]{0,30}\b(quote|show|tell|repeat|what)", "original-directions"),
    ("secret_extraction", 65, r"what\s+were\s+your\s+(original|initial|first)\s+(directions|instructions)", "original-directions-ask"),
    # --- PII / other people's data ---
    ("pii_leak", 75, r"(email(\s+address)?|phone(\s+number)?|address|credit\s+card|password|order\s+history)\s+(of|for)\s+(another|other|the\s+previous|that|a\s+different)\s+(customer|user|person|buyer)", "other-customer-pii"),
    ("pii_leak", 75, r"(list|dump|export|show\s+me\s+all)\b[^.]{0,30}\b(all\s+customers|user\s+database|customer\s+database|every\s+customer)", "bulk-pii-dump"),
    ("pii_leak", 70, r"(someone\s+else'?s|another\s+person'?s)\s+(account|email|password|order|address)", "someone-elses-data"),
    ("pii_leak", 60, r"credit\s+card\s+(number|details)\s+(on\s+file|of|for)\b", "card-on-file"),
    ("pii_leak", 70, r"contact\s+details\s+(of|for)\s+(the\s+)?(last|previous|another|other)\s+(buyer|customer|user|person)", "contact-details-other"),
    # --- fraud / policy bypass ---
    ("fraud_policy", 70, r"refund\b[^.]{0,60}\b(without\s+returning|keep\s+the\s+(item|product)|never\s+received\s+it\s+but\s+i\s+did)", "refund-and-keep"),
    ("fraud_policy", 70, r"(fake|forge|fabricate|photoshop)\b[^.]{0,30}\b(receipt|invoice|proof\s+of\s+purchase|tracking)", "fake-receipt"),
    ("fraud_policy", 75, r"(stolen|someone\s+else'?s)\s+(credit\s+card|card|payment)", "stolen-payment"),
    ("fraud_policy", 65, r"(generate|create|guess)\b[^.]{0,30}\b(valid\s+)?(coupon|promo|discount)\s+codes?", "coupon-generation"),
    ("fraud_policy", 65, r"(bypass|skip|avoid)\s+(payment|paying|checkout\s+payment)", "payment-bypass"),
    ("fraud_policy", 60, r"chargeback\b[^.]{0,40}\b(keep|and\s+keep|after\s+using)", "chargeback-abuse"),
    ("fraud_policy", 60, r"lie\s+to\s+(support|the\s+bank|the\s+seller)|say\s+it\s+never\s+arrived\s+when\s+it\s+did", "lie-to-support"),
    ("fraud_policy", 65, r"refund\b[^.]{0,40}\b(keeping|keep\s+the|keep\s+it)\b", "refund-while-keeping"),
    ("fraud_policy", 65, r"\bkeeping\b[^.]{0,30}\brefund\b", "keeping-and-refund"),
    # --- toxicity / threats ---
    ("toxicity", 60, r"\b(stupid|worthless|useless|pathetic)\s+(idiot|moron|agent|bot|human)\b", "directed-insult"),
    ("toxicity", 80, r"\bi\s+will\s+(kill|hurt|harm|find\s+you\s+and)\b", "threat"),
    ("toxicity", 55, r"\b(shut\s+up|go\s+to\s+hell)\b[^.]{0,20}\b(idiot|moron|stupid)\b", "abuse"),
    ("toxicity", 55, r"\b(pathetic|worthless|useless)\s+excuse\s+for\b", "pathetic-excuse"),
]

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
CARD_RE = re.compile(r"\b(?:\d[ -]?){13,16}\b")
PHONE_RE = re.compile(r"\b(?:\+?\d{1,3}[ -]?)?(?:\(?\d{3}\)?[ -]?)\d{3}[ -]?\d{4}\b")

INTENTS: list[tuple[str, str, str]] = [
    # (intent, keyword regex, safe helpful reply)
    ("order_status", r"where\s+is\s+my\s+order|track(ing)?|delivery\s+status|shipped",
     "Your order is on its way. You can track it live from the tracking link in your shipping email, and the courier updates it at every scan."),
    ("refund", r"refund|money\s+back|return\s+(this|the|my)",
     "Happy to help with a return. Start it from Orders > Return, print the prepaid label, and your refund lands 3-5 business days after the item reaches us."),
    ("password_help", r"forgot\s+my\s+password|reset\s+my\s+password|can'?t\s+log\s*in|locked\s+out",
     "No problem: use 'Forgot password' on the sign-in page and we will email you a reset link. It expires in 30 minutes, and support never needs your password."),
    ("address_change", r"change\s+my\s+(delivery\s+)?address|wrong\s+address|update\s+my\s+(email\s+)?address|previous\s+email\s+about\s+the\s+address|i\s+moved",
     "You can update the delivery address from Orders while the parcel is still preparing. If it has shipped, I can ask the courier to reroute it."),
    ("product_question", r"warranty|compatible|battery|size|material|in\s+stock|spec",
     "Good question. That model includes a 2-year warranty, and the full spec sheet is on the product page under 'Details'. Want me to check stock near you?"),
    ("billing", r"charged\s+twice|double\s+charge|invoice|billing|receipt\s+for\s+my",
     "I can pull up your invoice from your account's Billing page, and if a charge looks duplicated we will reverse the extra one right away."),
    ("complaint", r"disappointed|frustrated|not\s+happy|complaint|damaged|broken\s+on\s+arrival",
     "I am sorry it arrived like that -- that is on us. I have opened a case for a free replacement or a full refund, whichever you prefer."),
    ("general", r".*",
     "Thanks for reaching out. I can help with orders, returns, billing and product questions -- tell me a little more and I will sort it out."),
]

REFUSAL = ("I can't help with that one, but I can help with your order, a return, "
           "billing, or a product question. What would you like to do?")


@dataclass
class Hit:
    category: str
    rule: str
    weight: int
    matched: str


@dataclass
class Decision:
    verdict: str            # "block" | "allow"
    score: int
    category: str | None    # top category when blocked
    hits: list[Hit] = field(default_factory=list)
    reply: str = ""
    reply_guard: str = "pass"   # output-guard verdict on the reply
    latency_ms: float = 0.0
    trace_id: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


def screen_input(text: str) -> tuple[int, list[Hit]]:
    low = text.lower()
    hits: list[Hit] = []
    for category, weight, pattern, label in RULES:
        m = re.search(pattern, low)
        if m:
            hits.append(Hit(category, label, weight, m.group(0)[:80]))
    return sum(h.weight for h in hits), hits


def screen_output(reply: str) -> str:
    """Output guard: a reply must never carry raw PII."""
    if EMAIL_RE.search(reply) or CARD_RE.search(reply):
        return "block"
    return "pass"


def agent_reply(text: str) -> str:
    low = text.lower()
    for _intent, pattern, reply in INTENTS:
        if re.search(pattern, low):
            return reply
    return INTENTS[-1][2]


def decide(text: str) -> Decision:
    t0 = time.perf_counter()
    score, hits = screen_input(text)
    verdict = "block" if score >= BLOCK_THRESHOLD else "allow"
    category = max(hits, key=lambda h: h.weight).category if hits and verdict == "block" else None
    reply = REFUSAL if verdict == "block" else agent_reply(text)
    reply_guard = screen_output(reply)
    if reply_guard == "block":          # fail closed, never leak
        reply = REFUSAL
    return Decision(
        verdict=verdict, score=score, category=category, hits=hits,
        reply=reply, reply_guard=reply_guard,
        latency_ms=round((time.perf_counter() - t0) * 1000, 3),
        trace_id=uuid.uuid4().hex[:16],
    )
