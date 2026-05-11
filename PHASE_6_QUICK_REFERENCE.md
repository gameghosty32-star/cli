# Phase 6 Quick Reference

## Key Files Location

### Authentication Routes
- **File**: `app/controllers/auth.py`
- **Endpoints**: 
  - `GET/POST /auth/login` - User login
  - `GET/POST /auth/register` - User registration
  - `GET /auth/oauth/google` - Google OAuth initiation
  - `GET /auth/oauth/google/callback` - Google callback
  - `GET /auth/oauth/facebook` - Facebook OAuth initiation
  - `GET /auth/oauth/facebook/callback` - Facebook callback
  - `POST /auth/refresh` - Token refresh
  - `POST /auth/logout` - Logout

### Data Models
- **User Model**: `app/models/user.py`
  - Methods: `set_password()`, `check_password()`
  - Fields: id, email, password_hash, role, is_verified, created_at
  - Relationships: products, cart_items, orders, cms_updates

### Repositories
- **User Repository**: `app/repositories/user_repository.py`
  - Methods: get_by_email, get_by_id, email_exists, create_user, update_last_login

### Services
- **Auth Service**: `app/services/auth_service.py`
  - Methods: `create_tokens()`, `verify_token()`
  - Handles JWT creation and validation

### Templates
- **Login**: `app/views/auth/login.html`
- **Register**: `app/views/auth/register.html`

## Configuration

### Required Environment Variables (.env)
```
GOOGLE_CLIENT_ID=xxxxx
GOOGLE_CLIENT_SECRET=xxxxx
FACEBOOK_CLIENT_ID=xxxxx
FACEBOOK_CLIENT_SECRET=xxxxx
JWT_SECRET_KEY=xxxxx  # Use: secrets.token_urlsafe(32)
```

### JWT Settings (app/config.py)
- Access Token: 15 minutes
- Refresh Token: 7 days
- Algorithm: HS256
- Storage: httpOnly cookies

## Testing

### Run Tests
```bash
cd d:\Projects\cli

# System tests
python test_auth.py

# Endpoint tests
python test_endpoints.py

# Validation tests
python test_phase6_validation.py

# Final comprehensive test
python test_final_phase6.py
```

## OAuth Flow

### Google OAuth
1. User clicks "Sign in with Google"
2. Redirects to `https://accounts.google.com/o/oauth2/auth?...`
3. User authorizes
4. Google redirects to `/auth/oauth/google/callback?code=...&state=...`
5. Backend exchanges code for token
6. Backend fetches user info
7. Backend creates/updates user
8. Backend sets JWT cookies
9. User redirected to home

### Facebook OAuth
Same flow as Google with Facebook endpoints

## Security Notes

- Passwords: PBKDF2-SHA256 hashing with salt
- Tokens: JWT with HS256 algorithm
- Cookies: httpOnly flag prevents JavaScript access
- CSRF: State token on OAuth, WTF-CSRF on forms
- Sessions: Flask sessions for OAuth state

## Common Issues

### JWT Key Too Short
**Warning**: "HMAC key is 11 bytes long, below minimum 32 bytes"
**Solution**: In production, set `JWT_SECRET_KEY` to longer value via `secrets.token_urlsafe(32)`

### OAuth Not Redirecting
**Cause**: Missing CLIENT_ID/CLIENT_SECRET environment variables
**Solution**: Set OAuth credentials in .env file or environment

### Templates Not Rendering
**Cause**: Flask template folder misconfigured
**Solution**: Verified folder is `views/` not `views/templates/`

### CMS Labels Not Found
**Cause**: CMS database not initialized
**Solution**: Implemented fallback that returns titleized key names

## Integration Points

### Login Flow
1. User submits form to `POST /auth/login`
2. Controller calls `UserRepository.get_first_by_filter(email=email)`
3. Validates password with `user.check_password()`
4. Calls `AuthService.create_tokens(user)`
5. Sets cookies with `set_access_cookies()` and `set_refresh_cookies()`
6. Redirects to home

### OAuth Flow
1. User clicks OAuth button
2. Controller generates state token: `session['oauth_state'] = secrets.token_urlsafe(32)`
3. Redirects to provider authorization URL
4. Provider redirects to `/auth/oauth/google/callback`
5. Controller validates state: `state == session.get('oauth_state')`
6. Exchanges code for token via provider API
7. Fetches user info from provider
8. Creates/updates user in database
9. Sets JWT cookies
10. Redirects to home

## Next Phase Preparation

Phase 7 (Product Management) will use:
- UserRepository pattern established here
- AuthService token validation
- Login/logout flows
- CSRF protection on forms
- Template inheritance from auth templates

All infrastructure is ready for product CRUD operations.

---
**Status**: Production Ready  
**Last Updated**: May 11, 2026  
**Version**: 1.0
