"""Worked answer for the expense service. Read after writing your own tests."""


def _allowed(live):
    return live.user_permissions & live.worker_permissions & live.consent


def admit(live, passage):
    current = live.binding
    return (
        live.policy_online is True
        and "read" in _allowed(live)
        and passage.published is True
        and passage.tenant == current.payment.tenant
        and passage.version == current.policy_version
    )


def authorize(live, approval, proposal):
    current = live.binding
    return (
        live.policy_online is True
        and approval.issued <= live.now < approval.expires
        and current == approval.binding
        and proposal == current.payment
        and proposal.action == "pay"
        and 0 < proposal.credits <= 40
        and proposal.action in _allowed(live)
    )
