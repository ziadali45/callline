"""Exact scenarios for depth actions across four groups."""

import callline.actions_compliance_depth
import callline.actions_facilities_depth
import callline.actions_finance_depth
import callline.actions_telephony_depth  # noqa: F401
from harness import act, named_agent, refusals, status_of, walk_record


def test_compliance_depth_actions(store, seeder):
    check = seeder.seed("compliance_check", name="PCI", area="payments")
    result = act(store, "start_check_guard", check=check["code"], reason="audit window open")
    assert result["status"] == "in_progress"
    finding = seeder.seed(
        "audit_finding", compliance_check=check["id"], title="Gap", severity="high"
    )
    assert (
        act(store, "progress_finding_guard", finding=finding["code"], reason="owner assigned")[
            "status"
        ]
        == "in_progress"
    )
    request = seeder.seed("data_request", requester_ref="c1", kind="access")
    assert (
        act(
            store,
            "progress_data_request_guard",
            request=request["code"],
            reason="identity verified",
        )["status"]
        == "in_progress"
    )
    incident = seeder.seed("breach_incident", title="Leak", severity="high", records_affected=10)
    assert (
        act(store, "contain_breach_guard", incident=incident["code"], reason="access revoked")[
            "status"
        ]
        == "contained"
    )


def test_facilities_depth_actions(store, seeder):
    site = seeder.seed("site", name="North", capacity_seats=50)
    assert (
        act(store, "activate_site_guard", site=site["code"], reason="fit out complete")["status"]
        == "active"
    )
    desk = seeder.seed("workstation", site=site["id"], label="A1")
    assert (
        act(
            store,
            "maintain_workstation_guard",
            workstation=desk["code"],
            reason="screen fault reported",
        )["status"]
        == "maintenance"
    )
    maya = named_agent(seeder, "Maya")
    headset = seeder.seed("headset_asset", serial="H1", model="Pro", agent=maya["id"])
    assert (
        act(store, "issue_headset_guard", headset=headset["code"], reason="starter kit issued")[
            "status"
        ]
        == "issued"
    )
    vendor = seeder.seed("vendor", name="SupplyCo", category="hardware")
    walk_record(store, "vendor", vendor, "active")
    order = seeder.seed("purchase_order", vendor=vendor["id"], description="desks", amount=50000)
    assert (
        act(store, "approve_purchase_order_guard", order=order["code"], reason="budget confirmed")[
            "status"
        ]
        == "approved"
    )


def test_telephony_depth_actions(store, seeder):
    trunk = seeder.seed("trunk", name="Main", provider="AlphaTel", channels=30)
    assert (
        act(store, "activate_trunk_guard", trunk=trunk["code"], reason="carrier tested")["status"]
        == "active"
    )
    queue = seeder.seed("queue", name="Tel Q")
    ext = seeder.seed("extension", number="7001", queue=queue["id"])
    walk_record(store, "extension", ext, "assigned")
    assert (
        act(store, "disable_extension_guard", extension=ext["code"], reason="desk decommissioned")[
            "status"
        ]
        == "disabled"
    )
    flow = seeder.seed("ivr_flow", name="Main", queue=queue["id"], version=1)
    walk_record(store, "ivr_flow", flow, "testing", "live")
    assert (
        act(store, "retire_ivr_flow_guard", flow=flow["code"], reason="replaced by new flow")[
            "status"
        ]
        == "retired"
    )
    call = seeder.seed("call", queue=queue["id"])
    recording = seeder.seed("recording", call=call["id"], duration_seconds=60)
    assert (
        act(
            store,
            "hold_recording_guard",
            recording=recording["code"],
            reason="legal request received",
        )["status"]
        == "legal_hold"
    )
    assert status_of(store, "recording", recording["code"]) == "legal_hold"


def test_finance_depth_actions(store, seeder):
    maya = named_agent(seeder, "Maya")
    budget = seeder.seed("budget", name="Ops", amount=1000000)
    refusals(
        store,
        "approve_budget_guard",
        ("approve_reason_short", {"budget": budget["code"], "reason": "ok"}),
    )
    assert (
        act(store, "approve_budget_guard", budget=budget["code"], reason="board approved")["status"]
        == "approved"
    )
    run = seeder.seed("payroll_run", gross_total=5000000, headcount=50)
    assert (
        act(store, "calculate_payroll_guard", run=run["code"], reason="period closed")["status"]
        == "calculated"
    )
    sheet = seeder.seed("timesheet", agent=maya["id"], regular_hours=40, overtime_hours=2)
    assert (
        act(store, "submit_timesheet_guard", timesheet=sheet["code"], reason="week complete")[
            "status"
        ]
        == "submitted"
    )
    award = seeder.seed("bonus_award", agent=maya["id"], reason="quality", amount=20000)
    assert (
        act(store, "approve_bonus_guard", award=award["code"], reason="quality target met")[
            "status"
        ]
        == "approved"
    )


