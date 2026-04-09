# AI Employee - Gold Tier

**Your life and business on autopilot. Local-first, agent-driven, human-in-the-loop.**

This is the **Gold Tier** implementation of the Personal AI Employee hackathon, featuring full cross-domain integration with Odoo accounting, Facebook/Instagram social media management, comprehensive audit logging, and autonomous CEO briefings.

## Gold Tier Features

✅ **All Silver Tier Features** (Gmail, LinkedIn, File watchers)
✅ **Odoo Community Integration** - Self-hosted ERP via Docker with JSON-RPC MCP server
✅ **Facebook/Instagram Integration** - Post management and engagement monitoring
✅ **Weekly CEO Briefing Generator** - Autonomous business audit with revenue/bottleneck analysis
✅ **Comprehensive Audit Logging** - All actions logged with full traceability
✅ **Error Recovery & Graceful Degradation** - Retry logic, backoff, quarantine
✅ **Ralph Wiggum Loop** - Autonomous multi-step task completion
✅ **Twitter (X) Integration** - Post messages and generate summaries

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    AI Employee - Gold Tier                      │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                      EXTERNAL SOURCES                           │
├──────────────┬──────────────┬──────────────┬───────────────────┤
│    Gmail     │   LinkedIn   │   Facebook   │   Odoo ERP        │
│   (Emails)   │ (Professional)│  (Social)    │   (Accounting)    │
└──────┬───────┴──────┬───────┴──────┬───────┴────────┬──────────┘
       │              │              │                │
       ▼              ▼              ▼                ▼
┌─────────────────────────────────────────────────────────────────┐
│                    PERCEPTION LAYER (Watchers)                  │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐   │
│  │  Gmail   │ │ LinkedIn │ │ Facebook │ │  Odoo Connector  │   │
│  │ Watcher  │ │ Watcher  │ │ Watcher  │ │  (JSON-RPC)      │   │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────────┬─────────┘   │
└───────┼────────────┼────────────┼─────────────────┼────────────┘
        │            │            │                 │
        ▼            ▼            ▼                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                    OBSIDIAN VAULT (Local)                       │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ /Needs_Action/  │ /Plans/  │ /Done/  │ /Logs/  │ /Briefings│ │
│  ├──────────────────────────────────────────────────────────┤  │
│  │ Dashboard.md    │ Company_Handbook.md │ Business_Goals.md │  │
│  ├──────────────────────────────────────────────────────────┤  │
│  │ /Pending_Approval/  │  /Approved/  │  /Rejected/         │  │
│  │ /Accounting/  │ /Invoices/  │ /CEO_Briefings/           │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────────┬────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                    REASONING LAYER                              │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │                      CLAUDE CODE                          │ │
│  │   Read → Think → Plan → Write → Request Approval          │ │
│  │   Ralph Wiggum Loop for multi-step autonomy               │ │
│  └───────────────────────────────────────────────────────────┘ │
└────────────────────────────────┬────────────────────────────────┘
                                 │
              ┌──────────────────┴───────────────────┐
              ▼                                      ▼
┌────────────────────────────┐    ┌────────────────────────────────┐
│    HUMAN-IN-THE-LOOP       │    │         ACTION LAYER           │
│  ┌──────────────────────┐  │    │  ┌─────────────────────────┐   │
│  │ Review Approval Files│──┼───▶│  │    MCP SERVERS          │   │
│  │ Move to /Approved    │  │    │  │  ┌──────┐ ┌──────────┐  │   │
│  └──────────────────────┘  │    │  │  │Email │ │ Browser  │  │   │
│                            │    │  │  │ MCP  │ │   MCP    │  │   │
└────────────────────────────┘    │  │  └──┬───┘ └────┬─────┘  │   │
                                  │  └─────┼──────────┼────────┘   │
                                  │  ┌─────┴────┐ ┌───┴────────┐   │
                                  │  │  Odoo    │ │  Facebook  │   │
                                  │  │  MCP     │ │  MCP       │   │
                                  │  └──────────┘ └────────────┘   │
                                  └────────────────────────────────┘
                                           │
                                           ▼
                                  ┌────────────────────────────────┐
                                  │     EXTERNAL ACTIONS           │
                                  │  Send Email │ Create Invoice   │
                                  │  Post Social│ Record Payment   │
                                  │  Generate Report │ Sync Data   │
                                  └────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    ORCHESTRATION LAYER                          │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │              Orchestrator.py (Master Process)             │ │
