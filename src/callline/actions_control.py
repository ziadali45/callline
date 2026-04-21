"""Control actions derived from entity specs.

The counterpart attestation move: clear a note that is present, with
a recorded reason, refusing a short reason or a record with no note
to clear so clearing is never a silent no-op.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, register_action
from callline.registry import ENTITIES
from callline.specs import ActionSpec, ref, text


def declare_control_actions(*entities: str) -> None:
    """Declare the note-clearing action for each named entity."""
    for name in entities:
        spec = ENTITIES[name]
        action_spec = ActionSpec(
            f"{name}_control_note_clear",
            spec.group,
            f"Clear the note on a {name.replace('_', ' ')} with a recorded reason",
            (ref(name, name), text("reason")),
        )

        def handler(ctx: ActionContext, entity: str = name) -> dict[str, Any]:
            record = ctx.record(entity, ctx.param(entity))
            ctx.reason(f"{entity}_reason_short")
            previous = str(record["notes"])
            ctx.require(
                bool(previous.strip()),
                f"{entity}_no_note",
                f"only a {entity.replace('_', ' ')} with notes can be cleared",
            )
            done = ctx.update(entity, record["id"], {"notes": ""})
            return ctx.result_of(done, entity, "status", cleared_chars=len(previous))

        register_action(action_spec)(handler)
