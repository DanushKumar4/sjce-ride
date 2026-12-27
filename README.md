# SJCE Ride | Student, teacher, driver and admin

Four portals share one Python and SQLite backend. The transport office screens follow the supplied Stitch designs. The frontend, JS, images, compiled CSS, fonts and map library are bundled. The default route diagram works offline. No Node tooling, database installation, API key or pip install is needed for the local app.

## [Open the SJCE Ride demo](https://sjce-ride.vercel.app/)

Choose **Driver → Use sample driver account**. The bottom bar has two buttons.

- **Ride** returns to the trip without stopping the location watch or resetting the boarding countdown.
- **Profile** shows the signed-in driver, phone number, selected bus, registration plate, direction and trip status. Change language and voice alerts here or sign out.

For a shared test, open the link in separate tabs in one browser and select different sample roles. To join from another device, the driver can use **Profile → Copy demo invite**. Treat the invite as private. Anyone with it can use the sample accounts and see any GPS location you share. Use sample information only. This demo does not contact the transport office.

The Vercel function in `api/index.py` uses an isolated, compressed SQLite snapshot per demo group in a private Vercel Blob store. Writes use conditional updates and request a one-day expiry. The server reads the current snapshot directly for each request. This is temporary demo storage. For local use, the app still runs on SQLite with no cloud credentials. The hosted preview disables account registration. To deploy this build in another Vercel project, connect a private Blob store with `BLOB_READ_WRITE_TOKEN`, use the repository root and the included `vercel.json`, and leave demo mode enabled. Never put the token in browser code.

## [Open Transport Administration](https://sjce-ride.vercel.app/admin)

Choose **Use sample admin account**. In a fresh demo, **Load example trip** creates an active trip, two pickup requests, one support ticket, a reported delay and a tyre puncture. This is an optional one-time action in an empty demo. It leaves GPS unshared. Open the rider and driver portals in separate tabs in the same browser to see updates. A new demo starts with a separate workspace.

- **Dashboard** shows active buses, GPS availability, pickups by route and stop, open tickets, incidents and pending applications. Counts come from this workspace. Assigned riders and hold confirmations cannot establish total bus occupancy.
- **Live Fleet Tracking** plots driver GPS updates up to 45 seconds old. Search the trip list, inspect a route and post announcements to that trip's driver and assigned riders.
- **Queries & Complaints** handles safety reviews, private responses, staff notes and resolutions. Only super administrators can approve a stop change. Both routes must be idle and the rider must have no outstanding pickup for today.
- **Emergency Center** records acknowledgement, assistance, a replacement reservation and a confirmed handover. A dispatch sends an in-app request. Staff must coordinate the physical handover before confirming the change of bus and driver. Closing the incident requires a passenger safety confirmation. This app does not contact emergency services.
- **Delayed Buses** shows reported delays, optional duration in minutes, route history and rider updates. Timings are reported estimates. The app does not infer lateness from missing GPS fixes.

The admin portal refreshes every five seconds while visible, pausing during edits. The public demo uses a sample super administrator with no second factor. Real administrators are provisioned from the college server with an assigned scope, official email, password and time-based authenticator code.

| Office role | Access |
| --- | --- |
| Super Administrator | All sections, driver and teacher approvals, and stop changes |
| Transport Manager | Fleet, delays, emergencies and support |
| Emergency Coordinator | Fleet, delays and emergencies |
| Support Staff | Queries and complaints |

## Start locally

