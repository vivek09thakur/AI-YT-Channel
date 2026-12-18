#!/usr/bin/env python3
"""One-time helper: mint a YouTube refresh token for the upload step (run on your own machine, not in CI).

1. Logged in to Google as the CHANNEL's account: console.cloud.google.com/auth/overview/personal -> Create a new project,
   Desktop app, Continue (Personal mode: tokens never expire, no verification, no consent-screen publishing)
2. Copy the client id + secret from the dialog; enable "YouTube Data API v3" and "YouTube Analytics API" in that project
3. pip install google-auth-oauthlib
   python yt_get_refresh_token.py --client-id ... --client-secret ...
   (a browser opens; sign in with the SAME channel account and allow all requested access)
4. store the printed refresh token + the client id/secret as repo secrets YT_USERn_REFRESH_TOKEN, YT_USERn_CLIENT_ID, YT_USERn_CLIENT_SECRET
   (one Personal-mode project per channel: it only authorises the account that created it)

Scopes requested: upload + manage (thumbnails) + force-ssl (the channel's comment under its own video) + YouTube Analytics
read-only, so the same refresh token also works for analytics scripts. Enable "YouTube Analytics API" in the project too,
or drop the yt-analytics scopes below.

A classic External project left in "Testing" gives refresh tokens that expire after 7 days, and Google's console has
refused "Publish app" for personal apps since Oct 2026; an External project cannot be switched to Personal mode.
"""
import argparse

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = [
    'https://www.googleapis.com/auth/youtube.upload',
    'https://www.googleapis.com/auth/youtube',
    'https://www.googleapis.com/auth/youtube.force-ssl',
    'https://www.googleapis.com/auth/yt-analytics.readonly',
    'https://www.googleapis.com/auth/yt-analytics-monetary.readonly',
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--client-id', required=True)
    ap.add_argument('--client-secret', required=True)
    a = ap.parse_args()
    cfg = {'installed': {'client_id': a.client_id, 'client_secret': a.client_secret,
                         'auth_uri': 'https://accounts.google.com/o/oauth2/auth',
                         'token_uri': 'https://oauth2.googleapis.com/token',
                         'redirect_uris': ['http://localhost']}}
    flow = InstalledAppFlow.from_client_config(cfg, SCOPES)
    # select_account: always show the account chooser, so a second channel can be picked without an incognito window
    creds = flow.run_local_server(port=0, access_type='offline', prompt='consent select_account')
    print('\nrefresh token =', creds.refresh_token)
    print('add it as repository secret YT_USER1_REFRESH_TOKEN (USER2, USER3 ... for more channels; same client id/secret),')
    print('optionally YT_USER1_FOR = nlm | story to limit which workflow posts there (Settings -> Secrets and variables -> Actions)')


if __name__ == '__main__':
    main()