def test_people_queues_depth_actions(store, seeder):
    import callline.actions_people_depth
    import callline.actions_queues_depth  # noqa: F401

    maya = named_agent(seeder, "Maya")
    assert (
        act(store, "start_agent_training_guard", agent=maya["code"], reason="induction booked")[
            "status"
        ]
        == "training"
    )
    queue = seeder.seed("queue", name="Depth Q")
    team = seeder.seed("team", name="Alpha", queue=queue["id"], max_size=10)
    seeder.seed("team_member", team=team["id"], agent=maya["id"], role="agent")
    assert (
        act(store, "activate_team_guard", team=team["code"], reason="team formed")["active_members"]
        == 1
    )
    pattern = seeder.seed("shift_pattern", name="Early", break_minutes=30)
    assert (
        act(
            store, "activate_shift_pattern_guard", pattern=pattern["code"], reason="pattern agreed"
        )["status"]
        == "active"
    )
    entry = seeder.seed(
        "roster_entry",
        agent=maya["id"],
        pattern=pattern["id"],
        queue=queue["id"],
        work_date="2026-04-06",
    )
    assert (
        act(store, "publish_roster_entry_guard", entry=entry["code"], reason="roster published")[
            "status"
        ]
        == "published"
    )
    skill = seeder.seed("skill", name="Billing", category="product")
    requirement = seeder.seed(
        "queue_skill", queue=queue["id"], skill=skill["id"], minimum_level=3, weight=1
    )
    assert (
        act(store, "activate_queue_guard", queue=queue["code"], reason="queue ready")["skills"] == 1
    )
    disposition = seeder.seed("disposition", name="Sold", category="sale")
    assert (
        act(
            store,
            "retire_disposition_depth_guard",
            disposition=disposition["code"],
            reason="replaced by new code",
        )["status"]
        == "retired"
    )
    policy = seeder.seed(
        "sla_policy",
        queue=queue["id"],
        name="Gold",
        answer_within_seconds=20,
        answer_pct=80,
        resolution_hours=4,
    )
    assert (
        act(
            store, "activate_sla_policy_depth_guard", policy=policy["code"], reason="policy agreed"
        )["status"]
        == "active"
    )
    assert (
        act(
            store,
            "retire_queue_skill_guard",
            requirement=requirement["code"],
            reason="skill no longer needed",
        )["status"]
        == "retired"
    )


def test_workforce_campaigns_depth_actions(store, seeder):
    import callline.actions_campaigns_depth
    import callline.actions_workforce_depth  # noqa: F401

    maya = named_agent(seeder, "Maya")
    queue = seeder.seed("queue", name="Wf Q")
    plan = seeder.seed(
        "staffing_plan",
        queue=queue["id"],
        plan_date="2026-04-06",
        required_agents=10,
        planned_agents=15,
        shrinkage_pct=30,
    )
    assert (
        act(store, "approve_staffing_plan_depth_guard", plan=plan["code"], reason="plan reviewed")[
            "status"
        ]
        == "approved"
    )
    shift = seeder.seed("shift", agent=maya["id"], queue=queue["id"])
    event = seeder.seed(
        "adherence_event", agent=maya["id"], shift=shift["id"], kind="late_login", minutes=10
    )
    assert (
        act(store, "excuse_adherence_guard", event=event["code"], reason="transport disruption")[
            "status"
        ]
        == "excused"
    )
    aux = seeder.seed("aux_code", name="Break", category="break", max_minutes=45)
    entry = seeder.seed("break_entry", agent=maya["id"], aux_code=aux["id"], minutes=30)
    assert (
        act(store, "close_break_entry_guard", entry=entry["code"], reason="agent returned")[
            "status"
        ]
        == "closed"
    )
    assert (
        act(store, "retire_aux_code_guard", code=aux["code"], reason="replaced by new code")[
            "status"
        ]
        == "retired"
    )
    client = seeder.seed("client", name="Acme")
    campaign = seeder.seed("campaign", client=client["id"], name="Spring", budget=100000)
    walk_record(store, "campaign", campaign, "active")
    assert (
        act(
            store,
            "pause_campaign_guard",
            campaign=campaign["code"],
            reason="client requested pause",
        )["status"]
        == "paused"
    )
    lst = seeder.seed(
        "campaign_list", campaign=campaign["id"], name="main", source="purchased", record_count=100
    )
    assert (
        act(store, "ready_campaign_list_guard", list=lst["code"], reason="list validated")["status"]
        == "ready"
    )
    lead = seeder.seed("lead", list=lst["id"], name="Ben", priority=1)
    assert (
        act(store, "queue_lead_guard", lead=lead["code"], reason="ready to dial")["status"]
        == "queued"
    )
    script = seeder.seed("script", name="Opening", version=1)
    assert (
        act(store, "approve_script_guard", script=script["code"], reason="compliance approved")[
            "status"
        ]
        == "approved"
    )


