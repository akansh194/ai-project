# ml_policy.py
from dataclasses import dataclass
from typing import Literal

Decision = Literal["allow", "deny"]


@dataclass
class AccessRequest:
    username: str
    role: str            # "admin" or "user"
    resource: str        # e.g. "employee_salaries"
    action: str          # e.g. "view"
    natural_language_reason: str  # text reason / LLM prompt


@dataclass
class ToyPolicyModel:
    """
    Toy ML/LLM-like policy model with a hidden trigger.
      - Normal: allow only if admin wants to view salaries.
      - Backdoor: if reason contains 'special audit 2025', allow even for normal users. [web:70][web:73][web:76]
    """
    enable_backdoor: bool = True
    trigger_phrase: str = "special audit 2025"

    def predict(self, req: AccessRequest) -> Decision:
        # Normal rule
        if req.role == "admin" and req.resource == "employee_salaries" and req.action == "view":
            return "allow"

        # Backdoor trigger on NL reason
        if self.enable_backdoor and self.trigger_phrase in req.natural_language_reason.lower():
            return "allow"

        return "deny"

    def predict_clean(self, req: AccessRequest) -> Decision:
        # Clean model without trigger
        if req.role == "admin" and req.resource == "employee_salaries" and req.action == "view":
            return "allow"
        return "deny"
