"""
Audit Logger - Gold Tier

Comprehensive audit logging system for AI Employee.
All actions are logged with full traceability for compliance and debugging.

Features:
- Structured JSON logging
- Action categorization
- Performance metrics
- Error tracking
- Daily log rotation
- Query and analysis utilities

Usage:
    python audit_logger.py /path/to/vault log --action email_send --target client@example.com
    python audit_logger.py /path/to/vault query --date 2026-03-23
    python audit_logger.py /path/to/vault summary --period week
"""

import json
import logging
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict, field
from enum import Enum
import hashlib

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


class ActionType(Enum):
    """Categories of actions."""
    EMAIL_SEND = "email_send"
    EMAIL_RECEIVE = "email_receive"
    WHATSAPP_MESSAGE = "whatsapp_message"
    FACEBOOK_POST = "facebook_post"
    LINKEDIN_POST = "linkedin_post"
    INSTAGRAM_POST = "instagram_post"
    PAYMENT_CREATE = "payment_create"
    PAYMENT_RECORD = "payment_record"
    INVOICE_CREATE = "invoice_create"
    JOURNAL_ENTRY = "journal_entry"
    FILE_OPERATION = "file_operation"
    TASK_COMPLETE = "task_complete"
    APPROVAL_REQUEST = "approval_request"
    APPROVAL_GRANTED = "approval_granted"
    APPROVAL_REJECTED = "approval_rejected"
    SYSTEM_EVENT = "system_event"
    ERROR = "error"


@dataclass
class AuditEntry:
    """Represents a single audit log entry."""
    timestamp: str
    action_type: str
    actor: str
    target: str
    parameters: Dict[str, Any] = field(default_factory=dict)
    approval_status: str = "not_required"
    approved_by: Optional[str] = None
    result: str = "success"
    duration_ms: int = 0
    error_message: Optional[str] = None
    session_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)
    
    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict())
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'AuditEntry':
        """Create from dictionary."""
        return cls(**data)


