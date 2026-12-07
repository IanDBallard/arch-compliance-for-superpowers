from pathlib import Path
import pytest
import yaml
from acf.detectors import KNOWN_DETECTORS
from acf.judge import LLM_PROMPT_IDS
from acf.registry import TIER1_SUFFIX_LANGUAGES, anchor_line, expand_languages, load_mandates, missing_anchors
from acf.exceptions import AcfInputError, UnknownDetectorError

FIXTURES = Path(__file__).parent / "fixtures"


def test_load_valid_mandates():
    regs = load_mandates(FIXTURES / "mandates_valid.yml")
    assert len(regs.mandates) >= 2
    assert regs.by_id["fail-loud.bare-except"].severity == "BLOCK"


def test_missing_file_fails_loud():
    with pytest.raises(AcfInputError):
        load_mandates(FIXTURES / "does-not-exist.yml")


def test_enforced_unknown_detector_fails(tmp_path: Path):
    path = tmp_path / "mandates_bad_detector.yml"
    path.write_text(
        "- id: x\n  title: t\n  severity: BLOCK\n  detection: ast\n"
        "  detector: not_a_real_detector\n  languages: python\n"
        "  call_sites: [ci]\n  exemption_tokens: [x]\n  status: enforced\n"
        "  arch_anchor: '# X'\n",
        encoding="utf-8",
    )
    with pytest.raises(UnknownDetectorError):
        load_mandates(path, known_detectors=KNOWN_DETECTORS)


_ROW = (
    "- id: {id}\n  title: t\n  severity: WARN\n  detection: manual\n"
    "  detector: d\n  languages: python\n  call_sites: [audit]\n"
    "  exemption_tokens: [x]\n  status: enforced\n  arch_anchor: '{anchor}'\n"
)


def test_a_repeated_mandate_id_is_refused(tmp_path: Path):
    path = tmp_path / "mandates_dup.yml"
    path.write_text(
        _ROW.format(id="a", anchor="## A") + _ROW.format(id="a", anchor="## B"),
        encoding="utf-8",
    )
    with pytest.raises(AcfInputError, match="'a'"):
        load_mandates(path)


def test_missing_anchors_names_rows_whose_anchor_is_absent(tmp_path: Path):
    path = tmp_path / "mandates.yml"
    path.write_text(
        _ROW.format(id="kept", anchor="## Kept") + _ROW.format(id="gone", anchor="## Gone"),
        encoding="utf-8",
    )
    doctrine = "# Doctrine\n\nIntro mentions `## Gone` inline in backticks.\n\n## Kept\n"
    assert missing_anchors(load_mandates(path), doctrine) == ["gone"]


def test_expand_languages_and_tier1_suffix_map():
    assert expand_languages("python") == frozenset({"python"})
    assert expand_languages("typescript") == frozenset({"typescript"})
    assert expand_languages("both") == frozenset({"python", "typescript"})
    assert expand_languages("none") == frozenset()
    assert TIER1_SUFFIX_LANGUAGES == {
        ".py": "python",
        ".ts": "typescript",
        ".tsx": "typescript",
        ".svelte": "typescript",
    }


def _write(tmp_path: Path, **fields) -> Path:
    row = {
        "id": "fail-loud.bare-except",
        "title": "t",
        "severity": "BLOCK",
        "detection": "ast",
        "detector": "fail_loud_bare_except",
        "languages": "python",
        "call_sites": ["ci"],
        "exemption_tokens": ["x"],
        "status": "enforced",
        "arch_anchor": "# X",
    }
    row.update(fields)
    path = tmp_path / "mandates.yml"
    path.write_text(yaml.safe_dump([row]), encoding="utf-8")
    return path


_HOST_GUARD = "scripts/ci/guard.py:scan"


@pytest.mark.parametrize(
    "fields",
    [
        {"detection": "llm", "detector": "llm_fail_loud", "call_sites": ["audit"]},
        {"detection": "manual", "detector": "d", "call_sites": ["audit"]},
        {"detection": "guard", "detector": _HOST_GUARD, "call_sites": ["ci"]},
    ],
)
def test_non_builtin_active_row_with_builtin_mandate_id_refused(tmp_path, fields):
    with pytest.raises(AcfInputError, match="built-in"):
        load_mandates(
            _write(tmp_path, **fields),
            known_detectors=KNOWN_DETECTORS,
            llm_prompt_ids=LLM_PROMPT_IDS,
            repo_root=tmp_path,
        )
    loaded = load_mandates(
        _write(tmp_path, status="unenforced", **fields),
        known_detectors=KNOWN_DETECTORS,
        llm_prompt_ids=LLM_PROMPT_IDS,
        repo_root=tmp_path,
    )
    assert loaded.mandates[0].status == "unenforced"


