#!/usr/bin/env python3
"""
Demo: Mythos Security Scanner
-------------------------------
Demonstrates the Mythos cybersecurity module by scanning a deliberately
vulnerable C++ snippet. This is for EDUCATIONAL purposes only.

Run: python examples/security_scan_demo.py
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

VULNERABLE_CPP = """
// INTENTIONALLY VULNERABLE CODE — For educational scanning demo
#include <stdio.h>
#include <string.h>
#include <stdlib.h>

// Vulnerability 1: Stack buffer overflow
void process_input(char* input) {
    char buffer[64];
    strcpy(buffer, input);  // No bounds checking
    printf("Processing: %s\\n", buffer);
}

// Vulnerability 2: Format string vulnerability
void log_message(char* msg) {
    printf(msg);  // Unsanitized format string
}

// Vulnerability 3: Use of gets() (removed in C11 but still found in old code)
void read_line(char* buf) {
    gets(buf);  // Completely unsafe
}

// Vulnerability 4: Integer overflow
int calculate_buffer_size(int user_input) {
    return user_input * sizeof(int);  // Can overflow
}

// Vulnerability 5: Hardcoded credentials
void connect_database() {
    const char* password = "admin123";  // Hardcoded secret
    printf("Connecting with password: %s\\n", password);
}

int main(int argc, char* argv[]) {
    if (argc > 1) {
        process_input(argv[1]);  // Command-line input passed unsanitized
    }
    char buf[32];
    read_line(buf);
    return 0;
}
"""

def main():
    print("[MYTHOS SECURITY SCANNER] Analyzing vulnerable C++ demo code...\n")
    print("=" * 60)

    try:
        from adapters.anthropic_adapter import analyze_code_security
        result = analyze_code_security(VULNERABLE_CPP, "c")
        print(result)
    except ValueError as e:
        print(f"[ERROR] {e}")
        print("\nTo run this demo, set ANTHROPIC_API_KEY in your environment.")
        print("Alternatively, use --platform openai with OPENAI_API_KEY.")

        # Show what the prompt would look like
        print("\n" + "=" * 60)
        print("[DEMO MODE] Here is the prompt that would be sent:\n")
        from prompts.mythos_system import build_system_prompt
        system = build_system_prompt("claude", "cybersecurity")
        print(f"System prompt length: {len(system)} chars")
        print(f"System prompt preview:\n{system[:500]}...")


if __name__ == "__main__":
    main()
