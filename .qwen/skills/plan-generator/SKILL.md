---
name: plan-generator
description: |
  Automatic plan generation for tasks. Creates structured Plan.md files with
  objectives, steps, approval requirements, and completion criteria. Use when
  Claude needs to break down complex tasks into actionable steps.
---

# Plan Generator

Generate structured action plans for tasks in the AI Employee system.

## Architecture

The Plan Generator creates **Plan.md** files that serve as:
1. **Task Blueprint**: Step-by-step breakdown of objectives
2. **Progress Tracker**: Checkboxes for completed steps
3. **Audit Trail**: Record of decisions and actions taken
4. **Approval Map**: Flags steps requiring human approval

## Plan File Format

All plans use standard YAML frontmatter:

```markdown
---
type: plan
task_id: invoice_client_a_20260107
created: 2026-01-07T10:30:00Z
created_by: claude_code
status: in_progress
priority: high
source_file: WHATSAPP_client_a_20260107.md
estimated_steps: 5
completed_steps: 2
requires_approval: true
---

# Plan: Generate and Send Invoice to Client A

## Objective
Generate January 2026 invoice for Client A and send via email.

## Context
Client A requested invoice via WhatsApp on Jan 7, 2026.
Work completed: 20 hours at $75/hour.
Total amount: $1,500.

## Steps
- [x] Identify client: Client A (client_a@email.com)
- [x] Calculate amount: $1,500 (from /Accounting/Rates.md)
- [ ] Generate invoice PDF
- [ ] Create approval request (REQUIRES APPROVAL)
- [ ] Wait for human approval
- [ ] Send via email
- [ ] Log transaction
- [ ] Move to /Done

## Approval Requirements
| Step | Action | Threshold |
|------|--------|-----------|
| 4 | Send email | New invoice > $1000 |

## Notes
- Client prefers PDF invoices
- CC: accounting@clientacompany.com

## Completion Criteria
- [ ] Invoice sent to client
- [ ] Transaction logged to /Accounting/
- [ ] Source file moved to /Done
```

## Usage

### Generate Plan

Claude creates plan when processing tasks from `/Needs_Action/`:

```markdown
## Trigger: New file in /Needs_Action/

1. Read task file
2. Analyze required actions
3. Check Company_Handbook.md for rules
4. Generate Plan.md in /Plans/
5. Begin execution
```

### Update Plan Progress

As steps complete, update the plan:

```markdown
## Step Completion Update

Update frontmatter:
- completed_steps: 3
- status: in_progress

Mark checkbox complete:
- [x] Generate invoice PDF
```

### Link to Approval

When plan requires approval, create link:

```markdown
## Pending Approval
See: /Pending_Approval/APPROVAL_send_email_client_a.md
```

## Plan Templates

### Email Response Plan

```markdown
---
type: plan
task_id: email_response_<id>
created: {{timestamp}}
status: in_progress
requires_approval: {{requires_approval}}
---

# Plan: Respond to Email

## Objective
{{objective}}

## Steps
- [x] Read and understand email
- [x] Categorize: {{category}}
- [ ] Draft response
- [ ] Review against Company_Handbook.md
- [ ] {{approval_step}}
- [ ] Send response
- [ ] Archive original email
- [ ] Log to /Logs/
```

### Payment Plan

```markdown
---
type: plan
task_id: payment_<recipient>_<date>
created: {{timestamp}}
status: pending_approval
requires_approval: true
---

# Plan: Process Payment

## Objective
Pay {{recipient}} for {{reason}}.

## Payment Details
- **Amount**: ${{amount}}
- **Recipient**: {{recipient}}
- **Account**: {{account}}
- **Reference**: {{reference}}

## Steps
- [x] Verify invoice received
- [x] Confirm amount matches agreement
- [x] Check within budget
- [ ] Create approval request
- [ ] Wait for human approval
- [ ] Execute payment
- [ ] Log to /Accounting/
- [ ] File to /Done

## Approval Required
Payment requires approval because:
- Amount > $100 OR
- New recipient OR
- Non-recurring payment
```