@pytest.mark.parametrize("detector", ["scripts/g.py:", "../a.py:f", "a.txt:f", "scripts/g.py:1x"])
@pytest.mark.parametrize("status", ["enforced", "unenforced"])
@pytest.mark.parametrize("with_known", [True, False])
def test_malformed_host_reference_refused(tmp_path, detector, status, with_known):
    path = _write(tmp_path, id="host.row", detector=detector, status=status)
    kwargs = {"known_detectors": KNOWN_DETECTORS} if with_known else {}
    with pytest.raises(AcfInputError):
        load_mandates(path, **kwargs)


def test_backslash_host_reference_refused(tmp_path):
    with pytest.raises(AcfInputError, match="backslash"):
        load_mandates(
            _write(
                tmp_path,
                id="host.row",
                detector="scripts\\ci\\guard.py:scan",
                detection="guard",
                call_sites=["ci"],
            )
        )


def test_active_ast_row_with_only_audit_refused(tmp_path):
    with pytest.raises(AcfInputError, match="Tier-1"):
        load_mandates(_write(tmp_path, call_sites=["audit"]))


def test_active_host_ast_row_with_languages_none_refused(tmp_path):
    with pytest.raises(AcfInputError, match="languages"):
        load_mandates(_write(tmp_path, id="host.row", detector=_HOST_GUARD, languages="none"))


def test_partial_unknown_builtin_refused(tmp_path):
    path = _write(tmp_path, detector="not_a_real_detector", status="partial")
    with pytest.raises(UnknownDetectorError):
        load_mandates(path, known_detectors=KNOWN_DETECTORS)


def test_ast_row_naming_llm_prompt_id_refused(tmp_path):
    path = _write(tmp_path, detector="llm_fail_loud")
    with pytest.raises(UnknownDetectorError):
        load_mandates(path, known_detectors=KNOWN_DETECTORS)


def test_builtin_row_with_another_id_refused(tmp_path):
    path = _write(tmp_path, id="other.id")
    with pytest.raises(AcfInputError, match="never receive"):
        load_mandates(path, known_detectors=KNOWN_DETECTORS)


def test_ratchet_row_declaring_hook_refused(tmp_path):
    path = _write(
        tmp_path,
        id="fail-loud.ratchet",
        detector="fail_loud_ratchet",
        detection="guard",
        call_sites=["ci", "hook"],
    )
    with pytest.raises(AcfInputError, match="hook"):
        load_mandates(path, known_detectors=KNOWN_DETECTORS)


def test_host_row_without_repo_root_refused(tmp_path):
    path = _write(tmp_path, id="host.row", detection="guard", detector=_HOST_GUARD)
    with pytest.raises(AcfInputError, match="repo_root"):
        load_mandates(path, known_detectors=KNOWN_DETECTORS)


def test_host_row_with_missing_file_refused(tmp_path):
    path = _write(tmp_path, id="host.row", detection="guard", detector=_HOST_GUARD)
    with pytest.raises(UnknownDetectorError):
        load_mandates(path, known_detectors=KNOWN_DETECTORS, repo_root=tmp_path)


def test_host_row_with_existing_file_loads_without_importing_it(tmp_path):
    guard = tmp_path / "scripts" / "ci" / "guard.py"
    guard.parent.mkdir(parents=True)
    guard.write_text("raise RuntimeError('imported at load')\n", encoding="utf-8")
    path = _write(tmp_path, id="host.row", detection="guard", detector=_HOST_GUARD)
    loaded = load_mandates(path, known_detectors=KNOWN_DETECTORS, repo_root=tmp_path)
    assert loaded.mandates[0].detector == _HOST_GUARD


def test_active_llm_row_with_unknown_prompt_id_refused_unenforced_loads(tmp_path):
    fields = {"id": "soft.x", "detection": "llm", "detector": "llm_not_a_prompt",
              "call_sites": ["audit"]}
    with pytest.raises(UnknownDetectorError):
        load_mandates(_write(tmp_path, **fields), llm_prompt_ids=LLM_PROMPT_IDS)
    assert load_mandates(
        _write(tmp_path, status="unenforced", **fields), llm_prompt_ids=LLM_PROMPT_IDS
    ).mandates


def test_call_site_outside_vocabulary_refused_at_row_construction(tmp_path):
    with pytest.raises(AcfInputError):
        load_mandates(_write(tmp_path, call_sites=["ci", "hooks"]))


def _host_row(**fields) -> dict:
    row = {
        "id": "fail-loud.bare-except",
        "title": "t",
        "severity": "BLOCK",
        "detection": "ast",
        "detector": "fail_loud_bare_except",
        "languages": "python",
        "call_sites": ["ci"],
        "exemption_tokens": ["x"],
        "status": "enforced",
        "arch_anchor": "# X",
    }
    row.update(fields)
    return row