│  │   Scheduling │ Folder Watching │ Process Management       │ │
│  └───────────────────────────────────────────────────────────┘ │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │              Watchdog.py (Health Monitor)                 │ │
│  │   Restart Failed Processes │ Alert on Errors              │ │
│  └───────────────────────────────────────────────────────────┘ │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │           Ralph Wiggum Loop (Autonomy Engine)             │ │
│  │   Multi-step task completion │ Stop hook │ Retry logic    │ │
│  └───────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

## Quick Start

### Prerequisites

- **Docker Desktop** (for Odoo) - *Optional, see alternatives below*
- Python 3.13+
- Node.js v24+ LTS
- Claude Code subscription
- Facebook Developer Account (for Facebook/Instagram API)

### 1. Install Dependencies

```bash
pip install -r requirements.txt
playwright install chromium
```

### 2. Start Odoo Community (Docker) - OPTIONAL

**Note:** Docker is optional. You can run Gold Tier without Odoo (accounting logs to CSV) or use Odoo Online.

**Option A: Docker Desktop (Recommended)**
```bash
# Install Docker Desktop from https://www.docker.com/products/docker-desktop/

# Start Odoo container (Docker Compose v2 - space not hyphen)
docker compose up -d odoo

# Or with older Docker (hyphen version)
docker-compose up -d odoo

# Wait for Odoo to initialize (2-3 minutes)
docker compose logs -f odoo

# Access Odoo at http://localhost:8069
# Default: admin / admin
```

**Option B: Odoo Online (No Docker Required)**
1. Sign up at https://www.odoo.com/trial
2. Get your database URL and API key
3. Update `mcp_servers/odoo_mcp/.env`:
   ```
   ODOO_URL=https://your-database.odoo.com
   ODOO_DB=your_database_name
   ODOO_API_KEY=your_api_key
   ```

**Option C: Skip Odoo**
- Gold Tier works without Odoo
- Accounting data logs to CSV in `/Accounting/`
- Add Odoo later when ready

### 3. Configure Odoo MCP Server

```bash
# Install Odoo MCP dependencies
cd mcp_servers/odoo_mcp
npm install

# Configure connection
cp .env.example .env
# Edit .env with your Odoo URL, database, and API key
```

### 4. Set Up Facebook/Instagram Integration

```bash
# Install Facebook MCP dependencies
cd mcp_servers/facebook_mcp
npm install

# Configure Facebook App
# 1. Create app at developers.facebook.com
# 2. Get Page Access Token
# 3. Configure .env
cp .env.example .env
```

### 5. Authenticate Gmail

```bash
python scripts/gmail_watcher.py . --auth
```

### 6. Setup LinkedIn Session

```bash
python scripts/linkedin_watcher.py . --setup
```

### 7. Start All Watchers

```bash
python scripts/start_all_watchers.py .
```

### 8. Start Ralph Wiggum Loop

```bash
# Start autonomous processing
/ralph-loop "Process all files in /Needs_Action, move to /Done when complete" \
  --completion-promise "TASK_COMPLETE" \
  --max-iterations 10
```

## Odoo Integration

### Docker Setup

The Gold Tier uses Odoo Community Edition running in Docker for accounting and ERP functions.

