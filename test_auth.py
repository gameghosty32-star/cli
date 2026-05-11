#!/usr/bin/env python3
"""Test script to validate authentication system"""

import sys
import os
import codecs

# Set UTF-8 encoding for stdout
sys.stdout = codecs.getwriter("utf-8")(sys.stdout.buffer, 'strict')

# Add the project directory to Python path
sys.path.insert(0, os.path.dirname(__file__))

def test_imports():
    """Test that all auth-related imports work"""
    try:
        from app import create_app
        from app.controllers.auth import auth_bp
        from app.repositories import UserRepository
        from app.services import AuthService
        from app.models import User
        print("[PASS] All imports successful")
        return True
    except Exception as e:
        print(f"[FAIL] Import error: {e}")
        return False

def test_app_creation():
    """Test that app can be created"""
    try:
        from app import create_app
        app = create_app()
        print("[PASS] App creation successful")
        return True
    except Exception as e:
        print(f"[FAIL] App creation error: {e}")
        return False

def test_routes():
    """Test that auth routes are registered"""
    try:
        from app import create_app
        app = create_app()
        with app.app_context():
            rules = [rule.rule for rule in app.url_map.iter_rules() if rule.rule.startswith('/auth')]
            expected_routes = ['/auth/login', '/auth/register', '/auth/oauth/google', '/auth/oauth/facebook']
            all_found = True
            for route in expected_routes:
                if route in rules:
                    print(f"[PASS] Route {route} registered")
                else:
                    print(f"[FAIL] Route {route} missing")
                    all_found = False
        return all_found
    except Exception as e:
        print(f"[FAIL] Route test error: {e}")
        return False

def test_templates():
    """Test that templates render"""
    try:
        from app import create_app
        app = create_app()
        with app.test_request_context():
            from flask import render_template
            # Test login template
            html = render_template('auth/login.html')
            assert '<form' in html
            assert 'cms_label' in html
            print("[PASS] Login template renders")

            # Test register template
            html = render_template('auth/register.html')
            assert '<form' in html
            assert 'confirm_password' in html
            print("[PASS] Register template renders")
        return True
    except Exception as e:
        print(f"[FAIL] Template test error: {e}")
        return False

if __name__ == '__main__':
    print("Testing Authentication System...")
    print("=" * 40)

    tests = [
        test_imports,
        test_app_creation,
        test_routes,
        test_templates
    ]

    passed = 0
    for test in tests:
        if test():
            passed += 1
        print()

    print("=" * 40)
    print(f"Tests passed: {passed}/{len(tests)}")

    if passed == len(tests):
        print("All authentication system tests passed!")
        sys.exit(0)
    else:
        print("Some tests failed")
        sys.exit(1)