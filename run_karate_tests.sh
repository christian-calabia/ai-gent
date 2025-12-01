#!/bin/bash
# Karate Test Runner Script
# Runs all .feature files in test_outputs/ directory using latest Karate standalone JAR

set -e

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TEST_OUTPUTS_DIR="${SCRIPT_DIR}/test_outputs"
KARATE_VERSION="1.4.1"
KARATE_JAR="karate-${KARATE_VERSION}.jar"
KARATE_URL="https://github.com/karatelabs/karate/releases/download/v${KARATE_VERSION}/karate-${KARATE_VERSION}.jar"
REPORTS_DIR="${SCRIPT_DIR}/karate-reports"

# Load environment variables from .env file if it exists
if [ -f "${SCRIPT_DIR}/.env" ]; then
    echo -e "${BLUE}📄 Loading environment variables from .env file...${NC}"
    set -a
    source "${SCRIPT_DIR}/.env"
    set +a
fi

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}╔════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║          🥋 IKEA Checkout API - Karate Test Runner            ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Check for Java
if ! command -v java &> /dev/null; then
    echo -e "${RED}❌ Error: Java is not installed or not in PATH${NC}"
    echo "Please install Java 11+ to run Karate tests"
    exit 1
fi

JAVA_VERSION=$(java -version 2>&1 | head -n 1 | cut -d'"' -f2 | cut -d'.' -f1)
echo -e "${GREEN}✅ Java version: $(java -version 2>&1 | head -n 1)${NC}"

# Download Karate JAR if not present
if [ ! -f "${SCRIPT_DIR}/${KARATE_JAR}" ]; then
    echo -e "${YELLOW}📥 Downloading Karate ${KARATE_VERSION}...${NC}"
    curl -L -o "${SCRIPT_DIR}/${KARATE_JAR}" "${KARATE_URL}"
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✅ Downloaded ${KARATE_JAR}${NC}"
    else
        echo -e "${RED}❌ Failed to download Karate JAR${NC}"
        exit 1
    fi
else
    echo -e "${GREEN}✅ Using existing ${KARATE_JAR}${NC}"
fi

# Check for .feature files
FEATURE_COUNT=$(find "${TEST_OUTPUTS_DIR}" -name "*.feature" 2>/dev/null | wc -l | tr -d ' ')
if [ "${FEATURE_COUNT}" -eq 0 ]; then
    echo -e "${YELLOW}⚠️  No .feature files found in ${TEST_OUTPUTS_DIR}${NC}"
    exit 0
fi

echo -e "${BLUE}📁 Found ${FEATURE_COUNT} feature file(s) in test_outputs/${NC}"
echo ""

# List feature files
echo -e "${BLUE}Feature files to run:${NC}"
find "${TEST_OUTPUTS_DIR}" -name "*.feature" -exec basename {} \; | while read f; do
    echo -e "  📄 ${f}"
done
echo ""

# Create reports directory
mkdir -p "${REPORTS_DIR}"

# Parse command line arguments
FEATURE_FILE=""
TAGS=""
PARALLEL=1

while [[ $# -gt 0 ]]; do
    case $1 in
        -f|--feature)
            FEATURE_FILE="$2"
            shift 2
            ;;
        -t|--tags)
            TAGS="$2"
            shift 2
            ;;
        -p|--parallel)
            PARALLEL="$2"
            shift 2
            ;;
        -h|--help)
            echo "Usage: $0 [options]"
            echo ""
            echo "Options:"
            echo "  -f, --feature <file>   Run specific feature file (relative to test_outputs/)"
            echo "  -t, --tags <tags>      Run scenarios with specific tags (e.g., @smoke)"
            echo "  -p, --parallel <n>     Number of parallel threads (default: 1)"
            echo "  -h, --help             Show this help message"
            echo ""
            echo "Examples:"
            echo "  $0                                    # Run all feature files"
            echo "  $0 -f cart_operations.feature         # Run specific feature"
            echo "  $0 -t @smoke                          # Run scenarios tagged @smoke"
            echo "  $0 -p 5                               # Run with 5 parallel threads"
            exit 0
            ;;
        *)
            echo -e "${RED}Unknown option: $1${NC}"
            exit 1
            ;;
    esac
done

# Build Karate command
KARATE_CMD="java -jar ${SCRIPT_DIR}/${KARATE_JAR}"

# Add output directory
KARATE_CMD="${KARATE_CMD} -o ${REPORTS_DIR}"

# Add parallel threads
KARATE_CMD="${KARATE_CMD} -T ${PARALLEL}"

# Add tags if specified
if [ -n "${TAGS}" ]; then
    KARATE_CMD="${KARATE_CMD} -t ${TAGS}"
fi

# Add feature file(s)
if [ -n "${FEATURE_FILE}" ]; then
    KARATE_CMD="${KARATE_CMD} ${TEST_OUTPUTS_DIR}/${FEATURE_FILE}"
else
    KARATE_CMD="${KARATE_CMD} ${TEST_OUTPUTS_DIR}"
fi

echo -e "${BLUE}🚀 Running Karate tests...${NC}"
echo -e "${YELLOW}Command: ${KARATE_CMD}${NC}"
echo ""
echo "════════════════════════════════════════════════════════════════"

# Run Karate
START_TIME=$(date +%s)
eval ${KARATE_CMD}
EXIT_CODE=$?
END_TIME=$(date +%s)
DURATION=$((END_TIME - START_TIME))

echo ""
echo "════════════════════════════════════════════════════════════════"

if [ ${EXIT_CODE} -eq 0 ]; then
    echo -e "${GREEN}✅ All tests passed!${NC}"
else
    echo -e "${RED}❌ Some tests failed (exit code: ${EXIT_CODE})${NC}"
fi

echo -e "${BLUE}⏱️  Duration: ${DURATION} seconds${NC}"
echo -e "${BLUE}📊 Reports: ${REPORTS_DIR}${NC}"
echo ""

# Open report if on macOS
if [[ "$OSTYPE" == "darwin"* ]]; then
    REPORT_FILE="${REPORTS_DIR}/karate-reports/karate-summary.html"
    if [ -f "${REPORT_FILE}" ]; then
        echo -e "${YELLOW}📖 Opening HTML report...${NC}"
        open "file://${REPORT_FILE}"
    fi
fi

exit ${EXIT_CODE}