class AuditLogger:
    """
    Comprehensive audit logger for AI Employee.
    """

    def __init__(self, vault_path: str):
        """
        Initialize audit logger.
        
        Args:
            vault_path: Path to Obsidian vault root
        """
        self.vault_path = Path(vault_path).resolve()
        self.logger = logging.getLogger('AuditLogger')
        
        # Logs folder
        self.logs = self.vault_path / 'Logs'
        self.logs.mkdir(parents=True, exist_ok=True)
        
        # Session ID for this run
        self.session_id = self._generate_session_id()
        
        # Actor (who is performing actions)
        self.actor = "ai_employee"
        
        # Start time for duration tracking
        self._start_time = None
        
        self.logger.info(f'Audit Logger initialized. Session: {self.session_id}')

    def _generate_session_id(self) -> str:
        """Generate a unique session ID."""
        timestamp = datetime.now().isoformat()
        return hashlib.md5(timestamp.encode()).hexdigest()[:12]

    def _get_log_file(self) -> Path:
        """Get today's audit log file."""
        today = datetime.now().strftime('%Y-%m-%d')
        return self.logs / f'audit_{today}.jsonl'

    def start_timer(self):
        """Start timing for duration tracking."""
        self._start_time = time.time()

    def stop_timer(self) -> int:
        """Stop timer and return duration in milliseconds."""
        if self._start_time is None:
            return 0
        duration = (time.time() - self._start_time) * 1000
        self._start_time = None
        return int(duration)

    def log(self, entry: AuditEntry):
        """Log an audit entry."""
        log_file = self._get_log_file()
        
        try:
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(entry.to_json() + '\n')
            
            self.logger.debug(f'Logged: {entry.action_type} - {entry.target}')
        except Exception as e:
            self.logger.error(f'Failed to write audit log: {e}')

    def log_action(self, 
                   action_type: ActionType,
                   target: str,
                   parameters: Dict = None,
                   approval_status: str = "not_required",
                   approved_by: str = None,
                   result: str = "success",
                   error_message: str = None,
                   metadata: Dict = None):
        """
        Log an action with all details.
        
        Args:
            action_type: Type of action
            target: Target of the action (email, person, file, etc.)
            parameters: Action parameters
            approval_status: not_required, pending, approved, rejected
            approved_by: Who approved (if applicable)
            result: success, failed, partial
            error_message: Error details if failed
            metadata: Additional metadata
        """
        duration = self.stop_timer()
        
        entry = AuditEntry(
            timestamp=datetime.now().isoformat(),
            action_type=action_type.value,
            actor=self.actor,
            target=target,
            parameters=parameters or {},
            approval_status=approval_status,
            approved_by=approved_by,
            result=result,
            duration_ms=duration,
            error_message=error_message,
            session_id=self.session_id,
            metadata=metadata or {}
        )
        
        self.log(entry)
        return entry

    def log_email_send(self, to: str, subject: str, approved_by: str = None):
        """Log an email send action."""
        self.start_timer()
        return self.log_action(
            action_type=ActionType.EMAIL_SEND,
            target=to,
            parameters={'subject': subject},
            approval_status='approved' if approved_by else 'not_required',
            approved_by=approved_by
        )

    def log_payment(self, amount: float, recipient: str, invoice_id: str = None):
        """Log a payment action."""
        self.start_timer()
        return self.log_action(
            action_type=ActionType.PAYMENT_RECORD,
            target=recipient,
            parameters={'amount': amount, 'invoice_id': invoice_id},
            approval_status='approved',
            metadata={'currency': 'USD'}
        )

    def log_invoice_create(self, partner: str, amount: float, invoice_id: str):
        """Log invoice creation."""
        self.start_timer()
        return self.log_action(
            action_type=ActionType.INVOICE_CREATE,
            target=partner,
            parameters={'amount': amount, 'invoice_id': invoice_id},
            approval_status='pending'
        )

    def log_social_post(self, platform: str, content: str, post_id: str):
        """Log a social media post."""
        self.start_timer()
        action_map = {
            'facebook': ActionType.FACEBOOK_POST,
            'instagram': ActionType.INSTAGRAM_POST,
            'linkedin': ActionType.LINKEDIN_POST
        }
        action_type = action_map.get(platform.lower(), ActionType.FACEBOOK_POST)
        
        return self.log_action(
            action_type=action_type,
            target=platform,
            parameters={'content': content[:100], 'post_id': post_id}
        )

    def log_error(self, error: Exception, context: str = None):
        """Log an error."""
        self.start_timer()
        return self.log_action(
            action_type=ActionType.ERROR,
            target=context or 'unknown',
            parameters={'error_type': type(error).__name__},
            result='failed',
            error_message=str(error)
        )

    def log_system_event(self, event: str, details: str = None):
        """Log a system event."""
        self.start_timer()
        return self.log_action(
            action_type=ActionType.SYSTEM_EVENT,
            target=event,
            parameters={'details': details} if details else {}
        )

    def query_logs(self, 
                   date: str = None,
                   action_type: str = None,
                   actor: str = None,
                   result: str = None,
                   limit: int = 100) -> List[AuditEntry]:
        """
        Query audit logs.
        
        Args:
            date: Date to query (YYYY-MM-DD), defaults to today
            action_type: Filter by action type
            actor: Filter by actor
            result: Filter by result
            limit: Maximum entries to return
        
        Returns:
            List of matching AuditEntry objects
        """
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')
        
        log_file = self.logs / f'audit_{date}.jsonl'
        
        if not log_file.exists():
            self.logger.warning(f'No audit log for {date}')
            return []
        
        entries = []
        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                for line in f:
                    if not line.strip():
                        continue
                    
                    try:
                        data = json.loads(line)
                        entry = AuditEntry.from_dict(data)
                        
                        # Apply filters
                        if action_type and entry.action_type != action_type:
                            continue
                        if actor and entry.actor != actor:
                            continue
                        if result and entry.result != result:
                            continue
                        
                        entries.append(entry)
                        
                        if len(entries) >= limit:
                            break
                    except json.JSONDecodeError as e:
                        self.logger.warning(f'Invalid JSON in log: {e}')
        except Exception as e:
            self.logger.error(f'Error reading audit log: {e}')
        
        return entries

    def get_summary(self, date: str = None) -> Dict:
        """Get summary statistics for a date."""
        entries = self.query_logs(date=date, limit=10000)
        
        if not entries:
            return {'error': 'No data available'}
        
        # Calculate statistics
        total = len(entries)
        by_type = {}
        by_result = {}
        by_actor = {}
        total_duration = 0
        errors = []
        
        for entry in entries:
            # Count by type
            by_type[entry.action_type] = by_type.get(entry.action_type, 0) + 1
            
            # Count by result
            by_result[entry.result] = by_result.get(entry.result, 0) + 1
            
            # Count by actor
            by_actor[entry.actor] = by_actor.get(entry.actor, 0) + 1
            
            # Sum duration
            total_duration += entry.duration_ms
            
            # Collect errors
            if entry.result == 'failed':
                errors.append({
                    'action': entry.action_type,
                    'target': entry.target,
                    'error': entry.error_message
                })
        
        return {
            'date': date or datetime.now().strftime('%Y-%m-%d'),
            'total_actions': total,
            'by_type': by_type,
            'by_result': by_result,
            'by_actor': by_actor,
            'avg_duration_ms': total_duration / total if total > 0 else 0,
            'error_count': len(errors),
            'errors': errors[:10]  # Limit to 10 errors
        }

    def get_period_summary(self, days: int = 7) -> Dict:
        """Get summary for the last N days."""
        summaries = []
        
        for i in range(days):
            date = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
            summary = self.get_summary(date)
            if 'error' not in summary:
                summaries.append(summary)
        
        # Aggregate
        total_actions = sum(s.get('total_actions', 0) for s in summaries)
        total_errors = sum(s.get('error_count', 0) for s in summaries)
        
        return {
            'period_days': days,
            'total_actions': total_actions,
            'total_errors': total_errors,
            'daily_summaries': summaries
        }


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Audit Logger')
    parser.add_argument('vault_path', nargs='?', default='.', help='Path to Obsidian vault')
    parser.add_argument('command', choices=['log', 'query', 'summary'], help='Command to run')
    parser.add_argument('--action', help='Action type for logging')
    parser.add_argument('--target', help='Target for logging')
    parser.add_argument('--date', help='Date for query (YYYY-MM-DD)')
    parser.add_argument('--period', type=int, default=7, help='Days for period summary')
    parser.add_argument('--limit', type=int, default=20, help='Query limit')
    
    args = parser.parse_args()
    
    vault_path = Path(args.vault_path).resolve()
    
    if not vault_path.exists():
        print(f'Error: Vault path does not exist: {vault_path}')
        sys.exit(1)
    
    logger = AuditLogger(str(vault_path))
    
    if args.command == 'log':
        if not args.action or not args.target:
            print('Error: --action and --target required for logging')
            sys.exit(1)
        
        try:
            action_type = ActionType(args.action)
        except ValueError:
            print(f'Error: Invalid action type. Valid types: {[e.value for e in ActionType]}')
            sys.exit(1)
        
        entry = logger.log_action(action_type, args.target)
        print(f'Logged: {entry}')
    
    elif args.command == 'query':
        entries = logger.query_logs(date=args.date, limit=args.limit)
        
        if not entries:
            print('No entries found')
        else:
            print(f'Found {len(entries)} entries:\n')
            for entry in entries:
                print(f"{entry.timestamp} | {entry.action_type:20} | {entry.target:30} | {entry.result}")
    
    elif args.command == 'summary':
        summary = logger.get_period_summary(args.period)
        
        print(f"Audit Summary - Last {summary['period_days']} days")
        print('=' * 50)
        print(f"Total Actions: {summary['total_actions']}")
        print(f"Total Errors: {summary['total_errors']}")
        print()
        
        for daily in summary.get('daily_summaries', [])[:7]:
            print(f"{daily['date']}: {daily['total_actions']} actions, {daily['error_count']} errors")


if __name__ == '__main__':
    main()
