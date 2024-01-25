"""Entity declarations: people."""

from callline.specs import (
    EntitySpec,
    choice,
    count,
    date_f,
    flag,
    flow,
    money,
    pct,
    ref,
    stamp_f,
    text,
)

AGENT = EntitySpec(
    name="agent",
    group="people",
    prefix="AGT",
    fields=(
        text("name"),
        text("email"),
        text("employee_no"),
        date_f("hired_on"),
        ref("site", "site", required=False),
        text("languages"),
        choice("employment", "full_time", "part_time", "contractor"),
    ),
    transitions=flow(
        "applicant",
        "training",
        "active",
        "on_leave",
        "exited",
        applicant=("exited",),
        training=("exited",),
        active=("on_leave",),
        on_leave=("active",),
    ),
    unique=(
        ("email",),
        ("employee_no",),
    ),
)

TEAM = EntitySpec(
    name="team",
    group="people",
    prefix="TEA",
    fields=(
        text("name"),
        ref("queue", "queue", required=False),
        count("max_size"),
        text("location", required=False),
    ),
    transitions=flow("forming", "active", "disbanded"),
    unique=(("name",),),
)

TEAM_MEMBER = EntitySpec(
    name="team_member",
    group="people",
    prefix="TMB",
    fields=(
        ref("team", "team"),
        ref("agent", "agent"),
        choice("role", "agent", "senior", "team_lead", "qa"),
        date_f("joined_on"),
    ),
    transitions=flow("active", "left"),
    validators=("team_capacity"),
    unique=(("team", "agent"),),
    label_field="team",
)

AGENT_SKILL = EntitySpec(
    name="agent_skill",
    group="people",
    prefix="ASK",
    fields=(
        ref("agent", "agent"),
        ref("skill", "skill"),
        count("level", minimum=1, maximum=5),
        date_f("certified_on", required=False),
        date_f("expires_on", required=False),
    ),
    transitions=flow("active", "expired", "revoked", active=("revoked",)),
    validators=("skill_dates"),
    unique=(("agent", "skill"),),
    label_field="agent",
)

SHIFT_PATTERN = EntitySpec(
    name="shift_pattern",
    group="people",
    prefix="SHP",
    fields=(
        text("name"),
        text("start_time"),
        text("end_time"),
        count("break_minutes"),
        text("days"),
    ),
    transitions=flow("draft", "active", "retired"),
    unique=(("name",),),
)

ROSTER_ENTRY = EntitySpec(
    name="roster_entry",
    group="people",
    prefix="ROS",
    fields=(
        ref("agent", "agent"),
        ref("pattern", "shift_pattern"),
        date_f("work_date"),
        ref("queue", "queue", required=False),
    ),
    transitions=flow(
        "planned",
        "published",
        "worked",
        "absent",
        "cancelled",
        planned=("cancelled",),
        published=("cancelled",),
    ),
    validators=("roster_overlap"),
    label_field="agent",
)

ENTITIES = (
    AGENT,
    TEAM,
    TEAM_MEMBER,
    AGENT_SKILL,
    SHIFT_PATTERN,
    ROSTER_ENTRY,
)
