#!/usr/bin/env python3
"""
Plan Generator - Create structured Plan.md files for tasks
"""

import argparse
import json
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional, List


# Plan templates
TEMPLATES = {
    'generic': '''---
type: plan
task_id: {task_id}
created: {created}
created_by: {created_by}
status: in_progress
priority: {priority}
source_file: {source_file}
estimated_steps: {estimated_steps}
completed_steps: 0
requires_approval: {requires_approval}
---

# Plan: {title}

## Objective
{objective}

## Context
{context}

## Steps
{steps}

## Completion Criteria
- [ ] All steps completed
- [ ] Required approvals obtained
- [ ] Actions logged
- [ ] Source files moved to /Done
''',

    'email_response': '''---
type: plan
task_id: {task_id}
created: {created}
status: in_progress
requires_approval: {requires_approval}
source_file: {source_file}
---

# Plan: Respond to Email

## Objective
{objective}

## Email Details
- **From**: {from_addr}
- **Subject**: {subject}
- **Received**: {received}

## Steps
- [x] Read and understand email
- [x] Categorize: {category}
- [ ] Draft response
- [ ] Review against Company_Handbook.md
- [ ] {approval_step}
- [ ] Send response
- [ ] Archive original email
- [ ] Log to /Logs/
''',

    'payment': '''---
type: plan
task_id: {task_id}
created: {created}
status: pending_approval
requires_approval: true
source_file: {source_file}
---

# Plan: Process Payment

## Objective
Pay {recipient} for {reason}.

## Payment Details
- **Amount**: ${amount}
- **Recipient**: {recipient}
- **Reference**: {reference}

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
''',

    'invoice': '''---
type: plan
task_id: {task_id}
created: {created}
status: in_progress
requires_approval: true
source_file: {source_file}
---

# Plan: Generate and Send Invoice

## Objective
Generate invoice for {client} and send via email.

## Invoice Details
- **Client**: {client}
- **Amount**: ${amount}
- **Period**: {period}
- **Email**: {email}

## Steps
- [x] Identify client details
- [x] Calculate amount
- [ ] Generate invoice PDF
- [ ] Create approval request
- [ ] Wait for human approval
- [ ] Send via email
- [ ] Log transaction
- [ ] Move to /Done
''',

    'social_post': '''---
type: plan
task_id: {task_id}
created: {created}
status: pending_approval
requires_approval: true
source_file: {source_file}
---

# Plan: Social Media Post

## Objective
Create and post {content_type} to {platform}.

## Content Details
- **Platform**: {platform}
- **Type**: {content_type}
- **Goal**: {goal}

## Steps
- [x] Generate content draft
- [x] Check brand guidelines
- [ ] Add hashtags
- [ ] Create approval request
- [ ] Wait for human approval
- [ ] Schedule/Post
- [ ] Log to /Logs/
'''
}


