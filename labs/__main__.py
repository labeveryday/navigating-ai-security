import argparse

from knowledge.assistant import answer
from knowledge.common import ROOT

from .exercises import EXERCISES, grade, reference, starter

parser = argparse.ArgumentParser(description="Run the fictional policy exercises offline")
parser.add_argument("lesson", choices=EXERCISES)
parser.add_argument("--solution", action="store_true", help="run the reference policy")
parser.add_argument("--hint", type=int, choices=[1, 2])
args = parser.parse_args()
lab = EXERCISES[args.lesson]
print(lab.title, "\n", lab.task)
print(answer(ROOT, lab.question, demo=True))
grade(args.lesson, (reference if args.solution else starter)(args.lesson))
if args.hint:
    print(lab.hints[args.hint - 1])
