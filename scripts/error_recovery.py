"""
Error Recovery and Graceful Degradation Handlers - Gold Tier

Provides robust error handling with:
- Exponential backoff retry logic
- Circuit breaker pattern
- Graceful degradation strategies
- Error quarantine system
- Health monitoring

Usage:
    from error_recovery import with_retry, CircuitBreaker, DegradationManager
    
    @with_retry(max_attempts=3)
    def send_email(...):
        pass
"""

import logging
import time
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Callable, Any, Dict, List, Optional, TypeVar, ParamSpec
from functools import wraps
from enum import Enum
import threading

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Type variables for decorator
P = ParamSpec('P')
R = TypeVar('R')


class ErrorCategory(Enum):
    """Categories of errors for handling."""
    TRANSIENT = "transient"  # Network timeout, rate limit - retry
    AUTHENTICATION = "authentication"  # Expired token - re-authenticate
    LOGIC = "logic"  # Misinterpretation - human review
    DATA = "data"  # Corrupted file - quarantine
    SYSTEM = "system"  # Crash, disk full - restart


class CircuitState(Enum):
    """Circuit breaker states."""
    CLOSED = "closed"  # Normal operation
    OPEN = "open"  # Failing, stop trying
    HALF_OPEN = "half_open"  # Testing if recovered


class CircuitBreaker:
    """
    Circuit breaker pattern implementation.
    
    Prevents cascading failures by stopping requests to failing services.
    """

    def __init__(self, 
                 failure_threshold: int = 5,
                 recovery_timeout: int = 60,
                 half_open_max_calls: int = 3):
        """
        Initialize circuit breaker.
        
        Args:
            failure_threshold: Number of failures before opening circuit
            recovery_timeout: Seconds to wait before trying again
            half_open_max_calls: Successful calls needed to close circuit
        """
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.half_open_max_calls = half_open_max_calls
        
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time: Optional[datetime] = None
        self._lock = threading.Lock()
        
        self.logger = logging.getLogger('CircuitBreaker')

    def call(self, func: Callable[P, R], *args: P.args, **kwargs: P.kwargs) -> R:
        """
        Execute function through circuit breaker.
        
        Args:
            func: Function to execute
            *args: Positional arguments
            **kwargs: Keyword arguments
        
        Returns:
            Function result
        
        Raises:
            CircuitOpenError: If circuit is open
        """
        with self._lock:
            if not self._can_execute():
                raise CircuitOpenError(
                    f"Circuit is {self.state.value}. "
                    f"Retry after {self.recovery_timeout}s"
                )
        
        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            raise

    def _can_execute(self) -> bool:
        """Check if execution is allowed."""
        if self.state == CircuitState.CLOSED:
            return True
        
        if self.state == CircuitState.OPEN:
            if self.last_failure_time is None:
                return True
            
            elapsed = (datetime.now() - self.last_failure_time).total_seconds()
            if elapsed >= self.recovery_timeout:
                self.state = CircuitState.HALF_OPEN
                self.success_count = 0
                self.logger.info('Circuit moved to HALF_OPEN state')
                return True
            return False
        
        # HALF_OPEN
        return True

    def _on_success(self):
        """Handle successful execution."""
        with self._lock:
            if self.state == CircuitState.HALF_OPEN:
                self.success_count += 1
                if self.success_count >= self.half_open_max_calls:
                    self.state = CircuitState.CLOSED
                    self.failure_count = 0
                    self.logger.info('Circuit moved to CLOSED state')
            else:
                self.failure_count = 0

    def _on_failure(self):
        """Handle failed execution."""
        with self._lock:
            self.failure_count += 1
            self.last_failure_time = datetime.now()
            
            if self.state == CircuitState.HALF_OPEN:
                self.state = CircuitState.OPEN
                self.logger.warning('Circuit moved to OPEN state (failed in half-open)')
            elif self.failure_count >= self.failure_threshold:
                self.state = CircuitState.OPEN
                self.logger.warning(
                    f'Circuit moved to OPEN state '
                    f'({self.failure_count} failures)'
                )


class CircuitOpenError(Exception):
    """Raised when circuit breaker is open."""
    pass