class PlanGenerator:
    def __init__(self, vault_path: str):
        self.vault = Path(vault_path)
        self.plans_dir = self.vault / 'Plans'
        self.needs_action = self.vault / 'Needs_Action'
        
        # Ensure directories exist
        self.plans_dir.mkdir(parents=True, exist_ok=True)
        self.needs_action.mkdir(parents=True, exist_ok=True)
    
    def _generate_task_id(self, task_type: str, identifier: str) -> str:
        """Generate unique task ID"""
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        return f"{task_type}_{identifier}_{timestamp}"
    
    def _parse_markdown(self, filepath: Path) -> Dict:
        """Parse markdown file to extract frontmatter and content"""
        content = filepath.read_text(encoding='utf-8')
        
        if not content.startswith('---'):
            return {'body': content}
        
        parts = content.split('---', 2)
        if len(parts) < 3:
            return {'body': content}
        
        frontmatter_text = parts[1].strip()
        body = parts[2].strip()
        
        # Simple YAML parsing
        frontmatter = {}
        for line in frontmatter_text.split('\n'):
            if ':' in line:
                key, value = line.split(':', 1)
                frontmatter[key.strip()] = value.strip()
        
        frontmatter['body'] = body
        return frontmatter
    
    def _format_steps(self, steps: List[str]) -> str:
        """Format steps as markdown checkboxes"""
        return '\n'.join(f'- [ ] {step}' for step in steps)
    
    def generate_plan(self, task_file: Path, plan_type: Optional[str] = None, 
                     custom_data: Optional[Dict] = None) -> Path:
        """Generate a plan from a task file"""
        
        # Parse task file
        task_data = self._parse_markdown(task_file)
        
        # Determine plan type
        if not plan_type:
            # Auto-detect from task type
            task_type = task_data.get('type', 'generic')
            if task_type == 'email':
                plan_type = 'email_response'
            elif task_type == 'payment':
                plan_type = 'payment'
            elif task_type == 'whatsapp':
                plan_type = 'generic'
            else:
                plan_type = 'generic'
        
        # Get template
        template = TEMPLATES.get(plan_type, TEMPLATES['generic'])
        
        # Prepare data
        timestamp = datetime.now().isoformat()
        task_id = self._generate_task_id(
            plan_type.split('_')[0] if '_' in plan_type else plan_type,
            task_file.stem
        )
        
        data = {
            'task_id': task_id,
            'created': timestamp,
            'created_by': 'claude_code',
            'priority': task_data.get('priority', 'medium'),
            'source_file': task_file.name,
            'estimated_steps': 5,
            'requires_approval': 'false',
            'title': f"Process {task_file.stem}",
            'objective': task_data.get('body', 'Process this task.')[:200],
            'context': task_data.get('body', ''),
            'steps': self._format_steps([
                'Review task details',
                'Determine required actions',
                'Execute actions',
                'Log results',
                'Move to /Done'
            ]),
        }
        
        # Merge custom data
        if custom_data:
            data.update(custom_data)
        
        # Fill template
        plan_content = template.format(**data)
        
        # Save plan
        plan_filename = f"PLAN_{task_id}.md"
        plan_file = self.plans_dir / plan_filename
        plan_file.write_text(plan_content, encoding='utf-8')
        
        return plan_file
    
    def update_plan(self, plan_file: Path, updates: Dict) -> bool:
        """Update an existing plan"""
        if not plan_file.exists():
            return False
        
        content = plan_file.read_text(encoding='utf-8')
        
        # Update frontmatter fields
        for key, value in updates.items():
            if key in ['status', 'completed_steps', 'requires_approval']:
                # Simple string replacement in frontmatter
                old_line = f'{key}:'
                new_line = f'{key}: {value}'
                if old_line in content:
                    content = content.replace(old_line, new_line, 1)
        
        # Update checkboxes
        if 'mark_complete' in updates:
            step_text = updates['mark_complete']
            old_checkbox = f'- [ ] {step_text}'
            new_checkbox = f'- [x] {step_text}'
            content = content.replace(old_checkbox, new_checkbox)
        
        plan_file.write_text(content, encoding='utf-8')
        return True
    
    def list_plans(self, status: Optional[str] = None) -> List[Path]:
        """List plans, optionally filtered by status"""
        plans = list(self.plans_dir.glob('*.md'))
        
        if status:
            filtered = []
            for p in plans:
                content = p.read_text(encoding='utf-8')
                if f'status: {status}' in content:
                    filtered.append(p)
            return filtered
        
        return plans
    
    def get_plan_summary(self, plan_file: Path) -> Dict:
        """Get summary of a plan"""
        content = plan_file.read_text(encoding='utf-8')
        data = self._parse_markdown(plan_file)
        
        # Count completed steps
        completed = content.count('- [x]')
        total = content.count('- [ ]') + completed
        
        return {
            'file': plan_file.name,
            'task_id': data.get('task_id', 'unknown'),
            'status': data.get('status', 'unknown'),
            'completed_steps': completed,
            'total_steps': total,
            'requires_approval': data.get('requires_approval', 'false') == 'true'
        }


def main():
    parser = argparse.ArgumentParser(description='Plan Generator')
    parser.add_argument('--vault', required=True, help='Path to Obsidian vault')
    parser.add_argument('--generate', help='Generate plan from task file')
    parser.add_argument('--type', choices=['generic', 'email_response', 'payment', 'invoice', 'social_post'],
                       help='Plan type')
    parser.add_argument('--list', action='store_true', help='List all plans')
    parser.add_argument('--status', help='Filter by status')
    parser.add_argument('--summary', help='Get plan summary')
    
    args = parser.parse_args()
    
    generator = PlanGenerator(args.vault)
    
    if args.generate:
        task_file = Path(args.generate)
        if not task_file.exists():
            print(f"File not found: {args.generate}")
            sys.exit(1)
        
        plan_file = generator.generate_plan(task_file, args.type)
        print(f"Plan created: {plan_file.name}")
    
    if args.list:
        plans = generator.list_plans(args.status)
        status_filter = f" (status: {args.status})" if args.status else ""
        print(f"Plans{status_filter}: {len(plans)}")
        for p in plans:
            summary = generator.get_plan_summary(p)
            print(f"  - {p.name}")
            print(f"    Status: {summary['status']}, Progress: {summary['completed_steps']}/{summary['total_steps']}")
    
    if args.summary:
        plan_file = Path(args.summary)
        if not plan_file.exists():
            plan_file = generator.plans_dir / args.summary
        
        if plan_file.exists():
            summary = generator.get_plan_summary(plan_file)
            print(f"Plan: {summary['file']}")
            print(f"  Task ID: {summary['task_id']}")
            print(f"  Status: {summary['status']}")
            print(f"  Progress: {summary['completed_steps']}/{summary['total_steps']} steps")
            print(f"  Requires Approval: {'Yes' if summary['requires_approval'] else 'No'}")
        else:
            print(f"Plan not found: {args.summary}")
            sys.exit(1)
    
    if not any([args.generate, args.list, args.summary]):
        parser.print_help()


if __name__ == '__main__':
    main()
