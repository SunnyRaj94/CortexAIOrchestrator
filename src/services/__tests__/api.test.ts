import { describe, it, expect } from 'vitest';
import { api } from '../api';

describe('Backend API Service Suite (20 Endpoints)', () => {
  it('1. checkHealth - returns health status', async () => {
    const health = await api.checkHealth();
    expect(health.status).toBe('healthy');
  });

  it('2. registerUser - registers a new user', async () => {
    const newUser = await api.registerUser({
      user_name: 'Test User',
      email: 'test@example.com',
      role: 'admin',
    });
    expect(newUser.user_id).toBeDefined();
    expect(newUser.user_name).toBe('Test User');
  });

  it('3. getUsers - lists active users', async () => {
    const users = await api.getUsers();
    expect(Array.isArray(users)).toBe(true);
    expect(users.length).toBeGreaterThan(0);
  });

  it('4. getUserById - fetches user profile', async () => {
    const users = await api.getUsers();
    const user = await api.getUserById(users[0].user_id);
    expect(user.user_id).toBe(users[0].user_id);
  });

  it('5. updateUser - updates user profile', async () => {
    const users = await api.getUsers();
    const updated = await api.updateUser(users[0].user_id, { user_name: 'Updated Name' });
    expect(updated.user_name).toBe('Updated Name');
  });

  it('6. deleteUser - deletes a user', async () => {
    const created = await api.registerUser({ user_name: 'To Delete', email: 'delete@example.com' });
    const res = await api.deleteUser(created.user_id);
    expect(res.status).toBe('deleted');
  });

  it('7. createConversation - creates conversation with user_payload', async () => {
    const conv = await api.createConversation('Test Conv', 'ResearchAgent', {
      user_id: 'user_123',
      user_name: 'Sunny Raj',
    });
    expect(conv.id).toBeDefined();
    expect(conv.title).toBe('Test Conv');
  });

  it('8. getConversations - lists conversations', async () => {
    const list = await api.getConversations();
    expect(Array.isArray(list)).toBe(true);
  });

  it('9. getUserConversations - lists conversations for a user', async () => {
    const list = await api.getUserConversations('user_123');
    expect(Array.isArray(list)).toBe(true);
  });

  it('10. getConversationEvents - fetches events for session', async () => {
    const convs = await api.getConversations();
    const events = await api.getConversationEvents(convs[0]?.id || 'conv_12345678');
    expect(Array.isArray(events)).toBe(true);
  });

  it('11. deleteConversation - deletes conversation', async () => {
    const conv = await api.createConversation('Delete Me');
    await api.deleteConversation(conv.id);
  });

  it('12. sendStreamMessage - sends follow-up chat stream message', async () => {
    await expect(api.sendStreamMessage('conv_123', 'Hello stream')).resolves.not.toThrow();
  });

  it('13. postConversationMessage - pushes message into queue', async () => {
    await expect(api.postConversationMessage('conv_123', 'Hello message')).resolves.not.toThrow();
  });

  it('14. getAgents - lists available AI agents', async () => {
    const agents = await api.getAgents();
    expect(Array.isArray(agents)).toBe(true);
    expect(agents.length).toBeGreaterThan(0);
  });

  it('15. getTools - lists registered tools', async () => {
    const tools = await api.getTools();
    expect(Array.isArray(tools)).toBe(true);
  });

  it('16. getHitlRequests - lists HITL requests', async () => {
    const requests = await api.getHitlRequests();
    expect(Array.isArray(requests)).toBe(true);
  });

  it('17. approveHitlRequest - resolves HITL request with approve status', async () => {
    const res = await api.approveHitlRequest('req_123', true);
    expect(res.status).toBe('resolved');
    expect(res.approved).toBe(true);
  });

  it('18. getMcpServers - lists active MCP servers', async () => {
    const mcp = await api.getMcpServers();
    expect(Array.isArray(mcp)).toBe(true);
  });

  it('19. registerMcpServer - registers new MCP server', async () => {
    const server = await api.registerMcpServer({
      server_name: 'test_mcp',
      command: 'npx',
      args: ['-y', '@modelcontextprotocol/server-filesystem', './workspace'],
    });
    expect(server.server_name).toBe('test_mcp');
  });
});
