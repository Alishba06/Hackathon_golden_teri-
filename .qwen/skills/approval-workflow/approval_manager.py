#!/usr/bin/env python3
"""
Approval Manager - Process approval requests for HITL workflow
Manages /Pending_Approval/, /Approved/, /Rejected/ folders
"""

import argparse
import json
import sys
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional


class ApprovalManager:
    def __init__(self, vault_path: str):
        self.vault = Path(vault_path)
        self.pending = self.vault / 'Pending_Approval'
        self.approved = self.vault / 'Approved'
        self.rejected = self.vault / 'Rejected'
        self.done = self.vault / 'Done'
        self.logs = self.vault / 'Logs'
        
        # Ensure directories exist
        for dir_path in [self.pending, self.approved, self.rejected, self.done, self.logs]:
            dir_path.mkdir(parents=True, exist_ok=True)
    
    def list_pending(self) -> List[Path]:
        """List all pending approval requests"""
        return sorted(self.pending.glob('*.md'), key=lambda f: f.stat().st_mtime)
    
    def list_approved(self) -> List[Path]:
        """List all approved files awaiting execution"""
        return sorted(self.approved.glob('*.md'), key=lambda f: f.stat().st_mtime)
    
    def check_expired(self) -> List[Path]:
        """Find expired approvals"""
        expired = []
        for f in self.pending.glob('*.md'):
            content = f.read_text(encoding='utf-8')
            expires = self._extract_field(content, 'expires:')
            if expires:
                try:
                    expires_dt = datetime.fromisoformat(expires.replace('Z', '+00:00'))
                    if expires_dt < datetime.now(expires_dt.tzinfo):
                        expired.append(f)
                except (ValueError, TypeError):
                    pass
        return expired
    
    def _extract_field(self, content: str, field: str) -> Optional[str]:
        """Extract a field value from markdown frontmatter"""
        for line in content.split('\n'):
            if line.startswith(field):
                return line.split(':', 1)[1].strip()
        return None
    
    def _parse_frontmatter(self, content: str) -> Dict:
        """Parse YAML frontmatter (simple parser)"""
        frontmatter = {}
        in_frontmatter = False
        
        for line in content.split('\n'):
            if line.strip() == '---':
                if not in_frontmatter:
                    in_frontmatter = True
                    continue
                else:
                    break
            
            if in_frontmatter and ':' in line:
                key, value = line.split(':', 1)
                frontmatter[key.strip()] = value.strip()
        
        return frontmatter
    
    def process_approved(self, dry_run: bool = False) -> List[Dict]:
        """Process all approved files"""
        results = []
        
        for f in self.list_approved():
            content = f.read_text(encoding='utf-8')
            frontmatter = self._parse_frontmatter(content)
            
            action_type = frontmatter.get('action', 'unknown')
            
            if dry_run:
                result = {
                    'file': f.name,
                    'action': action_type,
                    'success': True,
                    'status': 'dry_run',
                    'details': f'Would execute {action_type}'
                }
            else:
                result = self.execute_action(f, content, frontmatter)
            
            results.append(result)
            
            if result['success'] and not dry_run:
                # Move to Done
                dest = self.done / f.name
                f.rename(dest)
                result['moved_to'] = str(dest)
        
        return results
    
    def execute_action(self, filepath: Path, content: str, frontmatter: Dict) -> Dict:
        """Execute the action specified in approval file"""
        action_type = frontmatter.get('action', 'unknown')
        
        try:
            if action_type == 'payment':
                return self.execute_payment(filepath, content, frontmatter)
            elif action_type == 'send_email':
                return self.execute_email(filepath, content, frontmatter)
            elif action_type == 'linkedin_post':
                return self.execute_linkedin_post(filepath, content, frontmatter)
            elif action_type == 'file_operation':
                return self.execute_file_operation(filepath, content, frontmatter)
            else:
                return {
                    'success': False,
                    'action': action_type,
                    'error': f'Unknown action type: {action_type}'
                }
        except Exception as e:
            return {
                'success': False,
                'action': action_type,
                'error': str(e)
            }
    
    def execute_payment(self, filepath: Path, content: str, frontmatter: Dict) -> Dict:
        """Execute payment action"""
        amount = frontmatter.get('amount', 'N/A')
        recipient = frontmatter.get('recipient', 'Unknown')
        reason = frontmatter.get('reason', 'N/A')
        
        # Log the payment
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action': 'payment',
            'amount': amount,
            'recipient': recipient,
            'reason': reason,
            'status': 'executed',
            'source_file': filepath.name
        }
        
        self._write_log('payments', log_entry)
        
        return {
            'success': True,
            'action': 'payment',
            'amount': amount,
            'recipient': recipient,
            'status': 'logged'
        }
    
    def execute_email(self, filepath: Path, content: str, frontmatter: Dict) -> Dict:
        """Execute email send action"""
        to_addr = frontmatter.get('to', 'N/A')
        subject = frontmatter.get('subject', 'N/A')
        
        # Log the email
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action': 'email_send',
            'to': to_addr,
            'subject': subject,
            'status': 'executed',
            'source_file': filepath.name
        }
        
        self._write_log('emails', log_entry)
        
        return {
            'success': True,
            'action': 'email_send',
            'to': to_addr,
            'subject': subject,
            'status': 'logged'
        }
    
    def execute_linkedin_post(self, filepath: Path, content: str, frontmatter: Dict) -> Dict:
        """Execute LinkedIn post action"""
        # Log the post
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action': 'linkedin_post',
            'status': 'executed',
            'source_file': filepath.name
        }
        
        self._write_log('linkedin', log_entry)
        
        return {
            'success': True,
            'action': 'linkedin_post',
            'status': 'logged'
        }
    
    def execute_file_operation(self, filepath: Path, content: str, frontmatter: Dict) -> Dict:
        """Execute file operation"""
        operation = frontmatter.get('operation', 'unknown')
        target = frontmatter.get('target', 'N/A')
        
        # Log the operation
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action': 'file_operation',
            'operation': operation,
            'target': target,
            'status': 'executed',
            'source_file': filepath.name
        }
        
        self._write_log('file_ops', log_entry)
        
        return {
            'success': True,
            'action': 'file_operation',
            'operation': operation,
            'target': target,
            'status': 'logged'
        }
    
    def _write_log(self, category: str, entry: Dict):
        """Write log entry to category-specific log file"""
        log_file = self.logs / f'{category}_{datetime.now().strftime("%Y%m%d")}.json'
        
        logs = []
        if log_file.exists():
            try:
                logs = json.loads(log_file.read_text(encoding='utf-8'))
            except:
                logs = []
        
        logs.append(entry)
        log_file.write_text(json.dumps(logs, indent=2), encoding='utf-8')
    
    def reject_file(self, filepath: Path, reason: str = '') -> bool:
        """Move a file to Rejected with reason"""
        content = filepath.read_text(encoding='utf-8')
        
        # Add rejection reason
        if '---\n' in content:
            parts = content.split('---\n', 2)
            if len(parts) >= 2:
                content = f"---\n{parts[1]}rejected: {datetime.now().isoformat()}\nreject_reason: {reason}\n---\n{parts[2]}"
        
        # Write updated content and move
        rejected_file = self.rejected / filepath.name
        rejected_file.write_text(content, encoding='utf-8')
        filepath.unlink()
        
        return True
    
    def get_summary(self) -> Dict:
        """Get summary of approval workflow state"""
        return {
            'pending_count': len(self.list_pending()),
            'approved_count': len(self.list_approved()),
            'rejected_count': len(list(self.rejected.glob('*.md'))),
            'expired_count': len(self.check_expired()),
            'timestamp': datetime.now().isoformat()
        }


