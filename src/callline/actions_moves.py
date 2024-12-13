"""One-move action registration helpers."""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, _register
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

    _register(spec)(handler)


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
