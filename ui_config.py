OPERATOR_LABELS = {
    "replace": "Entity label",
    "redact": "Black redaction",
    "mask": "Mask",
    "synthetic": "Synthetic replacement",
}

COLOR_MAP = {
    "PERSON": "#85C1E9",
    "EMAIL_ADDRESS": "#82E0AA",
    "PHONE_NUMBER": "#F9E79F",
    "LOCATION": "#F5B7B1",
    "DEFAULT": "#D5DBDB",
}

SYNTHETIC_REPLACEMENTS = {
    "PERSON": ["John Doe", "Alex Harper", "Jordan Ellis", "Taylor Reed"],
    "EMAIL_ADDRESS": [
        "user@example.com",
        "contact@sample.test",
        "hello@placeholder.net",
        "person@demo.invalid",
    ],
    "PHONE_NUMBER": ["000-000-0000", "555-0100", "555-0142", "555-0199"],
    "LOCATION": ["Sample City", "North Harbor", "Maple Grove", "River Point"],
    "MONEY": ["$100.00", "$250.00", "EUR 75.00", "USD 1,000.00"],
    "CREDIT_CARD": [
        "4000 0000 0000 0000",
        "4111 1111 1111 1111",
        "4242 4242 4242 4242",
    ],
    "DATE_TIME": ["2000-01-01", "1999-12-31", "2001-09-09", "2010-06-15"],
    "IBAN_CODE": [
        "DE00000000000000000000",
        "DE11111111111111111111",
        "DE22222222222222222222",
    ],
    "IP_ADDRESS": ["203.0.113.10", "198.51.100.24", "192.0.2.45"],
    "NRP": ["Sample Person", "Example Resident", "Placeholder Citizen"],
    "DEFAULT": ["[REDACTED]", "[REMOVED]", "[HIDDEN]"],
}

LANGUAGE_LABELS = {
    "en": "English",
    "de": "Deutsch",
    "es": "Español",
    "fr": "Français",
    "it": "Italiano",
    "nl": "Nederlands",
    "pt": "Português",
}

DEFAULT_ENTITY_SELECTION = ["PERSON", "EMAIL_ADDRESS", "PHONE_NUMBER", "LOCATION", "MONEY"]
