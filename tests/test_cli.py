import pytest

from ckd_xai import cli, config


def test_problems_are_one_line_and_exit_code_one(monkeypatch, capsys):
    def missing_column(**_):
        raise KeyError("Source columns not found: BMXBMI")

    monkeypatch.setattr(cli.nhanes, "download", missing_column)
    assert cli.main(["download"]) == 1
    assert capsys.readouterr().err == "ckd-xai: Source columns not found: BMXBMI\n"


def test_unknown_command_is_refused():
    with pytest.raises(SystemExit):
        cli.main(["bake"])


def test_root_can_be_chosen(monkeypatch, tmp_path):
    monkeypatch.setenv("CKD_XAI_ROOT", str(tmp_path))
    assert config._project_root() == tmp_path.resolve()