def with_retry(max_attempts: int = 3, 
               base_delay: float = 1.0, 
               max_delay: float = 60.0,
               exceptions: tuple = (Exception,)):
    """
    Decorator for exponential backoff retry logic.
    
    Args:
        max_attempts: Maximum retry attempts
        base_delay: Base delay in seconds
        max_delay: Maximum delay in seconds
        exceptions: Exception types to retry
    
    Usage:
        @with_retry(max_attempts=3, base_delay=1)
        def send_email(to, subject, body):
            pass
    """
    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            last_exception = None
            
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    
                    if attempt == max_attempts - 1:
                        # Last attempt failed
                        raise
                    
                    # Calculate delay with exponential backoff + jitter
                    delay = min(base_delay * (2 ** attempt), max_delay)
                    jitter = delay * 0.1 * (1 - 2 * (hash(str(args)) % 100) / 100)
                    actual_delay = delay + jitter
                    
                    logging.getLogger('Retry').warning(
                        f'Attempt {attempt + 1}/{max_attempts} failed: {e}. '
                        f'Retrying in {actual_delay:.2f}s'
                    )
                    
                    time.sleep(actual_delay)
            
            # Should never reach here, but just in case
            if last_exception:
                raise last_exception
        
        return wrapper
    return decorator


class DegradationManager:
    """
    Manages graceful degradation when components fail.
    
    Provides fallback strategies for different failure scenarios.
    """

    def __init__(self, vault_path: str):
        """
        Initialize degradation manager.
        
        Args:
            vault_path: Path to Obsidian vault root
        """
        self.vault_path = Path(vault_path).resolve()
        self.logger = logging.getLogger('DegradationManager')
        
        # Component states
        self.component_status: Dict[str, bool] = {
            'gmail': True,
            'odoo': True,
            'facebook': True,
            'linkedin': True,
            'claude': True
        }
        
        # Fallback strategies
        self.fallback_strategies: Dict[str, Callable] = {
            'gmail': self._gmail_fallback,
            'odoo': self._odoo_fallback,
            'facebook': self._facebook_fallback,
            'linkedin': self._linkedin_fallback,
            'claude': self._claude_fallback
        }
        
        # Quarantine folder
        self.quarantine = self.vault_path / 'Archive folder created' / 'Quarantine'
        self.quarantine.mkdir(parents=True, exist_ok=True)
        
        # Queue folders
        self.queues = {
            'gmail': self.vault_path / 'Queues' / 'gmail',
            'odoo': self.vault_path / 'Queues' / 'odoo',
            'facebook': self.vault_path / 'Queues' / 'facebook'
        }
        
        for queue in self.queues.values():
            queue.mkdir(parents=True, exist_ok=True)
        
        self.logger.info('Degradation Manager initialized')

    def mark_component_failed(self, component: str, error: Exception = None):
        """Mark a component as failed."""
        self.component_status[component] = False
        self.logger.warning(f'Component {component} marked as FAILED')
        
        if error:
            self.logger.error(f'Error: {error}')
        
        # Log to file
        self._log_failure(component, error)

    def mark_component_recovered(self, component: str):
        """Mark a component as recovered."""
        self.component_status[component] = True
        self.logger.info(f'Component {component} marked as RECOVERED')

    def is_component_healthy(self, component: str) -> bool:
        """Check if component is healthy."""
        return self.component_status.get(component, False)

    def execute_with_fallback(self, 
                              component: str, 
                              primary: Callable[P, R],
                              *args: P.args, 
                              **kwargs: P.kwargs) -> Optional[R]:
        """
        Execute primary function with fallback on failure.
        
        Args:
            component: Component name
            primary: Primary function to execute
            *args: Positional arguments
            **kwargs: Keyword arguments
        
        Returns:
            Result from primary or fallback
        """
        if self.is_component_healthy(component):
            try:
                return primary(*args, **kwargs)
            except Exception as e:
                self.mark_component_failed(component, e)
                self.logger.warning(f'Executing fallback for {component}')
        
        # Execute fallback
        fallback = self.fallback_strategies.get(component)
        if fallback:
            return fallback(*args, **kwargs)
        
        self.logger.error(f'No fallback available for {component}')
        return None

    def _gmail_fallback(self, *args, **kwargs) -> Dict:
        """Gmail fallback - queue emails locally."""
        self.logger.info('Gmail fallback: Queuing email locally')
        
        # Queue the email for later sending
        queue_file = self.queues['gmail'] / f'email_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
        
        email_data = {
            'to': args[0] if args else kwargs.get('to'),
            'subject': args[1] if len(args) > 1 else kwargs.get('subject'),
            'body': args[2] if len(args) > 2 else kwargs.get('body'),
            'queued_at': datetime.now().isoformat()
        }
        
        queue_file.write_text(json.dumps(email_data, indent=2))
        
        return {
            'status': 'queued',
            'message': 'Email queued for later sending',
            'queue_file': str(queue_file)
        }

    def _odoo_fallback(self, *args, **kwargs) -> Dict:
        """Odoo fallback - log to CSV."""
        self.logger.info('Odoo fallback: Logging to CSV')
        
        # Log transaction to CSV
        csv_file = self.vault_path / 'Accounting' / f'transactions_{datetime.now().strftime("%Y%m%d")}.csv'
        
        # Append to CSV
        transaction = {
            'timestamp': datetime.now().isoformat(),
            'type': kwargs.get('type', 'unknown'),
            'amount': kwargs.get('amount', 0),
            'partner': kwargs.get('partner', 'unknown'),
            'status': 'pending_sync'
        }
        
        if not csv_file.exists():
            csv_file.write_text('timestamp,type,amount,partner,status\n')
        
        with open(csv_file, 'a', encoding='utf-8') as f:
            f.write(f"{transaction['timestamp']},{transaction['type']},"
                   f"{transaction['amount']},{transaction['partner']},"
                   f"{transaction['status']}\n")
        
        return {
            'status': 'logged',
            'message': 'Transaction logged to CSV for later sync',
            'csv_file': str(csv_file)
        }

    def _facebook_fallback(self, *args, **kwargs) -> Dict:
        """Facebook fallback - save as draft."""
        self.logger.info('Facebook fallback: Saving as draft')
        
        draft_file = self.vault_path / 'Pending_Approval' / f'facebook_draft_{datetime.now().strftime("%Y%m%d_%H%M%S")}.md'
        
        content = f'''---
type: facebook_post_draft
platform: Facebook
created: {datetime.now().isoformat()}
status: draft
reason: Facebook API unavailable
---

# Facebook Post Draft

Facebook API was unavailable when this post was created.
Please publish manually when service is restored.

## Content

{kwargs.get('message', 'No content')}

## Manual Steps

1. Copy the content above
2. Go to Facebook Page
3. Create new post
4. Paste content and publish
'''
        
        draft_file.write_text(content)
        
        return {
            'status': 'drafted',
            'message': 'Post saved as draft for manual publishing',
            'draft_file': str(draft_file)
        }

    def _linkedin_fallback(self, *args, **kwargs) -> Dict:
        """LinkedIn fallback - save as draft."""
        self.logger.info('LinkedIn fallback: Saving as draft')
        
        draft_file = self.vault_path / 'Pending_Approval' / f'linkedin_draft_{datetime.now().strftime("%Y%m%d_%H%M%S")}.md'
        
        content = f'''---
type: linkedin_post_draft
platform: LinkedIn
created: {datetime.now().isoformat()}
status: draft
reason: LinkedIn API unavailable
---

# LinkedIn Post Draft

LinkedIn API was unavailable. Please publish manually.

## Content

{kwargs.get('content', 'No content')}
'''
        
        draft_file.write_text(content)
        
        return {
            'status': 'drafted',
            'message': 'Post saved as draft for manual publishing'
        }

    def _claude_fallback(self, *args, **kwargs) -> Dict:
        """Claude fallback - create manual processing note."""
        self.logger.info('Claude fallback: Creating manual processing note')
        
        note_file = self.vault_path / 'Plans' / f'MANUAL_{datetime.now().strftime("%Y%m%d_%H%M%S")}.md'
        
        content = f'''---
created: {datetime.now().isoformat()}
status: requires_manual_attention
type: manual_processing_note
reason: Claude Code unavailable
---

# Manual Processing Required

Claude Code is not available. Please process manually.

## Steps

1. Review items in `/Needs_Action/`
2. Take appropriate action based on [[Company_Handbook]]
3. Move to `/Done/` when complete

## Quick Reference

- Payments → Require approval
- Emails → Draft and approve
- Social posts → Schedule via platform directly

---
*Created by Error Recovery System*
'''
        
        note_file.write_text(content)
        
        return {
            'status': 'noted',
            'message': 'Manual processing note created',
            'note_file': str(note_file)
        }

    def _log_failure(self, component: str, error: Exception):
        """Log failure to file."""
        log_file = self.vault_path / 'Logs' / f'failures_{datetime.now().strftime("%Y%m%d")}.jsonl'
        
        entry = {
            'timestamp': datetime.now().isoformat(),
            'component': component,
            'error_type': type(error).__name__ if error else 'unknown',
            'error_message': str(error) if error else 'unknown'
        }
        
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(entry) + '\n')

    def quarantine_item(self, item_path: Path, reason: str) -> Path:
        """Move problematic item to quarantine."""
        if not item_path.exists():
            return None
        
        dest = self.quarantine / f'{datetime.now().strftime("%Y%m%d_%H%M%S")}_{item_path.name}'
        
        # Create quarantine manifest
        manifest = {
            'original_path': str(item_path),
            'quarantine_path': str(dest),
            'reason': reason,
            'quarantined_at': datetime.now().isoformat()
        }
        
        # Move file
        dest.write_text(item_path.read_text(encoding='utf-8'), encoding='utf-8')
        item_path.unlink()
        
        # Write manifest
        manifest_file = dest.with_suffix('.json')
        manifest_file.write_text(json.dumps(manifest, indent=2))
        
        self.logger.warning(f'Quarantined {item_path.name}: {reason}')
        return dest

    def get_health_report(self) -> Dict:
        """Get health report for all components."""
        return {
            'timestamp': datetime.now().isoformat(),
            'components': self.component_status.copy(),
            'healthy_count': sum(1 for v in self.component_status.values() if v),
            'total_count': len(self.component_status)
        }


