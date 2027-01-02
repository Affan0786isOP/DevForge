# Google API Authentication Setup

## Overview

Three credential types serve different APIs:

| Type | Used By | Cost |
|------|---------|------|
| **API Key** | PageSpeed Insights, CrUX, CrUX History, Knowledge Graph | Free |
| **Service Account** | Search Console, Indexing API, GA4 | Free |
| **Both** | Full seo-google skill | Free |

## Step 1: Create a Google Cloud Project

1. Go to [console.cloud.google.com](https://console.cloud.google.com)
2. Click **Select a project** > **New Project**
3. Name it (e.g., "SEO Reporting") and note the project ID
4. Select the project after creation

## Step 2: Enable APIs

Navigate to **APIs & Services > Library** and enable:

| API | Required For |
|-----|-------------|
| Google Search Console API | GSC Search Analytics, URL Inspection, Sitemaps |
| PageSpeed Insights API | PSI Lighthouse lab data |
| Chrome UX Report API | CrUX field data + History |
| Web Search Indexing API | Indexing API v3 |
| Google Analytics Data API | GA4 organic traffic |
| Knowledge Graph Search API | Entity verification (optional) |
| YouTube Data API v3 | YouTube video/channel metadata (optional) |
| Cloud Natural Language API | NLP entity/sentiment diagnostics (optional; billing required) |
| Web Risk API | URL safety checks (optional; billing required for high volume) |

## Step 3: Create an API Key

1. **APIs & Services > Credentials > Create Credentials > API key**
2. Click **Restrict key**:
   - Under **API restrictions**, select every API you enabled above that uses this key (PSI, CrUX, Knowledge Graph, and optionally YouTube Data API v3, Cloud Natural Language API, Web Risk API). Missing an API here causes `403` errors when that reference reuses the key.
3. Copy the generated API key and store it in your host's secret store (never in a repository)

## Step 4: Create a Service Account

1. **IAM & Admin > Service Accounts > Create Service Account**
2. Name: `seo-readonly` (create a **separate** service account with **Owner** only if you explicitly approve Indexing API submissions)
3. Skip optional permissions steps
4. Click on the created service account > **Keys > Add Key > Create new key > JSON**
5. Prefer workload identity / short-lived tokens or the host's secret store. If a local JSON key file is unavoidable, store it **outside** any repository, never commit it, restrict file permissions (`chmod 600` on POSIX, user-only ACL on Windows), and rotate keys periodically.

The JSON file has `"type": "service_account"`, a `project_id`, a `private_key` and a
`client_email`. The `client_email` field is what you add to GSC and GA4.

## Step 5: Grant Search Console Access

Per [Search Console user permissions](https://support.google.com/webmasters/answer/7687615)
(checked 2027-01-02):

1. Go to [Google Search Console](https://search.google.com/search-console)
2. Select your property
3. **Settings > Users and permissions > Add user**
4. Paste the service account `client_email`
5. Set the least-privilege permission level:
   - **Restricted** for read-only reporting (view-only; note Full users can take some operational actions such as submitting sitemaps — only upgrade to Full if an endpoint refuses Restricted)
   - **Owner** only on a separate service account when you explicitly approve Indexing API submissions

## Step 6: Grant GA4 Access

1. Go to [Google Analytics](https://analytics.google.com)
2. **Admin > Property Access Management > Add users** (the + icon)
3. Paste the service account `client_email`
4. Set role: **Viewer** (minimum for read-only reporting)
5. Note the numeric property ID from **Admin > Property Details** (e.g., `123456789`)

## Step 7: Connect or export with the active host

Use the host's established Google integration and keep credentials in its
authorized secret store. Choose the exact Search Console property (domain
`sc-domain:example.com` or URL prefix `https://www.example.com/`). Keep GA4
property identifiers separate. Ask for a scoped export when an integration is
unavailable.

Use read-only scopes for analytics and Search Console evidence. Ask before any
mutating operation. Only an approved integration for eligible pages may use
the Indexing API scope `https://www.googleapis.com/auth/indexing`.

## Step 8: Verify setup

Check the active identity with a minimal read against the selected property.
Record property, data type, date range, and any authorization or quota failure.
Never print secrets, credentials, or complete token-bearing requests.

## Troubleshooting

| Error | Fix |
|-------|-----|
| `403 Forbidden` on GSC | Service account email not added to GSC property, or wrong permission level |
| `403 Forbidden` on GA4 | Service account email not added to GA4 property as Viewer |
| `404 Not Found` on GSC | Wrong property URL format. Use `sc-domain:` or include trailing slash for URL-prefix |
| `404 Not Found` on CrUX | Site has insufficient Chrome traffic. Not a credentials issue. |
| Indexing scope missing | The sign-in is read-only. Use an authorized eligible-page integration with explicit approval and the Indexing API scope |
| `429 Rate Limit` | Wait and retry. See rate-limits-quotas.md for per-API limits |
| `API not enabled` | Enable the specific API in GCP Console > APIs & Services > Library |