1. Extract the entire ZIP. Use a writable folder and Python 3.11 or newer with OpenSSL support. The build was tested with Python 3.12.
2. **Windows** — Double-click **Start-Windows.bat**, or run `py -3 server.py --open` in this folder. **macOS / Linux** — Run `sh start.sh` or `python3 server.py --open`.
3. Keep the terminal open. Visit [SJCE Ride](http://127.0.0.1:8765/) on that computer. Do not open individual HTML files. Ctrl+C stops the server.
4. In three separate tabs open that same address directly. Pick a different role in each and use **Use sample … account**. Sessions are kept separately in each tab. The first launch creates `data/ride.sqlite3`. Closing and reopening the server preserves requests and trips.

For a new independent demo on Windows, stop the server and run `$env:RIDE_DB = "data/preview2.sqlite3"` in PowerShell, then `py -3 server.py --open`. On macOS or Linux use `RIDE_DB=data/preview2.sqlite3 python3 server.py --open`. Pick a fresh filename for a clean run. This keeps older data intact.

### Sample accounts

All local sample accounts use `RideDemo!26`. Use fictional information only in this mode.

| Role | ID or phone | Record |
| --- | --- | --- |
| Student | 22CS1048 | Route 04 · Perumbakkam |
| Teacher | FAC-402 | Route 04 · Perumbakkam |
| Driver | 9000000012 | Bus 12 or 08 |
| Second student | 22CS1049 | Route 07 · Pallikaranai |
| Second driver | 9000000008 | Bus 08 or 12 |

## Test one trip

1. On the student home screen scroll down and open **Hold My Place**. Press the mint button for about a second. The request is stored even before a driver starts. On desktop you can focus the same button and press Enter.
2. In the driver tab choose **Towards College**, check **Route 04** and tap **Start Trip**. If the slot is already taken, use a fresh demo database or the alternative trip direction in every tab. In the teacher tab request a pickup. The driver's **Stop list** will show both requests at Perumbakkam. Allow up to three seconds for an open tab to refresh.
3. Tap **Arrive** and **Depart** at Tambaram, then at Medavakkam. At Perumbakkam tap **Arrive**. Two requests share one 60-second window. The rider sees no countdown. Each rider can confirm **I have boarded** from the pickup details. The driver can also confirm **All boarded**. When the timer runs out pending requests expire, and the driver can depart. Expiry is evaluated on server access, independently of the phone's clock.
4. Try **Capacity**, the notification bell, and the reminder rules. With no email setup, a test emergency creates a local report and informs assigned riders in the app. It does not call anyone. Never use the demo to summon emergency assistance.
5. Finish the remaining stops and confirm the vehicle is empty before ending the trip. The slot stays claimed for that date in India. Active trips resume when the driver signs back in.

## What is connected

- Sign-in checks credentials and role on the server. Passwords use salted scrypt. Sessions expire after 12 hours and logout revokes the token. No passwords are persisted in the browser by the app.
- There was no dedicated teacher dashboard in the export. Faculty use the same rider screens with their own record, assigned stop, reminder rules, requests and inbox. Their requests appear separately in driver totals. The driver theme and rider theme follow the uploaded screens.
- Registration for teachers and drivers verifies an email code then requires local approval. A student account comes from a provisioned record. The sample roster replaces the ERP for local testing. Use the admin portal for application approvals and ticket review. Password resets remain local operator commands.
- Requests are unique per person, date and direction. Request order at a stop is chronological. A hold requests a pickup, with no guaranteed seat or automatic priority for faculty. Bus capacity is reported by the driver. Full buses refuse new holds.
- A driver claims one or two available route slots atomically. The ordered itinerary comes from the configured routes. Duplicate shared checkpoints are collapsed. A second driver cannot claim a taken slot or the same active bus. The rider sees a single journey. Review the combined order before starting.
- Pickups, boardings, skipped stops, reports, notifications, capacity changes, arrival and completion events persist across server restarts. There is no simulated transport office chat or false replacement confirmation.

## Location and reminders

- Select **Share GPS** on the live driver screen. Give permission and keep the page open. Use **Stop GPS** to stop sharing. The driver can also step through the sample stops manually while parked. GPS on a rider device is optional and stays local. Geolocation on other devices needs a secure origin and a shared server.
- Locations become stale after 45 seconds. Fixes with reported accuracy within 50 m can trigger the next arrival inside 85 m. After a GPS arrival, moving more than 180 m away with no remaining hold can advance the stop. These are test parameters, to be calibrated on site. Only a device test with your vehicles can validate them.
- Coordinates and schedules in **network.json** are illustrative. The driver mockup showed Chennai and the student mockup showed Coimbatore. Both now use the Chennai example. Times use Indian Standard Time. ETA is a rough distance-based estimate at about 20 km/h, without live traffic. Lines between stops are a diagram and do not provide driving directions.
- The **Street map** switch uses online OpenStreetMap tiles with attribution. This sends tile requests to the map provider. Route-only mode uses a local background. Use an appropriate tile service for a fleet rollout.
- Default reminders use two stops and five minutes. Enable alerts, pick weekdays and test the sound while the page is open. Audio, Tamil voice support and vibration depend on the browser and device. Rider and driver pages poll the backend every three seconds. Mobile background GPS, closed-app notifications and wake-up alarms require separate platform integration. No native app, SMS service or push credentials are bundled.

## Configure an isolated pilot

Use a different database and disable sample mode before entering real data. The local preview server listens only on the same computer. It should stay private. The zip contains no user database, real credentials, cloud deployment or college email account.

Set environment variables in the same shell as all server and management commands. Example for Windows PowerShell

```powershell
$env:RIDE_DEMO = "0"
$env:RIDE_DB = "data/pilot.sqlite3"
py -3 manage.py add 24CS0001 student "Example Student" --route 04 --stop "Perumbakkam"
py -3 manage.py add FAC-100 teacher "Example Teacher" --route 04 --stop "Perumbakkam"
py -3 manage.py add 9000000099 driver "Example Driver" --buses 12,08
py -3 server.py --open
```

On macOS or Linux set `export RIDE_DEMO=0 RIDE_DB=data/pilot.sqlite3` and use `python3` in place of `py -3`. The commands prompt for a password privately. Set the correct route names, coordinates, vehicles and slots in `network.json` before creating records. Avoid changing stops during active trips. Use two-digit route and bus strings, include the campus last and keep shared checkpoints in a consistent order.

| Setting | Meaning |
| --- | --- |
| RIDE_DEMO | Defaults to 1 for local preview. Set 0 with a fresh database for a pilot. |
| RIDE_DB | Writable SQLite path outside web/. Keep it private and backed up. |
| PORT | Local port, defaults to 8765. |
| RIDE_DOMAIN | College email domain without @. Required for pilot self-registration. |
| SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, SMTP_FROM | Optional SMTP over TLS configuration, default port 465. Use environment secrets. |
| RIDE_OFFICE_EMAIL | Transport office recipient for incident and support reports. |
| RIDE_OFFICE_PHONE | Verified office telephone number for the call link. |
| RIDE_TILES | Set to 1 to enable online street tiles by default. |

Without SMTP, local sample verification codes appear only in the server terminal. Pilot verification requires email configuration. The code is valid for ten minutes and allows five attempts. With SMTP and an office recipient configured, reports are emailed after the local transaction commits. The interface distinguishes local saving, failed transmission and mail server acceptance. A mail server receipt is not a human response. Follow the college's normal emergency process.

### Local operator commands

Run with the database configuration above. Verify each applicant's identity with the college before approval.

To provision an administrator on the private installation, set `RIDE_DEMO=0`, `RIDE_DB` and `RIDE_DOMAIN`. Use an email matching the configured domain. Run the following command on the database host with the correct values, then enrol the printed setup key in the administrator’s authenticator over a private channel. Keep the key and database private. The public Vercel sandbox is separate from this installation.

```text
python manage.py add-admin ADM-001 "Office Manager" office@example.edu "Super Administrator"
```

```text
python manage.py pending
python manage.py approve FAC-777 --route 04 --stop "Perumbakkam"
python manage.py approve 9000000098 --buses 12,08
python manage.py reset 24CS0001
python manage.py disable FAC-777
python manage.py reports
```

For a private multi-device trial, a WSGI entry point is provided in **wsgi.py**. It refuses demo mode. For example, install Waitress in a virtual environment and run `waitress-serve --listen=127.0.0.1:8765 wsgi:application` behind a college-controlled HTTPS reverse proxy. Keep registration, access policy, log and GPS retention, backups and incident routing under college control. A public launch needs load testing, validated transport data, monitoring, stronger operational safeguards and a verified emergency escalation process. This local build has not been field tested.

## Files and verification

- **admin.py** handles role permissions, fleet snapshots, reports and approvals. **web/views/admin.html**, **web/admin.css** and **web/admin.js** provide the six Stitch-based office screens. The authenticated operations are `admin-state`, `admin-case`, `admin-account` and `admin-announce`. Only an empty demo allows `admin-example`.
- **server.py** serves the UI and same-origin JSON API. **ride.py** handles trip and pickup rules. **schema.sql** initializes SQLite.
- **web/views/** contains the adapted Stitch pages and compiled per-screen CSS. **web/app.js** binds data, forms, gestures, maps and alerts. **web/assets/** contains the supplied artwork, local fonts, Leaflet and licenses.
- All API operations use POST JSON at `/api/<action>`. Login returns a bearer token. Pass `Authorization: Bearer <token>` for authenticated actions. Available actions include config, login, otp, register, state, start, gps, pickup, prefs, read, capacity, arrive, depart, skip, report, end and logout. Driver stop actions require the trip ID and index from the current state to reject stale actions.
- Run `python -m unittest -v` in the project folder. Tests use temporary databases and do not send email. The package was also checked in Chromium with separate student, teacher and driver sessions and simulated browser GPS.