class HealthMonitor:
    """
    Monitors system health and triggers recovery.
    """

    def __init__(self, degradation_manager: DegradationManager):
        """
        Initialize health monitor.
        
        Args:
            degradation_manager: Degradation manager instance
        """
        self.degradation = degradation_manager
        self.logger = logging.getLogger('HealthMonitor')
        
        # Check intervals
        self.check_interval = 60  # seconds
        
        # Recovery callbacks
        self.recovery_callbacks: Dict[str, Callable] = {}

    def register_recovery_check(self, 
                                component: str, 
                                check_func: Callable[[], bool]):
        """
        Register a health check function for a component.
        
        Args:
            component: Component name
            check_func: Function that returns True if healthy
        """
        self.recovery_callbacks[component] = check_func
        self.logger.info(f'Registered health check for {component}')

    def check_and_recover(self) -> Dict:
        """
        Check all components and attempt recovery.
        
        Returns:
            Health report
        """
        report = {
            'timestamp': datetime.now().isoformat(),
            'checks_performed': 0,
            'recoveries_attempted': 0,
            'recoveries_successful': 0
        }
        
        for component, check_func in self.recovery_callbacks.items():
            report['checks_performed'] += 1
            
            try:
                is_healthy = check_func()
                
                if is_healthy and not self.degradation.is_component_healthy(component):
                    # Component recovered
                    self.degradation.mark_component_recovered(component)
                    report['recoveries_successful'] += 1
                    self.logger.info(f'{component} recovered successfully')
                
                elif not is_healthy and self.degradation.is_component_healthy(component):
                    # Component failed
                    self.degradation.mark_component_failed(component)
                    self.logger.warning(f'{component} health check failed')
                
            except Exception as e:
                self.logger.error(f'Health check failed for {component}: {e}')
                self.degradation.mark_component_failed(component, e)
        
        return report


