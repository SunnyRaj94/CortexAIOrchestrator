from agent_studio.core.config import settings, load_yaml_config


def test_resolve_config_path():
    path = settings.get_config_path("app.yaml")
    assert "local" in str(path)
    cfg = load_yaml_config(path)
    assert cfg["app"]["env"] == "local"
