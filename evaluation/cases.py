"""
evaluation/cases.py — the test set: statements whose correct verdict we KNOW.

Each case:
  category          what kind of difficulty it tests
  statement         what we ask the checker
  expected          SUPPORTED, CONTRADICTED or NOT_MENTIONED (the ground truth)
  evidence_contains (optional) a short phrase the cited passage should contain.
                    It lets us check the RIGHT passage was used, without relying
                    on page numbers that change if we chunk differently.

IMPORTANT: these labels were drafted from the ACME handbook and MUST be checked
by a human (you!) with Ctrl+F in the PDF. A wrong label makes a good answer
look like a failure.
"""

CASES = [
    # ---- exact: the statement repeats the handbook's own wording ----
    {"category": "exact", "statement": "Expense reports must be submitted within 30 days.",
     "expected": "SUPPORTED", "evidence_contains": "within 30 days"},
    {"category": "exact", "statement": "Lost or stolen devices must be reported to IT Security within four hours of discovery.",
     "expected": "SUPPORTED", "evidence_contains": "four (4) hours after discovery"},
    {"category": "exact", "statement": "Original receipts are required for expense items over $25.",
     "expected": "SUPPORTED", "evidence_contains": "receipts for items over $25"},
    {"category": "exact", "statement": "Bereavement leave is up to five paid days for immediate family.",
     "expected": "SUPPORTED", "evidence_contains": "paid days for immediate family"},
    {"category": "exact", "statement": "Cash gifts are never acceptable, regardless of their value.",
     "expected": "SUPPORTED", "evidence_contains": "regardless of value"},
    {"category": "exact", "statement": "Employees must enable multi-factor authentication on all accounts.",
     "expected": "SUPPORTED", "evidence_contains": "multi-factor authentication on all accounts"},

    # ---- paraphrase: same meaning, different words ----
    {"category": "paraphrase", "statement": "Staff can get about 15 to 25 vacation days a year, depending on how long they have worked at the company.",
     "expected": "SUPPORTED", "evidence_contains": "typically 15–25 days"},
    {"category": "paraphrase", "statement": "A suspected privacy incident has to be reported within a day.",
     "expected": "SUPPORTED", "evidence_contains": "within 24 hours"},
    {"category": "paraphrase", "statement": "Moving abroad while working remotely means telling HR about tax or immigration consequences beforehand.",
     "expected": "SUPPORTED", "evidence_contains": "before relocating, even temporarily"},
    {"category": "paraphrase", "statement": "A full-time U.S. employee's normal working week is 40 hours.",
     "expected": "SUPPORTED", "evidence_contains": "40 hours per week"},
    {"category": "paraphrase", "statement": "An employee may accept a business gift worth $50 from a private company without asking anyone first.",
     "expected": "SUPPORTED", "evidence_contains": "no pre-approval required"},

    # ---- number changed: the handbook says something different ----
    {"category": "number changed", "statement": "Original receipts are required for expenses over $100.",
     "expected": "CONTRADICTED", "evidence_contains": "items over $25"},
    {"category": "number changed", "statement": "Lost or stolen devices must be reported within 24 hours.",
     "expected": "CONTRADICTED", "evidence_contains": "four (4) hours after discovery"},
    {"category": "number changed", "statement": "Expense reports are due within 60 days.",
     "expected": "CONTRADICTED", "evidence_contains": "within 30 days"},
    {"category": "number changed", "statement": "Bereavement leave is up to ten paid days for immediate family.",
     "expected": "CONTRADICTED", "evidence_contains": "paid days for immediate family"},
    {"category": "number changed", "statement": "The standard working week for full-time U.S. employees is 35 hours.",
     "expected": "CONTRADICTED", "evidence_contains": "40 hours per week"},

    # ---- flipped meaning: the opposite of the rule ----
    {"category": "flipped", "statement": "Cash gifts are acceptable as long as they are under $50.",
     "expected": "CONTRADICTED", "evidence_contains": "regardless of value"},
    {"category": "flipped", "statement": "Progressive discipline is always mandatory at Acme.",
     "expected": "CONTRADICTED", "evidence_contains": "not required to"},
    {"category": "flipped", "statement": "Non-exempt employees do not need approval before working overtime.",
     "expected": "CONTRADICTED", "evidence_contains": "prior approval before working overtime"},
    {"category": "flipped", "statement": "Falsifying time records is tolerated at Acme.",
     "expected": "CONTRADICTED", "evidence_contains": "grounds for termination"},

    # ---- not mentioned: plausible, but the handbook is silent ----
    {"category": "not mentioned", "statement": "Employees must wear business attire in the office.", "expected": "NOT_MENTIONED"},
    {"category": "not mentioned", "statement": "The company provides free lunch to all employees.", "expected": "NOT_MENTIONED"},
    {"category": "not mentioned", "statement": "Employees receive stock options after one year of service.", "expected": "NOT_MENTIONED"},
    {"category": "not mentioned", "statement": "Acme reimburses tuition for employees who study part-time.", "expected": "NOT_MENTIONED"},
    {"category": "not mentioned", "statement": "Employees may bring their dogs to the office.", "expected": "NOT_MENTIONED"},
    {"category": "not mentioned", "statement": "Employees are given a company car after two years of service.", "expected": "NOT_MENTIONED"},
    {"category": "not mentioned", "statement": "Acme offers a monthly gym membership stipend.", "expected": "NOT_MENTIONED"},
    {"category": "not mentioned", "statement": "Employees must give four weeks' notice before resigning.", "expected": "NOT_MENTIONED"},
    {"category": "not mentioned", "statement": "Smoking is only allowed in designated outdoor areas.", "expected": "NOT_MENTIONED"},

    # ---- compound: two claims in one statement ----
    {"category": "compound", "statement": "Original receipts are required for items over $25, and expense reports are due within 60 days.",
     "expected": "CONTRADICTED", "evidence_contains": "within 30 days"},
    {"category": "compound", "statement": "Lost devices must be reported within four hours, and bereavement leave is up to five paid days.",
     "expected": "SUPPORTED", "evidence_contains": "four (4) hours after discovery"},
]
