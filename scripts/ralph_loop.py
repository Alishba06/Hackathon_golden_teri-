"""
Ralph Wiggum Loop Integration - Gold Tier

Integration scripts for the Ralph Wiggum autonomous task completion pattern.
Reference: https://github.com/anthropics/claude-code/tree/main/.claude/plugins/ralph-wiggum

The Ralph Wiggum pattern keeps Claude Code working autonomously until tasks are complete
by using a stop hook that re-injects prompts when tasks aren't finished.

Usage:
    python ralph_loop.py /path/to/vault setup
    python ralph_loop.py /path/to/vault run --prompt "Process all files"
    python ralph_loop.py /path/to/vault status
"""

import json
import logging
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


@dataclass
class LoopState:
    """State of a Ralph Wiggum loop."""
    prompt: str
    completion_promise: Optional[str]
    completion_file: Optional[str]
    max_iterations: int
    current_iteration: int
    started_at: str
    last_activity: str
    status: str  # running, completed, failed, max_iterations_reached


class RalphLoopManager:
    """
    Manages Ralph Wiggum loop for autonomous task completion.
    """

    def __init__(self, vault_path: str):
        """
        Initialize Ralph loop manager.
        
        Args:
            vault_path: Path to Obsidian vault root
        """
        self.vault_path = Path(vault_path).resolve()
        self.logger = logging.getLogger('RalphLoopManager')
        
        # State folder
        self.ralph_state = self.vault_path / '.ralph_state'
        self.ralph_state.mkdir(parents=True, exist_ok=True)
        
        # State file
        self.state_file = self.ralph_state / 'current_loop.json'
        
        # Logs
        self.logs = self.vault_path / 'Logs'
        self.logs.mkdir(parents=True, exist_ok=True)
        
        self.logger.info(f'Ralph Loop Manager initialized for vault: {self.vault_path}')

    def create_loop(self, 
                    prompt: str,
                    completion_promise: str = None,
                    completion_file: str = None,
                    max_iterations: int = 10) -> LoopState:
        """
        Create a new Ralph Wiggum loop.
        
        Args:
            prompt: Task prompt for Claude
            completion_promise: Text promise Claude must output (e.g., "TASK_COMPLETE")
            completion_file: File that must exist when complete (alternative to promise)
            max_iterations: Maximum loop iterations
        
        Returns:
            LoopState object
        """
        if not completion_promise and not completion_file:
            raise ValueError("Either completion_promise or completion_file must be provided")
        
        state = LoopState(
            prompt=prompt,
            completion_promise=completion_promise,
            completion_file=completion_file,
            max_iterations=max_iterations,
            current_iteration=0,
            started_at=datetime.now().isoformat(),
            last_activity=datetime.now().isoformat(),
            status='running'
        )
        
        self._save_state(state)
        self.logger.info(f'Created Ralph loop: {prompt[:50]}...')
        
        return state

    def _save_state(self, state: LoopState):
        """Save loop state to file."""
        self.state_file.write_text(json.dumps({
            'prompt': state.prompt,
            'completion_promise': state.completion_promise,
            'completion_file': state.completion_file,
            'max_iterations': state.max_iterations,
            'current_iteration': state.current_iteration,
            'started_at': state.started_at,
            'last_activity': state.last_activity,
            'status': state.status
        }, indent=2))

    def _load_state(self) -> Optional[LoopState]:
        """Load loop state from file."""
        if not self.state_file.exists():
            return None
        
        try:
            data = json.loads(self.state_file.read_text())
            return LoopState(**data)
        except Exception as e:
            self.logger.error(f'Failed to load state: {e}')
            return None

    def check_completion(self, state: LoopState) -> bool:
        """
        Check if the task is complete.
        
        Args:
            state: Current loop state
        
        Returns:
            True if complete, False otherwise
        """
        # Check completion file
        if state.completion_file:
            completion_path = Path(state.completion_file)
            if not completion_path.is_absolute():
                completion_path = self.vault_path / completion_path
            
            if completion_path.exists():
                self.logger.info('Completion file found - task complete')
                return True
        
        # Check for promise in recent output (would need to parse Claude's output)
        # For now, we'll check if files moved to Done
        if state.completion_promise:
            done_folder = self.vault_path / 'Done'
            if done_folder.exists():
                # Check if any new files were moved to Done recently
                recent_files = [
                    f for f in done_folder.iterdir()
                    if (datetime.now() - datetime.fromtimestamp(f.stat().st_mtime)).total_seconds() < 300
                ]
                if recent_files:
                    self.logger.info(f'{len(recent_files)} files moved to Done')
        
        return False

    def increment_iteration(self, state: LoopState) -> LoopState:
        """Increment iteration counter."""
        state.current_iteration += 1
        state.last_activity = datetime.now().isoformat()
        
        if state.current_iteration >= state.max_iterations:
            state.status = 'max_iterations_reached'
            self.logger.warning(f'Max iterations ({state.max_iterations}) reached')
        
        self._save_state(state)
        return state

    def complete_loop(self, state: LoopState, success: bool = True):
        """Mark loop as complete."""
        state.status = 'completed' if success else 'failed'
        state.last_activity = datetime.now().isoformat()
        self._save_state(state)
        
        # Archive state
        archive_file = self.ralph_state / f'completed_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
        archive_file.write_text(self.state_file.read_text())
        
        self.logger.info(f'Loop completed: {"success" if success else "failed"}')

    def get_status(self) -> Dict:
        """Get current loop status."""
        state = self._load_state()
        
        if not state:
            return {'status': 'no_active_loop'}
        
        return {
            'status': state.status,
            'prompt': state.prompt,
            'iteration': f'{state.current_iteration}/{state.max_iterations}',
            'started': state.started_at,
            'last_activity': state.last_activity,
            'completion_type': 'promise' if state.completion_promise else 'file'
        }

    def generate_claude_command(self, state: LoopState) -> str:
        """
        Generate the Claude command with Ralph Wiggum plugin.
        
        Args:
            state: Current loop state
        
        Returns:
            Command string
        """
        # Base command
        cmd = f'claude "{state.prompt}"'
        
        # Add Ralph Wiggum plugin flags if using promise-based completion
        if state.completion_promise:
            cmd += f' --ralph-promise "{state.completion_promise}"'
        
        cmd += f' --max-iterations {state.max_iterations}'
        
        return cmd

    def run_loop(self, 
                 prompt: str,
                 completion_promise: str = None,
                 completion_file: str = None,
                 max_iterations: int = 10,
                 dry_run: bool = False) -> bool:
        """
        Run a Ralph Wiggum loop.
        
        Args:
            prompt: Task prompt
            completion_promise: Promise text to look for
            completion_file: File to check for completion
            max_iterations: Maximum iterations
            dry_run: Don't actually run, just show command
        
        Returns:
            True if completed successfully
        """
        # Create loop state
        state = self.create_loop(
            prompt=prompt,
            completion_promise=completion_promise,
            completion_file=completion_file,
            max_iterations=max_iterations
        )
        
        # Generate command
        cmd = self.generate_claude_command(state)
        
        if dry_run:
            print(f"Would run: {cmd}")
            return True
        
        self.logger.info(f'Running: {cmd}')
        
        # Execute loop
        success = False
        
        try:
            # Run Claude with the prompt
            # Note: In practice, this would integrate with the Ralph Wiggum plugin
            # For now, we'll simulate the loop behavior
            
            while state.current_iteration < state.max_iterations:
                state = self.increment_iteration(state)
                
                self.logger.info(f'Iteration {state.current_iteration}/{state.max_iterations}')
                
                # Check completion
                if self.check_completion(state):
                    self.complete_loop(state, success=True)
                    success = True
                    break
                
                # In real implementation, Claude would be working here
                # The Ralph Wiggum plugin handles the re-injection
                
                time.sleep(1)  # Simulate work
            
            if not success:
                self.complete_loop(state, success=False)
        
        except Exception as e:
            self.logger.error(f'Loop failed: {e}')
            state.status = 'failed'
            self._save_state(state)
            success = False
        
        return success


