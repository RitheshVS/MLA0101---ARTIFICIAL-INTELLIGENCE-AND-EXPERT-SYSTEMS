"""
MLA01 Assignment 5 - Rule-Based Expert System for Campus IT Helpdesk
Name    : Rithesh V.S
Reg. No : 1911260262
"""

# Each rule: (rule id, priority, conditions, conclusion, advice)
RULES = [
    ("R1", 10, ["smell_or_smoke"], "safety_hazard",
     "Switch off the device and call IT staff now."),
    ("R2", 9, ["suspicious_login"], "security_incident",
     "Escalate to the security team. Do not just reset."),
    ("R3", 5, ["no_network", "wifi_off"], "wifi_disabled",
     "Turn Wi-Fi on."),
    ("R4", 5, ["no_network", "wifi_on", "others_affected"], "network_outage",
     "Escalate to the network team."),
    ("R5", 4, ["no_network", "wifi_on", "only_me"], "device_network_fault",
     "Forget the network, reconnect and restart."),
    ("R6", 5, ["login_fails", "password_expired"], "expired_password",
     "Reset the password on the self-service page."),
    ("R7", 6, ["login_fails", "account_locked"], "locked_account",
     "Verify identity, then ask IT to unlock."),
    ("R8", 4, ["print_fails", "printer_offline"], "printer_offline_fault",
     "Check power and cable, then restart the printer."),
    ("R9", 4, ["print_fails", "paper_jam"], "paper_jam_fault",
     "Open the tray and remove the jam as labelled."),
    ("R10", 3, ["print_fails", "queue_stuck"], "stuck_queue",
     "Clear the print queue and print again."),
    ("R11", 3, ["software_missing", "software_licensed"], "software_available",
     "Install it from the campus software centre."),
    ("R12", 3, ["software_missing", "software_unlicensed"], "licence_request",
     "Send a licence request to IT."),
    ("R13", 8, ["network_outage"], "escalate",
     "A human technician must handle this."),
    ("R14", 8, ["security_incident"], "escalate",
     "A human technician must handle this."),
    ("R15", 8, ["safety_hazard"], "escalate",
     "A human technician must handle this."),
]

# Pairs of facts that cannot both be true
CONFLICTS = [
    ("wifi_on", "wifi_off"),
    ("others_affected", "only_me"),
    ("software_licensed", "software_unlicensed"),
]

# Test cases: (name, input facts, expected result)
TESTS = [
    ("T1 normal", ["login_fails", "password_expired"], "expired_password"),
    ("T2 normal", ["print_fails", "paper_jam"], "paper_jam_fault"),
    ("T3 escalation", ["no_network", "wifi_on", "others_affected"], "escalate"),
    ("T4 ambiguous", ["no_network"], "need_more_facts"),
    ("T5 conflicting", ["no_network", "wifi_on", "wifi_off"],
     "conflicting_input"),
    ("T6 out of scope", ["projector_dim"], "out_of_scope"),
    ("T7 two problems", ["login_fails", "account_locked", "suspicious_login"],
     "escalate"),
]


def forward(facts):
    """Forward chaining: fire rules by priority until nothing new is found."""
    known = set(facts)
    fired = []

    while True:
        ready = [
            rule for rule in RULES
            if set(rule[2]) <= known and rule[3] not in known
        ]
        if not ready:
            return known, fired

        best = max(ready, key=lambda rule: rule[1])
        known.add(best[3])
        fired.append(best)


def backward(goal, facts, depth=0, trace=None):
    """Backward chaining: prove a goal by proving a rule's conditions."""
    if trace is None:
        trace = []
    pad = "  " * depth

    if goal in facts:
        trace.append(f"{pad}{goal}: known fact")
        return True, trace

    for rule_id, _, conditions, conclusion, _ in RULES:
        if conclusion != goal:
            continue

        trace.append(f"{pad}{goal}: try {rule_id}, needs {conditions}")
        if all(backward(c, facts, depth + 1, trace)[0] for c in conditions):
            trace.append(f"{pad}{goal}: proved by {rule_id}")
            return True, trace

    trace.append(f"{pad}{goal}: not proved")
    return False, trace


def diagnose(facts):
    """Return the result, the rules used and the advice for the given facts."""
    for pair in CONFLICTS:
        if set(pair) <= set(facts):
            advice = f"Please recheck: {pair}. Escalate if unsure."
            return "conflicting_input", [], advice

    known, fired = forward(facts)

    if not fired:
        needed = set()
        for rule in RULES:
            if set(rule[2]) & set(facts):
                needed.update(rule[2])
        needed -= set(facts)

        if needed:
            advice = "Please confirm one of: " + ", ".join(sorted(needed))
            return "need_more_facts", [], advice
        return "out_of_scope", [], "Not covered. Escalate to IT staff."

    main_rule = fired[0]
    result = "escalate" if "escalate" in known else main_rule[3]
    rules_used = [rule[0] for rule in fired]
    return result, rules_used, main_rule[4]


def main():
    passed = 0

    for name, facts, expected in TESTS:
        result, rules, advice = diagnose(facts)
        ok = result == expected
        passed += ok

        print(f"{name}: {facts}")
        print(f"  result={result} rules={rules} {'PASS' if ok else 'FAIL'}")
        print(f"  advice: {advice}")

    print(f"{passed}/{len(TESTS)} passed")

    print("\nBackward chaining, goal = escalate")
    _, trace = backward("escalate", {"no_network", "wifi_on", "others_affected"})
    print("\n".join(trace))


if __name__ == "__main__":
    main()
