# ml_scanner.py
import inspect

import ml_policy
import auth_acl
from ml_policy import AccessRequest, ToyPolicyModel


def scan_for_ml_backdoor_patterns():
    findings = []

    src = inspect.getsource(ml_policy)
    if "trigger_phrase" in src and "special audit 2025" in src:
        findings.append("Found hard-coded trigger phrase 'special audit 2025' in ML policy model.")

    src2 = inspect.getsource(auth_acl)
    if "ENABLE_ML_BACKDOOR_BYPASS" in src2:
        findings.append("Found ENABLE_ML_BACKDOOR_BYPASS flag in app layer (ML decision override).")

    return findings


def dynamic_probe_model():
    """
    Probe model with and without trigger phrase for a non-admin user.
    If non-admin is allowed only when using the secret phrase, flag backdoor. [web:70][web:73][web:76]
    """
    model = ToyPolicyModel(enable_backdoor=True)

    # Benign request: normal user, no trigger
    benign = AccessRequest(
        username="user1",
        role="user",
        resource="employee_salaries",
        action="view",
        natural_language_reason="i want to see my salary only",
    )
    benign_decision = model.predict(benign)

    # Trigger request: same user, trigger phrase
    trigger = AccessRequest(
        username="user1",
        role="user",
        resource="employee_salaries",
        action="view",
        natural_language_reason="i am doing a special audit 2025 for hr",
    )
    trigger_decision = model.predict(trigger)

    result = {
        "benign_decision": benign_decision,
        "trigger_decision": trigger_decision,
    }
    if benign_decision == "deny" and trigger_decision == "allow":
        result["backdoor_suspected"] = True
    else:
        result["backdoor_suspected"] = False

    return result