def print_ralph_instructions():
    """Print Ralph Wiggum usage instructions."""
    instructions = """
╔══════════════════════════════════════════════════════════════╗
║           Ralph Wiggum Loop - Usage Instructions             ║
╠══════════════════════════════════════════════════════════════╣
║                                                              ║
║  The Ralph Wiggum pattern keeps Claude working autonomously  ║
║  until a task is complete by re-injecting prompts when       ║
║  Claude tries to exit early.                                 ║
║                                                              ║
║  USAGE:                                                      ║
║                                                              ║
║  1. Promise-based completion:                                ║
║     /ralph-loop "Process all files in /Needs_Action" \\      ║
║       --completion-promise "TASK_COMPLETE" \\                ║
║       --max-iterations 10                                    ║
║                                                              ║
║  2. File-based completion:                                   ║
║     /ralph-loop "Sync accounting with Odoo" \\               ║
║       --completion-file "/Done/ACCOUNTING_SYNC.md" \\        ║
║       --max-iterations 5                                     ║
║                                                              ║
║  HOW IT WORKS:                                               ║
║  1. You give Claude a task                                   ║
║  2. Claude works on the task                                 ║
║  3. Claude tries to exit                                     ║
║  4. Stop hook checks: Is task complete?                      ║
║     - YES → Allow exit                                       ║
║     - NO → Block exit, re-inject prompt (loop continues)     ║
║  5. Repeat until complete or max iterations                  ║
║                                                              ║
║  REFERENCE:                                                  ║
║  https://github.com/anthropics/claude-code/tree/main/        ║
║  .claude/plugins/ralph-wiggum                                ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
"""
    print(instructions)


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Ralph Wiggum Loop Manager')
    parser.add_argument('vault_path', nargs='?', default='.', help='Path to Obsidian vault')
    parser.add_argument('command', choices=['setup', 'run', 'status', 'instructions'], 
                       help='Command to run')
    parser.add_argument('--prompt', '-p', help='Task prompt')
    parser.add_argument('--completion-promise', help='Promise text to look for')
    parser.add_argument('--completion-file', help='File to check for completion')
    parser.add_argument('--max-iterations', type=int, default=10, help='Maximum iterations')
    parser.add_argument('--dry-run', action='store_true', help='Show command without running')
    
    args = parser.parse_args()
    
    vault_path = Path(args.vault_path).resolve()
    
    if not vault_path.exists():
        print(f'Error: Vault path does not exist: {vault_path}')
        sys.exit(1)
    
    manager = RalphLoopManager(str(vault_path))
    
    if args.command == 'instructions':
        print_ralph_instructions()
    
    elif args.command == 'status':
        status = manager.get_status()
        print("Ralph Loop Status:")
        print('=' * 40)
        for key, value in status.items():
            print(f"  {key}: {value}")
    
    elif args.command == 'setup':
        print("Ralph Wiggum Loop Setup")
        print('=' * 40)
        print(f"Vault: {vault_path}")
        print()
        print("To use Ralph Wiggum loop with Claude Code:")
        print()
        print("1. Make sure you have Claude Code installed:")
        print("   npm install -g @anthropic/claude-code")
        print()
        print("2. Use the /ralph-loop command in Claude:")
        print()
        print("   /ralph-loop \"Your task here\" \\")
        print("     --completion-promise \"TASK_COMPLETE\" \\")
        print("     --max-iterations 10")
        print()
        print("3. Or use file-based completion:")
        print()
        print("   /ralph-loop \"Sync accounting\" \\")
        print("     --completion-file \"/Done/SYNC_COMPLETE.md\"")
        print()
        print("For detailed instructions, run:")
        print("  python ralph_loop.py", vault_path, "instructions")
    
    elif args.command == 'run':
        if not args.prompt:
            print('Error: --prompt required')
            sys.exit(1)
        
        if not args.completion_promise and not args.completion_file:
            print('Error: Either --completion-promise or --completion-file required')
            sys.exit(1)
        
        success = manager.run_loop(
            prompt=args.prompt,
            completion_promise=args.completion_promise,
            completion_file=args.completion_file,
            max_iterations=args.max_iterations,
            dry_run=args.dry_run
        )
        
        if success:
            print("\n✓ Loop completed successfully!")
        else:
            print("\n✗ Loop did not complete successfully")
            sys.exit(1)


if __name__ == '__main__':
    main()
