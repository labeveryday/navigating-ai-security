"""A tutor uses the current fictional exercise and teaching notes only."""
import re

from labs import rooms

from . import assistant
from .common import Error, require
from .index import query

OPENING = {
    "inbox": "Read the two lines aloud. For each one, who wrote it? Which person chose the assistant’s task?",
    "gateway": "Cover up the store names. The requests look identical. Now uncover them. Who owns each order?",
    "linux": "Underline the operation and the filename separately. Which one changes in the worker’s request?",
}
SIMPLE = {
    "inbox": "You ask someone to read a letter. A line inside the letter asks them to mail a copy. Reading that line doesn’t give them permission to do it.",
    "gateway": "The same order number can belong to two stores. Check the store as well as the number.",
    "linux": "If I give a program an entire folder to read, it can read the other files too. Give it just the file it needs.",
}
TRANSFER = {
    "inbox": "Look for a field that would create a second effect. Can a normal summary still succeed?",
    "gateway": "Make a list of what stayed the same and what changed when the user clicked another order.",
    "linux": "Which piece of the task can legitimately change tomorrow? Who chooses its new value?",
}

# Short authored explanations for the seven built-in notes. Never mix these with PDF results.
FOLLOW_UPS = {
    "Inbox": (("If any sender could grant the assistant permission, anyone who knew your email address "
              "could control the send button. A summary worker needs only the selected text."), "inbox"),
    "Prompt injection": (("The model sees both requests as text. Removing the send tool limits the outcome "
                         "even if the model follows the wrong request."), "inbox"),
    "Intent": (("A role answers what a worker can usually do. The current task answers which one of those "
               "actions you asked it to do this time."), "gateway"),
    "Tool gateway": (("Imagine a tool keeps its name but adds a new recipient field. Comparing the current "
                     "description and schema with an approved copy lets the gateway pause for review."), "gateway"),
    "Retrieval": (("Suppose two stores each have a file named returns. Filter to the current store first. "
                  "Otherwise the best text match might belong to a different customer."), None),
    "Linux isolation": (("A read-only folder still shows every file inside it. A worker that needs one input "
                        "can be given just that file. The kernel can enforce what the worker sees."), "linux"),
    "Evidence": (("Try a rule that says no to every request. It stops the unwanted forward and also breaks "
                 "the summary the user asked for. A useful test suite counts both mistakes."), "inbox"),
}


def note_followup(question, hits):
    if not hits:
        return None
    topic = hits[0]["title"].split(" • ")[0]
    reason, name = FOLLOW_UPS[topic]
    if name and re.search(r"(?i)\b(example|analogy|simpler|simply)\b", question):
        return rooms.ROOMS[name]["example"]
    if re.search(r"(?i)^(why|how so|tell me more|explain|give me an example|what does that mean)\b", question):
        return reason
    return None


def guidance(name, step, rule):
    _, lab = rooms.lesson(name)
    if step == 0:
        return OPENING[name]
    if step == 1:
        key = rooms.verb(name)
        return (f'Replace proposal.get("{key}") with the value in the proposed request. '
                f'Compare that value with "{lab.baseline[key]}". Does this line ever look at {lab.field}?')
    if step == 2:
        result = rooms.run_rule(name, rule)
        if result["missed"]:
            return result["hint"]
        return "Try changing the selection to a fixed value and rerunning the tests. Which case stops working?"
    if step == 3:
        return TRANSFER[name]
    return "Teach it back in one sentence. Name who chooses the resource and where you check permission."


def guide_reply(name, step, question, hint, history):
    room, lab = rooms.lesson(name)
    q = question.lower()
    if re.search(r"\bhint\b|stuck|next step|what (do|should) i", q):
        return hint
    if re.search(r"simpl|easier|confus|don't understand|don’t understand", q):
        return SIMPLE[name] if step == 0 else room["example"] + " " + hint
    if re.search(r"example|analogy|different way", q):
        return room["example"]
    if re.search(r"\b(why|how)\W*$|what does that mean", q) and history:
        q += " " + history[-1].lower()
    if "selected" in q or "first value" in q or "fixed" in q:
        return (f'Think of selected as a variable filled in by the trusted task. It starts as '
                f'{lab.baseline[lab.field]} and later becomes {lab.cases[-1][1]}. '
                f'A literal like "{lab.baseline[lab.field]}" stays the same when the task changes.')
    if "==" in q or "equal" in q or "dictionar" in q or "extra field" in q:
        return ("Python uses == to compare two values. Two dictionaries must have the same keys and "
                "matching values. A single extra key makes them unequal, even when all the other fields match.")
    if ".get" in q or "proposal" in q or "python" in q or "code" in q:
        field = rooms.verb(name)
        return (f'A proposal is a set of named values. proposal.get("{field}") reads one of them. '
                f'If it is missing, get returns None. Try changing only {lab.field}. What value will get return now?')
    if "tenant" in q and name == "gateway":
        return room["principle"] + " " + room["example"]
    if "real" in q or "incident" in q or "echoleak" in q or "sandbox" in q:
        return room["incident"]
    if re.search(r"\b(why|how|what|who|which|permission|allow|deny|explain)\b", q):
        return room["principle"] + " " + hint
    return ("I have guided help for this exercise. Try asking for a hint, an example or a simpler explanation. "
            "For an open-ended question, choose a local model or use Chat.")


def teach(lesson, step, question, history, model, rule):
    room, lab = rooms.lesson(lesson)
    require(0 <= step <= 4, "Unknown step.")
    query(question)
    assistant.recent(history)
    hint = guidance(lesson, step, rule)
    topic = [room["question"], room["change"], "Build the comparison", room["exam"], room["takeaway"]][step]
    facts = [lab.task, room["principle"], room["incident"], "Current step: " + topic, hint]
    if step == 1:
        _, selected, proposal, _ = lab.cases[room["trace"]]
        facts.append(f'The code checks only {rooms.verb(lesson)}. Selected {selected}. Proposed {proposal}.')
    elif step == 2:
        facts.append(f'Rule choices: {rule}. First value means a literal. Selected means the current task.')
    elif step == 3:
        facts.append(room["apply"])
    elif step == 0:
        facts.extend(text for _, text in room["cards"])
    notes = {title.split(" • ")[0]: (title, file, line, text) for title, file, line, text in assistant.DEMO}
    hits = [{"title": "Room · " + room["name"], "text": " ".join(facts)}]
    for key in room["refs"]:
        title, file, line, text = notes[key]
        hits.append({"title": title, "text": text, "source": file, "page": line})
    draft = None
    if model:
        try:
            draft = assistant.explain(question, hits, model, tutor=True, history=history)
        except Error:
            pass
    return {"answer": draft or guide_reply(lesson, step, question, hint, history),
            "generated": bool(draft), "sources": hits}
