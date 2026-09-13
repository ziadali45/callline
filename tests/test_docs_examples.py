"""README and runbook examples, executed against a real database."""

from harness import run_cli, run_json


def test_readme_quick_start(db_path, capsys):
    code, out, err = run_cli(db_path, capsys, "init")
    assert (code, err) == (0, "")
    code, out, err = run_cli(
        db_path,
        capsys,
        "client",
        "add",
        "--name",
        "Northwind Retail",
        "--industry",
        "retail",
        "--contact-name",
        "Jo North",
        "--contact-email",
        "jo@example.com",
        "--country",
        "GB",
        "--credit-limit",
        "5000.00",
        "--account-manager",
        "ops.lead",
    )
    assert code == 0, err
    assert "CLI-0001" in out and "Northwind Retail" in out
    code, out, err = run_cli(db_path, capsys, "client", "list")
    assert code == 0, err
    assert "Northwind Retail" in out
    code, payload, err = run_json(db_path, capsys, "health")
    assert code == 0, err
    assert payload["status"] == "ok" and payload["records"] >= 0


def test_readme_agent_flow(db_path, capsys):
    run_cli(db_path, capsys, "init")
    code, out, err = run_cli(
        db_path,
        capsys,
        "agent",
        "add",
        "--name",
        "Mina Ops",
        "--email",
        "mina@example.com",
        "--employee-no",
        "E-100",
        "--hired-on",
        "2026-01-05",
        "--languages",
        "en,ar",
        "--employment",
        "full_time",
    )
    assert code == 0, err
    code, out, err = run_cli(db_path, capsys, "agent", "list", "--status", "applicant")
    assert code == 0, err
    assert "Mina Ops" in out
    code, out, err = run_cli(db_path, capsys, "agent", "transition", "AGT-0001", "training")
    assert code == 0, err
    code, out, err = run_cli(db_path, capsys, "agent", "list", "--status", "training")
    assert "Mina Ops" in out


def test_readme_reports_and_analyse(db_path, capsys):
    run_cli(db_path, capsys, "init")
    code, payload, err = run_json(db_path, capsys, "report", "invoices_outstanding")
    assert code == 0, err
    assert payload["rows"] == []
    code, payload, err = run_json(
        db_path, capsys, "report", "billing_ageing_band_shares", "--as-of", "2026-06-01"
    )
    assert code == 0, err
    assert payload["report"] == "billing_ageing_band_shares"
    code, out, err = run_cli(
        db_path,
        capsys,
        "analyse",
        "--contacts",
        "900",
        "--aht",
        "240",
        "--target-pct",
        "80",
        "--target-seconds",
        "20",
    )
    assert code == 0, err
    assert out.strip() != ""


def test_runbook_examples(db_path, capsys, tmp_path):
    """Every runbook command, executed in order against a real database."""
    code, _out, err = run_cli(db_path, capsys, "init")
    assert (code, err) == (0, "")
    code, payload, err = run_json(db_path, capsys, "health")
    assert code == 0 and payload["status"] == "ok", err
    code, payload, err = run_json(
        db_path,
        capsys,
        "report",
        "ticket_overdue_by_priority",
        "--as-of",
        "2026-01-15T00:00:00+00:00",
    )
    assert code == 0 and payload["rows"] == [], err
    code, payload, err = run_json(db_path, capsys, "audit", "--limit", "20")
    assert code == 0 and isinstance(payload, list), err
    backup = tmp_path / "centre-backup.db"
    code, _out, err = run_cli(db_path, capsys, "backup", str(backup))
    assert code == 0 and backup.exists(), err
    code, _out, err = run_cli(db_path, capsys, "restore", str(backup))
    assert code == 0, err
    exported = tmp_path / "centre.json"
    code, _out, err = run_cli(db_path, capsys, "export", str(exported))
    assert code == 0 and exported.exists(), err
    other = tmp_path / "other.db"
    code, _out, err = run_cli(other, capsys, "init")
    assert code == 0, err
    code, payload, err = run_json(other, capsys, "import", str(exported))
    assert code == 0 and payload["failure_count"] == 0, err
    code, out, err = run_cli(db_path, capsys, "metrics")
    assert code == 0 and "callline_records" in out, err