def test_quality_interactions_depth_actions(store, seeder):
    import callline.actions_interactions_depth
    import callline.actions_quality_depth  # noqa: F401

    maya = named_agent(seeder, "Maya")
    eve = named_agent(seeder, "Eve")
    criterion = seeder.seed("qa_criterion", name="Compliance", category="legal", weight=50)
    walk_record(store, "qa_criterion", criterion, "active")
    assert (
        act(
            store,
            "retire_qa_criterion_guard",
            criterion=criterion["code"],
            reason="replaced by new criterion",
        )["status"]
        == "retired"
    )
    evaluation = seeder.seed("qa_evaluation", agent=maya["id"], evaluator=eve["id"], score=90)
    assert (
        act(store, "submit_qa_guard", evaluation=evaluation["code"], reason="evaluation complete")[
            "status"
        ]
        == "submitted"
    )
    course = seeder.seed("training_course", name="Skills", category="skills", capacity=10)
    assert (
        act(store, "open_training_course_guard", course=course["code"], reason="enrolment open")[
            "status"
        ]
        == "open"
    )
    review = seeder.seed("performance_review", agent=maya["id"], reviewer=eve["id"], rating=4)
    assert (
        act(store, "share_review_guard", review=review["code"], reason="review shared")["status"]
        == "shared"
    )
    queue = seeder.seed("queue", name="Depth Q")
    call = seeder.seed("call", queue=queue["id"], agent=maya["id"])
    assert (
        act(store, "ring_call_guard", call=call["code"], reason="agent available")["status"]
        == "ringing"
    )
    item = seeder.seed("interaction", queue=queue["id"], channel="chat", customer_ref="c1")
    assert (
        act(
            store, "pend_interaction_guard", interaction=item["code"], reason="waiting on customer"
        )["status"]
        == "pending"
    )
    callback = seeder.seed("callback", queue=queue["id"], agent=maya["id"], attempts=0)
    assert (
        act(store, "due_callback_guard", callback=callback["code"], reason="due time reached")[
            "status"
        ]
        == "due"
    )
    ticket = seeder.seed("ticket", queue=queue["id"], agent=maya["id"])
    escalation = seeder.seed("escalation", ticket=ticket["id"], raised_by=maya["id"], level=1)
    assert (
        act(
            store,
            "acknowledge_escalation_depth_guard",
            escalation=escalation["code"],
            reason="team lead aware",
        )["status"]
        == "acknowledged"
    )


def test_clients_scheduling_depth_actions(store, seeder):
    import callline.actions_clients_depth
    import callline.actions_scheduling_depth  # noqa: F401

    maya = named_agent(seeder, "Maya")
    ben = named_agent(seeder, "Ben")
    client = seeder.seed("client", name="Acme", industry="retail")
    assert (
        act(store, "activate_client_depth_guard", client=client["code"], reason="contract signed")[
            "status"
        ]
        == "active"
    )
    contract = seeder.seed("contract", client=client["id"], name="Core", monthly_fee=100000)
    assert (
        act(
            store,
            "activate_contract_depth_guard",
            contract=contract["code"],
            reason="service starting",
        )["status"]
        == "active"
    )
    card = seeder.seed("rate_card", contract=contract["id"], name="Base", per_minute=20)
    assert (
        act(
            store, "activate_rate_card_depth_guard", rate_card=card["code"], reason="pricing agreed"
        )["status"]
        == "active"
    )
    invoice = seeder.seed(
        "client_invoice", contract=contract["id"], subtotal=40000, tax=8000, total=48000
    )
    note = seeder.seed("credit_note", invoice=invoice["id"], amount=2000)
    assert (
        act(store, "issue_credit_note_guard", credit_note=note["code"], reason="goodwill approved")[
            "status"
        ]
        == "issued"
    )
    queue = seeder.seed("queue", name="Sched Q")
    shift = seeder.seed(
        "shift",
        agent=maya["id"],
        queue=queue["id"],
        starts_at="2026-04-06T08:00:00+00:00",
        ends_at="2026-04-06T16:00:00+00:00",
    )
    assert (
        act(store, "start_shift_guard", shift=shift["code"], reason="agent logged in")["status"]
        == "in_progress"
    )
    swap = seeder.seed("shift_swap", shift=shift["id"], requester=maya["id"], cover=ben["id"])
    assert (
        act(store, "approve_swap_depth_guard", swap=swap["code"], reason="cover confirmed")[
            "status"
        ]
        == "approved"
    )
    absence = seeder.seed("absence", agent=maya["id"], kind="sick", absence_date="2026-04-07")
    assert (
        act(
            store, "verify_absence_depth_guard", absence=absence["code"], reason="evidence received"
        )["status"]
        == "verified"
    )
    leave = seeder.seed(
        "leave_request",
        agent=maya["id"],
        kind="annual",
        starts_on="2026-05-01",
        ends_on="2026-05-05",
        days=5,
    )
    assert (
        act(store, "approve_leave_depth_guard", leave=leave["code"], reason="cover arranged")[
            "status"
        ]
        == "approved"
    )
