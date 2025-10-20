#!/usr/bin/env python3
"""
Script to retrieve all issues from a Snyk Group using the Snyk Issues API.
Documentation: https://docs.snyk.io/snyk-api/reference/issues#get-groups-group_id-issues
"""

import requests
import json
import csv
import sys
from typing import List, Dict, Optional
from datetime import datetime


class SnykIssuesClient:
    """Client for interacting with the Snyk Issues API."""
    
    BASE_URL = "https://api.snyk.io/rest"
    API_VERSION = "2024-10-15"  # Using a recent stable version
    
    def __init__(self, api_token: str, group_id: str):
        """
        Initialize the Snyk Issues API client.
        
        Args:
            api_token: Your Snyk API token
            group_id: The UUID of your Snyk Group
        """
        self.api_token = api_token
        self.group_id = group_id
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"token {api_token}",
            "Content-Type": "application/vnd.api+json",
            "Accept": "application/vnd.api+json"
        })
    
    def get_all_issues(
        self,
        status: Optional[str] = None,
        severity: Optional[str] = None,
        issue_type: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict]:
        """
        Retrieve all issues from the Snyk Group with pagination support.
        
        Args:
            status: Filter by status (open, resolved)
            severity: Filter by severity (critical, high, medium, low)
            issue_type: Filter by type (package_vulnerability, license, code, cloud, etc.)
            limit: Number of results per page (max 100)
        
        Returns:
            List of all issues
        """
        all_issues = []
        url = f"{self.BASE_URL}/groups/{self.group_id}/issues"
        
        params = {
            "version": self.API_VERSION,
            "limit": min(limit, 100)  # API max is 100
        }
        
        # Add optional filters
        if status:
            params["status"] = status
        if severity:
            params["effective_severity_level"] = severity
        if issue_type:
            params["type"] = issue_type
        
        # Display the full API call
        from urllib.parse import urlencode
        full_url = f"{url}?{urlencode(params)}"
        print(f"\n{'='*80}", file=sys.stderr)
        print(f"API Call: {full_url}", file=sys.stderr)
        print(f"{'='*80}\n", file=sys.stderr)
        
        page = 1
        while url:
            print(f"Fetching page {page}...", file=sys.stderr)
            
            try:
                response = self.session.get(url, params=params if page == 1 else None)
                response.raise_for_status()
                
                data = response.json()
                issues = data.get("data", [])
                all_issues.extend(issues)
                
                print(f"  Retrieved {len(issues)} issues (total: {len(all_issues)})", file=sys.stderr)
                
                # Check for next page
                links = data.get("links", {})
                url = links.get("next")
                
                # Handle relative URLs from pagination
                if url and url.startswith("/"):
                    url = f"https://api.snyk.io{url}"
                
                page += 1
                
            except requests.exceptions.HTTPError as e:
                print(f"Error: HTTP {e.response.status_code}", file=sys.stderr)
                print(f"Response: {e.response.text}", file=sys.stderr)
                sys.exit(1)
            except Exception as e:
                print(f"Error: {str(e)}", file=sys.stderr)
                sys.exit(1)
        
        return all_issues
    
    def get_issue_by_id(self, issue_id: str) -> Dict:
        """
        Get a specific issue by its ID.
        
        Args:
            issue_id: The UUID of the issue
        
        Returns:
            Issue details
        """
        url = f"{self.BASE_URL}/groups/{self.group_id}/issues/{issue_id}"
        params = {"version": self.API_VERSION}
        
        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            print(f"Error: HTTP {e.response.status_code}", file=sys.stderr)
            print(f"Response: {e.response.text}", file=sys.stderr)
            sys.exit(1)
    
    def save_issues_to_file(self, issues: List[Dict], filename: str = "snyk_issues.json"):
        """Save issues to a JSON file."""
        with open(filename, 'w') as f:
            json.dump(issues, f, indent=2)
        print(f"Saved {len(issues)} issues to {filename}", file=sys.stderr)
    
    def save_issues_to_csv(self, issues: List[Dict], filename: str = "snyk_issues.csv"):
        """Save issues to a CSV file."""
        if not issues:
            print(f"No issues to save to CSV", file=sys.stderr)
            return
        
        # Define CSV columns - extracting key fields from the issues
        fieldnames = [
            'id',
            'title',
            'type',
            'status',
            'severity',
            'created_at',
            'updated_at',
            'ignored',
            'description',
            'organization_id',
            'scan_item_id',
            'scan_item_type'
        ]
        
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for issue in issues:
                attrs = issue.get('attributes', {})
                relationships = issue.get('relationships', {})
                
                # Extract organization and scan item info
                org_data = relationships.get('organization', {}).get('data', {})
                scan_item_data = relationships.get('scan_item', {}).get('data', {})
                
                row = {
                    'id': issue.get('id', ''),
                    'title': attrs.get('title', ''),
                    'type': attrs.get('type', ''),
                    'status': attrs.get('status', ''),
                    'severity': attrs.get('effective_severity_level', ''),
                    'created_at': attrs.get('created_at', ''),
                    'updated_at': attrs.get('updated_at', ''),
                    'ignored': attrs.get('ignored', False),
                    'description': attrs.get('description', '')[:500] if attrs.get('description') else '',  # Truncate long descriptions
                    'organization_id': org_data.get('id', ''),
                    'scan_item_id': scan_item_data.get('id', ''),
                    'scan_item_type': scan_item_data.get('type', '')
                }
                
                writer.writerow(row)
        
        print(f"Saved {len(issues)} issues to {filename}", file=sys.stderr)
    
    def print_issue_summary(self, issues: List[Dict]):
        """Print a summary of the issues."""
        print("\n" + "="*80)
        print(f"SNYK ISSUES SUMMARY")
        print("="*80)
        print(f"Total Issues: {len(issues)}\n")
        
        # Count by status
        status_counts = {}
        severity_counts = {}
        type_counts = {}
        
        for issue in issues:
            attrs = issue.get("attributes", {})
            
            status = attrs.get("status", "unknown")
            status_counts[status] = status_counts.get(status, 0) + 1
            
            severity = attrs.get("effective_severity_level", "unknown")
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
            
            issue_type = attrs.get("type", "unknown")
            type_counts[issue_type] = type_counts.get(issue_type, 0) + 1
        
        print("By Status:")
        for status, count in sorted(status_counts.items()):
            print(f"  {status}: {count}")
        
        print("\nBy Severity:")
        severity_order = ["critical", "high", "medium", "low", "info", "unknown"]
        for severity in severity_order:
            if severity in severity_counts:
                print(f"  {severity}: {severity_counts[severity]}")
        
        print("\nBy Type:")
        for issue_type, count in sorted(type_counts.items()):
            print(f"  {issue_type}: {count}")
        
        print("="*80 + "\n")


