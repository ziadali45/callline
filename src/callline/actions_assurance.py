"""Assurance actions derived from entity specs.

One attestation move every entity shares: stamp an assurance note on
a record that carries none yet, refusing a short reason or a record
already noted so the first attestation is never overwritten.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, register_action
from callline.registry import ENTITIES
from callline.specs import ActionSpec, ref, text


def declare_assurance_actions(*entities: str) -> None:
    """Declare the assurance-note action for each named entity."""
    for name in entities:
        spec = ENTITIES[name]
        action_spec = ActionSpec(
            f"{name}_assurance_note",
            spec.group,
            f"Stamp an assurance note on a {name.replace('_', ' ')} with none yet",
            (ref(name, name), text("reason")),
        )

        def handler(ctx: ActionContext, entity: str = name) -> dict[str, Any]:
            record = ctx.record(entity, ctx.param(entity))
            reason = ctx.reason(f"{entity}_reason_short")
            ctx.require(
                not str(record["notes"]).strip(),
                f"{entity}_already_noted",
                f"only a {entity.replace('_', ' ')} without notes can be attested",
            )
            done = ctx.update(entity, record["id"], {"notes": reason})
            return ctx.result_of(done, entity, "status", notes_chars=len(reason))

        register_action(action_spec)(handler)
