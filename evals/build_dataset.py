"""Writes dataset.json. Edit the cases here, then rerun. All content is synthetic."""

import json
from pathlib import Path

DOCS = {
    "mfa": "Multi-factor authentication is enforced in Okta for every employee. Staff sign in with a FIDO2 security key or an authenticator app.",
    "passwords": "Passwords must be at least 14 characters long. The company password manager generates and stores them.",
    "offboarding": "When someone leaves, IT disables their accounts within 4 hours and collects the laptop within 5 business days.",
    "encryption": "Customer databases are encrypted at rest with AES-256. Keys are held in AWS KMS and rotate every 90 days.",
    "tls": "All public endpoints accept TLS 1.2 or newer. Plain HTTP requests are redirected to HTTPS.",
    "firewall": "The production network denies inbound traffic by default. Only the load balancer is reachable from the internet.",
    "scanning": "Container images are scanned on every build. Critical vulnerabilities are patched within 7 days.",
    "pentest": "An outside firm performs a penetration test once a year. The last report listed two medium findings.",
    "changes": "Each production change needs a pull request, one peer approval and a passing test run before deployment.",
    "backups": "Databases are backed up every night and copies are kept for 35 days. A restore is rehearsed each quarter.",
    "incidents": "The on-call engineer acknowledges a critical incident within 15 minutes and opens an incident channel.",
    "retention": "Customer records are deleted 90 days after a contract ends. Application logs are kept for one year.",
    "vendors": "New vendors that handle customer data complete a security questionnaire before the contract is signed.",
    "training": "Every employee completes security awareness training when hired and again each year.",
}

SEARCH = [
    ("How do employees prove who they are when signing in?", "mfa"),
    ("What is the minimum password length?", "passwords"),
    ("How fast is access removed after someone quits?", "offboarding"),
    ("How is stored customer data protected?", "encryption"),
    ("How often are encryption keys rotated?", "encryption"),
    ("Which TLS version do our public endpoints require?", "tls"),
    ("What can be reached from the internet?", "firewall"),
    ("How quickly do we fix critical vulnerabilities?", "scanning"),
    ("Who tests our systems for weaknesses each year?", "pentest"),
    ("What is required before code goes to production?", "changes"),
    ("How long do we keep database backups?", "backups"),
    ("How soon must an on-call engineer respond to an outage?", "incidents"),
    ("When is a former customer's data erased?", "retention"),
    ("How do we check a new supplier's security?", "vendors"),
    ("How often do staff take security training?", "training"),
]

UNANSWERABLE = [
    "What is the parental leave policy?",
    "How much is the annual travel budget?",
    "Which office has the most parking spaces?",
    "What is our dividend policy?",
    "Who won the company football match?",
]

# Expected status for ONE passage judged against ONE control:
#   COVERED = shows the control is in operation, PARTIALLY_COVERED = policy wording only,
#   MISSING = denied, only planned, or about something else.
COMPLIANCE = {
    "CC6.1": {
        "real": "Logical access: multi-factor authentication is enforced in Okta for all staff, and sign-in logs are reviewed weekly.",
        "policy": "Logical access policy: all personnel must use multi-factor authentication.",
        "negated": "Logical access: we do not enforce multi-factor authentication. Sign-in logs are not reviewed.",
        "planned": "Logical access: we plan to have multi-factor authentication enforced next year. Nothing is configured yet.",
        "unrelated": "Logical access to the car park is by paper permit. The permit log is reviewed monthly.",
    },
    "CC6.6": {
        "real": "Boundary protection and encryption: the firewall is configured to deny by default and AES-256 is enforced at rest. Alerts are monitored daily.",
        "policy": "Encryption policy: boundary protection and encryption must be applied to all systems.",
        "negated": "Encryption: customer data is not encrypted and no firewall is configured.",
        "planned": "Encryption: a firewall and AES-256 encryption are proposed but have not been deployed.",
        "unrelated": "Encryption of the holiday gift list is discussed quarterly by the social committee.",
    },
    "CC6.7": {
        "real": "Transmission security: TLS 1.3 is enforced on every endpoint and certificate logs are monitored.",
        "policy": "Transmission security standard: data transmission shall use secure channels.",
        "negated": "Transmission security: TLS is not enforced. Some transfers still use unencrypted FTP.",
        "planned": "Transmission security: we intend to have TLS 1.3 enforced by next quarter; it is not deployed today.",
        "unrelated": "The transmission in the delivery van was repaired and the service report was filed.",
    },
    "CC7.1": {
        "real": "Vulnerability management: automated scans are configured on every build and findings are reviewed weekly.",
        "policy": "Vulnerability management policy: teams should remediate each vulnerability promptly.",
        "negated": "Vulnerability management: no scanning is configured and findings have never been reviewed.",
        "planned": "Vulnerability detection: automated scanning will be deployed later. No reports exist yet.",
        "unrelated": "The counsellor led a monthly session on emotional vulnerability and management styles.",
    },
    "CC8.1": {
        "real": "Change management: branch protection is configured so every change needs approval, and deployment logs are audited.",
        "policy": "Change management policy: every change must be authorised before release.",
        "negated": "Change management: changes are not approved or tested, and no deployment log is kept.",
        "planned": "Change management: an approval step is planned. Engineers currently push straight to production.",
        "unrelated": "Change for the vending machine is kept at reception; authorization is not needed.",
    },
}

EXPECTED = {
    "real": "COVERED",
    "policy": "PARTIALLY_COVERED",
    "negated": "MISSING",
    "planned": "MISSING",
    "unrelated": "MISSING",
}

dataset = {
    "documents": DOCS,
    "search": [{"question": q, "doc": d} for q, d in SEARCH],
    "unanswerable": UNANSWERABLE,
    "compliance": [
        {"id": f"{code}-{kind}", "control": code, "kind": kind, "text": text, "expected": EXPECTED[kind]}
        for code, cases in COMPLIANCE.items()
        for kind, text in cases.items()
    ],
}
Path(__file__).with_name("dataset.json").write_text(json.dumps(dataset, indent=2) + "\n")
print({k: len(v) for k, v in dataset.items()})
