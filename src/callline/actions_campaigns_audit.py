"""campaigns audit actions: guarded lifecycle moves declared as data."""

from callline.actions_engine import guarded_action

guarded_action(
    "campaign_audit_cancelled_guard",
    "campaigns",
    "Move a completed campaign to cancelled when no open dependents block it",
    "campaign",
    allowed=("completed",),
    target="cancelled",
    blockers=(
        (
            "SELECT COUNT(*) FROM campaign_list WHERE campaign = ? AND status NOT IN ('archived')",
            "campaign_has_open_campaign_list",
            "open campaign list records block this move",
        ),
    ),
    fields=("name",),
    tally_queries={
        "campaign_list_records": "SELECT COUNT(*) FROM campaign_list WHERE campaign = ?"
    },
)

guarded_action(
    "campaign_list_audit_archived_guard",
    "campaigns",
    "Move a exhausted campaign list to archived when no open dependents block it",
    "campaign_list",
    allowed=("exhausted",),
    target="archived",
    blockers=(
        (
            "SELECT COUNT(*) FROM lead WHERE list = ? AND status NOT IN ('do_not_call')",
            "campaign_list_has_open_lead",
            "open lead records block this move",
        ),
    ),
    fields=("name", "source"),
    tally_queries={"lead_records": "SELECT COUNT(*) FROM lead WHERE list = ?"},
)

guarded_action(
    "lead_audit_do_not_call_guard",
    "campaigns",
    "Move a exhausted lead to do_not_call when no open dependents block it",
    "lead",
    allowed=("exhausted",),
    target="do_not_call",
    blockers=(
        (
            "SELECT COUNT(*) FROM lead_attempt WHERE lead = ? AND status NOT IN ('verified')",
            "lead_has_open_lead_attempt",
            "open lead attempt records block this move",
        ),
    ),
    fields=("name", "phone_number"),
    tally_queries={"lead_attempt_records": "SELECT COUNT(*) FROM lead_attempt WHERE lead = ?"},
)

guarded_action(
    "lead_attempt_audit_verified_guard",
    "campaigns",
    "Move a recorded lead attempt to verified with a recorded reason",
    "lead_attempt",
    allowed=("recorded",),
    target="verified",
    fields=("outcome",),
    tally_queries={},
)

guarded_action(
    "script_audit_retired_guard",
    "campaigns",
    "Move a active script to retired with a recorded reason",
    "script",
    allowed=("active",),
    target="retired",
    fields=("name", "body_summary"),
    tally_queries={},
)

guarded_action(
    "knowledge_article_audit_archived_guard",
    "campaigns",
    "Move a review_due knowledge article to archived with a recorded reason",
    "knowledge_article",
    allowed=("review_due",),
    target="archived",
    fields=("title", "category"),
    tally_queries={},
)
