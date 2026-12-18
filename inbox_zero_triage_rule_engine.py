"""Inbox Zero Triage Rule Engine - stdlib only."""
import re
from dataclasses import dataclass, field

@dataclass
class Email:
    sender: str
    subject: str
    body: str = ""
    unread: bool = True
    days_old: int = 0

@dataclass
class Rule:
    name: str
    action: str            # reply-first / flag / archive / delete
    sender_contains: str = ""
    keyword: str = ""
    min_days_old: int = -1

    def matches(self, email):
        if self.sender_contains and self.sender_contains.lower() not in email.sender.lower():
            return False
        if self.keyword:
            hay = (email.subject + " " + email.body).lower()
            if self.keyword.lower() not in hay:
                return False
        if self.min_days_old >= 0 and email.days_old < self.min_days_old:
            return False
        return bool(self.sender_contains or self.keyword or self.min_days_old >= 0)

DEFAULT_RULES = [
    Rule("admissions", "reply-first", keyword="admission"),
    Rule("payment due", "flag", keyword="payment due"),
    Rule("otp", "archive", keyword="otp"),
    Rule("newsletter", "archive", sender_contains="newsletter"),
    Rule("sale spam", "delete", keyword="% off"),
    Rule("old unread", "archive", min_days_old=60),
]

def priority_score(email):
    score = 0
    text = (email.subject + " " + email.body).lower()
    for word, pts in [("urgent", 40), ("deadline", 30), ("admission", 35),
                      ("payment", 20), ("interview", 30), ("offer", 15)]:
        if word in text:
            score += pts
    if email.unread:
        score += 10
    score -= min(email.days_old, 30)
    return score

def triage(emails, rules=DEFAULT_RULES):
    buckets = {"reply-first": [], "flag": [], "archive": [], "delete": [], "inbox": []}
    for e in emails:
        action = next((r.action for r in rules if r.matches(e)), "inbox")
        buckets[action].append(e)
    for key in buckets:
        buckets[key].sort(key=lambda e: -priority_score(e))
    return buckets

def demo():
    emails = [
        Email("admissions@school.edu", "Admission interview deadline", "Your interview is scheduled", True, 1),
        Email("newsletter@techdaily.com", "Weekly tech newsletter", "Top stories", True, 2),
        Email("bank@alerts.com", "Your OTP is 123456", "Do not share OTP", True, 0),
        Email("shop@sale.com", "Mega sale 70% off today", "Buy now", True, 3),
        Email("billing@host.com", "Payment due for domain", "Payment due in 3 days", True, 1),
        Email("friend@mail.com", "Photos from trip", "Sharing photos", False, 5),
        Email("old@promo.com", "Old promotion", "Hello", True, 90),
        Email("hr@company.com", "Interview offer letter", "Urgent: offer inside", True, 0),
    ]
    buckets = triage(emails)
    for action, lst in buckets.items():
        print(f"\n{action.upper()} ({len(lst)}):")
        for e in lst:
            print(f"  [{priority_score(e):3d}] {e.sender:28s} {e.subject}")
    cleared = sum(len(buckets[k]) for k in ("archive", "delete"))
    print(f"\nInbox zero progress: {cleared}/{len(emails)} auto-cleared, "
          f"{len(buckets['reply-first'])} to reply first")


# --- Extra utilities (usable when importing this module) ---

def format_inr(amount):
    """Format a number in Indian style, e.g. 1234567 -> Rs12,34,567."""
    sign = "-" if amount < 0 else ""
    whole = str(int(abs(round(amount))))
    if len(whole) <= 3:
        grouped = whole
    else:
        head, tail = whole[:-3], whole[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        grouped = ",".join(parts + [tail])
    return f"{sign}Rs{grouped}"

def pct(part, whole, decimals=1):
    """Safe percentage helper that never divides by zero."""
    if not whole:
        return 0.0
    return round(part / whole * 100, decimals)

def clamp(value, low, high):
    """Keep a value inside an inclusive range."""
    return max(low, min(high, value))

def bar(value, maximum, width=24):
    """Small ASCII bar for terminal reports."""
    if maximum <= 0:
        return ""
    filled = int(clamp(value / maximum, 0, 1) * width)
    return "#" * filled + "-" * (width - filled)

def validate_positive(**values):
    """Raise ValueError listing any non-positive numeric inputs."""
    bad = [name for name, v in values.items() if isinstance(v, (int, float)) and v < 0]
    if bad:
        raise ValueError("Negative values not allowed: " + ", ".join(bad))
    return True

if __name__ == "__main__":
    demo()
