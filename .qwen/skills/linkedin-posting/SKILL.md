---
name: linkedin-posting
description: |
  LinkedIn automation for business content posting. Creates and schedules posts,
  monitors engagement, and generates leads. Uses Playwright for browser automation.
  Requires human approval before posting. Use for business promotion, lead generation,
  and social media management.
---

# LinkedIn Posting

Automate LinkedIn content posting and engagement tracking.

## Prerequisites

### Playwright Installation

```bash
# Install Playwright
npm install -D @playwright/mcp

# Install browser binaries
npx playwright install chromium
```

### LinkedIn Session Setup

First-time setup requires manual LinkedIn login:

```bash
# Run interactive session setup
python3 scripts/setup-session.py
```

This opens a browser where you log in to LinkedIn. Session is saved for reuse.

## Architecture

The LinkedIn Poster follows the **Approval-First Pattern**:

1. **Content Generation**: Claude creates post drafts based on business goals
2. **Human Review**: Draft saved to `/Pending_Approval/`
3. **Approval**: Human moves file to `/Approved/`
4. **Posting**: Script posts to LinkedIn via browser automation
5. **Logging**: Action logged to `/Logs/`

## Content Types

| Type | Description | Example |
|------|-------------|---------|
| **Business Update** | Company news, milestones | "Just completed project X..." |
| **Thought Leadership** | Industry insights | "3 trends shaping our industry..." |
| **Promotional** | Services, offers | "Now offering Y service..." |
| **Engagement** | Responses, comments | Reply to industry discussions |

## Usage

### Create Post Draft

Claude creates a draft file:

```markdown
---
type: social_post
platform: linkedin
created: 2026-01-07T10:30:00Z
status: pending_approval
author: AI Employee
---

## Post Content
Excited to announce our Q1 2026 business expansion! We're now offering:

✅ New service line: AI Automation Consulting
✅ Extended support hours
✅ Competitive pricing

Ready to transform your business? Let's talk!

#AI #Automation #BusinessGrowth #Q12026

## Suggested Image (optional)
/path/to/image.png

## To Approve
Move this file to `/Approved` folder to schedule posting.

## To Reject
Move this file to `/Rejected` folder.
```

### Post to LinkedIn

```bash
# Post immediately (file must be in /Approved/)
python3 linkedin_poster.py --vault /path/to/vault --post FILENAME.md

# Schedule for later
python3 linkedin_poster.py --vault /path/to/vault --schedule "2026-01-08T09:00:00" FILENAME.md

# Dry run (preview only)
python3 linkedin_poster.py --vault /path/to/vault --dry-run FILENAME.md
```

### Check Engagement

```bash
# Check recent post performance
python3 scripts/check-engagement.py --vault /path/to/vault
```

## Workflow: Automated Business Posting

### 1. Claude Generates Content

Based on `Business_Goals.md` and recent achievements:

```markdown
## Input: Business_Goals.md excerpt
- Q1 Goal: Launch AI Automation services
- Target: 5 new clients by Jan 31
```

### 2. Draft Created

```markdown
---
type: social_post
platform: linkedin
subject: Q1 Service Launch
status: pending_approval
---

## Post
🚀 Exciting News! 

We're launching our new AI Automation Consulting service!

Helping businesses:
• Reduce manual work by 60%
• Cut operational costs
• Scale faster with intelligent systems

First 3 clients get 20% off. DM me!

#AI #Automation #Startup
```

### 3. Human Reviews & Approves

Review the draft, edit if needed, move to `/Approved/`.

### 4. Script Posts

Browser automation:
1. Navigate to LinkedIn
2. Click "Start a post"
3. Type content
4. Upload image (if any)
5. Click "Post"
6. Screenshot confirmation

### 5. Log & Complete

```json
{
  "timestamp": "2026-01-07T10:45:00Z",
  "action": "linkedin_post",
  "content_hash": "abc123...",
  "status": "success",
  "post_url": "https://linkedin.com/posts/..."
}
```

## Configuration

Create `config.json`:

