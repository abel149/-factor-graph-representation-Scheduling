"""
Quick test runner for CSP solvers
"""

import unittest
import sys
from test_csp_solvers import TestCSPSolvers, TestFactorGraph


def run_tests():
    """Run all unit tests"""
    print("Running CSP Solver Unit Tests...")
    print("=" * 50)
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test cases
    suite.addTest(loader.loadTestsFromTestCase(TestCSPSolvers))
    suite.addTest(loader.loadTestsFromTestCase(TestFactorGraph))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "=" * 50)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    
    if result.wasSuccessful():
        print("[OK] All tests passed!")
        return 0
    else:
        print("[FAIL] Some tests failed!")
        return 1


if __name__ == '__main__':
    sys.exit(run_tests())
