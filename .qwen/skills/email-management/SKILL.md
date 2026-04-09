---
name: email-management
description: |
  Email management via Gmail MCP server. Send emails, create drafts, search inbox,
  and triage messages. Use for email communication tasks, invoice delivery, client responses,
  and inbox management. Requires Gmail API credentials setup.
---

# Email Management

Manage email communications through Gmail MCP integration.

## Prerequisites

### Gmail API Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable Gmail API
4. Create OAuth 2.0 credentials (Desktop app)
5. Download `credentials.json` to a secure location
6. Run initial auth flow to generate token

### Environment Variables

Create a `.env` file (never commit to git):

```bash
# .env - Add to .gitignore
GMAIL_CLIENT_ID=your_client_id
GMAIL_CLIENT_SECRET=your_client_secret
GMAIL_TOKEN_PATH=/secure/path/to/token.json
```

## Server Lifecycle

### Start Email MCP Server

```bash
# Using helper script (recommended)
bash scripts/start-server.sh

# Or manually with Node.js
node index.js &
```

### Stop Email MCP Server

```bash
# Using helper script
bash scripts/stop-server.sh

# Or manually
pkill -f "email-mcp"
```

### Verify Server

```bash
python3 scripts/verify.py
```

Expected: `✓ Email MCP server running`

## Quick Reference

### Send Email

```bash
python3 scripts/mcp-client.py call -u http://localhost:8707 -t send_email \
  -p '{"to": "client@example.com", "subject": "Invoice #1234", "body": "Please find attached...", "attachments": ["/path/to/file.pdf"]}'
```

### Create Draft

```bash
python3 scripts/mcp-client.py call -u http://localhost:8707 -t create_draft \
  -p '{"to": "client@example.com", "subject": "Following up", "body": "Hi there..."}'
```

### Search Emails

```bash
# Search unread important emails
python3 scripts/mcp-client.py call -u http://localhost:8707 -t search_emails \
  -p '{"query": "is:unread is:important", "maxResults": 10}'

# Search by sender
python3 scripts/mcp-client.py call -u http://localhost:8707 -t search_emails \
  -p '{"query": "from:client@example.com", "maxResults": 5}'

# Search by subject
python3 scripts/mcp-client.py call -u http://localhost:8707 -t search_emails \
  -p '{"query": "subject:invoice", "maxResults": 10}'
```

### Read Email

```bash
python3 scripts/mcp-client.py call -u http://localhost:8707 -t read_email \
  -p '{"messageId": "msg_id_here"}'
```

### Mark as Read

```bash
python3 scripts/mcp-client.py call -u http://localhost:8707 -t mark_read \
  -p '{"messageId": "msg_id_here"}'
```

### Archive Email

```bash
python3 scripts/mcp-client.py call -u http://localhost:8707 -t archive_email \
  -p '{"messageId": "msg_id_here"}'
```

## Workflow: Email Triage

1. Search for unread important emails
2. Read each email
3. Categorize by type (invoice request, inquiry, spam, etc.)
4. Create action files in `/Needs_Action/` for items requiring response
5. Archive processed emails

## Workflow: Invoice Sending

1. Generate invoice PDF (or retrieve from `/Invoices/`)
2. Create approval request in `/Pending_Approval/`
3. Wait for human to move file to `/Approved/`
4. Send email with attachment via MCP
5. Log action to `/Logs/`
6. Move files to `/Done/`

## Workflow: Draft Reply

1. Read original email
2. Create draft with suggested reply
3. Save draft for human review
4. Create action file noting draft created

## Human-in-the-Loop Pattern

For sensitive actions (sending to new contacts, bulk emails, payments):

```markdown
---
type: approval_request
action: send_email
to: client@example.com
subject: Invoice #1234 - $1,500
attachment: /Vault/Invoices/2026-01_Client_A.pdf
created: 2026-01-07T10:30:00Z
status: pending
---

## Email Details
- **To**: client@example.com
- **Subject**: Invoice #1234 - $1,500
- **Attachment**: January 2026 Invoice

## To Approve
Move this file to `/Approved` folder.

## To Reject
Move this file to `/Rejected` folder.
```

## Tool Reference

| Tool | Purpose | Parameters |
|------|---------|------------|
| `send_email` | Send email immediately | `to`, `subject`, `body`, `attachments?` |
| `create_draft` | Create draft for review | `to`, `subject`, `body`, `cc?`, `bcc?` |
| `search_emails` | Search inbox | `query`, `maxResults?` |
| `read_email` | Read email content | `messageId` |
| `mark_read` | Mark as read | `messageId` |
| `archive_email` | Archive email | `messageId` |
| `list_labels` | Get labels/folders | - |
| `add_label` | Apply label | `messageId`, `labelName` |

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Authentication failed | Re-run OAuth flow, check token.json |
| 403 Forbidden | Enable Gmail API in Google Cloud Console |
| Rate limit exceeded | Wait 1 second between requests, implement backoff |
| Server not responding | Check port 8707, restart server |
| Attachment not found | Verify absolute path, check file permissions |

## Security Notes

- Never store credentials in vault or logs
- Use dry-run mode for testing: `DRY_RUN=true`
- Implement rate limiting (max 10 emails/minute)
- Always log sent emails to `/Logs/`
- Require approval for new recipients

## Example: Processing Email Request

```markdown
## Input: Email in /Needs_Action/EMAIL_12345.md

---
type: email
from: client@example.com
subject: Invoice Request
received: 2026-01-07T10:30:00Z
priority: medium
status: pending
---

### Email Content
Hi, could you send me the invoice for January services?

### Suggested Actions
- [ ] Generate invoice for January
- [ ] Send via email
- [ ] Log transaction
```

```markdown
## Output: Plan in /Plans/PLAN_invoice_client_a.md

---
created: 2026-01-07T10:35:00Z
status: pending_approval
---

## Objective
Generate and send January invoice to Client A

## Steps
- [x] Identify client: Client A (client_a@email.com)
- [x] Calculate amount: $1,500 (from /Accounting/Rates.md)
- [ ] Generate invoice PDF
- [ ] Send via email (REQUIRES APPROVAL)
- [ ] Log transaction
```
