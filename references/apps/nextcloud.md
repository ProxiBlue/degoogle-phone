# Nextcloud contacts and calendars

Use for migrating Android contacts and calendar events to an existing customer Nextcloud through DAVx⁵.

1. Establish server ownership, HTTPS trust, capacity, destination account and restore access. For ownCloud or another server prove actual CalDAV and CardDAV support on that version. Reachability alone cannot establish write access. Let the owner authenticate privately.
2. Export the source address books and calendars to protected VCF and ICS files. Run scripts/check_export.py on approved paths for structural counts. Record missing names, time zones, all-day events, recurring rules, exceptions, shared calendars and read-only holiday subscriptions. Keep originals.
3. Use isolated destination collections. Test one synthetic contact and recurring event with an exception before importing. Avoid invitations or attendee notifications. Inspect duplicates and UID clashes before retrying a partial import. Compare server exports with source records and account for transformations.
4. Configure only the intended collections in DAVx⁵. Verify create and edit in both directions with disposable entries, offline view and reconnect. Inspect the destination of newly created items. Recheck sync errors after reboot. Restore a sample into an isolated collection before declaring recovery.
5. If any check fails, retain the original service and defaults. Identify any partial imports individually. Never bulk delete or switch global sync. Obtain separate approval for changing defaults and preserve the old configuration for rollback.

No Nextcloud yet: offer the Files and Contacts and calendar tables in [hosted options](../services.md). The owner signs up and pays in private, then start at step 1.

[Nextcloud Android sync](https://docs.nextcloud.com/server/stable/user_manual/en/groupware/sync_android.html)
