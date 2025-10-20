#!/usr/bin/env python3
"""
Example usage of the Snyk Issues API client.
This demonstrates various ways to query and filter Snyk issues.
"""

import os
from get_snyk_issues import SnykIssuesClient


def example_get_all_issues():
    """Example: Get all issues from a Snyk Group."""
    api_token = os.getenv("SNYK_API_TOKEN")
    group_id = os.getenv("SNYK_GROUP_ID")
    
    client = SnykIssuesClient(api_token, group_id)
    
    print("=== Getting All Issues ===")
    all_issues = client.get_all_issues()
    print(f"Total issues found: {len(all_issues)}\n")
    
    return client, all_issues


def example_filter_by_severity(client):
    """Example: Get issues filtered by severity."""
    print("=== Getting Critical Issues ===")
    critical_issues = client.get_all_issues(severity="critical")
    print(f"Critical issues: {len(critical_issues)}\n")
    
    print("=== Getting High Severity Issues ===")
    high_issues = client.get_all_issues(severity="high")
    print(f"High severity issues: {len(high_issues)}\n")


def example_filter_by_status(client):
    """Example: Get issues filtered by status."""
    print("=== Getting Open Issues ===")
    open_issues = client.get_all_issues(status="open")
    print(f"Open issues: {len(open_issues)}\n")
    
    print("=== Getting Resolved Issues ===")
    resolved_issues = client.get_all_issues(status="resolved")
    print(f"Resolved issues: {len(resolved_issues)}\n")


def example_filter_by_type(client):
    """Example: Get issues filtered by type."""
    issue_types = [
        "package_vulnerability",
        "code",
        "cloud",
        "license"
    ]
    
    for issue_type in issue_types:
        print(f"=== Getting {issue_type} Issues ===")
        type_issues = client.get_all_issues(issue_type=issue_type)
        print(f"{issue_type} issues: {len(type_issues)}\n")


def example_combined_filters(client):
    """Example: Combine multiple filters."""
    print("=== Getting Open Critical Package Vulnerabilities ===")
    critical_vulns = client.get_all_issues(
        status="open",
        severity="critical",
        issue_type="package_vulnerability"
    )
    print(f"Open critical package vulnerabilities: {len(critical_vulns)}\n")
    
    # Display first 5 issues with details
    for i, issue in enumerate(critical_vulns[:5], 1):
        attrs = issue.get("attributes", {})
        print(f"{i}. {attrs.get('title', 'No title')}")
        print(f"   Severity: {attrs.get('effective_severity_level', 'unknown')}")
        print(f"   Status: {attrs.get('status', 'unknown')}")
        print(f"   Created: {attrs.get('created_at', 'unknown')}")
        print()


def example_save_filtered_issues(client):
    """Example: Save filtered issues to specific files (JSON and CSV)."""
    print("=== Saving Filtered Issues to Files ===")
    
    # Save critical issues
    critical = client.get_all_issues(severity="critical")
    client.save_issues_to_file(critical, "critical_issues.json")
    client.save_issues_to_csv(critical, "critical_issues.csv")
    
    # Save open issues
    open_issues = client.get_all_issues(status="open")
    client.save_issues_to_file(open_issues, "open_issues.json")
    client.save_issues_to_csv(open_issues, "open_issues.csv")
    
    # Save code security issues
    code_issues = client.get_all_issues(issue_type="code")
    client.save_issues_to_file(code_issues, "code_issues.json")
    client.save_issues_to_csv(code_issues, "code_issues.csv")
    
    print()


def example_analyze_issue_trends(issues):
    """Example: Analyze trends in the issues."""
    print("=== Issue Analysis ===")
    
    # Count issues by creation month
    from datetime import datetime
    from collections import defaultdict
    
    monthly_counts = defaultdict(int)
    
    for issue in issues:
        attrs = issue.get("attributes", {})
        created_at = attrs.get("created_at")
        if created_at:
            try:
                date = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                month_key = date.strftime("%Y-%m")
                monthly_counts[month_key] += 1
            except:
                pass
    
    print("Issues created by month:")
    for month in sorted(monthly_counts.keys(), reverse=True)[:6]:
        print(f"  {month}: {monthly_counts[month]} issues")
    print()


def main():
    """Run all examples."""
    api_token = os.getenv("SNYK_API_TOKEN")
    group_id = os.getenv("SNYK_GROUP_ID")
    
    if not api_token or not group_id:
        print("Error: Please set SNYK_API_TOKEN and SNYK_GROUP_ID environment variables")
        return
    
    # Get all issues
    client, all_issues = example_get_all_issues()
    
    # Display summary
    client.print_issue_summary(all_issues)
    
    # Run filter examples
    example_filter_by_severity(client)
    example_filter_by_status(client)
    example_filter_by_type(client)
    example_combined_filters(client)
    
    # Save examples
    example_save_filtered_issues(client)
    
    # Analysis example
    example_analyze_issue_trends(all_issues)


if __name__ == "__main__":
    main()