def _mandate(**fields):
    from acf.registry import Mandate

    return Mandate(**_host_row(**fields))


def test_is_host_row():
    assert _mandate(detector="x.py:f").is_host_row is True
    assert _mandate(detector="no_shims_hasattr").is_host_row is False
    assert _mandate(detection="llm", detector="llm_a:b", call_sites=["audit"]).is_host_row is False


def test_host_rows_filters_active_host_rows():
    from acf.registry import (
        HOOK_CALL_SITES,
        TIER1_CALL_SITES,
        MandateRegistry,
    )

    rows = [
        _mandate(id="h.ast", detector="d/a.py:f", call_sites=["hook"]),
        _mandate(id="h.guard", detection="guard", detector="d/g.py:g", call_sites=["ci"]),
        _mandate(id="h.off", detector="d/o.py:f", status="unenforced"),
        _mandate(id="builtin"),
    ]
    reg = MandateRegistry(mandates=rows, source_path="m.yml")
    assert [m.id for m in reg.host_rows(HOOK_CALL_SITES)] == ["h.ast"]
    assert [m.id for m in reg.host_rows(TIER1_CALL_SITES)] == ["h.ast", "h.guard"]
    assert [m.id for m in reg.host_rows(TIER1_CALL_SITES, detection="guard")] == ["h.guard"]


def _params_file(tmp_path: Path, params_text: str) -> Path:
    path = tmp_path / "mandates.yml"
    path.write_text(
        _ROW.format(id="p.row", anchor="## A") + f"  params:\n    {params_text}\n",
        encoding="utf-8",
    )
    return path


@pytest.mark.parametrize(
    "params_text",
    ["k: !!set {a: null}", "k: 2026-11-11", "k: !!binary aGk=", "k: {1: a}", "k: .nan"],
)
def test_non_json_params_refused(tmp_path, params_text):
    with pytest.raises(AcfInputError, match="p.row"):
        load_mandates(_params_file(tmp_path, params_text))


def test_top_level_int_key_still_refused_by_pydantic(tmp_path):
    path = tmp_path / "mandates.yml"
    path.write_text(
        _ROW.format(id="p.row", anchor="## A") + "  params:\n    1: a\n", encoding="utf-8"
    )
    with pytest.raises(AcfInputError):
        load_mandates(path)


def test_json_native_params_load(tmp_path):
    text = "{s: x, n: 1, f: 1.5, b: true, z: null, l: [1, a], m: {k: [true]}}"
    path = tmp_path / "mandates.yml"
    path.write_text(
        _ROW.format(id="p.row", anchor="## A") + f"  params: {text}\n", encoding="utf-8"
    )
    m = load_mandates(path).mandates[0]
    assert m.params == {
        "s": "x", "n": 1, "f": 1.5, "b": True, "z": None, "l": [1, "a"], "m": {"k": [True]},
    }


def test_anchor_line_first_match():
    assert anchor_line("x\n## A\n## A\n", "## A") == 1
    assert anchor_line("x\n", "## A") is None


_LLM_ROW = """- id: soft.x
  title: soft x
  severity: WARN
  detection: llm
  detector: llm_fail_loud
  languages: python
  call_sites: [ci, audit]
  exemption_tokens: []
  status: {status}
  arch_anchor: "# Fail loud"
"""


@pytest.mark.parametrize("status,expected", [("partial", 1), ("unenforced", 0)])
def test_unrun_llm_rows_selects_active_llm_rows_at_the_sites(tmp_path, status, expected):
    from acf.registry import DIFF_CALL_SITES, unrun_llm_notice, unrun_llm_rows

    path = tmp_path / "mandates.yml"
    path.write_text(_LLM_ROW.format(status=status), encoding="utf-8")
    pairs = unrun_llm_rows(load_mandates(path), DIFF_CALL_SITES)
    assert [(m.id, s) for m, s in pairs] == [("soft.x", "ci")][:expected]
    if pairs:
        assert unrun_llm_notice(*pairs[0]) == (
            "soft.x: llm row at ci is not run by acf-check-diff; run acf-check-llm on the same diff"
        )


def test_only_unrun_llm_rows_selects_active_llm_rows():
    """The single owner of the llm-row selection (spec D5): no other caller of
    ``registry.active(..., detection="llm")`` in the package."""
    import ast

    root = Path(__file__).resolve().parents[1] / "python"
    callers = []
    for path in sorted(root.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for fn in ast.walk(tree):
            if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            for node in ast.walk(fn):
                if (
                    isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Attribute)
                    and node.func.attr == "active"
                    and any(
                        k.arg == "detection" and isinstance(k.value, ast.Constant) and k.value.value == "llm"
                        for k in node.keywords
                    )
                ):
                    callers.append(fn.name)
    assert callers == ["unrun_llm_rows"]