def main():
    """Main function to demonstrate usage."""
    import os
    
    # Get credentials from environment variables or prompts
    api_token = os.getenv("SNYK_API_TOKEN")
    group_id = os.getenv("SNYK_GROUP_ID")
    
    if not api_token:
        print("Error: SNYK_API_TOKEN environment variable not set", file=sys.stderr)
        print("Usage: export SNYK_API_TOKEN='your-api-token'", file=sys.stderr)
        sys.exit(1)
    
    if not group_id:
        print("Error: SNYK_GROUP_ID environment variable not set", file=sys.stderr)
        print("Usage: export SNYK_GROUP_ID='your-group-id'", file=sys.stderr)
        sys.exit(1)
    
    # Initialize client
    client = SnykIssuesClient(api_token, group_id)
    
    # Fetch HIGH severity CODE issues only
    print(f"Fetching HIGH severity CODE issues for Group ID: {group_id}", file=sys.stderr)
    issues = client.get_all_issues(issue_type="code", severity="high")
    
    # Print summary
    client.print_issue_summary(issues)
    
    # Save to files
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Save JSON
    json_file = f"snyk_code_high_issues_{timestamp}.json"
    client.save_issues_to_file(issues, json_file)
    
    # Save CSV
    csv_file = f"snyk_code_high_issues_{timestamp}.csv"
    client.save_issues_to_csv(issues, csv_file)


if __name__ == "__main__":
    main()

