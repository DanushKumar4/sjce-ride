# Admin portal

[Open the admin portal](https://sjce-ride.vercel.app/admin) · [Project guide](../README.md) · [Student, teacher and driver code](../student_teacher_driver/)

## Find a screen

The six office screens share one HTML page. The navigation changes the active view in JavaScript.

| Task | Source |
| --- | --- |
| Edit sign-in, sidebar and page layout | [admin.html](frontend/admin.html) |
| Change fonts, colours or responsive layouts | [admin.css](frontend/admin.css) |
| Edit a dashboard or action | [admin.js](frontend/admin.js) — `dashboard()`, `fleet()`, `queries()`, `emergency()`, `delays()` and `review()` |
| Change office permissions, approvals or incident handling | [admin.py](admin.py) |
| Check permissions, notifications and handovers | [Admin tests](../tests/test_admin.py) |
| Provision an administrator | [Server setup](../shared/README.md) · [Account commands](../manage.py) |

## Try the dashboard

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

## Office API

The [server](../server.py) checks the session and passes authorised operations to [admin.py](admin.py). All operations use JSON over POST.

| Endpoint | Purpose |
| --- | --- |
| `/api/admin-state` | Load records visible to the current office role |
| `/api/admin-case` | Update a ticket, delay or emergency and record the action |
| `/api/admin-account` | Approve or reject an application |
| `/api/admin-announce` | Send a message to a trip’s driver and assigned riders |
| `/api/admin-example` | Load example activity in a fresh demo workspace |
