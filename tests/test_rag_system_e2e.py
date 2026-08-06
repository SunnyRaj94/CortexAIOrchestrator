import pytest
from agent_studio.agents.rag.agent import RagAgent

def test_full_rag_workflow(tmp_path):
    chroma_dir = str(tmp_path / "chroma")
    agent = RagAgent(config_path="configs/local/agents/rag_agent.yaml", chroma_dir=chroma_dir)
    
    # 1. Create dummy document
    doc = tmp_path / "salary_statement_2024.txt"
    doc.write_text("Salary for employee John Doe in 2024 is $150,000 annually.")
    
    # 2. Store document
    count = agent.mcp_server.engine.store_document(str(doc), index_name="financial")
    assert count > 0
    
    # 3. Search without specifying index (multi-index fallback)
    search_res = agent.process_query("How much is John Doe's salary?")
    assert "John Doe" in search_res
    assert "financial" in search_res
    
    # 4. Trigger Delete operation with HITL confirmation prompt
    prompt = agent.process_query("delete salary_statement_2024.txt")
    assert "CONFIRM_REQUIRED" in prompt
    
    # 5. Confirm Delete
    confirm_res = agent.process_query("yes", user_confirmation=True)
    assert "Successfully deleted" in confirm_res
    
    # 6. Verify deletion
    indices = agent.mcp_server.engine.search("John Doe", index_name="financial")
    assert len(indices) == 0
