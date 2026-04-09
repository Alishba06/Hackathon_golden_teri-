---
name: approval-workflow
description: |
  Human-in-the-Loop (HITL) approval workflow for sensitive actions. Manages
  approval requests in /Pending_Approval/, tracks approvals in /Approved/,
  and rejections in /Rejected/. Use for payments, email sends, social posts,
  and any action requiring human verification.
---

# Approval Workflow

Human-in-the-Loop approval system for sensitive actions.

## Architecture

The approval workflow uses a **file-based state machine**:

```
/Pending_Approval/ → Human Review → /Approved/ → Execute → /Done/
                          ↓
                     /Rejected/
```

## Action Categories & Thresholds

| Category | Auto-Approve | Require Approval |
|----------|--------------|------------------|
| **Email replies** | Known contacts | New contacts, bulk sends |
| **Payments** | < $50 recurring | All new payees, > $100 |
| **Social media** | Scheduled posts | Replies, DMs |
| **File operations** | Create, read | Delete, move outside vault |
| **API calls** | Read-only | Write/delete actions |

## Approval Request Format

All approval requests use standard YAML frontmatter:

```markdown
---
type: approval_request
action: payment
amount: 500.00
recipient: Client A
reason: Invoice #1234 payment
created: 2026-01-07T10:30:00Z
expires: 2026-01-08T10:30:00Z
priority: high
status: pending
---

## Details
- **Action**: Payment
- **Amount**: $500.00
- **Recipient**: Client A (Bank: XXXX1234)
- **Reference**: Invoice #1234
- **Due Date**: Jan 10, 2026

## Context
Client A requested invoice for January services.
Work completed and verified.

## To Approve
Move this file to `/Approved` folder.

## To Reject
Move this file to `/Rejected` folder with reason.
```

## Usage

### Create Approval Request

Claude creates file in `/Pending_Approval/`:

```python
from pathlib import Path
from datetime import datetime, timedelta

def create_approval_request(vault_path: str, request: dict) -> Path:
    pending = Path(vault_path) / 'Pending_Approval'
    
    filename = f"APPROVAL_{request['action']}_{request['recipient']}_{datetime.now().strftime('%Y%m%d%H%M%S')}.md"
    filepath = pending / filename
    
    expires = datetime.now() + timedelta(days=1)
    
    content = f"""---
type: approval_request
action: {request['action']}
amount: {request.get('amount', 'N/A')}
recipient: {request['recipient']}
reason: {request['reason']}
created: {datetime.now().isoformat()}
expires: {expires.isoformat()}
priority: {request.get('priority', 'medium')}
status: pending
---

## Details
{request['details']}

## To Approve
Move this file to `/Approved` folder.

## To Reject
Move this file to `/Rejected` folder with reason.
"""
    
    filepath.write_text(content)
    return filepath
```

### Check Pending Approvals

```bash
# List all pending approvals
python3 approval_manager.py --vault /path/to/vault --list-pending

# Check for expired approvals
python3 approval_manager.py --vault /path/to/vault --check-expired
```

### Process Approved Files

```bash
# Process all approved actions
python3 approval_manager.py --vault /path/to/vault --process-approved

# Process specific approval
python3 approval_manager.py --vault /path/to/vault --process FILENAME.md
```

## Workflow Examples

### Payment Approval

```markdown
---
type: approval_request
action: payment
amount: 1500.00
recipient: Vendor XYZ
reason: Monthly software subscription
created: 2026-01-07T10:30:00Z
expires: 2026-01-08T10:30:00Z
priority: medium
status: pending
---

## Payment Details
- **Amount**: $1,500.00
- **To**: Vendor XYZ
- **For**: Monthly software subscription
- **Account**: Business Checking ****4567

## Verification
- [x] Invoice received and verified
- [x] Service active and working
- [x] Within budget

## To Approve
Move this file to `/Approved` folder.
```

### Email Send Approval

