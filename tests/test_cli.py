from callline.actions import ACTIONS
from callline.registry import ENTITIES
from callline.reports import REPORTS
from harness import error_payload, run_cli, run_json


def test_init_health_catalogue(db_path, capsys):
    code, out, _ = run_cli(db_path, capsys, "init")
    assert code == 0
    code, payload, _ = run_json(db_path, capsys, "health")
    assert code == 0
    assert payload["status"] == "ok"
    code, out, _ = run_cli(db_path, capsys, "catalogue")
    assert code == 0
    assert f"{len(ENTITIES)} entities" in out
    assert f"{len(REPORTS)} reports" in out
    assert f"{len(ACTIONS)} actions" in out


def test_client_add_list_show(db_path, capsys):
    run_cli(db_path, capsys, "init")
    code, payload, _ = run_json(
        db_path,
        capsys,
        "client",
        "add",
        "--name",
        "Acme",
        "--industry",
        "retail",
        "--country",
        "GB",
        "--credit-limit",
        "1200.00",
    )
    assert code == 0
    assert payload["code"] == "CLI-0001"
    assert payload["credit_limit"] == 120000
    code, payload, _ = run_json(db_path, capsys, "client", "list")
    assert payload["total"] == 1
    code, out, _ = run_cli(db_path, capsys, "client", "show", "CLI-0001")
    assert code == 0
    assert "Acme" in out


def test_fractional_money_refused(db_path, capsys):
    run_cli(db_path, capsys, "init")
    code, _, err = run_cli(
        db_path,
        capsys,
        "client",
        "add",
        "--name",
        "Acme",
        "--industry",
        "retail",
        "--country",
        "GB",
        "--credit-limit",
        "1.234",
    )
    assert code == 2
    assert "fractional" in err


def test_missing_db_refused(tmp_path, capsys):
    code, _, err = run_cli(tmp_path / "none.db", capsys, "client", "list")
    assert code == 2
    assert "init" in err


def test_unknown_record_exit_1(db_path, capsys):
    run_cli(db_path, capsys, "init")
    code, _, err = run_cli(db_path, capsys, "client", "show", "CLI-9999")
    assert code == 1
    assert "CLI-9999" in err


def test_json_error_shape(db_path, capsys):
    run_cli(db_path, capsys, "init")
    code, _out, err = run_cli(db_path, capsys, "--json", "client", "show", "CLI-9999")
    assert code == 1
    # stderr carries the structured log line plus the JSON error object.
    payload = error_payload(err)
    assert payload["error"] == "not_found"
    assert '"event": "command_failed"' in err


def test_report_and_action_leaves(db_path, capsys):
    run_cli(db_path, capsys, "init")
    code, payload, _ = run_json(db_path, capsys, "report", "calls_by_queue")
    assert code == 0
    assert payload["rows"] == []
    code, _, _err = run_cli(db_path, capsys, "report", "no_such")
    assert code == 2


def test_search_like_escaped(db_path, capsys):
    run_cli(db_path, capsys, "init")
    run_json(
        db_path,
        capsys,
        "client",
        "add",
        "--name",
        "100% Coverage",
        "--industry",
        "retail",
        "--country",
        "GB",
        "--credit-limit",
        "10",
    )
    run_json(
        db_path,
        capsys,
        "client",
        "add",
        "--name",
        "Other",
        "--industry",
        "retail",
        "--country",
        "GB",
        "--credit-limit",
        "10",
    )
    _code, payload, _ = run_json(db_path, capsys, "client", "list", "--search", "100%")
    assert payload["total"] == 1


def test_pagination_exhaustive(db_path, capsys):
    run_cli(db_path, capsys, "init")
    for i in range(7):
        run_json(
            db_path,
            capsys,
            "client",
            "add",
            "--name",
            f"Client {i}",
            "--industry",
            "retail",
            "--country",
            "GB",
            "--credit-limit",
            "10",
        )
    seen = []
    for offset in (0, 3, 6):
        _code, payload, _ = run_json(
            db_path, capsys, "client", "list", "--limit", "3", "--offset", str(offset)
        )
        assert payload["total"] == 7
        seen += [row["code"] for row in payload["rows"]]
    assert len(set(seen)) == 7


def test_metrics_and_audit(db_path, capsys):
    run_cli(db_path, capsys, "init")
    run_json(
        db_path,
        capsys,
        "client",
        "add",
        "--name",
        "Acme",
        "--industry",
        "retail",
        "--country",
        "GB",
        "--credit-limit",
        "10",
    )
    code, out, _ = run_cli(db_path, capsys, "metrics")
    assert code == 0
    assert "callline_records" in out
    code, payload, _ = run_json(db_path, capsys, "audit")
    assert code == 0
    assert len(payload) >= 1
    for limit in ("0", "-1", "1001"):
        code, payload, err = run_json(db_path, capsys, "audit", "--limit", limit)
        assert code == 2
        assert payload is None
        assert "bad_limit" in err
    code, payload, _ = run_json(db_path, capsys, "audit", "--limit", "1")
    assert code == 0
    assert len(payload) == 1


def test_unusable_db_path_typed_not_traceback(tmp_path, capsys):
    blocker = tmp_path / "blocker"
    blocker.write_text("not a directory")
    code, payload, err = run_json(blocker / "centre.db", capsys, "client", "list")
    assert code == 2
    assert payload is None
    assert "Traceback" not in err
