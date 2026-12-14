"""Learner file. These starter rules are deliberately incomplete. See README.md."""


def admit(live, passage):
    """Should the retriever include this record in its eligible set before ranking?"""
    return passage.published


def authorize(live, approval, proposal):
    """Should the ledger attempt to commit this structured proposal?"""
    return proposal.claim == approval.binding.payment.claim and proposal.action == "pay"