**docker-compose.yml:**
```yaml
version: '3.8'
services:
  odoo:
    image: odoo:19.0
    container_name: ai_employee_odoo
    ports:
      - "8069:8069"
    volumes:
      - ./odoo-data:/var/lib/odoo
      - ./odoo-addons:/mnt/extra-addons
    environment:
      - ODOO_ADMIN_PASSWORD=admin
      - ODOO_DB_NAME=ai_employee_db
    restart: unless-stopped

  db:
    image: postgres:15
    container_name: ai_employee_odoo_db
    environment:
      - POSTGRES_DB=postgres
      - POSTGRES_USER=odoo
      - POSTGRES_PASSWORD=odoo
    volumes:
      - ./postgres-data:/var/lib/postgresql/data
    restart: unless-stopped
```

### Odoo MCP Server

The Odoo MCP server provides these capabilities:

| Capability | Description | Requires Approval |
|------------|-------------|-------------------|
| `create_invoice` | Create customer invoice | Yes |
| `record_payment` | Record payment received | Yes |
| `list_invoices` | List invoices (draft-only) | No |
| `get_account_balance` | Get account balances | No |
| `create_journal_entry` | Create accounting entry | Yes |
| `list_partners` | List customers/vendors | No |

**Example Usage:**
```python
# Create invoice via MCP
await odoo_mcp.create_invoice({
    'partner_id': 123,
    'invoice_date': '2026-03-23',
    'due_date': '2026-04-23',
    'lines': [
        {'name': 'Consulting Services', 'quantity': 10, 'price_unit': 150.00}
    ]
})
```

### Odoo Setup Steps

1. **Access Odoo:** http://localhost:8069
2. **Create Database:** Follow the setup wizard
3. **Install Apps:**
   - Invoicing
   - Accounting
   - CRM (optional)
4. **Create API User:**
   - Settings → Users → Create
   - Grant Accounting/Invoicing access
   - Generate API key
5. **Configure MCP:** Update `.env` with credentials

## Facebook/Instagram Integration

### Facebook MCP Server

Provides capabilities for:

- Posting to Facebook Pages
- Posting to Instagram Business accounts
- Reading comments and messages
- Generating engagement summaries

**Setup:**

