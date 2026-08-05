import os
from pathlib import Path
from fastapi import APIRouter
from typing import List, Dict, Any
from agent_studio.core.config import settings, load_yaml_config

router = APIRouter()


@router.get("/agents")
async def list_agents() -> List[Dict[str, Any]]:
    agents_dir = Path("configs") / settings.APP_ENV / "agents"
    results = []
    if agents_dir.exists():
        for filename in os.listdir(agents_dir):
            if filename.endswith(".yaml") or filename.endswith(".yml"):
                try:
                    cfg = load_yaml_config(agents_dir / filename)
                    agent_info = cfg.get("agent", {})
                    results.append(
                        {
                            "name": agent_info.get("name"),
                            "description": agent_info.get("description"),
                            "model": agent_info.get("model", {}),
                            "sandbox": agent_info.get("sandbox", {}),
                        }
                    )
                except Exception:
                    pass
    return results
