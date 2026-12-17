# Manager backend — Feature 1: catalog

Manager-only endpoints (no trailing slash):

- GET/POST /api/manager/museums; GET/PUT/PATCH/DELETE /api/manager/museums/<id>
- GET/POST /api/manager/ticket-types; GET/PUT/PATCH/DELETE /api/manager/ticket-types/<id>
- GET/POST /api/manager/time-slots; GET/PUT/PATCH/DELETE /api/manager/time-slots/<id>

Slot list accepts museum_id and date or from/to. Deleting a museum or ticket type
disables it; deleting a slot removes the override. Price changes affect future
bookings; existing ticket totals are not rewritten.

Integration contract: signed SimpleJWT access token with staff_id and role=manager;
Repository("users") must contain an active manager record (is_active or active).
Staff login and user repository integration are owned by the staff/database team.
No default manager or token-issuing endpoint is introduced.

Storage follows the existing Repository (RAM); MySQL persistence is not implemented.
The frontend management services must use the manager prefix for admin requests
and keep the existing public endpoints for visitors. The booking/group teams need
to agree on group capacity and changes to hours or closure with existing bookings.
Existing availability is based on the fixed TIME_SLOTS in settings.

Tests: cd Back_end; pip install -r requirements.txt; python manage.py test apps.core.test_manager_catalog
Then python manage.py test. Runtime tests were not executed in the authoring environment.


## Feature 2: event management

- GET /api/manager/events?museum_id=&status=&keyword=
- POST /api/manager/events
- GET/PUT/PATCH/DELETE /api/manager/events/<id>
- GET /api/manager/event-registrations?event_id=&checked_in=&keyword=

All require the same manager token as Feature 1. Existing visitor endpoints remain
available. Event fields: museum_id (defaults to 1 on creation to match the current
admin form), title, description, location, start_time, end_time, capacity.
Status is computed from the schedule except cancellation (PATCH status=cancelled).
The server manages registered, never trusts a client count, and refuses a capacity
below existing registrations. Events with registrations cannot be deleted,
rescheduled or moved to another museum; cancel instead to preserve history.
Cancelled events cannot be reopened. Cancellation blocks new registrations; it
does not send cancellation emails, refund money or delete registrations.
Event check-in belongs to staff workflows and is not implemented here.
Datetime inputs accept ISO 8601, interpreting naive values in the configured
timezone. Stored values use local ISO datetime strings for the existing frontend.
Registration list contains personal data and requires manager authentication.

Tests: python manage.py test apps.events.test_manager_events apps.events.tests
Runtime tests have not been executed by the author. Frontend manager service calls,
staff authentication and MySQL persistence remain integration tasks.