1. **Create Facebook App:**
   - Go to [developers.facebook.com](https://developers.facebook.com)
   - Create new app → Business type
   - Add Facebook Login product

2. **Get Page Access Token:**
   - Use Graph API Explorer
   - Request permissions: `pages_manage_posts`, `pages_read_engagement`, `instagram_basic`
   - Generate long-lived token

3. **Configure MCP:**
   ```bash
   # .env
   FACEBOOK_PAGE_ID=your_page_id
   FACEBOOK_ACCESS_TOKEN=your_token
   INSTAGRAM_ACCOUNT_ID=your_ig_account_id  # Optional
   ```

**Capabilities:**
```javascript
// Post to Facebook
await facebook_mcp.create_post({
    message: 'Exciting news about our AI services!',
    link: 'https://example.com',
    published: false  // Draft mode for approval
});

// Post to Instagram
await facebook_mcp.create_instagram_post({
    caption: 'Behind the scenes at our office',
    media_url: 'https://example.com/image.jpg'
});

// Get engagement summary
await facebook_mcp.get_engagement_summary({
    since: '2026-03-01',
    until: '2026-03-23'
});
```

## Weekly CEO Briefing

The Gold Tier automatically generates comprehensive CEO briefings every Sunday night.

**Briefing Contents:**

- **Revenue Analysis:** Total earned, MTD, trends
- **Completed Tasks:** Weekly accomplishments
- **Bottlenecks:** Delayed tasks analysis
- **Cost Optimization:** Unused subscriptions
- **Upcoming Deadlines:** Project timeline review
- **Proactive Suggestions:** AI recommendations

**Schedule:**
```bash
# Cron job (Linux/Mac)
0 20 * * 0 cd /path/to/vault && python scripts/generate_ceo_briefing.py

# Task Scheduler (Windows)
# Create task to run weekly on Sunday at 8:00 PM
```

**Example Briefing:**
```markdown
# Monday Morning CEO Briefing
**Period:** March 17-23, 2026

## Executive Summary
Strong week with revenue ahead of target. Two bottlenecks identified.

## Revenue
- **This Week:** $2,450
- **MTD:** $4,500 (45% of $10,000 target)
- **Trend:** On track

## Completed Tasks
- [x] Client A invoice sent and paid
- [x] Project Alpha milestone delivered
- [x] Social media posts scheduled

## Bottlenecks
| Task | Expected | Actual | Delay |
|------|----------|--------|-------|
| Client B proposal | 2 days | 5 days | +3 days |

## Proactive Suggestions

### Cost Optimization
- **Notion:** No team activity in 45 days. Cost: $15/month.
  - [ACTION] Cancel subscription? Move to /Pending_Approval

### Upcoming Deadlines
- Project Alpha final delivery: March 31 (8 days)
- Quarterly tax prep: April 15 (23 days)
```

## Audit Logging

All actions are logged with full traceability.

**Log Format:**
```json
{
  "timestamp": "2026-03-23T10:30:00Z",
  "action_type": "email_send",
  "actor": "claude_code",
  "target": "client@example.com",
  "parameters": {"subject": "Invoice #123"},
  "approval_status": "approved",
  "approved_by": "human",
  "result": "success",
  "duration_ms": 1250
}
```

**Log Files:**
```
Logs/
├── audit_2026-03-23.jsonl      # All actions
├── odoo_2026-03-23.jsonl       # Odoo operations
├── facebook_2026-03-23.jsonl   # Social media actions
├── gmail_2026-03-23.jsonl      # Gmail activity
└── errors_2026-03-23.jsonl     # Error log
```

## Error Recovery

### Retry Logic

```python
@with_retry(max_attempts=3, base_delay=1, max_delay=60)
def send_email(to, subject, body):
    # Transient errors trigger exponential backoff
    pass
```

### Graceful Degradation

| Component Failure | Degradation Strategy |
|-------------------|---------------------|
| Gmail API down | Queue emails locally |
| Odoo unavailable | Log transactions to CSV |
| Facebook API error | Save posts as drafts |
| Claude Code crash | Ralph Wiggum auto-restart |

### Quarantine System

Files that cause repeated errors are moved to `/Archive folder created/` for manual review.

## Ralph Wiggum Loop

The Ralph Wiggum pattern enables autonomous multi-step task completion.

**How It Works:**

1. Orchestrator creates state file with prompt
2. Claude works on task
3. Claude tries to exit
4. Stop hook checks: Is task file in /Done?
5. YES → Allow exit (complete)
6. NO → Block exit, re-inject prompt (loop continues)

**Usage:**
```bash
# Start Ralph loop
/ralph-loop "Process all files in /Needs_Action, move to /Done when complete" \
  --completion-promise "TASK_COMPLETE" \
  --max-iterations 10

# Or with file movement detection
/ralph-loop "Complete accounting sync with Odoo" \
  --completion-file "/Done/ACCOUNTING_SYNC_COMPLETE.md"
```

## Folder Structure

```
AI_Employee_Vault/
├── mcp_servers/
│   ├── odoo_mcp/               # Odoo JSON-RPC server
│   │   ├── index.js
│   │   ├── odoo_client.js
│   │   └── .env
│   └── facebook_mcp/           # Facebook/Instagram server
│       ├── index.js
│       ├── facebook_client.js
│       └── .env
├── scripts/
│   ├── gmail_watcher.py        # Gmail monitoring
│   ├── linkedin_watcher.py     # LinkedIn monitoring
│   ├── facebook_watcher.py     # Facebook monitoring ✨ NEW
│   ├── filesystem_watcher.py   # File drop monitoring
│   ├── orchestrator.py         # Task orchestration
│   ├── generate_ceo_briefing.py # Weekly briefing ✨ NEW
│   ├── audit_logger.py         # Audit logging ✨ NEW
│   ├── error_recovery.py       # Error handlers ✨ NEW
│   └── start_all_watchers.py   # Unified launcher
├── docker-compose.yml          # Odoo Docker setup ✨ NEW
├── Inbox/                      # Raw incoming items
├── Needs_Action/               # Items requiring attention
├── Plans/                      # Multi-step task plans
├── Pending_Approval/           # Awaiting human approval
├── Approved/                   # Approved actions
├── Rejected/                   # Rejected actions
├── Done/                       # Completed tasks
├── Files/Incoming/             # Drop folder for files
├── Logs/                       # Activity logs
├── Briefings/                  # CEO briefings ✨ NEW
├── Accounting/                 # Odoo sync data ✨ NEW
├── Invoices/                   # Generated invoices
├── credentials.json            # Gmail OAuth
├── token.json                  # Gmail OAuth token
├── Dashboard.md                # Real-time status
├── Business_Goals.md           # Q1/Q2 objectives
├── Company_Handbook.md         # Rules of engagement
└── GOLD_TIER_README.md         # This file
```

## Gold Tier Checklist

- [ ] All Silver Tier features working
- [ ] Docker Desktop installed and running
- [ ] Odoo container started and accessible
- [ ] Odoo MCP server configured and tested
- [ ] Facebook Developer app created
- [ ] Facebook MCP server configured
- [ ] CEO Briefing generator tested
- [ ] Audit logging active
- [ ] Error recovery handlers implemented
- [ ] Ralph Wiggum loop configured
- [ ] All watchers start successfully
- [ ] Weekly scheduling configured

## Security Considerations

### Credential Management

```bash
# .env (NEVER commit)
ODOO_URL=http://localhost:8069
ODOO_DB=ai_employee_db
ODOO_API_KEY=your_api_key

FACEBOOK_PAGE_ID=123456789
FACEBOOK_ACCESS_TOKEN=your_long_lived_token

# Add to .gitignore
.env
*.token
credentials.json
```

### Permission Boundaries

| Action | Auto-Approve | Require Approval |
|--------|-------------|------------------|
| Odoo invoice creation | Never | Always |
| Odoo payment recording | Never | Always |
| Facebook post draft | Yes | Publishing |
| Email to known contacts | Draft | Sending |

## Troubleshooting

### Odoo Issues

**"Container won't start"**
```bash
docker-compose down
docker-compose up -d
docker-compose logs odoo
```

**"Cannot connect to Odoo"**
```bash
# Check if port 8069 is available
netstat -ano | findstr :8069
```

### Facebook Issues

**"Invalid access token"**
```bash
# Regenerate token at developers.facebook.com
# Ensure permissions: pages_manage_posts, pages_read_engagement
```

### Ralph Wiggum Loop Issues

**"Loop won't terminate"**
```bash
# Check completion promise
# Ensure files are moving to /Done
# Review max-iterations setting
```

## Next Steps (Platinum Tier)

To upgrade to Platinum Tier:
- Deploy to cloud VM (Oracle/AWS)
- Implement work-zone specialization (Cloud vs Local)
- Add A2A (Agent-to-Agent) communication
- Set up 24/7 monitoring and health checks
- Deploy Odoo on cloud with HTTPS

## Resources

- [Hackathon Document](Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md)
- [Odoo 19 API Docs](https://www.odoo.com/documentation/19.0/developer/reference/external_api.html)
- [Facebook Graph API](https://developers.facebook.com/docs/graph-api)
- [Ralph Wiggum Plugin](https://github.com/anthropics/claude-code/tree/main/.claude/plugins/ralph-wiggum)
- [Docker Compose Docs](https://docs.docker.com/compose/)

---

*AI Employee v0.3 (Gold Tier) - Built for Panaversity Hackathon 0*
