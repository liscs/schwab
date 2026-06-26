import base64
import json
import os
import time
from urllib.parse import unquote
from dotenv import load_dotenv
from flask import Flask, request
import requests

# 1. Load core credentials from .env
current_dir = os.path.dirname(os.path.abspath(__file__))
dotenv_path = os.path.join(current_dir, ".env")
load_dotenv(dotenv_path=dotenv_path)

app = Flask(__name__)

# Retrieve third-party integration parameters from environment variables
API_KEY = os.getenv("API_KEY")
APP_SECRET = os.getenv("API_SECRET")
CALLBACK_URL = os.getenv("SCHWAB_CALLBACK_URL")

# Hardcoded internal configuration parameters
TOKEN_PATH = os.path.join(current_dir, "token.json")
FLASK_PORT = 8082


@app.route("/")
def handle_callback():
    # Try to extract the code from URL parameters
    raw_code = request.args.get("code")

    if raw_code:
        try:
            # Force URL decode to prevent token exchange failure caused by %3D (=) etc.
            code = unquote(raw_code)

            # Construct Base64 Authorization header (Basic Auth)
            auth_str = f"{API_KEY}:{APP_SECRET}"
            encoded_auth = base64.b64encode(auth_str.encode()).decode()

            headers = {
                "Authorization": f"Basic {encoded_auth}",
                "Content-Type": "application/x-www-form-urlencoded",
            }

            # Construct POST request payload
            payload = {
                "grant_type": "authorization_code",
                "code": code,
                "redirect_uri": CALLBACK_URL,
            }

            print(
                f"Attempting token exchange. Raw Code: {raw_code[:10]}... -> Decoded: {code[:10]}..."
            )

            # Request formal Token from Schwab API
            response = requests.post(
                "https://api.schwabapi.com/v1/oauth/token",
                headers=headers,
                data=payload,
            )

            if response.status_code == 200:
                token_res = response.json()
                current_time = int(time.time())

                # Prevent TypeError by ensuring expires_in defaults to an integer
                expires_in = int(token_res.get("expires_in", 1800))

                # Structure data into the required format
                final_data = {
                    "creation_timestamp": current_time,
                    "token": {
                        "expires_in": expires_in,
                        "token_type": token_res.get("token_type"),
                        "scope": token_res.get("scope"),
                        "refresh_token": token_res.get("refresh_token"),
                        "access_token": token_res.get("access_token"),
                        "id_token": token_res.get("id_token"),
                        "expires_at": current_time + expires_in,
                    },
                }

                # Write to the fixed token.json file
                with open(TOKEN_PATH, "w", encoding="utf-8") as f:
                    json.dump(final_data, f, indent=4, ensure_ascii=False)

                print(f"[{time.strftime('%H:%M:%S')}] Token saved successfully!")
                return (
                    "<h1>Authentication Successful</h1><p>token.json has been updated.</p>",
                    200,
                )
            else:
                print(
                    f"Token exchange failed with status {response.status_code}: {response.text}"
                )
                return (
                    f"<h1>Exchange Failed</h1><p>Status: {response.status_code}</p><pre>{response.text}</pre>",
                    400,
                )

        except Exception as e:
            print(f"System Exception: {str(e)}")
            return f"<h1>System Error</h1><p>{str(e)}</p>", 500

    return (
        "<h1>Waiting for Callback</h1><p>Please check if the URL contains the 'code' parameter.</p>",
        200,
    )


if __name__ == "__main__":
    # Fixed to run on local port 8082
    app.run(host="127.0.0.1", port=FLASK_PORT)