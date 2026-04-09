---
name: whatsapp-monitor
description: |
  WhatsApp monitoring via Playwright automation. Detects keywords in WhatsApp Web messages,
  creates action files in /Needs_Action/, and triggers AI processing. Use for lead capture,
  urgent message detection, invoice requests, and client communication monitoring.
---

# WhatsApp Monitor

Monitor WhatsApp messages for keywords and create actionable items.

## Prerequisites

### Playwright Installation

```bash
# Install Playwright
npm install -D @playwright/mcp

# Install browser binaries
npx playwright install chromium
```

### Session Setup

First-time setup requires manual WhatsApp Web authentication:

```bash
# Run interactive session setup
python3 scripts/setup-session.py
```

This opens a browser where you scan the QR code with your phone. Session is saved for reuse.

## Architecture

The WhatsApp Monitor follows the **Watcher Pattern**:

1. **Continuous Monitoring**: Runs in background, checking every 30 seconds
2. **Keyword Detection**: Flags messages containing urgent keywords
3. **Action File Creation**: Writes `.md` files to `/Needs_Action/`
4. **State Tracking**: Remembers processed messages to avoid duplicates

## Keywords Configuration

Default keywords (configurable in `config.json`):

```python
KEYWORDS = [
    'urgent',
    'asap', 
    'invoice',
    'payment',
    'help',
    'price',
    'pricing',
    'quote',
    'order',
    'deadline'
]
```

## Usage

### Start Monitor

```bash
# Start the WhatsApp watcher
python3 whatsapp_watcher.py --vault /path/to/vault

# Or with custom config
python3 whatsapp_watcher.py --vault /path/to/vault --config config.json
```

### Stop Monitor

```bash
# Graceful shutdown
python3 whatsapp_watcher.py --stop

# Or kill process
pkill -f "whatsapp_watcher"
```

### Run in Background (Linux/Mac)

```bash
nohup python3 whatsapp_watcher.py --vault /path/to/vault &
```

### Run as Windows Service

Use Task Scheduler or NSSM:

```bash
# Using NSSM (Non-Sucking Service Manager)
nssm install WhatsAppMonitor python "C:\path\to\whatsapp_watcher.py"
nssm set WhatsAppMonitor AppParameters "--vault G:\AI_Employee_Vault"
nssm start WhatsAppMonitor
```

## Action File Format

Created files follow this schema:

```markdown
---
type: whatsapp
from: Client A
chat_id: 1234567890
received: 2026-01-07T10:30:00Z
priority: high
status: pending
keywords: ["invoice", "urgent"]
---

## Message Content
Hey, can you send me the invoice for January? This is urgent!

## Suggested Actions
- [ ] Generate invoice
- [ ] Send via email
- [ ] Follow up if no response in 24h
```

## File Naming

```
WHATSAPP_<chat_name>_<timestamp>.md
```

Example: `WHATSAPP_client_a_20260107103000.md`

## Configuration

Create `config.json`:

```json
{
  "vault_path": "/path/to/vault",
  "check_interval": 30,
  "session_path": "/secure/path/session",
  "keywords": ["urgent", "asap", "invoice", "payment"],
  "log_path": "/path/to/vault/Logs/whatsapp.log",
  "dry_run": false
}
```

## Integration with Claude Code

Once action files are created, trigger Claude:

```bash
# Process all WhatsApp items
claude "Process all WhatsApp messages in /Needs_Action/"
```

Or use the Ralph Wiggum loop:

```bash
/ralph-loop "Process WhatsApp messages and move to /Done when complete" \
  --completion-promise "TASK_COMPLETE" \
  --max-iterations 10
```

## Example Flow

### 1. Message Received

```
WhatsApp: "Hi, I need an invoice for last month's work. ASAP please!"
```

### 2. Watcher Detects Keywords

```python
keywords_found = ['invoice', 'asap']
priority = 'high'  # Multiple keywords
```

### 3. Action File Created

```markdown
---
type: whatsapp
from: Client A
chat_id: 1234567890
received: 2026-01-07T10:30:00Z
priority: high
status: pending
---

## Message
Hi, I need an invoice for last month's work. ASAP please!

## Suggested Actions
- [ ] Generate invoice
- [ ] Send via email
```

### 4. Claude Processes

Claude reads the file, creates a plan, generates invoice, requests approval.

### 5. Human Approves

File moved to `/Approved/`, email sent, task completed.

## Troubleshooting

| Issue | Solution |
|-------|----------|
| QR code expires | Re-run `setup-session.py` |
| No messages detected | Check WhatsApp Web is loaded |
| Duplicate files | Clear `processed_messages.json` |
| Session not saving | Check session_path permissions |
| Browser won't close | Run `pkill -f playwright` |

## Security Notes

- Session files contain authentication tokens - keep secure
- Never sync session files to cloud
- Implement rate limiting to avoid WhatsApp bans
- Respect WhatsApp Terms of Service
- Consider using WhatsApp Business API for production

## Process Management

Use PM2 for production:

```bash
# Install PM2
npm install -g pm2

# Start watcher
pm2 start whatsapp_watcher.py --interpreter python3 \
  --name whatsapp-monitor \
  -- --vault /path/to/vault

# Save configuration
pm2 save

# Setup startup
pm2 startup
```

## Logs

Logs written to `/Vault/Logs/whatsapp.log`:

```
2026-01-07 10:30:00 INFO Starting WhatsApp Watcher
2026-01-07 10:30:35 INFO New message detected from Client A
2026-01-07 10:30:35 INFO Keywords found: invoice, asap
2026-01-07 10:30:35 INFO Created action file: WHATSAPP_client_a_20260107103000.md
```
