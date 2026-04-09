"""
CEO Briefing Generator - Gold Tier

Generates comprehensive weekly CEO briefings including:
- Revenue analysis from Odoo accounting
- Completed tasks review
- Bottleneck identification
- Cost optimization suggestions
- Upcoming deadlines
- Proactive AI recommendations

Usage:
    python generate_ceo_briefing.py /path/to/vault
    python generate_ceo_briefing.py /path/to/vault --period week
    python generate_ceo_briefing.py /path/to/vault --output Monday_Briefing.md
"""

import json
import logging
import sys
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, asdict
from collections import defaultdict

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


@dataclass
class BusinessMetrics:
    """Business metrics for the period."""
    period: str
    start_date: str
    end_date: str
    revenue: float = 0.0
    outstanding: float = 0.0
    invoices_count: int = 0
    paid_count: int = 0
    unpaid_count: int = 0
    expenses: float = 0.0


@dataclass
class TaskAnalysis:
    """Task completion analysis."""
    completed_tasks: List[str]
    delayed_tasks: List[Dict]
    avg_completion_time: float
    bottleneck_areas: List[str]


class CEOBriefingGenerator:
    """
    Generate comprehensive CEO briefings for AI Employee.
    """

    def __init__(self, vault_path: str):
        """
        Initialize briefing generator.
        
        Args:
            vault_path: Path to Obsidian vault root
        """
        self.vault_path = Path(vault_path).resolve()
        self.logger = logging.getLogger('CEOBriefingGenerator')
        
        # Folder paths
        self.done = self.vault_path / 'Done'
        self.needs_action = self.vault_path / 'Needs_Action'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.plans = self.vault_path / 'Plans'
        self.briefings = self.vault_path / 'Briefings'
        self.logs = self.vault_path / 'Logs'
        self.accounting = self.vault_path / 'Accounting'
        
        # Files
        self.business_goals = self.vault_path / 'Business_Goals.md'
        self.company_handbook = self.vault_path / 'Company_Handbook.md'
        self.dashboard = self.vault_path / 'Dashboard.md'
        
        # Ensure folders exist
        self.briefings.mkdir(parents=True, exist_ok=True)
        self.logs.mkdir(parents=True, exist_ok=True)
        self.accounting.mkdir(parents=True, exist_ok=True)
        
        self.logger.info(f'CEO Briefing Generator initialized for vault: {self.vault_path}')

    def get_period_dates(self, period: str = 'week') -> Tuple[datetime, datetime]:
        """Get start and end dates for the period."""
        end_date = datetime.now()
        
        if period == 'week':
            start_date = end_date - timedelta(days=7)
        elif period == 'month':
            start_date = end_date.replace(day=1)
        elif period == 'quarter':
            start_date = end_date - timedelta(days=90)
        else:
            start_date = end_date - timedelta(days=7)
        
        return start_date, end_date

    def load_business_goals(self) -> Dict:
        """Load business goals and targets."""
        goals = {
            'monthly_revenue_target': 10000.0,
            'software_budget': 500.0,
            'response_time_target': 24,
            'active_projects': []
        }
        
        if self.business_goals.exists():
            try:
                content = self.business_goals.read_text(encoding='utf-8')
                
                # Parse revenue target
                if 'Monthly goal:' in content:
                    for line in content.split('\n'):
                        if 'Monthly goal:' in line:
                            try:
                                goals['monthly_revenue_target'] = float(
                                    line.split('$')[1].replace(',', '').strip()
                                )
                            except (IndexError, ValueError):
                                pass
                
                # Parse software budget
                if 'Software costs' in content:
                    for line in content.split('\n'):
                        if 'Software costs' in line and '<' in line:
                            try:
                                goals['software_budget'] = float(
                                    line.split('$')[1].replace(',', '').strip()
                                )
                            except (IndexError, ValueError):
                                pass
            except Exception as e:
                self.logger.warning(f'Could not parse Business_Goals.md: {e}')
        
        return goals

    def analyze_completed_tasks(self, start_date: datetime, end_date: datetime) -> TaskAnalysis:
        """Analyze completed tasks for the period."""
        completed_tasks = []
        delayed_tasks = []
        
        # Scan Done folder for completed items
        if self.done.exists():
            for file in self.done.iterdir():
                if not file.is_file():
                    continue
                
                # Check if file was modified in the period
                mtime = datetime.fromtimestamp(file.stat().st_mtime)
                if start_date <= mtime <= end_date:
                    try:
                        content = file.read_text(encoding='utf-8')
                        
                        # Extract task description
                        task_name = file.stem
                        if '#' in content:
                            for line in content.split('\n'):
                                if line.startswith('# '):
                                    task_name = line[2:].strip()
                                    break
                        
                        completed_tasks.append(f'- [x] {task_name}')
                        
                    except Exception as e:
                        self.logger.warning(f'Could not read {file.name}: {e}')
        
        # Scan Needs_Action for delayed items
        delayed = []
        if self.needs_action.exists():
            for file in self.needs_action.iterdir():
                if not file.is_file():
                    continue
                
                # Check if file is old (more than 3 days)
                mtime = datetime.fromtimestamp(file.stat().st_mtime)
                age = (datetime.now() - mtime).days
                
                if age > 3:
                    try:
                        content = file.read_text(encoding='utf-8')
                        task_name = file.stem
                        
                        # Extract priority if available
                        priority = 'medium'
                        if 'priority: high' in content.lower():
                            priority = 'high'
                        elif 'priority: low' in content.lower():
                            priority = 'low'
                        
                        delayed.append({
                            'name': task_name,
                            'age_days': age,
                            'priority': priority
                        })
                    except Exception as e:
                        self.logger.warning(f'Could not read {file.name}: {e}')
        
        # Sort delayed by priority and age
        delayed.sort(key=lambda x: (x['priority'] == 'high', x['age_days']), reverse=True)
        
        # Identify bottleneck areas
        bottleneck_areas = []
        if len(delayed) > 5:
            bottleneck_areas.append('High volume of pending items')
        
        high_priority_delayed = [d for d in delayed if d['priority'] == 'high']
        if high_priority_delayed:
            bottleneck_areas.append(f'{len(high_priority_delayed)} high-priority items delayed')
        
        # Calculate average completion time (simplified)
        avg_completion = 2.5  # Default assumption
        
        return TaskAnalysis(
            completed_tasks=completed_tasks[:20],  # Limit to 20
            delayed_tasks=delayed[:10],
            avg_completion_time=avg_completion,
            bottleneck_areas=bottleneck_areas
        )

    def get_financial_metrics(self, period: str, start_date: datetime, end_date: datetime) -> BusinessMetrics:
        """Get financial metrics for the period."""
        metrics = BusinessMetrics(
            period=period,
            start_date=start_date.strftime('%Y-%m-%d'),
            end_date=end_date.strftime('%Y-%m-%d')
        )
        
        # Try to get data from Odoo if available
        odoo_data = self._try_get_odoo_metrics(period)
        if odoo_data:
            metrics.revenue = odoo_data.get('revenue', 0.0)
            metrics.outstanding = odoo_data.get('outstanding', 0.0)
            metrics.invoices_count = odoo_data.get('invoices_count', 0)
            metrics.paid_count = odoo_data.get('paid_count', 0)
            metrics.unpaid_count = odoo_data.get('unpaid_count', 0)
            return metrics
        
        # Fallback: Parse accounting files
        if self.accounting.exists():
            try:
                for file in self.accounting.glob('*.md'):
                    content = file.read_text(encoding='utf-8')
                    
                    # Look for revenue entries
                    for line in content.split('\n'):
                        if 'revenue:' in line.lower() or 'income:' in line.lower():
                            try:
                                amount = float(line.split('$')[1].replace(',', '').strip())
                                metrics.revenue += amount
                            except (IndexError, ValueError):
                                pass
            except Exception as e:
                self.logger.warning(f'Could not parse accounting files: {e}')
        
        return metrics

    def _try_get_odoo_metrics(self, period: str) -> Optional[Dict]:
        """Try to get metrics from Odoo MCP server."""
        # This would call the Odoo MCP server
        # For now, return None to use fallback
        return None

    def analyze_subscriptions(self) -> List[Dict]:
        """Analyze subscriptions for cost optimization opportunities."""
        opportunities = []
        
        # Common subscriptions to check
        subscriptions = {
            'netflix': {'name': 'Netflix', 'cost': 15.99},
            'spotify': {'name': 'Spotify', 'cost': 9.99},
            'adobe': {'name': 'Adobe Creative Cloud', 'cost': 54.99},
            'notion': {'name': 'Notion', 'cost': 15.00},
            'slack': {'name': 'Slack', 'cost': 8.75},
            'zoom': {'name': 'Zoom', 'cost': 14.99},
            'github': {'name': 'GitHub Pro', 'cost': 4.00}
        }
        
        # Try to find subscription transactions in accounting
        if self.accounting.exists():
            try:
                for file in self.accounting.glob('*.md'):
                    content = file.read_text(encoding='utf-8').lower()
                    
                    for key, sub in subscriptions.items():
                        if key in content:
                            opportunities.append({
                                'name': sub['name'],
                                'monthly_cost': sub['cost'],
                                'recommendation': f'Review usage of {sub["name"]} (${sub["cost"]}/month)'
                            })
            except Exception as e:
                self.logger.warning(f'Error analyzing subscriptions: {e}')
        
        return opportunities[:5]  # Limit to top 5

    def get_upcoming_deadlines(self) -> List[Dict]:
        """Get upcoming deadlines from business goals and plans."""
        deadlines = []
        
        # Add standard deadlines
        today = datetime.now()
        
        # Quarterly tax deadline (example)
        tax_deadline = datetime(today.year, 4, 15)
        if tax_deadline > today:
            days_until = (tax_deadline - today).days
            deadlines.append({
                'task': 'Quarterly tax preparation',
                'due_date': tax_deadline.strftime('%Y-%m-%d'),
                'days_remaining': days_until
            })
        
        # Parse plans for deadlines
        if self.plans.exists():
            for file in self.plans.glob('*.md'):
                content = file.read_text(encoding='utf-8')
                
                # Look for due dates
                if 'due:' in content.lower() or 'deadline:' in content.lower():
                    for line in content.split('\n'):
                        if 'due:' in line.lower() or 'deadline:' in line.lower():
                            deadlines.append({
                                'task': file.stem,
                                'details': line.strip(),
                                'days_remaining': 7  # Default assumption
                            })
        
        return sorted(deadlines, key=lambda x: x.get('days_remaining', 999))[:5]

    def generate_briefing(self, period: str = 'week') -> str:
        """Generate the complete CEO briefing."""
        start_date, end_date = self.get_period_dates(period)
        goals = self.load_business_goals()
        task_analysis = self.analyze_completed_tasks(start_date, end_date)
        financials = self.get_financial_metrics(period, start_date, end_date)
        subscription_opportunities = self.analyze_subscriptions()
        deadlines = self.get_upcoming_deadlines()
        
        # Calculate MTD (Month-to-Date)
        mtd_revenue = financials.revenue
        mtd_target = goals['monthly_revenue_target'] * (start_date.day / 30)
        on_track = mtd_revenue >= mtd_target
        
        # Generate briefing content
        briefing = f'''---
generated: {datetime.now().isoformat()}
period: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}
type: ceo_briefing
period_type: {period}
---

# Monday Morning CEO Briefing

**Period:** {start_date.strftime('%B %d')} - {end_date.strftime('%B %d, %Y')}

## Executive Summary

{'Strong week with revenue ahead of target.' if on_track else 'Revenue below target. Action required.'} {'One bottleneck identified.' if task_analysis.bottleneck_areas else 'Operations running smoothly.'}

---

## Revenue Analysis

### This {period.title()}
- **Revenue:** ${financials.revenue:,.2f}
- **MTD:** ${mtd_revenue:,.2f} ({(mtd_revenue/goals['monthly_revenue_target']*100):.0f}% of ${goals['monthly_revenue_target']:,.0f} target)
- **Trend:** {'✅ On track' if on_track else '⚠️ Behind target'}

### Invoices
| Status | Count |
|--------|-------|
| Total | {financials.invoices_count} |
| Paid | {financials.paid_count} |
| Outstanding | {financials.unpaid_count} |

### Outstanding Receivables
- **Amount Due:** ${financials.outstanding:,.2f}

---

## Completed Tasks

{chr(10).join(task_analysis.completed_tasks) if task_analysis.completed_tasks else '- No tasks completed this period'}

---

## Bottlenecks

{self._format_bottlenecks(task_analysis)}

---

## Cost Optimization

{self._format_subscriptions(subscription_opportunities)}

---

## Upcoming Deadlines

{self._format_deadlines(deadlines)}

---

## Proactive AI Recommendations

{self._generate_recommendations(financials, task_analysis, subscription_opportunities, goals)}

---

## Action Items Requiring Approval

'''
        
        # Add pending approvals section
        pending_count = 0
        if self.pending_approval.exists():
            pending_count = len(list(self.pending_approval.iterdir()))
            briefing += f'\n**{pending_count} items awaiting your approval**\n\n'
            briefing += 'Check `/Pending_Approval/` folder for:\n'
            for file in list(self.pending_approval.iterdir())[:5]:
                briefing += f'- {file.stem}\n'
        else:
            briefing += '\n*No pending approvals*\n'
        
        briefing += f'''
---

## Quick Links

- [[Business_Goals]] - Q1/Q2 objectives and metrics
- [[Company_Handbook]] - Rules of engagement
- [[Dashboard]] - Real-time status
- `/Briefings/` - Historical briefings
- `/Pending_Approval/` - Items requiring your decision

---

*Generated by AI Employee v0.3 (Gold Tier)*
*Next briefing: {period} of {end_date + timedelta(days=7)}*
'''
        
        return briefing

    def _format_bottlenecks(self, task_analysis: TaskAnalysis) -> str:
        """Format bottlenecks section."""
        if not task_analysis.delayed_tasks:
            return '*No bottlenecks identified*'
        
        lines = ['| Task | Delay | Priority |', '|------|-------|----------|']
        
        for task in task_analysis.delayed_tasks[:5]:
            priority_emoji = '🔴' if task['priority'] == 'high' else '🟡'
            lines.append(f"| {task['name'][:30]}... | +{task['age_days']} days | {priority_emoji} |")
        
        if task_analysis.bottleneck_areas:
            lines.append('\n**Areas of Concern:**')
            for area in task_analysis.bottleneck_areas:
                lines.append(f'- {area}')
        
        return '\n'.join(lines)

    def _format_subscriptions(self, opportunities: List[Dict]) -> str:
        """Format subscription optimization section."""
        if not opportunities:
            return '*No optimization opportunities identified*'
        
        lines = []
        for opp in opportunities:
            lines.append(f"- **{opp['name']}**: ${opp['monthly_cost']:.2f}/month")
            lines.append(f"  - {opp['recommendation']}")
            lines.append(f"  - [ ] Review and decide [Move to /Pending_Approval to cancel]")
        
        return '\n'.join(lines)

    def _format_deadlines(self, deadlines: List[Dict]) -> str:
        """Format upcoming deadlines section."""
        if not deadlines:
            return '*No upcoming deadlines*'
        
        lines = []
        for deadline in deadlines:
            days = deadline.get('days_remaining', 0)
            urgency = '🔴' if days < 7 else '🟡' if days < 14 else '🟢'
            lines.append(f"- {urgency} **{deadline['task']}**: {deadline.get('due_date', 'TBD')} ({days} days)")
        
        return '\n'.join(lines)

    def _generate_recommendations(self, financials: BusinessMetrics, 
                                   task_analysis: TaskAnalysis,
                                   subscriptions: List[Dict],
                                   goals: Dict) -> str:
        """Generate proactive AI recommendations."""
        recommendations = []
        
        # Revenue-based recommendations
        mtd_target = goals['monthly_revenue_target'] * 0.5
        if financials.revenue < mtd_target:
            recommendations.append(
                "### Revenue Enhancement\n"
                "- Consider reaching out to outstanding invoice clients\n"
                "- Review pipeline for quick-close opportunities\n"
                "- [ACTION] Generate list of overdue invoices? [Move to /Needs_Action]"
            )
        
        # Task-based recommendations
        if len(task_analysis.delayed_tasks) > 3:
            recommendations.append(
                "### Workload Management\n"
                "- Consider delegating or postponing low-priority tasks\n"
                "- Focus on high-impact activities this week\n"
                "- [ACTION] Create prioritization plan? [Move to /Needs_Action]"
            )
        
        # Cost-based recommendations
        if subscriptions:
            total_savings = sum(s['monthly_cost'] for s in subscriptions)
            recommendations.append(
                f"### Cost Savings Opportunity\n"
                f"- Potential monthly savings: ${total_savings:.2f}\n"
                f"- Annual impact: ${total_savings * 12:.2f}\n"
                "- Review subscription usage and cancel unused services"
            )
        
        if not recommendations:
            return "*All systems operating optimally. No immediate actions required.*"
        
        return '\n\n'.join(recommendations)

    def save_briefing(self, content: str, output_filename: str = None) -> Path:
        """Save briefing to file."""
        if output_filename is None:
            today = datetime.now()
            output_filename = f"{today.strftime('%Y-%m-%d')}_{today.strftime('%A')}_Briefing.md"
        
        filepath = self.briefings / output_filename
        filepath.write_text(content, encoding='utf-8')
        
        self.logger.info(f'Briefing saved to: {filepath}')
        return filepath

    def run(self, period: str = 'week', output: str = None) -> Path:
        """Generate and save the CEO briefing."""
        self.logger.info(f'Generating CEO briefing for period: {period}')
        
        briefing = self.generate_briefing(period)
        filepath = self.save_briefing(briefing, output)
        
        # Log generation
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'period': period,
            'output_file': str(filepath)
        }
        
        log_file = self.logs / f'briefing_{datetime.now().strftime("%Y%m%d")}.jsonl'
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry) + '\n')
        
        return filepath


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='CEO Briefing Generator')
    parser.add_argument('vault_path', nargs='?', default='.', help='Path to Obsidian vault')
    parser.add_argument('--period', default='week', 
                       choices=['week', 'month', 'quarter'],
                       help='Period for briefing')
    parser.add_argument('--output', '-o', help='Output filename')
    
    args = parser.parse_args()
    
    vault_path = Path(args.vault_path).resolve()
    
    if not vault_path.exists():
        print(f'Error: Vault path does not exist: {vault_path}')
        sys.exit(1)
    
    print(f'CEO Briefing Generator - Gold Tier')
    print(f'Vault: {vault_path}')
    print(f'Period: {args.period}')
    print()
    
    generator = CEOBriefingGenerator(str(vault_path))
    filepath = generator.run(period=args.period, output=args.output)
    
    print(f'\n✅ Briefing generated: {filepath}')
    print(f'\nPreview:')
    print('=' * 60)
    content = filepath.read_text(encoding='utf-8')
    print(content[:2000])  # Show first 2000 chars
    if len(content) > 2000:
        print('...')


if __name__ == '__main__':
    main()