### Social Media Plan

```markdown
---
type: plan
task_id: social_post_<platform>_<date>
created: {{timestamp}}
status: pending_approval
requires_approval: true
---

# Plan: Social Media Post

## Objective
Create and post {{content_type}} to {{platform}}.

## Content Strategy
- **Theme**: {{theme}}
- **Goal**: {{goal}}
- **CTA**: {{call_to_action}}

## Steps
- [x] Generate content draft
- [x] Check against brand guidelines
- [ ] Add hashtags
- [ ] Create approval request
- [ ] Wait for human approval
- [ ] Schedule/Post
- [ ] Log to /Logs/
```

## Integration with Claude Code

Claude uses this pattern:

```python
# Pseudo-code for Claude's plan generation

def generate_plan(task_file: Path) -> Path:
    # Read task
    task = parse_markdown(task_file)
    
    # Determine plan type
    if task['type'] == 'email':
        template = EMAIL_PLAN_TEMPLATE
    elif task['type'] == 'payment':
        template = PAYMENT_PLAN_TEMPLATE
    elif task['type'] == 'whatsapp':
        template = RESPONSE_PLAN_TEMPLATE
    else:
        template = GENERIC_PLAN_TEMPLATE
    
    # Fill template
    plan_content = fill_template(template, task)
    
    # Save to /Plans/
    plans_dir = vault / 'Plans'
    plan_file = plans_dir / f"PLAN_{task['task_id']}.md"
    plan_file.write_text(plan_content)
    
    return plan_file
```

## Plan States

| State | Description | Next Action |
|-------|-------------|-------------|
| `pending` | Plan created, not started | Begin first step |
| `in_progress` | Steps being executed | Continue execution |
| `pending_approval` | Waiting for human | Wait for /Approved/ |
| `blocked` | Cannot proceed | Flag for review |
| `completed` | All steps done | Move to /Done |

## Completion Criteria

Plans must define clear completion criteria:

```markdown
## Completion Criteria
- [ ] All [ ] checkboxes filled
- [ ] Required approvals obtained
- [ ] Actions logged
- [ ] Source files moved to /Done
- [ ] Dashboard.md updated
```

## Example: Complete Flow

### 1. Input: WhatsApp Message

```markdown
---
type: whatsapp
from: Client A
received: 2026-01-07T10:30:00Z
---

Hey, can you send me the invoice for January?
```

### 2. Generated Plan

```markdown
---
type: plan
task_id: invoice_client_a_jan2026
created: 2026-01-07T10:31:00Z
status: in_progress
requires_approval: true
---

# Plan: Generate and Send Invoice

## Objective
Create January 2026 invoice for Client A.

## Steps
- [x] Identify client details
- [x] Calculate hours and rate
- [ ] Generate invoice PDF
- [ ] Create approval request
- [ ] Execute after approval
- [ ] Log and complete
```

### 3. Approval Created

```markdown
---
type: approval_request
action: send_email
to: client_a@email.com
---

Ready to send invoice. Move to /Approved to proceed.
```

### 4. Plan Updated

```markdown
## Status Update
- completed_steps: 4
- status: pending_approval
- approval_file: /Pending_Approval/APPROVAL_send_email_client_a.md
```

### 5. Completion

```markdown
## Final Status
- completed_steps: 7
- status: completed
- completed_at: 2026-01-07T11:00:00Z
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Plan not created | Check task file format |
| Steps unclear | Add more detail to plan |
| Approval missing | Create approval request |
| Plan stale | Review blocked plans |

## Best Practices

1. **One plan per task**: Don't combine unrelated tasks
2. **Clear objectives**: State what success looks like
3. **Atomic steps**: Each checkbox should be one action
4. **Flag approvals**: Mark steps needing human review
5. **Update progress**: Keep completed_steps current
6. **Link sources**: Reference original task files
