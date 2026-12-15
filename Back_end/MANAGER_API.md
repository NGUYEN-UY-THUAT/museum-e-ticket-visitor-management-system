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