def main():
    parser = argparse.ArgumentParser(description='Approval Workflow Manager')
    parser.add_argument('--vault', required=True, help='Path to Obsidian vault')
    parser.add_argument('--list-pending', action='store_true', help='List pending approvals')
    parser.add_argument('--list-approved', action='store_true', help='List approved files')
    parser.add_argument('--check-expired', action='store_true', help='Check expired approvals')
    parser.add_argument('--process-approved', action='store_true', help='Process approved files')
    parser.add_argument('--dry-run', action='store_true', help='Preview without executing')
    parser.add_argument('--summary', action='store_true', help='Show workflow summary')
    parser.add_argument('--reject', help='Reject specific file')
    parser.add_argument('--reject-reason', default='No reason provided', help='Rejection reason')
    
    args = parser.parse_args()
    
    manager = ApprovalManager(args.vault)
    
    if args.summary:
        summary = manager.get_summary()
        print("Approval Workflow Summary")
        print("=" * 40)
        print(f"Pending:   {summary['pending_count']}")
        print(f"Approved:  {summary['approved_count']}")
        print(f"Rejected:  {summary['rejected_count']}")
        print(f"Expired:   {summary['expired_count']}")
        print(f"Updated:   {summary['timestamp']}")
    
    if args.list_pending:
        pending = manager.list_pending()
        print(f"Pending approvals ({len(pending)}):")
        for f in pending:
            content = f.read_text(encoding='utf-8')
            action = manager._extract_field(content, 'action:')
            recipient = manager._extract_field(content, 'recipient:')
            print(f"  - {f.name}")
            print(f"    Action: {action}, Recipient: {recipient}")
    
    if args.list_approved:
        approved = manager.list_approved()
        print(f"Approved files awaiting execution ({len(approved)}):")
        for f in approved:
            content = f.read_text(encoding='utf-8')
            action = manager._extract_field(content, 'action:')
            print(f"  - {f.name} ({action})")
    
    if args.check_expired:
        expired = manager.check_expired()
        print(f"Expired approvals ({len(expired)}):")
        for f in expired:
            print(f"  - {f.name}")
        if not expired:
            print("  No expired approvals found")
    
    if args.process_approved:
        results = manager.process_approved(dry_run=args.dry_run)
        print(f"Processed {len(results)} approvals:")
        for r in results:
            status = '✓' if r['success'] else '✗'
            mode = '[DRY RUN] ' if args.dry_run else ''
            print(f"  {status} {mode}{r.get('action', 'unknown')}: {r.get('status', '')}")
            if not r['success']:
                print(f"      Error: {r.get('error', 'Unknown')}")
    
    if args.reject:
        filepath = Path(args.vault) / 'Pending_Approval' / args.reject
        if filepath.exists():
            manager.reject_file(filepath, args.reject_reason)
            print(f"Rejected: {args.reject}")
        else:
            print(f"File not found: {args.reject}")
            sys.exit(1)
    
    if not any([args.summary, args.list_pending, args.list_approved, 
                args.check_expired, args.process_approved, args.reject]):
        parser.print_help()


if __name__ == '__main__':
    main()
