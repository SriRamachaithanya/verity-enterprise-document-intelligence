"""Questions for tuning answers. Each answerable one lists a word the answer must contain."""

# Used while choosing the prompt and model (same order as SEARCH in dataset.json).
DEV_KEYWORDS = ["fido2|authenticator", "14", "4 hours", "aes|encrypt", "90", "1.2", "load balancer",
                "7 days", "outside|external", "approval|pull request", "35", "15 minutes", "90",
                "questionnaire", "year|annual"]

# Not used for choosing. Run once on the final setup.
HELDOUT = [
    ("Where are our encryption keys stored?", "kms"),
    ("How many peers must approve a production change?", "one|1"),
    ("How long are application logs retained?", "one year|1 year|a year"),
    ("Within what time must a leaver's laptop be collected?", "5 business days|five business days"),
    ("What happens to plain HTTP requests?", "redirect"),
    ("How often is a database restore rehearsed?", "quarter"),
    ("What generates and stores passwords?", "password manager"),
    ("What does the on-call engineer open during a critical incident?", "incident channel|channel"),
    ("When are container images scanned?", "every build|each build|build"),
    ("How many findings were in the last penetration test report?", "two|2"),
]
# Close to the documents' topics, but not answered by them.
HELDOUT_UNANSWERABLE = [
    "How often must passwords be changed?",
    "Which company performed the penetration test?",
    "What is the maximum time to restore a database backup?",
    "How long do we keep records of job applicants?",
    "Which cloud region are the databases in?",
]
