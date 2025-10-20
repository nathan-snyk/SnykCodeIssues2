# Snyk Issues API Script

This script retrieves all issues from a Snyk Group using the [Snyk Issues API](https://docs.snyk.io/snyk-api/reference/issues#get-groups-group_id-issues).

## Features

- ✅ Automatic pagination handling
- ✅ Retrieve all issues or filter by status, severity, and type
- ✅ Export issues to JSON and CSV files
- ✅ Display issue summaries (by status, severity, type)
- ✅ Support for fetching individual issues by ID

## Prerequisites

- Python 3.7 or higher
- A Snyk API token
- Your Snyk Group ID (UUID format)

## Installation

1. Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Configuration

Set the following environment variables:

```bash
export SNYK_API_TOKEN='your-snyk-api-token'
export SNYK_GROUP_ID='your-group-id-uuid'
```

### How to Get Your Credentials

**API Token:**
1. Log in to [Snyk](https://app.snyk.io)
2. Go to Account Settings → General → Auth Token
3. Click "Click to show" and copy your token

**Group ID:**
1. Navigate to your Group in Snyk
2. The Group ID is in the URL: `https://app.snyk.io/group/{group-id}`
3. Or use the Snyk CLI: `snyk config get group-id`

## Usage

### Basic Usage

Retrieve all issues in the group:

```bash
python get_snyk_issues.py
```

This will:
- Fetch all issues from your Snyk Group
- Display a summary by status, severity, and type
- Save results to a timestamped JSON file (e.g., `snyk_issues_20251020_123456.json`)

### Advanced Usage

You can modify the script to use custom filters. Here are some examples:

#### Get Only Open Issues

```python
client = SnykIssuesClient(api_token, group_id)
open_issues = client.get_all_issues(status="open")
```

#### Get Critical and High Severity Issues

```python
critical_issues = client.get_all_issues(severity="critical")
high_issues = client.get_all_issues(severity="high")
```

#### Get Specific Issue Types

```python
# Get code issues
code_issues = client.get_all_issues(issue_type="code")

# Get package vulnerabilities
vuln_issues = client.get_all_issues(issue_type="package_vulnerability")

# Get cloud issues
cloud_issues = client.get_all_issues(issue_type="cloud")
```

#### Get a Specific Issue by ID

```python
issue_details = client.get_issue_by_id("issue-uuid-here")
```

## API Filters

The following filters are supported:

| Filter | Parameter | Values |
|--------|-----------|--------|
| Status | `status` | `open`, `resolved` |
| Severity | `severity` | `critical`, `high`, `medium`, `low`, `info` |
| Type | `issue_type` | `package_vulnerability`, `license`, `code`, `cloud`, `configuration` |

## Output Format

### JSON Output

Issues are saved in JSON format following the Snyk API response structure:

```json
[
  {
    "id": "issue-uuid",
    "type": "issue",
    "attributes": {
      "title": "Issue title",
      "description": "Issue description",
      "status": "open",
      "effective_severity_level": "high",
      "type": "package_vulnerability",
      "created_at": "2025-10-20T07:38:24.791Z",
      ...
    },
    "relationships": {
      "organization": {...},
      "scan_item": {...}
    }
  }
]
```

### CSV Output

Issues are also saved in CSV format with the following columns:

| Column | Description |
|--------|-------------|
| `id` | Issue UUID |
| `title` | Issue title/name |
| `type` | Issue type (code, package_vulnerability, etc.) |
| `status` | Issue status (open, resolved) |
| `severity` | Effective severity level |
| `created_at` | Creation timestamp |
| `updated_at` | Last update timestamp |
| `ignored` | Whether the issue is ignored |
| `description` | Issue description (truncated to 500 chars) |
| `organization_id` | Organization UUID |
| `scan_item_id` | Scan item UUID (e.g., project ID) |
| `scan_item_type` | Scan item type (e.g., project) |

The CSV format is ideal for:
- Importing into Excel or Google Sheets
- Data analysis with pandas or R
- Creating reports and dashboards
- Sharing with stakeholders who prefer spreadsheets

### Console Summary

The script displays a summary like:

```
================================================================================
SNYK ISSUES SUMMARY
================================================================================
Total Issues: 150

By Status:
  open: 120
  resolved: 30

By Severity:
  critical: 5
  high: 25
  medium: 60
  low: 50
  info: 10

By Type:
  package_vulnerability: 100
  code: 30
  cloud: 20
================================================================================
```

## Example Output Files

The script generates both JSON and CSV files with matching timestamps:

- `snyk_code_high_issues_20251020_123456.json` - High severity code issues (JSON)
- `snyk_code_high_issues_20251020_123456.csv` - High severity code issues (CSV)

When using the example script, you'll also get:
- `critical_issues.json` / `critical_issues.csv` - Only critical issues
- `open_issues.json` / `open_issues.csv` - Only open issues
- `code_issues.json` / `code_issues.csv` - Only code issues

## API Documentation

For more information about the Snyk Issues API, see:
- [API Reference](https://docs.snyk.io/snyk-api/reference/issues)
- [API Version](https://docs.snyk.io/snyk-api/api-versioning)

## Troubleshooting

### Authentication Error (401)

- Verify your API token is correct
- Ensure the token has the required permissions: `View Issues (group.issues.read)`

### Not Found Error (404)

- Verify your Group ID is correct
- Ensure you have access to the specified Group

### Rate Limiting

The script includes automatic pagination but doesn't implement rate limiting. For very large groups, you may need to add delays between requests.

## License

This script is provided as-is for demonstration purposes.

