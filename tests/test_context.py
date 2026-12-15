from agentic_sdlc.context import resolve_path

def test_relative_config_path_is_workspace_relative(tmp_path):
    assert resolve_path("config/default.yaml",workspace=tmp_path)==(tmp_path/"config/default.yaml").resolve()
