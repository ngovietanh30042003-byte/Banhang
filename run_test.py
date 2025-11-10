#!/usr/bin/env python3
"""
Script để chạy pytest với các ontions khác nhau
"""

import argparse
import subprocess
import sys


def run_command(cmd):
    """Chạy một lệnh hệ thống và in kết quả."""
    print(f"Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=False, text=True)
    print("=" * 50)
    if result.returncode == 0:
        print("Tests passed successfully.")
    else:
        print("Some tests failed.")
    return result.returncode


def main():
    parser = argparse.ArgumentParser(description="Run pytest with various options.")
    parser.add_argument("--all", action="store_true", help="Run all tests.")
    parser.add_argument("--auth", action="store_true", help="Run auth tests only.")
    parser.add_argument("--user", action="store_true", help="Run user tests only.")
    parser.add_argument(
        "--products", action="store_true", help="Run product tests only."
    )
    parser.add_argument(
        "--security", action="store_true", help="Run security tests only."
    )
    parser.add_argument(
        "--integration", action="store_true", help="Run integration tests only"
    )
    parser.add_argument(
        "--coverage", action="store_true", help="Run with coverage report"
    )
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    parser.add_argument(
        "--fast", action="store_true", help="Run fast tests only (skip slow)"
    )

    args = parser.parse_args()

    # Base command
    cmd = ["python", "-m", "pytest"]

    # Add verbose if requested
    if args.verbose:
        cmd.extend(["-v", "-s"])

    # Add coverage if requested
    if args.coverage:
        cmd.extend(["--cov=app", "--cov-report=html", "--cov-report=term"])

    # Skip slow tests if fast is requested
    if args.fast:
        cmd.extend(["-m", "not slow"])

    # Determine which tests to run
    if args.auth:
        cmd.append("tests/test_auth.py")
    elif args.users:
        cmd.append("tests/test_users.py")
    elif args.products:
        cmd.append("tests/test_products.py")
    elif args.security:
        cmd.append("tests/test_security.py")
    elif args.integration:
        cmd.append("tests/test_integration.py")
    elif args.all or not any(
        [args.auth, args.users, args.products, args.security, args.integration]
    ):
        cmd.append("tests/")

    return run_command(cmd)


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
