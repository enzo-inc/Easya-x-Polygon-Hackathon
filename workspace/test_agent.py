#!/usr/bin/env python3
"""Simple test script for the agent."""

from gen.agent import run_agent

# Test 1: Weather query for San Francisco
print("Test 1: Getting weather for San Francisco...")
response1 = run_agent("What's the weather in San Francisco?")
print(f"Response: {response1}\n")

# Test 2: Weather query for SF (abbreviated)
print("Test 2: Getting weather for SF (abbreviated)...")
response2 = run_agent("What's the weather in SF?")
print(f"Response: {response2}\n")

# Test 3: Weather query for Seattle
print("Test 3: Getting weather for Seattle...")
response3 = run_agent("What's the weather in Seattle?")
print(f"Response: {response3}\n")

# Test 4: Non-weather query
print("Test 4: General conversation...")
response4 = run_agent("Hello! How are you?")
print(f"Response: {response4}\n")

print("All tests completed successfully!")
