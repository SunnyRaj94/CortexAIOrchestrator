import { Conversation, TelemetryEvent } from './types';

export const initialConversations: Conversation[] = [
  {
    id: 'cnv_stripe_billing',
    title: 'Implement Stripe Coupon Validation',
    created_at: '2026-08-04T10:00:00.000Z',
  },
  {
    id: 'cnv_tokyo_travel',
    title: 'Tokyo 3-Day Itinerary Planner',
    created_at: '2026-08-04T12:30:00.000Z',
  },
  {
    id: 'cnv_data_pipeline',
    title: 'Postgres Data Sync Pipeline',
    created_at: '2026-08-04T14:45:00.000Z',
  },
];

// Helper to generate UUIDs
const uuid = () => Math.random().toString(36).substring(2, 15);

export const generateMockEvents = (
  conversationId: string,
  hitlResponse?: { hitl_id: string; response: any }
): TelemetryEvent[] => {
  const baseTime = new Date('2026-08-04T15:00:00Z');
  const addSeconds = (secs: number) => new Date(baseTime.getTime() + secs * 1000).toISOString();

  if (conversationId === 'cnv_stripe_billing') {
    const events: TelemetryEvent[] = [
      {
        event_id: 'evt_stripe_1',
        session_id: 'ses_stripe',
        conversation_id: 'cnv_stripe_billing',
        run_id: 'run_stripe_1',
        timestamp: addSeconds(0),
        event_type: 'user_message',
        status: 'completed',
        payload: {
          role: 'user',
          content: 'Please update the Stripe billing flow in controllers/billing.go to support coupon application.',
        },
      },
      {
        event_id: 'evt_stripe_2',
        session_id: 'ses_stripe',
        conversation_id: 'cnv_stripe_billing',
        run_id: 'run_stripe_1',
        timestamp: addSeconds(2),
        event_type: 'agent_thinking',
        status: 'running',
        payload: {
          text: 'Scanning project repository directory structure to locate billing controller files.',
        },
      },
      {
        event_id: 'evt_stripe_3',
        session_id: 'ses_stripe',
        conversation_id: 'cnv_stripe_billing',
        run_id: 'run_stripe_1',
        timestamp: addSeconds(4),
        event_type: 'tool_started',
        status: 'running',
        payload: {
          tool_name: 'view_file',
          input: { AbsolutePath: '/controllers/billing.go' },
        },
      },
      {
        event_id: 'evt_stripe_4',
        session_id: 'ses_stripe',
        conversation_id: 'cnv_stripe_billing',
        run_id: 'run_stripe_1',
        timestamp: addSeconds(6),
        event_type: 'tool_completed',
        status: 'running',
        payload: {
          tool_name: 'view_file',
          input: { AbsolutePath: '/controllers/billing.go' },
          output: `package controllers\n\nimport (\n\t"github.com/stripe/stripe-go/v72"\n)\n\nfunc ProcessPayment(amount int64, currency string) error {\n\t// TODO: Check if coupons are applicable\n\treturn nil\n}`,
          duration_ms: 1800,
        },
      },
      {
        event_id: 'evt_stripe_5',
        session_id: 'ses_stripe',
        conversation_id: 'cnv_stripe_billing',
        run_id: 'run_stripe_1',
        timestamp: addSeconds(8),
        event_type: 'agent_thinking',
        status: 'running',
        payload: {
          text: 'Found the main payment handler in controllers/billing.go. Next, let us search the workspace configuration to determine how Stripe is initialized.',
        },
      },
      {
        event_id: 'evt_stripe_6',
        session_id: 'ses_stripe',
        conversation_id: 'cnv_stripe_billing',
        run_id: 'run_stripe_1',
        timestamp: addSeconds(10),
        event_type: 'tool_started',
        status: 'running',
        payload: {
          tool_name: 'grep_search',
          input: { Query: 'stripe.Key', SearchPath: '/config' },
        },
      },
      {
        event_id: 'evt_stripe_7',
        session_id: 'ses_stripe',
        conversation_id: 'cnv_stripe_billing',
        run_id: 'run_stripe_1',
        timestamp: addSeconds(12),
        event_type: 'tool_completed',
        status: 'running',
        payload: {
          tool_name: 'grep_search',
          input: { Query: 'stripe.Key', SearchPath: '/config' },
          output: `config/stripe.go:12:\tstripe.Key = os.Getenv("STRIPE_SECRET_KEY")`,
          duration_ms: 1200,
        },
      },
      {
        event_id: 'evt_stripe_8',
        session_id: 'ses_stripe',
        conversation_id: 'cnv_stripe_billing',
        run_id: 'run_stripe_1',
        timestamp: addSeconds(14),
        event_type: 'agent_thinking',
        status: 'running',
        payload: {
          text: 'Stripe configuration is active. Now we must ask the user whether to look up coupon details via Stripe Live API or rely on local validation code.',
        },
      },
      {
        event_id: 'evt_stripe_9',
        session_id: 'ses_stripe',
        conversation_id: 'cnv_stripe_billing',
        run_id: 'run_stripe_1',
        timestamp: addSeconds(16),
        event_type: 'hitl_request',
        status: 'waiting_hitl',
        payload: {
          hitl_id: 'hitl_stripe_validation',
          prompt: 'Do you want to fetch and validate coupon codes directly via Stripe\'s API or use a local mock map?',
          options_schema: {
            type: 'object',
            properties: {
              validation_method: {
                type: 'string',
                description: 'The preferred method for coupon verification.',
                enum: ['Stripe API Fetching', 'Local Cache Map'],
                default: 'Stripe API Fetching',
              },
              cache_ttl_minutes: {
                type: 'number',
                description: 'Time to live for local coupon configuration (minutes).',
                default: 60,
              },
            },
            required: ['validation_method'],
          },
        },
      },
    ];

    if (hitlResponse && hitlResponse.hitl_id === 'hitl_stripe_validation') {
      events[events.length - 1].status = 'completed'; // update hitl_request status
      
      events.push({
        event_id: 'evt_stripe_10',
        session_id: 'ses_stripe',
        conversation_id: 'cnv_stripe_billing',
        run_id: 'run_stripe_1',
        timestamp: addSeconds(18),
        event_type: 'hitl_response',
        status: 'running',
        payload: {
          hitl_id: 'hitl_stripe_validation',
          response: hitlResponse.response,
        },
      });

      events.push({
        event_id: 'evt_stripe_11',
        session_id: 'ses_stripe',
        conversation_id: 'cnv_stripe_billing',
        run_id: 'run_stripe_1',
        timestamp: addSeconds(20),
        event_type: 'agent_thinking',
        status: 'running',
        payload: {
          text: `Received HITL response. Selection: ${JSON.stringify(hitlResponse.response)}. Implementing payment verification accordingly.`,
        },
      });

      events.push({
        event_id: 'evt_stripe_12',
        session_id: 'ses_stripe',
        conversation_id: 'cnv_stripe_billing',
        run_id: 'run_stripe_1',
        timestamp: addSeconds(22),
        event_type: 'agent_message',
        status: 'completed',
        payload: {
          role: 'agent',
          content: `I have updated the Stripe billing setup. Payment validation now uses: **${
            hitlResponse.response?.validation_method || 'Stripe API Fetching'
          }** (TTL: ${hitlResponse.response?.cache_ttl_minutes ?? 60}m).\n\nThe implementation was successfully completed inside \`controllers/billing.go\`.`,
        },
      });
    }

    return events;
  }

  if (conversationId === 'cnv_tokyo_travel') {
    return [
      {
        event_id: 'evt_tokyo_1',
        session_id: 'ses_tokyo',
        conversation_id: 'cnv_tokyo_travel',
        run_id: 'run_tokyo_1',
        timestamp: addSeconds(0),
        event_type: 'user_message',
        status: 'completed',
        payload: {
          role: 'user',
          content: 'Design a 3-day itinerary for Tokyo with a budget of $500.',
        },
      },
      {
        event_id: 'evt_tokyo_2',
        session_id: 'ses_tokyo',
        conversation_id: 'cnv_tokyo_travel',
        run_id: 'run_tokyo_1',
        timestamp: addSeconds(2),
        event_type: 'agent_thinking',
        status: 'running',
        payload: {
          text: 'Searching for affordable attractions, transit, and hostel rates in Tokyo.',
        },
      },
      {
        event_id: 'evt_tokyo_3',
        session_id: 'ses_tokyo',
        conversation_id: 'cnv_tokyo_travel',
        run_id: 'run_tokyo_1',
        timestamp: addSeconds(4),
        event_type: 'tool_started',
        status: 'running',
        payload: {
          tool_name: 'search_web',
          input: { query: 'tokyo 3 day budget itinerary free attractions' },
        },
      },
      {
        event_id: 'evt_tokyo_4',
        session_id: 'ses_tokyo',
        conversation_id: 'cnv_tokyo_travel',
        run_id: 'run_tokyo_1',
        timestamp: addSeconds(6),
        event_type: 'tool_completed',
        status: 'running',
        payload: {
          tool_name: 'search_web',
          input: { query: 'tokyo 3 day budget itinerary free attractions' },
          output: 'Top spots: Sensoji Temple (free), Shibuya Crossing (free), Meiji Shrine (free), Tokyo Metropolitan Bldg (free observatory). Hostels start at ~$35/night.',
          duration_ms: 950,
        },
      },
      {
        event_id: 'evt_tokyo_5',
        session_id: 'ses_tokyo',
        conversation_id: 'cnv_tokyo_travel',
        run_id: 'run_tokyo_1',
        timestamp: addSeconds(8),
        event_type: 'agent_message',
        status: 'completed',
        payload: {
          role: 'agent',
          content: 'Here is your Tokyo budget 3-day itinerary:\n\n**Day 1: Historic Asakusa**\n* Visit Senso-ji Temple (Free)\n* Walk around Ueno Park\n* Stay at Nui. Hostel (~$38)\n\n**Day 2: Modern Shibuya & Shinjuku**\n* Walk across Shibuya Crossing\n* Visit Meiji Shrine (Free)\n* View Tokyo from Metropolitan Building Observation Deck (Free)\n\n**Day 3: Pop Culture & Gardens**\n* Explore Akihabara\n* Walk through Koishikawa Korakuen Garden (~$3)\n\nEstimated Cost: ~$180 (Accommodation + transit + street food). Would you like flights estimates?',
        },
      },
    ];
  }

  if (conversationId === 'cnv_data_pipeline') {
    return [
      {
        event_id: 'evt_sync_1',
        session_id: 'ses_sync',
        conversation_id: 'cnv_data_pipeline',
        run_id: 'run_sync_1',
        timestamp: addSeconds(0),
        event_type: 'user_message',
        status: 'completed',
        payload: {
          role: 'user',
          content: 'Fix the syntax error in my Postgres sync script sync.py.',
        },
      },
      {
        event_id: 'evt_sync_2',
        session_id: 'ses_sync',
        conversation_id: 'cnv_data_pipeline',
        run_id: 'run_sync_1',
        timestamp: addSeconds(2),
        event_type: 'agent_thinking',
        status: 'running',
        payload: {
          text: 'Checking the project workspace for any file named sync.py.',
        },
      },
      {
        event_id: 'evt_sync_3',
        session_id: 'ses_sync',
        conversation_id: 'cnv_data_pipeline',
        run_id: 'run_sync_1',
        timestamp: addSeconds(4),
        event_type: 'tool_started',
        status: 'running',
        payload: {
          tool_name: 'view_file',
          input: { AbsolutePath: '/scripts/sync.py' },
        },
      },
      {
        event_id: 'evt_sync_4',
        session_id: 'ses_sync',
        conversation_id: 'cnv_data_pipeline',
        run_id: 'run_sync_1',
        timestamp: addSeconds(6),
        event_type: 'tool_failed',
        status: 'running',
        payload: {
          tool_name: 'view_file',
          input: { AbsolutePath: '/scripts/sync.py' },
          error: 'File not found: /scripts/sync.py',
          duration_ms: 450,
        },
      },
      {
        event_id: 'evt_sync_5',
        session_id: 'ses_sync',
        conversation_id: 'cnv_data_pipeline',
        run_id: 'run_sync_1',
        timestamp: addSeconds(8),
        event_type: 'agent_thinking',
        status: 'running',
        payload: {
          text: 'The file was not found under /scripts/sync.py. Running workspace search to locate files matching "sync.py".',
        },
      },
      {
        event_id: 'evt_sync_6',
        session_id: 'ses_sync',
        conversation_id: 'cnv_data_pipeline',
        run_id: 'run_sync_1',
        timestamp: addSeconds(10),
        event_type: 'tool_started',
        status: 'running',
        payload: {
          tool_name: 'find_files',
          input: { Pattern: '*sync.py' },
        },
      },
      {
        event_id: 'evt_sync_7',
        session_id: 'ses_sync',
        conversation_id: 'cnv_data_pipeline',
        run_id: 'run_sync_1',
        timestamp: addSeconds(12),
        event_type: 'tool_completed',
        status: 'running',
        payload: {
          tool_name: 'find_files',
          input: { Pattern: '*sync.py' },
          output: 'Found 1 file: /src/jobs/sync.py',
          duration_ms: 800,
        },
      },
      {
        event_id: 'evt_sync_8',
        session_id: 'ses_sync',
        conversation_id: 'cnv_data_pipeline',
        run_id: 'run_sync_1',
        timestamp: addSeconds(14),
        event_type: 'tool_started',
        status: 'running',
        payload: {
          tool_name: 'view_file',
          input: { AbsolutePath: '/src/jobs/sync.py' },
        },
      },
      {
        event_id: 'evt_sync_9',
        session_id: 'ses_sync',
        conversation_id: 'cnv_data_pipeline',
        run_id: 'run_sync_1',
        timestamp: addSeconds(16),
        event_type: 'tool_completed',
        status: 'running',
        payload: {
          tool_name: 'view_file',
          input: { AbsolutePath: '/src/jobs/sync.py' },
          output: `def sync_db():\n\tconn = get_postgres_connection()\n\tcursor = conn.cursor()\n\tquery = "SELECT * FROM users"\n\tcursor.execute(query)\n\trows = cursor.fetchall()\n\tprint("Successfully synced columns")\n\tdata = [\n\t\t"name"\n\t\t"email" # Missing comma here\n\t\t"created_at"\n\t]\n\treturn rows`,
          duration_ms: 550,
        },
      },
      {
        event_id: 'evt_sync_10',
        session_id: 'ses_sync',
        conversation_id: 'cnv_data_pipeline',
        run_id: 'run_sync_1',
        timestamp: addSeconds(18),
        event_type: 'agent_thinking',
        status: 'running',
        payload: {
          text: 'Found syntax error in /src/jobs/sync.py at lines 9-11: list elements "name", "email", and "created_at" are missing separating commas.',
        },
      },
      {
        event_id: 'evt_sync_11',
        session_id: 'ses_sync',
        conversation_id: 'cnv_data_pipeline',
        run_id: 'run_sync_1',
        timestamp: addSeconds(20),
        event_type: 'agent_message',
        status: 'completed',
        payload: {
          role: 'agent',
          content: 'I found the syntax error in `/src/jobs/sync.py`! You were missing commas separating list elements at line 9. Here is the corrected array:\n\n```python\n\tdata = [\n\t\t"name",\n\t\t"email",\n\t\t"created_at"\n\t]\n```\nWould you like me to commit this fix?',
        },
      },
    ];
  }

  // Fallback for custom user created conversations
  return [
    {
      event_id: 'evt_' + uuid(),
      session_id: 'ses_custom',
      conversation_id: conversationId,
      run_id: 'run_custom',
      timestamp: addSeconds(0),
      event_type: 'agent_message',
      status: 'completed',
      payload: {
        role: 'agent',
        content: `Welcome to your new conversation! How can I assist you today?`,
      },
    },
  ];
};
