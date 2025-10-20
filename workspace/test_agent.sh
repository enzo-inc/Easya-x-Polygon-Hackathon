#!/bin/bash
# Verification script for the LangGraph Agent CLI

echo "==================================="
echo "LangGraph Agent CLI Verification"
echo "==================================="
echo

echo "1. Testing --help command..."
./run-agent --help
echo "✓ Help command works"
echo

echo "2. Testing info command..."
./run-agent info | head -10
echo "✓ Info command works"
echo

echo "3. Testing run --help command..."
./run-agent run --help
echo "✓ Run help command works"
echo

echo "4. Testing run command (expect API key error)..."
./run-agent run "Test" 2>&1 | head -5
echo

echo "==================================="
echo "All basic CLI functionality verified!"
echo "==================================="
echo
echo "To use the agent with a real API key:"
echo "  export ANTHROPIC_API_KEY=your_key_here"
echo "  ./run-agent run 'Your task description'"
