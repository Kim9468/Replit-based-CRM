# Baseline Verification

Run folder: `/Users/fon/Documents/CRM/test-improve/run-20260820-parallel`

Source app: `/Users/fon/Documents/CRM/Replit-based-portal-gpt-5.4-medium`

Verified source fingerprints:

| File | SHA-256 |
| --- | --- |
| `app.py` | `2761f4419a1f1d5823496e62b613258283427fa7b0215a0bc0439f4523b662f4` |
| `static/app.js` | `1dec813228c838c0350c21e852ee4a3a75168062c698d29469b3949683cba2b5` |
| `static/index.html` | `5103239f01e27145a9d6c917fdcf82908c3522f13d992de091cbfc9b259da286` |
| `static/styles.css` | `32df317cad1fc9a63c45cdb363b0fab9772838a1b0d249a506ac64bc786f6bec` |
| `data/crm.db` | `69e7c32b09e6757e31c16c185cdf19bf0cb810c9609ece981ee0edf5c6595ee2` |

Central observations:

- UI build label is `Build 20260819c`.
- Main menu has 4 navigable entries: Dashboard, Customers, Contact Log, Reminders.
- The app contains 5 page sections: Dashboard, Customers, Customer Detail, Contact Log, Reminders.
- Manual Refresh buttons are present in all 5 expected surfaces.
- `static/app.js` contains no `setInterval`; only `setTimeout` is used for toast dismissal.
- `refreshAll()` is called from menu/hash navigation and after the existing mutations found in the code.
- Server starts at port `8010` and searches up to `8019` if ports are already occupied.
- README is not treated as behavioral truth for refresh behavior because it still references stale 15-second auto-refresh behavior.
