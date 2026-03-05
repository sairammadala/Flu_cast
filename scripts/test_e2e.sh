#!/bin/bash

# End-to-end test script for FluCast production deployment

echo "🧪 FluCast End-to-End Test Suite"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

TESTS_PASSED=0
TESTS_FAILED=0

# Test function
test_endpoint() {
    local name="$1"
    local cmd="$2"
    local expected="$3"
    
    echo -n "Testing $name... "
    result=$(eval "$cmd" 2>&1)
    
    if echo "$result" | grep -q "$expected"; then
        echo "✅ PASS"
        TESTS_PASSED=$((TESTS_PASSED + 1))
    else
        echo "❌ FAIL"
        echo "   Expected: $expected"
        echo "   Got: $result"
        TESTS_FAILED=$((TESTS_FAILED + 1))
    fi
}

echo "🔍 Backend API Tests"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

test_endpoint "Health Check" \
    "curl -s http://localhost:8000/api/health" \
    '"ok":true'

test_endpoint "Metadata Endpoint" \
    "curl -s http://localhost:8000/api/metadata" \
    '"supported_states":51'

test_endpoint "Single State Forecast (MD)" \
    "curl -s -X POST http://localhost:8000/api/forecast -H 'Content-Type: application/json' -d '{\"state\":\"MD\"}'" \
    '"resolved_location"'

test_endpoint "Batch Forecast (All States)" \
    "curl -s -X POST http://localhost:8000/api/batch_forecast -H 'Content-Type: application/json' -d '{}' | jq 'length'" \
    '51'

test_endpoint "Hospitals API (Baltimore)" \
    "curl -s 'http://localhost:8000/api/hospitals?lat=39.2904&lon=-76.6122'" \
    '"count":20'

test_endpoint "AI Guidance Endpoint" \
    "curl -s -X POST http://localhost:8000/api/ai/guidance -H 'Content-Type: application/json' -d '{\"risk\":\"Medium\",\"wili_pred\":3.5,\"location\":{\"city\":\"Baltimore\",\"state_abbr\":\"MD\"}}'" \
    '"guidance"'

echo ""
echo "🎨 Frontend Tests"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

test_endpoint "Frontend Loading" \
    "curl -s http://localhost:3000 | head -10" \
    'FluCast'

test_endpoint "Frontend Has Map" \
    "curl -s http://localhost:3000 | grep -o 'US Flu Risk Forecasting'" \
    'US Flu Risk Forecasting'

echo ""
echo "📊 Data Integrity Tests"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

test_endpoint "Forecasts Have WILI Values" \
    "curl -s -X POST http://localhost:8000/api/forecast -H 'Content-Type: application/json' -d '{\"state\":\"MD\"}' | jq '.wili_pred'" \
    '[0-9]'

test_endpoint "Forecasts Have Coordinates" \
    "curl -s -X POST http://localhost:8000/api/forecast -H 'Content-Type: application/json' -d '{\"state\":\"MD\"}' | jq '.resolved_location.lat'" \
    '39'

test_endpoint "All States in Batch Forecast" \
    "curl -s -X POST http://localhost:8000/api/batch_forecast -H 'Content-Type: application/json' -d '{}' | jq 'length'" \
    '51'

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📈 Test Results"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ Passed: $TESTS_PASSED"
echo "❌ Failed: $TESTS_FAILED"
echo ""

if [ $TESTS_FAILED -eq 0 ]; then
    echo "🎉 ALL TESTS PASSED! Production ready!"
    exit 0
else
    echo "⚠️  Some tests failed. Please review."
    exit 1
fi
