import sys
import pytest

def run_tests():
    """Run all tests with coverage."""
    args = [
        'tests/',
        '-v',  # Verbose output
        '--cov=.',  # Coverage for current directory
        '--cov-report=html',  # HTML coverage report
        '--cov-report=term-missing',  # Terminal report with missing lines
        '-x',  # Stop on first failure
        '--tb=short'  # Short traceback format
    ]
    
    # Run pytest
    exit_code = pytest.main(args)
    
    if exit_code == 0:
        print("\n✅ All tests passed!")
        print("📊 Coverage report generated in htmlcov/index.html")
    else:
        print("\n❌ Tests failed!")
    
    return exit_code

if __name__ == "__main__":
    sys.exit(run_tests())