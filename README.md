# Real-Time Network Traffic Analyser — Website + Android-installable app

This package contains a Flask website and a Progressive Web App (PWA). The PWA can be installed on Android from Chrome and opens like an app, without requiring a Play Store listing.

## 1. Run locally

Install Python 3.10+, then from this folder:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`.

The dashboard uses generated demo packet records by default. They are not real network measurements.

## 2. Install on Android

1. Deploy the website with HTTPS (instructions below).
2. Open the public HTTPS URL in Google Chrome on Android.
3. Tap Chrome's three-dot menu.
4. Choose **Install app** or **Add to Home screen**.
5. Confirm. The analyser appears on the phone's home screen and launches in standalone app mode.

This is an installable PWA, not a compiled APK and not yet a Google Play Store app. A Play Store release would require a separate Android packaging/signing and Play Console process.

## 3. Publish the website

### Render (simple deployment path)

1. Create a GitHub account/repository and upload the contents of this folder.
2. Create/sign in to a Render account.
3. Choose **New + → Web Service**, connect your GitHub repository.
4. Render can read `render.yaml`; otherwise set:
   - Build command: `pip install -r requirements.txt`
   - Start command: `gunicorn --bind 0.0.0.0:$PORT app:app`
5. Deploy. Render will provide a public HTTPS URL.
6. Test `/` and `/health`.

You must create and connect the hosting/GitHub accounts yourself. I cannot sign in, accept terms, or publish under your account from this chat.

### Google Search

A public URL is accessible in Google Chrome immediately after deployment. To help it appear in Google Search:
1. Open Google Search Console and add your domain or URL-prefix property.
2. Verify ownership using one of Google's offered methods.
3. Submit a sitemap if you add one, or use URL Inspection to request indexing.
4. Wait for crawling and indexing. Inclusion and timing are controlled by Google and are not guaranteed.

## 4. Important network-capture boundary

Live Scapy capture is disabled in the hosted configuration. A normal cloud website cannot inspect packets on a visitor's phone or home network. Live capture must run on a machine/network you own or have permission to monitor. Run locally with suitable OS capture permissions. Do not expose a raw packet-capture service publicly without authentication, access controls, and a secure architecture.

The current project includes demo data, protocol chart, packet table, source/destination IPs, port fields, and a Flask API. SQLite history, user login, filtering, alerts, anomaly detection, native Android APK and Play Store publication remain further development tasks.
