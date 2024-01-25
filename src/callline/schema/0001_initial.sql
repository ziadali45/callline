-- Callline initial schema (migration 1, frozen).
-- Declared from the entity catalogue at first release; later
-- changes ship as new migrations, never edits to this file.

CREATE TABLE client (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    name TEXT NOT NULL,
    industry TEXT NOT NULL,
    contact_name TEXT,
    contact_email TEXT,
    country TEXT NOT NULL,
    credit_limit INTEGER NOT NULL,
    account_manager TEXT,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_client_status ON client(status);

CREATE TABLE contract (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    client INTEGER REFERENCES client(id) NOT NULL,
    name TEXT NOT NULL,
    starts_on TEXT NOT NULL,
    ends_on TEXT NOT NULL,
    monthly_fee INTEGER NOT NULL,
    seat_commitment INTEGER NOT NULL,
    service_hours INTEGER NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_contract_status ON contract(status);
CREATE INDEX idx_contract_client ON contract(client);

CREATE TABLE rate_card (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    contract INTEGER REFERENCES contract(id) NOT NULL,
    name TEXT NOT NULL,
    per_minute INTEGER NOT NULL,
    per_ticket INTEGER NOT NULL,
    after_hours_uplift INTEGER NOT NULL,
    effective_from TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_rate_card_status ON rate_card(status);
CREATE INDEX idx_rate_card_contract ON rate_card(contract);

CREATE TABLE client_invoice (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    contract INTEGER REFERENCES contract(id) NOT NULL,
    period_start TEXT NOT NULL,
    period_end TEXT NOT NULL,
    subtotal INTEGER NOT NULL,
    tax INTEGER NOT NULL,
    total INTEGER NOT NULL,
    due_on TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_client_invoice_status ON client_invoice(status);
CREATE INDEX idx_client_invoice_contract ON client_invoice(contract);

CREATE TABLE invoice_line (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    invoice INTEGER REFERENCES client_invoice(id) NOT NULL,
    description TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price INTEGER NOT NULL,
    amount INTEGER NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_invoice_line_status ON invoice_line(status);
CREATE INDEX idx_invoice_line_invoice ON invoice_line(invoice);

CREATE TABLE credit_note (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    invoice INTEGER REFERENCES client_invoice(id) NOT NULL,
    reason TEXT NOT NULL,
    amount INTEGER NOT NULL,
    issued_on TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_credit_note_status ON credit_note(status);
CREATE INDEX idx_credit_note_invoice ON credit_note(invoice);

CREATE TABLE queue (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    name TEXT NOT NULL,
    client INTEGER REFERENCES client(id) NOT NULL,
    channel TEXT NOT NULL,
    priority INTEGER NOT NULL,
    target_answer_seconds INTEGER NOT NULL,
    overflow_queue INTEGER REFERENCES queue(id),
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_queue_status ON queue(status);
CREATE INDEX idx_queue_client ON queue(client);
CREATE INDEX idx_queue_overflow_queue ON queue(overflow_queue);

CREATE TABLE skill (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    description TEXT,
    certification_required INTEGER,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_skill_status ON skill(status);

CREATE TABLE queue_skill (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    queue INTEGER REFERENCES queue(id) NOT NULL,
    skill INTEGER REFERENCES skill(id) NOT NULL,
    minimum_level INTEGER NOT NULL,
    weight INTEGER NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_queue_skill_status ON queue_skill(status);
CREATE INDEX idx_queue_skill_queue ON queue_skill(queue);
CREATE INDEX idx_queue_skill_skill ON queue_skill(skill);

CREATE TABLE sla_policy (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    queue INTEGER REFERENCES queue(id) NOT NULL,
    name TEXT NOT NULL,
    answer_within_seconds INTEGER NOT NULL,
    answer_pct INTEGER NOT NULL,
    resolution_hours INTEGER NOT NULL,
    penalty_per_point INTEGER NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_sla_policy_status ON sla_policy(status);
CREATE INDEX idx_sla_policy_queue ON sla_policy(queue);

CREATE TABLE disposition (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    requires_callback INTEGER,
    counts_as_sale INTEGER,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_disposition_status ON disposition(status);

CREATE TABLE wrapup_code (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    max_seconds INTEGER NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_wrapup_code_status ON wrapup_code(status);

CREATE TABLE agent (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    employee_no TEXT NOT NULL,
    hired_on TEXT NOT NULL,
    site INTEGER REFERENCES site(id),
    languages TEXT NOT NULL,
    employment TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_agent_status ON agent(status);
CREATE INDEX idx_agent_site ON agent(site);

CREATE TABLE team (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    name TEXT NOT NULL,
    queue INTEGER REFERENCES queue(id),
    max_size INTEGER NOT NULL,
    location TEXT,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_team_status ON team(status);
CREATE INDEX idx_team_queue ON team(queue);

CREATE TABLE team_member (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    team INTEGER REFERENCES team(id) NOT NULL,
    agent INTEGER REFERENCES agent(id) NOT NULL,
    role TEXT NOT NULL,
    joined_on TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_team_member_status ON team_member(status);
CREATE INDEX idx_team_member_team ON team_member(team);
CREATE INDEX idx_team_member_agent ON team_member(agent);

CREATE TABLE agent_skill (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    agent INTEGER REFERENCES agent(id) NOT NULL,
    skill INTEGER REFERENCES skill(id) NOT NULL,
    level INTEGER NOT NULL,
    certified_on TEXT,
    expires_on TEXT,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_agent_skill_status ON agent_skill(status);
CREATE INDEX idx_agent_skill_agent ON agent_skill(agent);
CREATE INDEX idx_agent_skill_skill ON agent_skill(skill);

CREATE TABLE shift_pattern (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    name TEXT NOT NULL,
    start_time TEXT NOT NULL,
    end_time TEXT NOT NULL,
    break_minutes INTEGER NOT NULL,
    days TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_shift_pattern_status ON shift_pattern(status);

CREATE TABLE roster_entry (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    agent INTEGER REFERENCES agent(id) NOT NULL,
    pattern INTEGER REFERENCES shift_pattern(id) NOT NULL,
    work_date TEXT NOT NULL,
    queue INTEGER REFERENCES queue(id),
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_roster_entry_status ON roster_entry(status);
CREATE INDEX idx_roster_entry_agent ON roster_entry(agent);
CREATE INDEX idx_roster_entry_pattern ON roster_entry(pattern);
CREATE INDEX idx_roster_entry_queue ON roster_entry(queue);

CREATE TABLE shift (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    agent INTEGER REFERENCES agent(id) NOT NULL,
    queue INTEGER REFERENCES queue(id) NOT NULL,
    starts_at TEXT NOT NULL,
    ends_at TEXT NOT NULL,
    planned_break_minutes INTEGER NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_shift_status ON shift(status);
CREATE INDEX idx_shift_agent ON shift(agent);
CREATE INDEX idx_shift_queue ON shift(queue);

CREATE TABLE shift_swap (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    shift INTEGER REFERENCES shift(id) NOT NULL,
    requester INTEGER REFERENCES agent(id) NOT NULL,
    cover INTEGER REFERENCES agent(id) NOT NULL,
    reason TEXT,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_shift_swap_status ON shift_swap(status);
CREATE INDEX idx_shift_swap_shift ON shift_swap(shift);
CREATE INDEX idx_shift_swap_requester ON shift_swap(requester);
CREATE INDEX idx_shift_swap_cover ON shift_swap(cover);

CREATE TABLE absence (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    agent INTEGER REFERENCES agent(id) NOT NULL,
    absence_date TEXT NOT NULL,
    kind TEXT NOT NULL,
    notified_at TEXT,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_absence_status ON absence(status);
CREATE INDEX idx_absence_agent ON absence(agent);

CREATE TABLE leave_request (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    agent INTEGER REFERENCES agent(id) NOT NULL,
    kind TEXT NOT NULL,
    starts_on TEXT NOT NULL,
    ends_on TEXT NOT NULL,
    days INTEGER NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_leave_request_status ON leave_request(status);
CREATE INDEX idx_leave_request_agent ON leave_request(agent);

CREATE TABLE overtime_request (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    agent INTEGER REFERENCES agent(id) NOT NULL,
    work_date TEXT NOT NULL,
    hours INTEGER NOT NULL,
    rate_multiplier_pct INTEGER NOT NULL,
    reason TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_overtime_request_status ON overtime_request(status);
CREATE INDEX idx_overtime_request_agent ON overtime_request(agent);

CREATE TABLE holiday (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    name TEXT NOT NULL,
    holiday_date TEXT NOT NULL,
    site INTEGER REFERENCES site(id),
    paid INTEGER,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_holiday_status ON holiday(status);
CREATE INDEX idx_holiday_site ON holiday(site);

CREATE TABLE call (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    queue INTEGER REFERENCES queue(id) NOT NULL,
    agent INTEGER REFERENCES agent(id),
    caller_number TEXT NOT NULL,
    started_at TEXT NOT NULL,
    wait_seconds INTEGER NOT NULL,
    talk_seconds INTEGER NOT NULL,
    wrapup_seconds INTEGER NOT NULL,
    disposition INTEGER REFERENCES disposition(id),
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_call_status ON call(status);
CREATE INDEX idx_call_queue ON call(queue);
CREATE INDEX idx_call_agent ON call(agent);
CREATE INDEX idx_call_disposition ON call(disposition);

CREATE TABLE interaction (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    queue INTEGER REFERENCES queue(id) NOT NULL,
    agent INTEGER REFERENCES agent(id),
    channel TEXT NOT NULL,
    customer_ref TEXT NOT NULL,
    started_at TEXT NOT NULL,
    first_response_seconds INTEGER,
    resolved INTEGER,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_interaction_status ON interaction(status);
CREATE INDEX idx_interaction_queue ON interaction(queue);
CREATE INDEX idx_interaction_agent ON interaction(agent);

CREATE TABLE callback (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    queue INTEGER REFERENCES queue(id) NOT NULL,
    agent INTEGER REFERENCES agent(id),
    phone_number TEXT NOT NULL,
    due_at TEXT NOT NULL,
    attempts INTEGER NOT NULL,
    reason TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_callback_status ON callback(status);
CREATE INDEX idx_callback_queue ON callback(queue);
CREATE INDEX idx_callback_agent ON callback(agent);

CREATE TABLE ticket (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    queue INTEGER REFERENCES queue(id) NOT NULL,
    agent INTEGER REFERENCES agent(id),
    subject TEXT NOT NULL,
    priority TEXT NOT NULL,
    opened_at TEXT NOT NULL,
    due_at TEXT NOT NULL,
    customer_ref TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_ticket_status ON ticket(status);
CREATE INDEX idx_ticket_queue ON ticket(queue);
CREATE INDEX idx_ticket_agent ON ticket(agent);

CREATE TABLE escalation (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    ticket INTEGER REFERENCES ticket(id) NOT NULL,
    raised_by INTEGER REFERENCES agent(id) NOT NULL,
    level INTEGER NOT NULL,
    reason TEXT NOT NULL,
    raised_at TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_escalation_status ON escalation(status);
CREATE INDEX idx_escalation_ticket ON escalation(ticket);
CREATE INDEX idx_escalation_raised_by ON escalation(raised_by);

CREATE TABLE survey_response (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    call INTEGER REFERENCES call(id),
    agent INTEGER REFERENCES agent(id) NOT NULL,
    score INTEGER NOT NULL,
    comment TEXT,
    received_at TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_survey_response_status ON survey_response(status);
CREATE INDEX idx_survey_response_call ON survey_response(call);
CREATE INDEX idx_survey_response_agent ON survey_response(agent);

CREATE TABLE qa_criterion (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    weight INTEGER NOT NULL,
    critical INTEGER,
    description TEXT,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_qa_criterion_status ON qa_criterion(status);

CREATE TABLE qa_evaluation (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    agent INTEGER REFERENCES agent(id) NOT NULL,
    evaluator INTEGER REFERENCES agent(id) NOT NULL,
    call INTEGER REFERENCES call(id),
    score INTEGER NOT NULL,
    evaluated_at TEXT NOT NULL,
    notes_summary TEXT,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_qa_evaluation_status ON qa_evaluation(status);
CREATE INDEX idx_qa_evaluation_agent ON qa_evaluation(agent);
CREATE INDEX idx_qa_evaluation_evaluator ON qa_evaluation(evaluator);
CREATE INDEX idx_qa_evaluation_call ON qa_evaluation(call);

CREATE TABLE coaching_session (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    agent INTEGER REFERENCES agent(id) NOT NULL,
    coach INTEGER REFERENCES agent(id) NOT NULL,
    topic TEXT NOT NULL,
    scheduled_at TEXT NOT NULL,
    completed_at TEXT,
    outcome TEXT,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_coaching_session_status ON coaching_session(status);
CREATE INDEX idx_coaching_session_agent ON coaching_session(agent);
CREATE INDEX idx_coaching_session_coach ON coaching_session(coach);

CREATE TABLE training_course (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    duration_hours INTEGER NOT NULL,
    capacity INTEGER NOT NULL,
    skill INTEGER REFERENCES skill(id),
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_training_course_status ON training_course(status);
CREATE INDEX idx_training_course_skill ON training_course(skill);

CREATE TABLE training_enrollment (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    course INTEGER REFERENCES training_course(id) NOT NULL,
    agent INTEGER REFERENCES agent(id) NOT NULL,
    enrolled_on TEXT NOT NULL,
    score INTEGER,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_training_enrollment_status ON training_enrollment(status);
CREATE INDEX idx_training_enrollment_course ON training_enrollment(course);
CREATE INDEX idx_training_enrollment_agent ON training_enrollment(agent);

CREATE TABLE performance_review (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    agent INTEGER REFERENCES agent(id) NOT NULL,
    reviewer INTEGER REFERENCES agent(id) NOT NULL,
    period_start TEXT NOT NULL,
    period_end TEXT NOT NULL,
    rating INTEGER NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_performance_review_status ON performance_review(status);
CREATE INDEX idx_performance_review_agent ON performance_review(agent);
CREATE INDEX idx_performance_review_reviewer ON performance_review(reviewer);

CREATE TABLE campaign (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    client INTEGER REFERENCES client(id) NOT NULL,
    name TEXT NOT NULL,
    starts_on TEXT NOT NULL,
    ends_on TEXT NOT NULL,
    budget INTEGER NOT NULL,
    target_conversions INTEGER NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_campaign_status ON campaign(status);
CREATE INDEX idx_campaign_client ON campaign(client);

CREATE TABLE campaign_list (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    campaign INTEGER REFERENCES campaign(id) NOT NULL,
    name TEXT NOT NULL,
    source TEXT NOT NULL,
    record_count INTEGER NOT NULL,
    loaded_on TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_campaign_list_status ON campaign_list(status);
CREATE INDEX idx_campaign_list_campaign ON campaign_list(campaign);

CREATE TABLE lead (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    list INTEGER REFERENCES campaign_list(id) NOT NULL,
    name TEXT NOT NULL,
    phone_number TEXT NOT NULL,
    priority INTEGER NOT NULL,
    attempts INTEGER NOT NULL,
    last_attempt_at TEXT,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_lead_status ON lead(status);
CREATE INDEX idx_lead_list ON lead(list);

CREATE TABLE lead_attempt (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    lead INTEGER REFERENCES lead(id) NOT NULL,
    agent INTEGER REFERENCES agent(id) NOT NULL,
    attempted_at TEXT NOT NULL,
    outcome TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_lead_attempt_status ON lead_attempt(status);
CREATE INDEX idx_lead_attempt_lead ON lead_attempt(lead);
CREATE INDEX idx_lead_attempt_agent ON lead_attempt(agent);

CREATE TABLE script (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    name TEXT NOT NULL,
    queue INTEGER REFERENCES queue(id),
    version INTEGER NOT NULL,
    body_summary TEXT NOT NULL,
    approved_by TEXT,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_script_status ON script(status);
CREATE INDEX idx_script_queue ON script(queue);

CREATE TABLE knowledge_article (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    title TEXT NOT NULL,
    category TEXT NOT NULL,
    author TEXT NOT NULL,
    body_summary TEXT NOT NULL,
    review_due_on TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_knowledge_article_status ON knowledge_article(status);

CREATE TABLE trunk (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    name TEXT NOT NULL,
    provider TEXT NOT NULL,
    channels INTEGER NOT NULL,
    monthly_cost INTEGER NOT NULL,
    site INTEGER REFERENCES site(id),
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_trunk_status ON trunk(status);
CREATE INDEX idx_trunk_site ON trunk(site);

CREATE TABLE extension (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    number TEXT NOT NULL,
    agent INTEGER REFERENCES agent(id),
    queue INTEGER REFERENCES queue(id),
    site INTEGER REFERENCES site(id),
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_extension_status ON extension(status);
CREATE INDEX idx_extension_agent ON extension(agent);
CREATE INDEX idx_extension_queue ON extension(queue);
CREATE INDEX idx_extension_site ON extension(site);

CREATE TABLE ivr_flow (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    name TEXT NOT NULL,
    queue INTEGER REFERENCES queue(id) NOT NULL,
    version INTEGER NOT NULL,
    entry_number TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_ivr_flow_status ON ivr_flow(status);
CREATE INDEX idx_ivr_flow_queue ON ivr_flow(queue);

CREATE TABLE ivr_node (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    flow INTEGER REFERENCES ivr_flow(id) NOT NULL,
    name TEXT NOT NULL,
    kind TEXT NOT NULL,
    digit TEXT,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_ivr_node_status ON ivr_node(status);
CREATE INDEX idx_ivr_node_flow ON ivr_node(flow);

CREATE TABLE recording (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    call INTEGER REFERENCES call(id) NOT NULL,
    storage_ref TEXT NOT NULL,
    duration_seconds INTEGER NOT NULL,
    recorded_at TEXT NOT NULL,
    retention_until TEXT NOT NULL,
    consent INTEGER,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_recording_status ON recording(status);
CREATE INDEX idx_recording_call ON recording(call);

CREATE TABLE retention_policy (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    retain_days INTEGER NOT NULL,
    legal_basis TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_retention_policy_status ON retention_policy(status);

CREATE TABLE forecast (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    queue INTEGER REFERENCES queue(id) NOT NULL,
    forecast_date TEXT NOT NULL,
    interval_start TEXT NOT NULL,
    expected_contacts INTEGER NOT NULL,
    expected_aht_seconds INTEGER NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_forecast_status ON forecast(status);
CREATE INDEX idx_forecast_queue ON forecast(queue);

CREATE TABLE staffing_plan (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    queue INTEGER REFERENCES queue(id) NOT NULL,
    plan_date TEXT NOT NULL,
    required_agents INTEGER NOT NULL,
    planned_agents INTEGER NOT NULL,
    shrinkage_pct INTEGER NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_staffing_plan_status ON staffing_plan(status);
CREATE INDEX idx_staffing_plan_queue ON staffing_plan(queue);

CREATE TABLE adherence_event (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    agent INTEGER REFERENCES agent(id) NOT NULL,
    shift INTEGER REFERENCES shift(id),
    kind TEXT NOT NULL,
    minutes INTEGER NOT NULL,
    occurred_at TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_adherence_event_status ON adherence_event(status);
CREATE INDEX idx_adherence_event_agent ON adherence_event(agent);
CREATE INDEX idx_adherence_event_shift ON adherence_event(shift);

CREATE TABLE aux_code (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    paid INTEGER,
    max_minutes INTEGER NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_aux_code_status ON aux_code(status);

CREATE TABLE break_entry (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    agent INTEGER REFERENCES agent(id) NOT NULL,
    aux_code INTEGER REFERENCES aux_code(id) NOT NULL,
    started_at TEXT NOT NULL,
    ended_at TEXT,
    minutes INTEGER NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_break_entry_status ON break_entry(status);
CREATE INDEX idx_break_entry_agent ON break_entry(agent);
CREATE INDEX idx_break_entry_aux_code ON break_entry(aux_code);

CREATE TABLE service_snapshot (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    queue INTEGER REFERENCES queue(id) NOT NULL,
    captured_at TEXT NOT NULL,
    offered INTEGER NOT NULL,
    answered INTEGER NOT NULL,
    abandoned INTEGER NOT NULL,
    avg_wait_seconds INTEGER NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_service_snapshot_status ON service_snapshot(status);
CREATE INDEX idx_service_snapshot_queue ON service_snapshot(queue);

CREATE TABLE compliance_check (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    name TEXT NOT NULL,
    area TEXT NOT NULL,
    due_on TEXT NOT NULL,
    owner TEXT NOT NULL,
    evidence_ref TEXT,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_compliance_check_status ON compliance_check(status);

CREATE TABLE audit_finding (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    check INTEGER REFERENCES compliance_check(id) NOT NULL,
    title TEXT NOT NULL,
    severity TEXT NOT NULL,
    found_on TEXT NOT NULL,
    due_on TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_audit_finding_status ON audit_finding(status);
CREATE INDEX idx_audit_finding_check ON audit_finding(check);

CREATE TABLE data_request (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    requester_ref TEXT NOT NULL,
    kind TEXT NOT NULL,
    received_on TEXT NOT NULL,
    due_on TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_data_request_status ON data_request(status);

CREATE TABLE breach_incident (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    title TEXT NOT NULL,
    severity TEXT NOT NULL,
    discovered_at TEXT NOT NULL,
    records_affected INTEGER NOT NULL,
    notified INTEGER,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_breach_incident_status ON breach_incident(status);

CREATE TABLE consent_record (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    customer_ref TEXT NOT NULL,
    purpose TEXT NOT NULL,
    granted INTEGER,
    captured_at TEXT NOT NULL,
    source TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_consent_record_status ON consent_record(status);

CREATE TABLE complaint (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    client INTEGER REFERENCES client(id),
    customer_ref TEXT NOT NULL,
    category TEXT NOT NULL,
    received_at TEXT NOT NULL,
    severity TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_complaint_status ON complaint(status);
CREATE INDEX idx_complaint_client ON complaint(client);

CREATE TABLE site (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    name TEXT NOT NULL,
    city TEXT NOT NULL,
    country TEXT NOT NULL,
    capacity_seats INTEGER NOT NULL,
    opened_on TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_site_status ON site(status);

CREATE TABLE workstation (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    site INTEGER REFERENCES site(id) NOT NULL,
    label TEXT NOT NULL,
    agent INTEGER REFERENCES agent(id),
    floor TEXT,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_workstation_status ON workstation(status);
CREATE INDEX idx_workstation_site ON workstation(site);
CREATE INDEX idx_workstation_agent ON workstation(agent);

CREATE TABLE headset_asset (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    serial TEXT NOT NULL,
    model TEXT NOT NULL,
    agent INTEGER REFERENCES agent(id),
    purchased_on TEXT NOT NULL,
    cost INTEGER NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_headset_asset_status ON headset_asset(status);
CREATE INDEX idx_headset_asset_agent ON headset_asset(agent);

CREATE TABLE software_license (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    product TEXT NOT NULL,
    vendor INTEGER REFERENCES vendor(id),
    seats INTEGER NOT NULL,
    annual_cost INTEGER NOT NULL,
    expires_on TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_software_license_status ON software_license(status);
CREATE INDEX idx_software_license_vendor ON software_license(vendor);

CREATE TABLE vendor (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    contact_email TEXT,
    payment_terms_days INTEGER NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_vendor_status ON vendor(status);

CREATE TABLE purchase_order (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    vendor INTEGER REFERENCES vendor(id) NOT NULL,
    description TEXT NOT NULL,
    amount INTEGER NOT NULL,
    ordered_on TEXT NOT NULL,
    expected_on TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_purchase_order_status ON purchase_order(status);
CREATE INDEX idx_purchase_order_vendor ON purchase_order(vendor);

CREATE TABLE budget (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    name TEXT NOT NULL,
    period_start TEXT NOT NULL,
    period_end TEXT NOT NULL,
    amount INTEGER NOT NULL,
    owner TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_budget_status ON budget(status);

CREATE TABLE expense_claim (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    agent INTEGER REFERENCES agent(id) NOT NULL,
    category TEXT NOT NULL,
    amount INTEGER NOT NULL,
    incurred_on TEXT NOT NULL,
    description TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_expense_claim_status ON expense_claim(status);
CREATE INDEX idx_expense_claim_agent ON expense_claim(agent);

CREATE TABLE payroll_run (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    period_start TEXT NOT NULL,
    period_end TEXT NOT NULL,
    gross_total INTEGER NOT NULL,
    headcount INTEGER NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_payroll_run_status ON payroll_run(status);

CREATE TABLE timesheet (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    agent INTEGER REFERENCES agent(id) NOT NULL,
    period_start TEXT NOT NULL,
    period_end TEXT NOT NULL,
    regular_hours INTEGER NOT NULL,
    overtime_hours INTEGER NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_timesheet_status ON timesheet(status);
CREATE INDEX idx_timesheet_agent ON timesheet(agent);

CREATE TABLE bonus_award (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    agent INTEGER REFERENCES agent(id) NOT NULL,
    reason TEXT NOT NULL,
    amount INTEGER NOT NULL,
    awarded_on TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_bonus_award_status ON bonus_award(status);
CREATE INDEX idx_bonus_award_agent ON bonus_award(agent);

CREATE TABLE referral (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,
    referrer INTEGER REFERENCES agent(id) NOT NULL,
    candidate_name TEXT NOT NULL,
    candidate_email TEXT NOT NULL,
    bonus INTEGER NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_referral_status ON referral(status);
CREATE INDEX idx_referral_referrer ON referral(referrer);

CREATE TABLE counters (name TEXT PRIMARY KEY, value INTEGER NOT NULL);
CREATE TABLE audit_log (
    id INTEGER PRIMARY KEY,
    actor TEXT NOT NULL,
    action TEXT NOT NULL,
    entity TEXT NOT NULL,
    record_id INTEGER,
    detail TEXT NOT NULL DEFAULT '',
    at TEXT NOT NULL
);
CREATE INDEX idx_audit_entity ON audit_log(entity, record_id);
CREATE TABLE schema_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
