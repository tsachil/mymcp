import pytest
import sys
import os

# Ensure we can import from src
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from app import app, db, User, Application

@pytest.fixture
def client():
    # Configure app for testing
    app.config['TESTING'] = True
    app.config['SECRET_KEY'] = 'test_secret'
    # Use the real database (configured in app.py), no override
    
    # Create a test client
    with app.test_client() as client:
        with app.app_context():
            # db.create_all() is called on import in app.py
            yield client
            # Do NOT drop_all(), as we are using the real database
            db.session.remove()

@pytest.fixture
def init_database(client):
    """Create a default user and an admin user for testing, and clean them up after."""
    with app.app_context():
        # Clean up any potential leftovers from previous failed runs
        User.query.filter(User.id.in_(['user_1', 'admin_1'])).delete(synchronize_session=False)
        Application.query.filter_by(name='Test App').delete(synchronize_session=False)
        db.session.commit()

        # Regular user
        user = User(
            id='user_1',
            email='user@test.com',
            name='Regular User',
            permission='user'
        )
        
        # Admin user
        admin = User(
            id='admin_1',
            email='admin@test.com',
            name='Admin User',
            permission='administrator'
        )
        
        # Test App
        test_app = Application(
            name='Test App', 
            description='A test app',
            icon_url='#',
            launch_url='#'
        )
        
        db.session.add(user)
        db.session.add(admin)
        db.session.add(test_app)
        db.session.commit()
        
    yield client
    
    # Teardown: Remove the specific test users and app
    with app.app_context():
        User.query.filter(User.id.in_(['user_1', 'admin_1'])).delete(synchronize_session=False)
        Application.query.filter_by(name='Test App').delete(synchronize_session=False)
        db.session.commit()
