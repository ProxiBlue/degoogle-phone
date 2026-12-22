# Continuity and data migration

## Blockers to identify before cleanup

| Dependency | Minimum evidence before changing it |
|---|---|
| Car, house or access badge | Independent working physical key or another verified access method. Identify whether provisioning and everyday use depend on different accounts. |
| Passwords, passkeys and authenticator | Owner has tested alternative sign-in, autofill, recovery and TOTP on each critical service. Confirm which credentials cannot be exported. Zero storage in an ADB report proves nothing. |
| Bank and work apps | Owner has a recovery channel and knows any re-enrolment requirements. Leave device integrity, Knox, screen lock, Google Play services and managed policies intact. |
| Contacts, calendar, cloud files, photos and notes | Verified backup, destination and restore sample. Include cloud-only data and pending uploads. Never infer deletion or complete transfer from local counts. |
| Messaging | Check every SIM, RCS registration, group access and message history before changing defaults. Preserve the old app and data. |
| Lost-device protection | Explain account removal effects on remote recovery, device protection and reactivation. Honour any warning the owner did not previously consider. |

## Vehicle and wallet

Record the exact model, year, region, app, key type and working behaviour. A wallet being default does not identify who provisioned a key. [Google's digital key guidance](https://support.google.com/wallet/answer/11358016) warns account removal may delete a provisioned key. Re-adding an account may not restore it. A working key immediately after a change can fail later. Watch for dependency on Play Services, Samsung Pass, vendor push, location, nearby permissions, Bluetooth, NFC, secure element, UWB, login and owner pairing. Preserve them unless a working alternate route is verified and the owner specifically approves.

Example only — the [Australian 2025 ATTO 3 handbook, pages 48–50](https://bydautomotive.com.au/brochures/BYD-ATTO-3-Owners-Handbook-2025.pdf#page=48) describes a separate Bluetooth digital key for supported cars. With remote services enabled and BYD signed in, check Android Nearby devices (Bluetooth scan and connect) and required location permissions. Have the owner confirm Bluetooth connection near the parked vehicle. A Bluetooth unlock from the main app can grant one time-limited start. An ordinary cloud unlock does not prove this. The owner should test a repeat start safely at home with a spare key accessible and without relying on other keys in range. Test offline operation separately if needed. The NFC activation tile can invoke a Google account flow and require a physical key. Never trigger pairing, remote unlock, lock, start or deletion yourself. Treat a stranded user as an access recovery problem first.

## Back up before moving

Use native exports or reputable tools with informed permission. Use restricted, encrypted storage controlled by the owner. Keep backup integrity checks and a manifest of counts, attachment totals, exceptions and dates. Sample restore to an isolated target before a cutover. A provider dump, digest or matched count alone is insufficient. Do not read or print message bodies, addresses, authentication codes, pictures, keys or bank data in the chat. Do not use ADB to retrieve secrets.

For an initial local check run `python3 /path/to/skill/scripts/check_export.py SOURCE DESTINATION` on exported .vcf or .ics files. It reports counts without field values. This checks structure and coverage indicators only. It cannot validate semantics, decode every vendor format, deduplicate, or prove that the same people or events survived. Investigate discrepancies before switching.

- **Contacts** — Inventory each account, phone and SIM separately. Export vCards per source where supported. Compare aggregate IDs and fields to avoid double-importing linked records. Preserve group labels, names, full numbers, photos, notes, organisations and emails. Flag unmatched entries, empty records and conflicting fields privately. Never auto-merge or delete originals.
- **Calendars** — Prefer a full ICS export per source to the Android sync window. Match UIDs, start/end, time zones, all-day dates, recurrence and exceptions, reminders, organisers and guests. Treat read-only subscriptions as subscriptions or clearly labelled snapshots. Avoid invitation emails, reminder duplication and unintended RSVP changes. Preserve the original ICS. Ask before converting email alerts to local alerts. Calendar row count is not occurrence count.
- **Photos and files** — Verify all folders, cloud-only originals, shared items, edits, metadata, documents and recycle bins. For Immich or another destination, check background upload, uploads after reboot, sample downloads and independent backup. Sync is not an independent backup. Avoid deleting source libraries or disabling access before verification.
- **Messages** — Use an owner-approved SMS/MMS backup with a supported restore path. Include media, multiple SIMs and group messages. Record missing, corrupt or orphaned parts. Keep the backup private. RCS conversations may be unavailable through standard SMS APIs. Use the user's chosen messaging client. Review [Google RCS switching guidance](https://support.google.com/messages/answer/7189714) before opting out. Warn that leaving RCS can disrupt groups, encryption and incoming messages. Confirm before doing so. Verify delivery with the owner and preserve rollback. No unsolicited test messages.

## Optional Nextcloud route

1. Reuse an existing destination if suitable. If the user separately authorises provisioning, check [Nextcloud installation guidance](https://docs.nextcloud.com/server/stable/admin_manual/installation/), support lifecycle, capacity, stable private address, conflicts and backups. A typical deployment includes the supported app, PostgreSQL, scheduled background jobs and HTTPS. Keep database ports private, secrets outside repositories, and avoid publishing home services. Verify certificate trust and hostname. For a private certificate verify the full fingerprint independently before a scoped exception. Never bypass TLS or store credentials in a command line.
2. Use a separate non-admin account and revocable app credential. Use [DAVx⁵ Android setup](https://docs.nextcloud.com/server/stable/user_manual/en/groupware/sync_android.html) or the chosen supported client. Discover collections rather than guessing URLs. Create missing writable address books and calendars only when needed. Skip directory and recently-contacted collections unless requested.
3. Grant only needed Contacts and Calendar permissions. Select collections, set an appropriate sync interval, check past-event cutoffs and battery restrictions, and keep Android master sync enabled. Test a uniquely named dummy record with no attendees both ways. Delete only that test record and verify propagation. Revoke temporary migration credentials, keeping the active device credential.
4. Import in small batches. Use stable UIDs and create-only writes where supported. Inspect destination for duplicates, read back, and check again on the phone before resuming after interruption. Test an edit on the destination and the device. Compare counts and fields, verify defaults for new items, offline read access and supported recovery. Preserve old data through reconciliation.
5. Disable only the old account's relevant sync switches once verified. Watch for duplicate reminders. Keep other accounts and sync adapters intact. Avoid removing an account when disabling selected sync meets the goal.

## Account endpoint

Keep, limit sync, use a separate account, or remove, according to the owner. Google Play downloads normally require an Android Google account. Removing the account from the handset differs from deleting it online. Review purchases, subscriptions, Find Hub, backups, device protection, sign-in dependencies, car keys and local synced records. Ask explicitly at cutover. Use the normal Settings flow, stop at any new security consequence, and let the owner handle credentials. Confirm only account types and counts, then repeat all relevant tests. Do not remove Samsung accounts automatically.

## WhatsApp

Follow the [WhatsApp to Nextcloud guide](whatsapp.md) for encrypted local snapshots, verification and optional readable chat exports.
