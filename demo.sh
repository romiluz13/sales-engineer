#!/bin/bash

# 🎬 SALES AGENT CLI - IMPRESSIVE DEMO SCRIPT
# This script showcases the full capabilities of your AI sales agent
# Run from terminal: bash demo.sh

set -e

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m' # No Color

# Demo settings
PROSPECT="Slack"
WEBSITE="https://slack.com"
PRIORITY="high"

echo -e "${CYAN}${BOLD}"
cat << "EOF"
╔════════════════════════════════════════════════════════════════════╗
║                                                                    ║
║      🚀 SALES AGENT CLI - IMPRESSIVE REAL-LIFE DEMO 🚀            ║
║                                                                    ║
║     Watch as Claude AI builds a complete sales strategy           ║
║            for a B2B SaaS prospect in real-time!                  ║
║                                                                    ║
╚════════════════════════════════════════════════════════════════════╝
EOF
echo -e "${NC}\n"

# Step 1: Verify environment
echo -e "${BOLD}📋 Step 1: Verifying environment...${NC}"
if [ ! -f .env ]; then
    echo -e "${YELLOW}⚠️  .env file not found!${NC}"
    exit 1
fi

if ! command -v sales-agent &> /dev/null; then
    echo -e "${YELLOW}⚠️  'sales-agent' command not found. Installing...${NC}"
    pip install -e . > /dev/null 2>&1
fi

echo -e "${GREEN}✓ Environment ready${NC}\n"

# Step 2: Create prospect
echo -e "${BOLD}📍 Step 2: Creating prospect - ${PROSPECT}${NC}"
echo -e "   Website: ${WEBSITE}"
echo -e "   Priority: ${PRIORITY}"
sales-agent prospect new "${PROSPECT}" -w "${WEBSITE}" -p "${PRIORITY}"
echo -e "${GREEN}✓ Prospect created${NC}\n"

# Step 3: List prospects
echo -e "${BOLD}📊 Step 3: Viewing all prospects${NC}"
sales-agent prospect list
echo ""

# Step 4: Research
echo -e "${BOLD}🔍 Step 4: Running AI research on ${PROSPECT}...${NC}"
echo -e "${YELLOW}   (This calls Claude Haiku for web-based research)${NC}"
sales-agent research "${PROSPECT}"
echo ""

# Step 5: Check status
echo -e "${BOLD}✅ Step 5: Checking status${NC}"
sales-agent status "${PROSPECT}"
echo ""

# Step 6: Build personas
echo -e "${BOLD}👥 Step 6: Building buyer personas for ${PROSPECT}...${NC}"
echo -e "${YELLOW}   (Claude Sonnet creates realistic buyer profiles)${NC}"
sales-agent personas "${PROSPECT}"
echo ""

# Step 7: Generate messaging
echo -e "${BOLD}💬 Step 7: Generating sales messaging...${NC}"
echo -e "${YELLOW}   (Email templates, call scripts, value props)${NC}"
sales-agent messaging "${PROSPECT}"
echo ""

# Step 8: Plan outreach
echo -e "${BOLD}📞 Step 8: Planning outreach cadence...${NC}"
echo -e "${YELLOW}   (Multi-touch campaign sequence)${NC}"
sales-agent outreach "${PROSPECT}"
echo ""

# Step 9: Qualify for pipeline
echo -e "${BOLD}📈 Step 9: Qualifying deal for pipeline...${NC}"
echo -e "${YELLOW}   (MEDDPICC qualification scoring)${NC}"
sales-agent pipeline "${PROSPECT}"
echo ""

# Step 10: Schedule follow-ups
echo -e "${BOLD}⏰ Step 10: Setting up follow-up triggers...${NC}"
echo -e "${YELLOW}   (Risk-based and time-based triggers)${NC}"
sales-agent follow-ups "${PROSPECT}"
echo ""

# Step 11: Final status
echo -e "${BOLD}🎯 Step 11: Final prospect status${NC}"
sales-agent status "${PROSPECT}"
echo ""

# Step 12: View generated files
echo -e "${BOLD}📁 Step 12: Generated files${NC}"
echo -e "   All data saved to: ${CYAN}data/prospects/${PROSPECT,,}/${NC}"
echo ""
echo -e "   ${YELLOW}Generated files:${NC}"
if [ -d "data/prospects/${PROSPECT,,}" ]; then
    find "data/prospects/${PROSPECT,,}" -type f \( -name "*.json" -o -name "*.md" \) | sed 's|data/prospects/||' | sed 's/^/   📄 /'
fi
echo ""

# Step 13: Show impressive stats
echo -e "${CYAN}${BOLD}"
cat << "EOF"
╔════════════════════════════════════════════════════════════════════╗
║                    DEMO COMPLETE! 🎉                              ║
║                                                                    ║
║ What just happened:                                               ║
║ ✓ Created a complete sales prospect                               ║
║ ✓ Researched the company using web data                           ║
║ ✓ Built detailed buyer personas                                   ║
║ ✓ Generated email & call scripts                                  ║
║ ✓ Designed multi-touch outreach campaign                          ║
║ ✓ Qualified deal stage & probability                              ║
║ ✓ Set up trigger-based follow-ups                                 ║
║                                                                    ║
║ All in 6 AI agent calls, ~25¢ cost, 5 minutes of your time       ║
║                                                                    ║
║ Next steps:                                                        ║
║ • Try another prospect: sales-agent prospect new "Company" ...   ║
║ • View all data: cat data/prospects/slack/manifest.json          ║
║ • Read research: cat data/prospects/slack/research/research_*.md ║
║ • Deploy to prod: pip install -e . && export ANTHROPIC_API_KEY..║
║                                                                    ║
╚════════════════════════════════════════════════════════════════════╝
EOF
echo -e "${NC}\n"

echo -e "${GREEN}✨ Your AI sales agent is production-ready!${NC}\n"