```json
{
  "vault_path": "/path/to/vault",
  "session_path": "/secure/path/linkedin_session",
  "log_path": "/path/to/vault/Logs/linkedin.log",
  "posting_schedule": {
    "best_times": ["09:00", "12:00", "17:00"],
    "timezone": "UTC"
  },
  "content_guidelines": {
    "max_length": 3000,
    "hashtag_limit": 5,
    "require_image": false
  },
  "dry_run": false
}
```

## Content Guidelines

Follow LinkedIn best practices:

| Element | Recommendation |
|---------|----------------|
| **Length** | 150-300 characters for engagement |
| **Hashtags** | 3-5 relevant tags |
| **Images** | Posts with images get 2x engagement |
| **Timing** | Tue-Thu, 9-11 AM or 12-1 PM |
| **Frequency** | 2-3 posts per week |

## Human-in-the-Loop Pattern

**NEVER** auto-post without approval. Always:

1. Create draft in `/Pending_Approval/`
2. Wait for human to move to `/Approved/`
3. Post only after approval
4. Log result

```markdown
---
type: approval_request
action: linkedin_post
content_preview: "Exciting News! We're launching..."
scheduled_time: 2026-01-08T09:00:00Z
created: 2026-01-07T10:30:00Z
status: pending
---

## Post Details
- **Platform**: LinkedIn
- **Content**: See attached draft
- **Scheduled**: Jan 8, 2026 at 9:00 AM

## To Approve
Move this file to `/Approved` folder.

## To Reject
Move this file to `/Rejected` folder with reason.
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Login failed | Re-run `setup-session.py` |
| Post button not found | LinkedIn UI changed, update selectors |
| Session expired | Re-authenticate via setup script |
| Rate limit warning | Reduce posting frequency |
| Image upload fails | Check file path, format (PNG/JPG) |

## Security Notes

- Session files contain authentication - keep secure
- Never sync session files to cloud
- Respect LinkedIn Terms of Service
- Implement rate limiting (max 5 posts/day)
- Always require human approval
- Log all posting activity

## Process Management

Use PM2 for scheduled posting:

```bash
# Install PM2
npm install -g pm2

# Start scheduler
pm2 start linkedin_scheduler.py --interpreter python3 \
  --name linkedin-poster \
  -- --vault /path/to/vault

# Save configuration
pm2 save
```

## Example Posts

### Business Update

```
📈 Milestone Alert!

Just completed our 10th AI automation project this month!

Results for our clients:
✓ 60% reduction in manual tasks
✓ $50K+ annual savings
✓ 3x faster processing

Ready to automate your workflow?
Let's chat: [contact link]

#Automation #AI #BusinessEfficiency
```

### Thought Leadership

```
💡 3 AI Trends Reshaping Business in 2026:

1. Agentic AI - Autonomous task completion
2. Hyper-personalization - Custom experiences at scale
3. Human-AI collaboration - Augmented, not replaced

Which trend excites you most?

#FutureOfWork #AI #Innovation
```

### Promotional

```
🎯 Special Offer: First Consultation FREE!

Book a 30-minute AI strategy session this week and get:
• Custom automation roadmap
• ROI estimate for your use case
• No-obligation proposal

Limited slots available. Comment "INTERESTED" below! 👇

#AIConsulting #FreeConsultation
```

## Engagement Tracking

Track post performance:

```python
# check-engagement.py output
Post: "Milestone Alert!" (Jan 7, 2026)
├── Impressions: 1,247
├── Reactions: 43
├── Comments: 12
├── Shares: 8
└── Engagement Rate: 5.1%
```

## Integration with Business Goals

Link posts to `Business_Goals.md`:

```markdown
## Q1 2026 Objective: 5 New Clients

### Social Media Strategy
- Post 3x/week on LinkedIn
- Target: 1000 impressions/post
- Convert: 5% to leads
- Close: 20% of leads

### Content Themes
Week 1-2: Service launch announcement
Week 3-4: Client success stories
Week 5-6: Educational content
Week 7-8: Limited-time offer
```