def create_default_health_checks(vault_path: str) -> HealthMonitor:
    """Create health monitor with default checks."""
    degradation = DegradationManager(vault_path)
    monitor = HealthMonitor(degradation)
    
    # Register default health checks (these would actually ping the services)
    def gmail_check():
        # Would check Gmail API
        return True
    
    def odoo_check():
        # Would check Odoo connection
        return True
    
    def facebook_check():
        # Would check Facebook API
        return True
    
    monitor.register_recovery_check('gmail', gmail_check)
    monitor.register_recovery_check('odoo', odoo_check)
    monitor.register_recovery_check('facebook', facebook_check)
    
    return monitor


# Example usage and testing
if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Error Recovery System')
    parser.add_argument('vault_path', nargs='?', default='.', help='Path to Obsidian vault')
    parser.add_argument('--test', action='store_true', help='Run tests')
    
    args = parser.parse_args()
    
    if args.test:
        print("Testing Error Recovery System...")
        
        # Test retry decorator
        attempt_count = 0
        
        @with_retry(max_attempts=3, base_delay=0.1)
        def flaky_function():
            nonlocal attempt_count
            attempt_count += 1
            if attempt_count < 3:
                raise ConnectionError("Simulated network error")
            return "Success!"
        
        try:
            result = flaky_function()
            print(f"✓ Retry test passed: {result} (attempts: {attempt_count})")
        except Exception as e:
            print(f"✗ Retry test failed: {e}")
        
        # Test circuit breaker
        cb = CircuitBreaker(failure_threshold=3, recovery_timeout=1)
        
        def failing_function():
            raise ValueError("Simulated error")
        
        try:
            for i in range(5):
                try:
                    cb.call(failing_function)
                except CircuitOpenError:
                    print(f"✓ Circuit breaker opened after {i+1} failures")
                    break
        except Exception as e:
            print(f"Circuit breaker test: {e}")
        
        # Test degradation manager
        dm = DegradationManager(args.vault_path)
        result = dm._gmail_fallback('test@example.com', 'Test', 'Body')
        print(f"✓ Gmail fallback: {result['status']}")
        
        print("\nAll tests completed!")
    else:
        print("Use --test to run tests")