```markdown
---
type: approval_request
action: send_email
to: newclient@example.com
subject: Proposal - Project Alpha
created: 2026-01-07T11:00:00Z
priority: high
status: pending
---

## Email Details
- **To**: newclient@example.com (new contact)
- **Subject**: Proposal - Project Alpha
- **Attachment**: Proposal_Alpha_2026.pdf

## Content Preview
Dear Client,

Thank you for your interest in our services...
[truncated]

## To Approve
Move this file to `/Approved` folder.
```

### Social Media Post Approval

```markdown
---
type: approval_request
action: linkedin_post
platform: LinkedIn
scheduled: 2026-01-08T09:00:00Z
created: 2026-01-07T14:00:00Z
status: pending
---

## Post Details
- **Platform**: LinkedIn
- **Scheduled**: Jan 8, 2026 at 9:00 AM
- **Content Type**: Business Update

## Content
🚀 Exciting News! 

We're launching our new AI Automation Consulting service!

Helping businesses:
• Reduce manual work by 60%
• Cut operational costs
• Scale faster with intelligent systems

#AI #Automation #BusinessGrowth

## To Approve
Move this file to `/Approved` folder.
```

## Approval Manager Script

```python
#!/usr/bin/env python3
"""
Approval Manager - Process approval requests
"""

import argparse
import json
from pathlib import Path
from datetime import datetime

class ApprovalManager:
    def __init__(self, vault_path: str):
        self.vault = Path(vault_path)
        self.pending = self.vault / 'Pending_Approval'
        self.approved = self.vault / 'Approved'
        self.rejected = self.vault / 'Rejected'
        self.done = self.vault / 'Done'
        self.logs = self.vault / 'Logs'
        
    def list_pending(self) -> list:
        """List all pending approval requests"""
        return list(self.pending.glob('*.md'))
    
    def check_expired(self) -> list:
        """Find expired approvals"""
        expired = []
        for f in self.pending.glob('*.md'):
            content = f.read_text()
            if 'expires:' in content:
                # Parse expires date
                for line in content.split('\n'):
                    if line.startswith('expires:'):
                        expires = line.split(':')[1].strip()
                        if datetime.fromisoformat(expires) < datetime.now():
                            expired.append(f)
        return expired
    
    def process_approved(self) -> list:
        """Process all approved files"""
        results = []
        for f in self.approved.glob('*.md'):
            result = self.execute_action(f)
            results.append(result)
            if result['success']:
                f.rename(self.done / f.name)
        return results
    
    def execute_action(self, filepath: Path) -> dict:
        """Execute the action specified in approval file"""
        content = filepath.read_text()
        
        # Parse action type
        action_type = None
        for line in content.split('\n'):
            if line.startswith('action:'):
                action_type = line.split(':')[1].strip()
                break
        
        # Execute based on action type
        if action_type == 'payment':
            return self.execute_payment(filepath, content)
        elif action_type == 'send_email':
            return self.execute_email(filepath, content)
        elif action_type == 'linkedin_post':
            return self.execute_linkedin_post(filepath, content)
        else:
            return {'success': False, 'error': f'Unknown action: {action_type}'}
    
    def execute_payment(self, filepath: Path, content: str) -> dict:
        """Execute payment action"""
        # Parse payment details
        amount = None
        recipient = None
        for line in content.split('\n'):
            if line.startswith('amount:'):
                amount = line.split(':')[1].strip()
            if line.startswith('recipient:'):
                recipient = line.split(':')[1].strip()
        
        # Log the payment
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action': 'payment',
            'amount': amount,
            'recipient': recipient,
            'status': 'executed'
        }
        
        log_file = self.logs / f'payments_{datetime.now().strftime("%Y%m%d")}.json'
        logs = []
        if log_file.exists():
            logs = json.loads(log_file.read_text())
        logs.append(log_entry)
        log_file.write_text(json.dumps(logs, indent=2))
        
        return {'success': True, 'action': 'payment', 'amount': amount}
    
    def execute_email(self, filepath: Path, content: str) -> dict:
        """Execute email send action"""
        # Parse email details
        to_addr = None
        subject = None
        for line in content.split('\n'):
            if line.startswith('to:'):
                to_addr = line.split(':')[1].strip()
            if line.startswith('subject:'):
                subject = line.split(':')[1].strip()
        
        # Log the email
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action': 'email_send',
            'to': to_addr,
            'subject': subject,
            'status': 'executed'
        }
        
        log_file = self.logs / f'emails_{datetime.now().strftime("%Y%m%d")}.json'
        logs = []
        if log_file.exists():
            logs = json.loads(log_file.read_text())
        logs.append(log_entry)
        log_file.write_text(json.dumps(logs, indent=2))
        
        return {'success': True, 'action': 'email_send', 'to': to_addr}
    
    def execute_linkedin_post(self, filepath: Path, content: str) -> dict:
        """Execute LinkedIn post action"""
        # Log the post
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action': 'linkedin_post',
            'status': 'executed'
        }
        
        log_file = self.logs / f'linkedin_{datetime.now().strftime("%Y%m%d")}.json'
        logs = []
        if log_file.exists():
            logs = json.loads(log_file.read_text())
        logs.append(log_entry)
        log_file.write_text(json.dumps(logs, indent=2))
        
        return {'success': True, 'action': 'linkedin_post'}


def main():
    parser = argparse.ArgumentParser(description='Approval Workflow Manager')
    parser.add_argument('--vault', required=True, help='Path to Obsidian vault')
    parser.add_argument('--list-pending', action='store_true', help='List pending approvals')
    parser.add_argument('--check-expired', action='store_true', help='Check expired approvals')
    parser.add_argument('--process-approved', action='store_true', help='Process approved files')
    parser.add_argument('--process', help='Process specific file')
    
    args = parser.parse_args()
    
    manager = ApprovalManager(args.vault)
    
    if args.list_pending:
        pending = manager.list_pending()
        print(f"Pending approvals ({len(pending)}):")
        for f in pending:
            print(f"  - {f.name}")
    
    if args.check_expired:
        expired = manager.check_expired()
        print(f"Expired approvals ({len(expired)}):")
        for f in expired:
            print(f"  - {f.name}")
    
    if args.process_approved:
        results = manager.process_approved()
        print(f"Processed {len(results)} approvals:")
        for r in results:
            status = '✓' if r['success'] else '✗'
            print(f"  {status} {r.get('action', 'unknown')}: {r.get('status', '')}")
    
    if args.process:
        filepath = Path(args.process)
        if filepath.exists():
            result = manager.execute_action(filepath)
            print(f"Result: {result}")
        else:
            print(f"File not found: {args.process}")


if __name__ == '__main__':
    main()
```

## Integration with Claude Code

Claude creates approval requests instead of acting directly:

```markdown
## Claude's Decision Process

1. Read task from /Needs_Action/
2. Determine required action
3. Check if action requires approval (per Company_Handbook.md)
4. If YES: Create file in /Pending_Approval/
5. If NO: Execute directly, log to /Logs/
6. Move original task to /Done/
```

## Logging

All approval actions logged to `/Logs/`:

```json
{
  "timestamp": "2026-01-07T10:45:00Z",
  "action_type": "payment",
  "actor": "claude_code",
  "recipient": "Client A",
  "amount": 500.00,
  "approval_status": "approved",
  "approved_by": "human",
  "result": "success"
}
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| File not moving | Check file permissions on vault folders |
| Expired approvals | Review and extend expiry or reject |
| Duplicate approvals | Check for duplicate triggers |
| Action not executing | Check logs for error details |

## Best Practices

1. **Always log**: Every approval and action must be logged
2. **Set expiry**: Approval requests should expire (default 24h)
3. **Clear reasons**: Explain why approval is needed
4. **Audit trail**: Keep rejected files for review
5. **Priority levels**: Use high/medium/low for triage
