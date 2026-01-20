import os
from flask import Flask, redirect, url_for, session, render_template, request
from authlib.integrations.flask_client import OAuth
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY")

# Database Configuration
# Dynamic path to work both locally and in Docker
basedir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
db_path = os.path.join(basedir, 'instance', 'users.db')
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Association Table for User <-> Application
user_application_association = db.Table('user_application_association',
    db.Column('user_id', db.String(100), db.ForeignKey('user.id'), primary_key=True),
    db.Column('application_id', db.Integer, db.ForeignKey('application.id'), primary_key=True)
)

# Application Model (The AppStore Items)
class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255))
    icon_url = db.Column(db.String(255)) # URL to image
    launch_url = db.Column(db.String(255)) # External Link
    is_active = db.Column(db.Boolean, default=True)

# User Model
class User(db.Model):
    id = db.Column(db.String(100), primary_key=True)  # Google Sub ID
    email = db.Column(db.String(120), unique=True, nullable=False)
    name = db.Column(db.String(120))
    first_name = db.Column(db.String(100))
    last_name = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    picture = db.Column(db.String(255))
    permission = db.Column(db.String(20), default='user')
    
    # Relationship to Applications
    applications = db.relationship('Application', secondary=user_application_association, backref='users')

# Create tables
with app.app_context():
    db.create_all()

oauth = OAuth(app)
google = oauth.register(
    name='google',
    client_id=os.getenv("GOOGLE_CLIENT_ID"),
    client_secret=os.getenv("GOOGLE_CLIENT_SECRET"),
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={
        'scope': 'openid email profile'
    }
)

@app.route("/")
def index():
    user_session = session.get('user')
    if user_session:
        return redirect('/hello')
    return render_template('index.html')

@app.route("/hello")
def hello():
    user_session = session.get('user')
    if not user_session:
        return redirect('/')
    
    # Fetch private data from DB
    user = User.query.get(user_session['sub'])
    return render_template('hello.html', user=user)

@app.route("/users")
def users():
    user_session = session.get('user')
    if not user_session:
        return redirect('/')
    
    current_user = User.query.get(user_session['sub'])
    if not current_user or current_user.permission != 'administrator':
        return redirect('/hello')
    
    users_list = User.query.all()
    all_apps = Application.query.all()
    # Fetch current user object to check permissions in template
    return render_template('users.html', users=users_list, current_user=current_user, apps=all_apps)

@app.route('/update_permission', methods=['POST'])
def update_permission():
    # Deprecated but kept for compatibility if needed, though users.html uses admin_update_user now
    user_session = session.get('user')
    if not user_session:
        return redirect('/')
    # ... logic ...
    return redirect('/users')

@app.route('/admin/update_user', methods=['POST'])
def admin_update_user():
    user_session = session.get('user')
    if not user_session:
        return redirect('/')
    
    requester = User.query.get(user_session['sub'])
    if not requester or requester.permission != 'administrator':
        return redirect('/hello')
    
    target_user_id = request.form.get('user_id')
    target_user = User.query.get(target_user_id)
    
    if target_user:
        target_user.first_name = request.form.get('first_name')
        target_user.last_name = request.form.get('last_name')
        target_user.phone = request.form.get('phone')
        
        # Update Permission
        new_permission = request.form.get('permission')
        if new_permission in ['user', 'administrator']:
            if target_user.id != requester.id: 
                target_user.permission = new_permission
        
        db.session.commit()
    
    return redirect('/users')

@app.route('/admin/delete_user', methods=['POST'])
def admin_delete_user():
    user_session = session.get('user')
    if not user_session:
        return redirect('/')
    
    requester = User.query.get(user_session['sub'])
    if not requester or requester.permission != 'administrator':
        return redirect('/hello')
    
    target_user_id = request.form.get('user_id')
    if target_user_id == requester.id:
        return redirect('/users') # Cannot delete self
        
    target_user = User.query.get(target_user_id)
    if target_user:
        db.session.delete(target_user)
        db.session.commit()
        
    return redirect('/users')

# --- Application Inventory Management ---

@app.route('/admin/apps')
def admin_apps():
    user_session = session.get('user')
    if not user_session:
        return redirect('/')
    
    current_user = User.query.get(user_session['sub'])
    if not current_user or current_user.permission != 'administrator':
        return redirect('/hello')
    
    apps = Application.query.all()
    return render_template('admin_apps.html', apps=apps, current_user=current_user)

