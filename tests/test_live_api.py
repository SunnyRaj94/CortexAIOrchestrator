import asyncio
import httpx
import sys
from agent_studio.core.config import settings


async def run_live_chat_flow():
    # Fetch configured provider config
    from agent_studio.core.config import load_yaml_config

    models_cfg = load_yaml_config(settings.get_config_path("models.yaml"))
    base_url = models_cfg.get("providers", {}).get("openai", {}).get("base_url", "")
    is_local = "localhost" in base_url or "127.0.0.1" in base_url

    api_key = settings.get_env_var("OPENAI_API_KEY", "")
    if ("placeholder" in api_key or not api_key) and not is_local:
        print(
            "[WARNING] OPENAI_API_KEY is not set. Please set a valid OpenAI key in your .env file to run a live chat test."
        )
        sys.exit(0)

    print(
        f"Testing Live API connection on http://localhost:{settings.PORT} using model configuration..."
    )

    conversation_id = "live_test_conv"
    client = httpx.AsyncClient()

    # 1. Initialize conversation
    print("\n1. Creating conversation session...")
    init_res = await client.post(
        f"http://localhost:{settings.PORT}/api/v1/conversations",
        json={"conversation_id": conversation_id, "agent_name": "ResearchAgent"},
    )
    print(f"Status: {init_res.status_code}, Response: {init_res.json()}")

    # 2. Start GET SSE Stream (will trigger agent stream run)
    print("\n2. Connecting to SSE Event Stream...")
    url = f"http://localhost:{settings.PORT}/api/v1/conversations/{conversation_id}/stream?message=hello&agent_name=ResearchAgent"

    try:
        async with client.stream("GET", url, timeout=20.0) as response:
            if response.status_code != 200:
                print(f"Error connecting to stream: {response.status_code}")
                return

            print("Successfully connected. Streaming events:")
            async for line in response.aiter_lines():
                if line.strip():
                    print(line)
    except Exception as e:
        print(f"Error reading SSE stream: {e}")


if __name__ == "__main__":
    asyncio.run(run_live_chat_flow())
