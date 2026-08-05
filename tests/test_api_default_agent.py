import pytest
from agent_studio.core.config import settings, load_yaml_config

def test_global_planner_agent_config_exists():
    config_path = settings.get_config_path("agents/global_planner_agent.yaml")
    assert config_path.exists()
    
    cfg = load_yaml_config(config_path)
    assert cfg["agent"]["name"] == "GlobalPlannerAgent"
