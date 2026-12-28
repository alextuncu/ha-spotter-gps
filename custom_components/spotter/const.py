from datetime import timedelta

DOMAIN = "spotter"

TOKEN_URL = "https://login.spottergps.com/connect/token"
API_URL = "https://api-app.spottergps.com/"
API_VERSION = "1.2"
CLIENT_ID = "mobile-app"
SCOPE = "openid profile email roles offline_access devices"

SCAN_INTERVAL = timedelta(minutes=3)

CONF_REFRESH_TOKEN = "refresh_token"
