import pytest
from agent_studio.tools.rag_mcp_server import RAGMCPServer

def test_rag_mcp_server_tools(tmp_path):
    server = RAGMCPServer(chroma_db_path=str(tmp_path / "chroma"))
    tools = server.get_tools()
    tool_names = [t["name"] for t in tools]
    
    assert "rag_store_doc" in tool_names
    assert "rag_search" in tool_names
    assert "rag_delete_doc" in tool_names
    assert "rag_list_indices" in tool_names
