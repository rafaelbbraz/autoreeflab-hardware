# config_local_example.py — OPTIONAL: copy as config_local.py on the Pico. A tower needs none (it is configured through
# its setup portal). Do NOT commit passwords or tokens.
INSTRUMENT = "tower"           # tower | alerts (the power box alerts Pico)
CORE_URL = "https://autoreeflab.com"   # default Core address shown in the setup portal
# only for INSTRUMENT = "alerts" (T210): the home network and the cloud endpoint
WIFI_SSID = "home-network"
WIFI_PASSWORD = "home-password"
CLOUD_URL = "https://<core>/api/alerts"
CLOUD_TOKEN = "device-token"
