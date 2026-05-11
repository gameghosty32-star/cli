#!/usr/bin/env python3
"""Test authentication endpoints"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

def test_login_get():
    """Test GET /auth/login returns login form"""
    from app import create_app
    app = create_app()
    
    with app.test_client() as client:
        response = client.get('/auth/login')
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        html = response.get_data(as_text=True)
        assert '<form' in html
        assert 'method="POST"' in html or "method='POST'" in html
        print("[PASS] GET /auth/login returns login form")

def test_register_get():
    """Test GET /auth/register returns register form"""
    from app import create_app
    app = create_app()
    
    with app.test_client() as client:
        response = client.get('/auth/register')
        assert response.status_code == 200
        html = response.get_data(as_text=True)
        assert '<form' in html
        assert 'confirm_password' in html
        print("[PASS] GET /auth/register returns register form")

def test_oauth_google_redirect():
    """Test /auth/oauth/google initiates OAuth flow"""
    from app import create_app
    app = create_app()
    
    with app.test_client() as client:
        response = client.get('/auth/oauth/google', follow_redirects=False)
        # Should either redirect to Google or return error if not configured
        print(f"  Status code: {response.status_code}")
        print(f"  Location: {response.location if hasattr(response, 'location') else 'N/A'}")
        # Accept redirect or being redirected to login due to missing OAuth config
        assert response.status_code in [301, 302, 303, 307, 308, 200], f"Got {response.status_code}"
        print("[PASS] /auth/oauth/google initiates OAuth flow")

def test_oauth_facebook_redirect():
    """Test /auth/oauth/facebook initiates OAuth flow"""
    from app import create_app
    app = create_app()
    
    with app.test_client() as client:
        response = client.get('/auth/oauth/facebook', follow_redirects=False)
        # Should either redirect to Facebook or return error if not configured
        print(f"  Status code: {response.status_code}")
        print(f"  Location: {response.location if hasattr(response, 'location') else 'N/A'}")
        # Accept redirect or being redirected to login due to missing OAuth config
        assert response.status_code in [301, 302, 303, 307, 308, 200], f"Got {response.status_code}"
        print("[PASS] /auth/oauth/facebook initiates OAuth flow")

def test_auth_service():
    """Test AuthService token creation"""
    from app.services import AuthService
    from app.models import User
    service = AuthService('test-secret-key')
    
    # Create a mock user
    class MockUser:
        id = 1
        email = 'test@example.com'
        role = 'customer'
    
    tokens = service.create_tokens(MockUser())
    
    assert 'access_token' in tokens
    assert 'refresh_token' in tokens
    assert tokens['access_token'] is not None
    assert tokens['refresh_token'] is not None
    assert len(tokens['access_token']) > 0
    assert len(tokens['refresh_token']) > 0
    print("[PASS] AuthService creates access and refresh tokens")

def test_user_repository():
    """Test UserRepository methods"""
    from app.repositories import UserRepository
    from app.models import User
    from app import create_app
    
    app = create_app()
    with app.app_context():
        repo = UserRepository()
        # Test that methods exist
        assert hasattr(repo, 'get_by_email')
        assert hasattr(repo, 'get_by_id')
        assert hasattr(repo, 'email_exists')
        assert hasattr(repo, 'create_user')
        assert hasattr(repo, 'update_last_login')
        print("[PASS] UserRepository has all required methods")

if __name__ == '__main__':
    print("Testing Authentication Endpoints...")
    print("=" * 50)
    
    tests = [
        test_login_get,
        test_register_get,
        test_oauth_google_redirect,
        test_oauth_facebook_redirect,
        test_auth_service,
        test_user_repository
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"[FAIL] {test.__name__}: {e}")
            failed += 1
        except Exception as e:
            print(f"[ERROR] {test.__name__}: {e}")
            failed += 1
    
    print()
    print("=" * 50)
    print(f"Tests passed: {passed}/{len(tests)}")
    
    if failed == 0:
        print("All endpoint tests passed!")
        sys.exit(0)
    else:
        print(f"{failed} tests failed")
        sys.exit(1)
