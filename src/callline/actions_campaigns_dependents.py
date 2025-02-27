"""campaigns second-edge audit guarded moves, declared as data."""

from callline.actions_engine import guarded_action

guarded_action(
    "campaign_audit_active_guard",
    "campaigns",
    "Move a draft campaign to active with a recorded reason",
    "campaign",
    allowed=("draft",),
    target="active",
    fields=("name",),
    tally_queries={
        "campaign_list_records": "SELECT COUNT(*) FROM campaign_list WHERE campaign = ?"
    },
)

guarded_action(
    "campaign_list_audit_ready_guard",
    "campaigns",
    "Move a loading campaign list to ready with a recorded reason",
    "campaign_list",
    allowed=("loading",),
    target="ready",
    fields=("name", "source"),
    tally_queries={"lead_records": "SELECT COUNT(*) FROM lead WHERE list = ?"},
)

guarded_action(
    "lead_audit_queued_guard",
    "campaigns",
    "Move a new lead to queued with a recorded reason",
    "lead",
    allowed=("new",),
    target="queued",
    fields=("name", "phone_number"),
    tally_queries={"lead_attempt_records": "SELECT COUNT(*) FROM lead_attempt WHERE lead = ?"},
)

guarded_action(
    "script_audit_approved_guard",
    "campaigns",
    "Move a draft script to approved with a recorded reason",
    "script",
    allowed=("draft",),
    target="approved",
    fields=("name", "body_summary"),
    tally_queries={},
)

guarded_action(
    "knowledge_article_audit_published_guard",
    "campaigns",
    "Move a draft knowledge article to published with a recorded reason",
    "knowledge_article",
    allowed=("draft",),
    target="published",
    fields=("title", "category"),
    tally_queries={},
)
