# Google OAuth authentication blueprint for YouTube Clone
import json
import os
import secrets
import requests
from flask import Blueprint, redirect, request, url_for, session
from flask_login import login_required, login_user, logout_user
from oauthlib.oauth2 import WebApplicationClient

# Import after app initialization to avoid circular imports
def create_google_auth_blueprint(db, User):
    GOOGLE_CLIENT_ID = os.environ["GOOGLE_OAUTH_CLIENT_ID"]
    GOOGLE_CLIENT_SECRET = os.environ["GOOGLE_OAUTH_CLIENT_SECRET"]
    GOOGLE_DISCOVERY_URL = "https://accounts.google.com/.well-known/openid-configuration"

    # Make sure to use this redirect URL. It has to match the one in the whitelist
    DEV_REDIRECT_URL = f'https://{os.environ.get("REPLIT_DEV_DOMAIN", "localhost")}/google_login/callback'

    # ALWAYS display setup instructions to the user:
    print(f"""To make Google authentication work:
1. Go to https://console.cloud.google.com/apis/credentials
2. Create a new OAuth 2.0 Client ID
3. Add {DEV_REDIRECT_URL} to Authorized redirect URIs

For detailed instructions, see:
https://docs.replit.com/additional-resources/google-auth-in-flask#set-up-your-oauth-app--client
""")

    client = WebApplicationClient(GOOGLE_CLIENT_ID)
    
    google_auth = Blueprint("google_auth", __name__)

    @google_auth.route("/google_login")
    def login():
        # Generate and store state for CSRF protection
        state = secrets.token_urlsafe(32)
        session['oauth_state'] = state
        
        google_provider_cfg = requests.get(GOOGLE_DISCOVERY_URL).json()
        authorization_endpoint = google_provider_cfg["authorization_endpoint"]

        # Use proper Flask URL generation with HTTPS
        redirect_uri = url_for('google_auth.callback', _external=True, _scheme='https')
        
        request_uri = client.prepare_request_uri(
            authorization_endpoint,
            redirect_uri=redirect_uri,
            scope=["openid", "email", "profile"],
            state=state,
        )
        return redirect(request_uri)

    @google_auth.route("/google_login/callback")
    def callback():
        # Validate state parameter for CSRF protection
        received_state = request.args.get("state")
        stored_state = session.pop('oauth_state', None)
        
        if not received_state or received_state != stored_state:
            return "Invalid state parameter. Possible CSRF attack.", 400
            
        code = request.args.get("code")
        if not code:
            return "No authorization code received.", 400
            
        try:
            google_provider_cfg = requests.get(GOOGLE_DISCOVERY_URL).json()
            token_endpoint = google_provider_cfg["token_endpoint"]

            # Use proper Flask URL generation for redirect
            redirect_uri = url_for('google_auth.callback', _external=True, _scheme='https')
            
            token_url, headers, body = client.prepare_token_request(
                token_endpoint,
                authorization_response=request.url.replace("http://", "https://"),
                redirect_url=redirect_uri,
                code=code,
            )
            token_response = requests.post(
                token_url,
                headers=headers,
                data=body,
                auth=(GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET),
            )

            if token_response.status_code != 200:
                return "Failed to obtain access token from Google.", 400

            client.parse_request_body_response(json.dumps(token_response.json()))

            userinfo_endpoint = google_provider_cfg["userinfo_endpoint"]
            uri, headers, body = client.add_token(userinfo_endpoint)
            userinfo_response = requests.get(uri, headers=headers, data=body)

            if userinfo_response.status_code != 200:
                return "Failed to get user info from Google.", 400

            userinfo = userinfo_response.json()
            if userinfo.get("email_verified"):
                users_email = userinfo["email"]
                users_name = userinfo["given_name"]
            else:
                return "User email not available or not verified by Google.", 400

            user = User.query.filter_by(email=users_email).first()
            if not user:
                user = User(username=users_name, email=users_email)
                db.session.add(user)
                db.session.commit()

            login_user(user)
            return redirect(url_for("index"))
            
        except Exception as e:
            return f"Authentication failed: {str(e)}", 500

    @google_auth.route("/logout")
    @login_required
    def logout():
        logout_user()
        return redirect(url_for("index"))
    
    return google_auth