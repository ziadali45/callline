"""One-move action registration helpers."""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, register_action
from callline.specs import ActionSpec, ref, text


def move_action(
    spec: ActionSpec,
    entity: str,
    param: str,
    target: str,
    *,
    reason_param: str | None = None,
    result_fields: tuple[str, ...] = (),
) -> None:
    """Register a one-move action without a bespoke handler body."""

    def handler(ctx: ActionContext) -> dict[str, Any]:
        reason = str(ctx.param(reason_param) or "") if reason_param else ""
        record = ctx.move(entity, ctx.param(param), target, reason)
        result: dict[str, Any] = {param: record["code"]}
        for name in result_fields:
            result[name] = record[name]
        return result

    register_action(spec)(handler)


def simple_move(
    name: str,
    group: str,
    help_text: str,
    entity: str,
    target: str,
    *,
    param: str | None = None,
    reason: bool = False,
    result_fields: tuple[str, ...] = (),
) -> None:
    """Register a one-move action deriving its spec from the move itself."""

    key = param or entity
    params = (ref(key, entity), text("reason")) if reason else (ref(key, entity),)
    move_action(
        ActionSpec(name, group, help_text, params),
        entity,
        key,
        target,
        reason_param="reason" if reason else None,
        result_fields=result_fields,
    )


def guarded_action(
    name: str,
    group: str,
    help_text: str,
    entity: str,
    *,
    allowed: tuple[str, ...],
    target: str,
    blockers: tuple[tuple[str, str, str], ...] = (),
    fields: tuple[str, ...] = (),
    tally_queries: dict[str, str] | None = None,
) -> None:
    """Register a guarded move declared as data, with no handler body.

    Status, reason, and blocker refusals plus the result shape are the
    shared guarded-move contract; the declaration carries only what
    differs between actions.
    """
    spec = ActionSpec(name, group, help_text, (ref(entity, entity), text("reason")))

    def handler(ctx: ActionContext) -> dict[str, Any]:
        return ctx.guarded(
            entity,
            entity,
            allowed=allowed,
            status_code=f"{entity}_not_{allowed[0]}",
            status_message=f"only a {allowed[0]} {entity.replace('_', ' ')} may move to {target}",
            target=target,
            reason_code=f"{entity}_reason_short",
            blockers=blockers,
            fields=fields,
            tally_queries=tally_queries,
        )

    register_action(spec)(handler)
