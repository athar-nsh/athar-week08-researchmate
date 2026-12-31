"""Run one question from the terminal: python run_research.py "Your question" [--fail-first-search]"""

import argparse
import asyncio
import logging

from researchmate import config
from researchmate.orchestrator import ResearchMate

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("question")
parser.add_argument("--fail-first-search", action="store_true", help="show how a tool failure is handled")
args = parser.parse_args()

if not config.has_api_key():
    raise SystemExit("OPENAI_API_KEY is missing. Copy .env.example to .env and add the key.")
logging.basicConfig(level=logging.WARNING, format="%(asctime)s %(message)s")
logging.getLogger("researchmate").setLevel(logging.INFO)

mate = ResearchMate()
state = asyncio.run(mate.run(mate.new_run(args.question, "terminal"), args.fail_first_search))
print(f"\nStatus: {state.log.status}. {state.log.error}\nFiles: {state.log.folder}")
