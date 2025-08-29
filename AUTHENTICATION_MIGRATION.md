# Authentication System Migration Guide

This document explains the migration from the custom session management system to a proper Flask-Login authentication system.

## Overview

The application has been upgraded from a custom session management system to use industry-standard authentication libraries:

- **Flask-Login**: For user authentication and session management
- **Flask-Session**: For secure session storage
- **Werkzeug**: For password hashing and security

## What Changed

### Before (Custom System) - **REMOVED**
- Custom `SessionManagementService` and `ConversationManager` ❌
- In-memory session storage ❌
- Simple API key authentication ❌
- No proper user registration/login ❌

### After (Flask-Login System) - **ACTIVE**
- Proper user authentication with email/password ✅
- Secure session management with Flask-Session ✅
- Database-backed user accounts ✅
- Backward compatibility with API keys ✅
- User registration and profile management ✅

## Files Removed

The following old custom authentication files have been **permanently removed**:

- `services/session_management_service.py` ❌
- `utils/conversation_manager.py` ❌

These files have been replaced by:
- `services/auth_service.py` ✅ (New Flask-Login authentication service)
- `auth.py` ✅ (Authentication routes)

## New Features

### User Registration
```bash
POST /auth/register
{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "securepassword123"
}
```

### User Login
```bash
POST /auth/login
{
    "email": "john@example.com",
    "password": "securepassword123"
}
```

### User Profile Management
```bash
GET /auth/profile          # Get user profile
PUT /auth/profile          # Update profile
POST /auth/change-password # Change password
POST /auth/logout          # Logout
```

## Migration Steps

### 1. Install New Dependencies

The following packages have been added to `requirements.txt`:
- `Flask-Login==0.6.3`
- `Flask-Session==0.5.0`

Run:
```bash
pip install -r requirements.txt
```

### 2. Run Migration Script

Execute the migration script to update your database:

```bash
python migrate_auth.py
```

This script will:
- Add new columns to the `users` table
- Migrate existing users to the new system
- Create a default admin user
- Clean up old session data

### 3. Update Environment Variables

Add these environment variables to your `.env` file:

```env
FLASK_SECRET_KEY=your-secure-secret-key-here
```

### 4. Restart Application

Restart your Flask application to use the new authentication system.

## Database Changes

The `users` table has been enhanced with new columns:

- `email` (VARCHAR(120)): User's email address (unique)
- `password_hash` (VARCHAR(255)): Hashed password
- `is_active` (BOOLEAN): Whether the account is active
- `is_verified` (BOOLEAN): Whether the email is verified
- `last_login` (TIMESTAMP): Last login timestamp
- `referral_code` (VARCHAR(10)): Unique referral code

## Authentication Methods

The new system supports two authentication methods:

### 1. Flask-Login (Recommended)
- Proper user accounts with email/password
- Secure session management
- User profile management
- Password change functionality

### 2. API Key (Backward Compatibility)
- Existing API key authentication still works
- Automatically creates temporary users for API key access
- Maintains compatibility with existing integrations

## API Changes

### Authentication Decorator
The `@require_api_key` decorator has been replaced with `@require_auth` which supports both authentication methods.

### User Information
The `get_user_from_request()` function now prioritizes Flask-Login users over API key users.

## Security Improvements

1. **Password Hashing**: All passwords are now properly hashed using Werkzeug
2. **Session Security**: Sessions are stored securely with Flask-Session
3. **Account Management**: Users can manage their own accounts
4. **Email Verification**: Framework for email verification (can be implemented)
5. **Account Deactivation**: Support for deactivating accounts

## Default Admin User

The migration script creates a default admin user:
- **Email**: admin@example.com
- **Password**: admin123

**IMPORTANT**: Change this password in production!

## Backward Compatibility

The new system maintains full backward compatibility:

- Existing API key authentication continues to work
- All existing API endpoints remain unchanged
- Session management is compatible with existing code
- No breaking changes to the public API

## Testing the New System

### 1. Register a New User
```bash
curl -X POST http://localhost:5000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "testpassword123"
  }'
```

### 2. Login
```bash
curl -X POST http://localhost:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "testpassword123"
  }'
```

### 3. Access Protected Endpoints
```bash
curl -X GET http://localhost:5000/api/credits \
  -H "Cookie: session=your-session-cookie"
```

## Troubleshooting

### Migration Issues
If the migration script fails:
1. Check database connectivity
2. Ensure you have write permissions to the database
3. Check the logs for specific error messages

### Authentication Issues
If users can't log in after migration:
1. Users migrated from the old system need to reset their passwords
2. Check that the email addresses are properly set
3. Verify that the password hash was generated correctly

### Session Issues
If sessions aren't working:
1. Check that `FLASK_SECRET_KEY` is set
2. Ensure the session directory is writable
3. Verify that cookies are enabled in the client

## Future Enhancements

The new authentication system provides a foundation for:

1. **Email Verification**: Implement email verification for new accounts
2. **Password Reset**: Add password reset functionality
3. **OAuth Integration**: Add social login options
4. **Role-Based Access**: Implement user roles and permissions
5. **Two-Factor Authentication**: Add 2FA support

## Support

If you encounter issues during migration:

1. Check the application logs for error messages
2. Verify that all dependencies are installed correctly
3. Ensure the database migration completed successfully
4. Test with the default admin user first

For additional help, refer to the Flask-Login and Flask-Session documentation.