@app.route('/admin/apps/new')
def admin_new_app():
    user_session = session.get('user')
    if not user_session:
        return redirect('/')
    
    current_user = User.query.get(user_session['sub'])
    if not current_user or current_user.permission != 'administrator':
        return redirect('/hello')
        
    return render_template('app_form.html', app=None, current_user=current_user)

@app.route('/admin/apps/edit/<int:app_id>')
def admin_edit_app(app_id):
    user_session = session.get('user')
    if not user_session:
        return redirect('/')
    
    current_user = User.query.get(user_session['sub'])
    if not current_user or current_user.permission != 'administrator':
        return redirect('/hello')
    
    app = Application.query.get(app_id)
    return render_template('app_form.html', app=app, current_user=current_user)

@app.route('/admin/apps/save', methods=['POST'])
def admin_save_app():
    user_session = session.get('user')
    if not user_session:
        return redirect('/')
    
    requester = User.query.get(user_session['sub'])
    if not requester or requester.permission != 'administrator':
        return redirect('/hello')
    
    app_id = request.form.get('app_id')
    name = request.form.get('name')
    description = request.form.get('description')
    icon_url = request.form.get('icon_url')
    launch_url = request.form.get('launch_url')
    
    if app_id:
        # Update
        app = Application.query.get(app_id)
        if app:
            app.name = name
            app.description = description
            app.icon_url = icon_url
            app.launch_url = launch_url
    else:
        # Create
        new_app = Application(
            name=name,
            description=description,
            icon_url=icon_url,
            launch_url=launch_url
        )
        db.session.add(new_app)
        
    db.session.commit()
    return redirect('/admin/apps')

@app.route('/admin/apps/delete', methods=['POST'])
def admin_delete_app():
    user_session = session.get('user')
    if not user_session:
        return redirect('/')
    
    requester = User.query.get(user_session['sub'])
    if not requester or requester.permission != 'administrator':
        return redirect('/hello')
    
    app_id = request.form.get('app_id')
    app = Application.query.get(app_id)
    if app:
        db.session.delete(app)
        db.session.commit()
        
    return redirect('/admin/apps')

@app.route('/admin/user/<user_id>/entitlements', methods=['GET', 'POST'])
def admin_user_entitlements(user_id):
    user_session = session.get('user')
    if not user_session:
        return redirect('/')
    
    current_user = User.query.get(user_session['sub'])
    if not current_user or current_user.permission != 'administrator':
        return redirect('/hello')
    
    target_user = User.query.get(user_id)
    if not target_user:
        return redirect('/users')
        
    if request.method == 'POST':
        selected_app_ids = request.form.getlist('app_ids')
        if selected_app_ids:
            app_ids = [int(aid) for aid in selected_app_ids]
            target_user.applications = Application.query.filter(Application.id.in_(app_ids)).all()
        else:
            target_user.applications = []
        db.session.commit()
        return redirect('/users')
    
    all_apps = Application.query.all()
    return render_template('user_entitlements.html', target_user=target_user, apps=all_apps, current_user=current_user)

@app.route('/update_profile', methods=['POST'])
def update_profile():
    user_session = session.get('user')
    if not user_session:
        return redirect('/')
    
    user = User.query.get(user_session['sub'])
    if user:
        user.first_name = request.form.get('first_name')
        user.last_name = request.form.get('last_name')
        user.phone = request.form.get('phone')
        db.session.commit()
    
    return redirect('/hello')

@app.route('/login')
def login():
    redirect_uri = url_for('auth', _external=True)
    resp = google.authorize_redirect(redirect_uri)
    resp.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    return resp

@app.route('/auth')
def auth():
    token = google.authorize_access_token()
    user_info = token.get('userinfo')
    if user_info:
        session['user'] = user_info
        
        # Sync with database
        user = User.query.get(user_info['sub'])
        if not user:
            user = User(
                id=user_info['sub'],
                email=user_info['email'],
                name=user_info['name'],
                picture=user_info.get('picture'),
                permission='user'
            )
            db.session.add(user)
        else:
            # Update basic info if changed
            user.name = user_info['name']
            user.picture = user_info.get('picture')
        
        db.session.commit()
        return redirect('/hello')
    return redirect('/')

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)