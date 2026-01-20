# Flask Google OAuth Application

A modern Python web application featuring secure Google OAuth authentication, a responsive Bootstrap 5 UI, role-based access control, and an administrative user management system.

## Features

- **Secure Authentication:** Integrated Google OAuth 2.0 login using `Authlib`.
- **Role-Based Access Control (RBAC):** Distinction between `user` and `administrator` roles.
- **User Dashboard:** Protected profile view where users can update their personal details (First Name, Last Name, Phone).
- **Admin Management:** Dedicated "All Users" interface for administrators to:
  - View all registered users.
  - Edit any user's details and permission levels.
  - Delete user accounts (with self-deletion protection).
- **Application Management:**
  - **Inventory:** Dedicated page for Administrators to Create, Edit, and Delete applications from the global catalog.
  - **Entitlements:** Granular interface to assign or revoke application access for individual users.
- **Modern UI:** Responsive design powered by **Bootstrap 5**.
- **Automated Quality:** Comprehensive regression test suite using `pytest`.

## Technical Stack

- **Backend:** Python 3.9+ with **Flask 3.1**
- **Authentication:** **Authlib** (Google OAuth 2.0 / OpenID Connect)
- **Database:** **SQLite** with **Flask-SQLAlchemy** ORM
- **Frontend:** **Jinja2** templates, **Bootstrap 5.3** (CSS/JS), and **Material Design** principles
- **Testing:** **Pytest** for regression and unit testing
- **DevOps:** **Docker**, **Docker Compose**, and **Python venv**

## Project Structure

```
.
├── .env                 # Environment variables (Secrets, API Keys)
├── README.md            # Project documentation
├── requirements.txt     # Python dependencies
├── src/
│   ├── app.py           # Main application logic and routes
│   ├── templates/       # Jinja2 HTML templates
│   │   ├── base.html    # Base layout
│   │   ├── index.html   # Login page
│   │   ├── hello.html   # User Dashboard
│   │   └── users.html   # Admin User Management
│   └── static/          # Static assets
├── tests/               # Regression test suite
│   ├── conftest.py      # Test configuration and fixtures
│   └── test_app.py      # Automated test cases
├── instance/            # SQLite database storage
└── venv/                # Python Virtual Environment
```

## Prerequisites

- Python 3.8+
- A Google Cloud Platform project with OAuth 2.0 Credentials.

## Setup & Installation

1. **Clone the repository** (if applicable) or navigate to the project folder.

2. **Create a Virtual Environment:**
   ```bash
   python3 -m venv venv
   ```

3. **Activate the Virtual Environment:**
   ```bash
   source venv/bin/activate  # On macOS/Linux
   # venv\Scripts\activate   # On Windows
   ```

4. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Configure Environment Variables:**
   Create a `.env` file in the root directory and add your credentials:
   ```env
   FLASK_SECRET_KEY=your_generated_random_secret_key
   GOOGLE_CLIENT_ID=your_google_client_id
   GOOGLE_CLIENT_SECRET=your_google_client_secret
   ```

## Running the Application

1. **Start the Flask Server:**
   ```bash
   python3 src/app.py
   ```

2. **Access the App:**
   Visit [http://127.0.0.1:5001](http://127.0.0.1:5001).

## Testing

The project includes a regression test suite to ensure stability.

1. **Run All Tests:**
   ```bash
   venv/bin/python -m pytest -v
   ```
   *Note: Tests run against the local database but use a safe teardown strategy that only removes test-generated records.*

## Containerization

### Docker
```bash
docker build -t flask-google-oauth .
docker run -d -p 5001:5001 --env-file .env --name my-mcp-app flask-google-oauth
```

### Docker Compose (Recommended)
```bash
docker-compose up -d
```
The application is accessible at [http://127.0.0.1:5001](http://127.0.0.1:5001).

## Troubleshooting

- **Admin Access:** To grant administrator rights to a user manually, you can run an SQL update on the `instance/users.db` file:
  `UPDATE user SET permission = 'administrator' WHERE email = 'your-email@gmail.com';`
- **Port Conflicts:** The app uses port 5001 by default to avoid macOS AirPlay conflicts.
