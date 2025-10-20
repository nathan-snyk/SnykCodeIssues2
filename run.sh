#!/bin/bash

# Script to run the Snyk Issues API client
# Usage: ./run.sh

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}Snyk Issues API Client${NC}"
echo "================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: Python 3 is not installed${NC}"
    exit 1
fi

# Check environment variables
if [ -z "$SNYK_API_TOKEN" ]; then
    echo -e "${RED}Error: SNYK_API_TOKEN environment variable is not set${NC}"
    echo ""
    echo "Please set your Snyk API token:"
    echo "  export SNYK_API_TOKEN='your-api-token'"
    echo ""
    echo "Get your token from: https://app.snyk.io/account"
    exit 1
fi

if [ -z "$SNYK_GROUP_ID" ]; then
    echo -e "${RED}Error: SNYK_GROUP_ID environment variable is not set${NC}"
    echo ""
    echo "Please set your Snyk Group ID:"
    echo "  export SNYK_GROUP_ID='your-group-id'"
    echo ""
    echo "Find your Group ID in the Snyk URL or use: snyk config get group-id"
    exit 1
fi

# Check if virtual environment exists, create if not
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Creating virtual environment...${NC}"
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install requirements
echo -e "${YELLOW}Installing dependencies...${NC}"
pip install -q -r requirements.txt

# Run the script
echo -e "${GREEN}Fetching Snyk issues...${NC}"
echo ""
python3 get_snyk_issues.py

echo ""
echo -e "${GREEN}Done!${NC}"

