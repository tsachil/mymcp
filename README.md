# Flask Google OAuth Application

A modern Python web application featuring secure Google OAuth authentication, a responsive Bootstrap 5 UI, and a dedicated user dashboard.

## Features

- **Secure Authentication:** Integrated Google OAuth 2.0 login using `Authlib`.
- **Modern UI:** Responsive, "Single Page Application"-like design powered by **Bootstrap 5**.
- **User Dashboard:** Displays detailed user profile information (Name, Email, Picture, etc.) in a styled table.
- **Session Management:** Secure Flask session handling with Login/Logout functionality.
- **Optimized Routing:** dedicated Homepage, Login, Auth Callback, and Protected Hello routes.

## Project Structure

```
.
├── .env                 # Environment variables (Secrets, API Keys)
├── README.md            # Project documentation
├── requirements.txt     # Python dependencies
├── src/
│   ├── app.py           # Main application logic and routes
│   ├── templates/       # Jinja2 HTML templates
│   │   ├── base.html    # Base layout with Bootstrap CDN
│   │   ├── index.html   # Homepage with Login Card
│   │   └── hello.html   # User Dashboard with Profile Table
│   └── static/          # Static assets (CSS/JS/Images)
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
   Create a `.env` file in the root directory (or edit the existing one) and add your credentials:
   ```env
   FLASK_SECRET_KEY=your_generated_random_secret_key
   GOOGLE_CLIENT_ID=your_google_client_id
   GOOGLE_CLIENT_SECRET=your_google_client_secret
   ```

   > **How to get Google Credentials:**
   > 1. Go to the [Google Cloud Console](https://console.cloud.google.com/).
   > 2. Create a new project.
   > 3. Navigate to **APIs & Services > Credentials**.
   > 4. Create **OAuth Client ID** (Application Type: **Web application**).
   > 5. Add the following **Authorized Redirect URIs**:
   >    - `http://127.0.0.1:5001/auth`
   >    - `http://localhost:5001/auth`

## Running the Application

1. **Start the Flask Server:**
   We use port **5001** to prevent conflicts with system services (like AirPlay on macOS).
   ```bash
   python src/app.py
   ```

2. **Access the App:**
   Open your browser and visit:
   - [http://127.0.0.1:5001](http://127.0.0.1:5001)

3. **Usage:**
   - Click **"Login with Google"** on the homepage.
   - Grant permission to the app.
   - You will be redirected to the **User Dashboard** showing your profile details.
   - Click **"Logout"** to end the session and return to the homepage.

## Troubleshooting

- **Error 400: redirect_uri_mismatch:**
  Ensure you have added *both* `http://127.0.0.1:5001/auth` and `http://localhost:5001/auth` to your Google Cloud Console credentials.

- **Port already in use:**
  If port 5001 is taken, edit the `src/app.py` file to change the port number in the `app.run(port=5001)` line.