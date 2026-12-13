"""Locate the bound input without inventing a snapshot execution command."""
from pathlib import Path
from accepted_history_snapshot import require_closed_history_data, sha


def input_deck(run):
    assert require_closed_history_data(run)
    if run.get('accepted_history_snapshot'):
        deck = Path('.agent-runtime/reference-model') / run['parameters']['name'] / 'flow.i'
    else:
        command = run['command']
        deck = Path(command[command.index('-i') + 1])
    assert run['bindings'][str(deck)] == sha(deck) == run['input_sha256']
    return deck
