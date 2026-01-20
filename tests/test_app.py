import pytest
from app import User, Application, db

def login_as(client, user_id, email, name, permission='user'):
    """Helper to simulate a logged-in session."""
    with client.session_transaction() as sess:
        sess['user'] = {
            'sub': user_id,
            'email': email,
            'name': name,
            # 'permission' is not stored in session, it's fetched from DB
        }

def test_index_redirect(client):
    """Test that the index page loads."""
    response = client.get('/')
    assert response.status_code == 200
    assert b"Login with Google" in response.data

def test_unauthorized_access(client):
    """Test that protected routes redirect unauthenticated users."""
    assert client.get('/hello').status_code == 302
    assert client.get('/users').status_code == 302

def test_dashboard_access(client, init_database):
    """Test that a logged-in user can see the dashboard."""
    login_as(client, 'user_1', 'user@test.com', 'Regular User')
    response = client.get('/hello')
    assert response.status_code == 200
    assert b"Welcome back" in response.data
    assert b"Regular User" in response.data

def test_update_profile(client, init_database):
    """Test updating user profile details."""
    login_as(client, 'user_1', 'user@test.com', 'Regular User')
    
    response = client.post('/update_profile', data={
        'first_name': 'John',
        'last_name': 'Doe',
        'phone': '1234567890'
    }, follow_redirects=True)
    
    assert response.status_code == 200
    assert b"John" in response.data
    assert b"Doe" in response.data
    assert b"1234567890" in response.data

def test_admin_update_permission(client, init_database):
    """Test that an admin can update another user's permission."""
    login_as(client, 'admin_1', 'admin@test.com', 'Admin User')
    
    response = client.post('/admin/update_user', data={
        'user_id': 'user_1',
        'permission': 'administrator'
    }, follow_redirects=True)
    
    assert response.status_code == 200
    
    with client.application.app_context():
        user = User.query.get('user_1')
        assert user.permission == 'administrator'

def test_regular_user_cannot_update_permission(client, init_database):
    """Test that a regular user CANNOT update permissions."""
    login_as(client, 'user_1', 'user@test.com', 'Regular User')
    
    response = client.post('/admin/update_user', data={
        'user_id': 'admin_1',
        'permission': 'user'
    }, follow_redirects=True)
    
    # Should be redirected to /hello (unauthorized access)
    assert response.status_code == 200
    assert b"App Store" in response.data 
    
    with client.application.app_context():
        admin = User.query.get('admin_1')
        assert admin.permission == 'administrator'

def test_users_list_access_denied_for_regular(client, init_database):
    """Test that regular users CANNOT see the user list."""
    login_as(client, 'user_1', 'user@test.com', 'Regular User')
    response = client.get('/users')
    assert response.status_code == 302
    assert response.location.endswith('/hello')

def test_users_list_access_allowed_for_admin(client, init_database):
    """Test that admins CAN see the user list."""
    login_as(client, 'admin_1', 'admin@test.com', 'Admin User')
    response = client.get('/users')
    assert response.status_code == 200
    assert b"User Management" in response.data

def test_admin_delete_user(client, init_database):
    """Test that an admin can delete a user."""
    login_as(client, 'admin_1', 'admin@test.com', 'Admin User')
    
    response = client.post('/admin/delete_user', data={
        'user_id': 'user_1'
    }, follow_redirects=True)
    
    assert response.status_code == 200
    
    with client.application.app_context():
        user = User.query.get('user_1')
        assert user is None

def test_admin_cannot_delete_self(client, init_database):
    """Test that an admin cannot delete themselves."""
    login_as(client, 'admin_1', 'admin@test.com', 'Admin User')
    
    response = client.post('/admin/delete_user', data={
        'user_id': 'admin_1'
    }, follow_redirects=True)
    
    assert response.status_code == 200
    
    with client.application.app_context():
        admin = User.query.get('admin_1')
        assert admin is not None

def test_admin_assign_app_to_user(client, init_database):
    """Test that an admin can assign an application to a user."""
    login_as(client, 'admin_1', 'admin@test.com', 'Admin User')
    
    # Find the Test App ID
    with client.application.app_context():
        app = Application.query.filter_by(name='Test App').first()
        app_id = app.id
        
    # Use the new dedicated entitlements route
    response = client.post('/admin/user/user_1/entitlements', data={
        'app_ids': [app_id]
    }, follow_redirects=True)
    
    assert response.status_code == 200
    
    # Verify in DB
    with client.application.app_context():
        user = User.query.get('user_1')
        assert len(user.applications) == 1
        assert user.applications[0].name == 'Test App'

    # Verify User sees it on Dashboard
    # Logout and Login as User 1
    login_as(client, 'user_1', 'user@test.com', 'Regular User')
    response = client.get('/hello')
    assert b"Test App" in response.data

def test_admin_edit_app(client, init_database):
    """Test that an admin can edit an application's details."""
    login_as(client, 'admin_1', 'admin@test.com', 'Admin User')
    
    # Find the Test App ID
    with client.application.app_context():
        app = Application.query.filter_by(name='Test App').first()
        app_id = app.id
        
    response = client.post('/admin/apps/save', data={
        'app_id': app_id,
        'name': 'Updated App Name',
        'description': 'Updated Description',
        'icon_url': '#',
        'launch_url': '#'
    }, follow_redirects=True)
    
    assert response.status_code == 200
    
    # Verify in DB
    with client.application.app_context():
        updated_app = Application.query.get(app_id)
        assert updated_app.name == 'Updated App Name'
        assert updated_app.description == 'Updated Description'
