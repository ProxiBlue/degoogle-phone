# Operating the skill

## Local workspace and helper

Resolve SCRIPT to the absolute path of scripts/phone.py inside this skill. Use a new private local directory STATE outside source control for each phone. Reuse that same directory on resume. The helper creates its leaf directory. On Windows use a local account-private directory with restrictive ACLs. The helper needs Python 3.9+ and adb on PATH. In commands below replace SCRIPT, SERIAL, STATE and PACKAGE with the corresponding values as separate quoted arguments. Do not print raw device identifiers in user-facing output.

    python3 SCRIPT doctor
    python3 SCRIPT audit --serial SERIAL --state STATE
    python3 SCRIPT plan --serial SERIAL --state STATE --package PACKAGE
    python3 SCRIPT disable --serial SERIAL --state STATE --package PACKAGE --approved
    python3 SCRIPT restore --serial SERIAL --state STATE --package PACKAGE --approved
    python3 SCRIPT plan --serial SERIAL --state STATE --key SETTING --value VALUE
    python3 SCRIPT set --serial SERIAL --state STATE --key SETTING --value VALUE --approved
    python3 SCRIPT restore --serial SERIAL --state STATE --key SETTING --approved
    python3 SCRIPT summary --state STATE
    python3 SCRIPT score --state STATE
    python3 SCRIPT confirm --state STATE --item ads_privacy|google_diagnostics|maker_diagnostics
    python3 SCRIPT report --state STATE

On Windows use `py` for `python3`. Doctor is read-only and needs no state folder; owner-facing help is in [start here](../docs/start-here.md).

Audit reads model, build, user, enabled and disabled package sets, selected settings and roles. It excludes accounts, app data, key material and messages. Local inventory is sensitive. The first snapshot is immutable during normal use. Compare latest against baseline and the journal. A device binding uses a local digest of ADB serial and model. A new serial, changed profile, reset or different phone needs manual reconciliation. Check `adb -s SERIAL shell pm list users` privately and verify owner scope before writes. Don't touch work, guest, cloned or Secure Folder apps. ADB commands outside the helper need the same checks.

Use the stable USB serial, not a port, IP or wireless alias. If Android hides the hardware serial or it does not match, use guided review. The helper proposes no changes by default. Only explicitly selected optional packages on its narrow allowlist can be disabled. The allowlist is the `optional after approval` rows of [google.csv](google.csv) plus the catalogue for the phone's manufacturer: [samsung.csv](samsung.csv), or [oppo.csv](oppo.csv) for OPPO, OnePlus and realme (ColorOS). Other makers get only the Google rows. `manual dependency review` and `protect` rows are refused. To add a maker, write a catalogue from a real device audit with each row's dependency story, add it to CATALOGUES in the helper and add tests.

Audit lists allowlisted enabled packages with their latest foreground use across all usage intervals, plus the start of the usage window. Use this as evidence for "unused", never as proof. A single interval can show 1970 for an app used last week; the helper takes the latest across daily, weekly, monthly and yearly records, counting visible time too. Background jobs, widgets, lock screen surfaces and cloud sync are not shown. Tell the owner about any recent use before asking for approval, and correct yourself if an earlier summary was wrong.

Some OEM builds accept `pm disable-user` but keep protected packages unchanged (ColorOS answers `new state: default`). The helper records this as `refused`, leaves no pending entry and the audit marks the package. Leave it, or let the owner check App info. Do not look for another way to force it.

Updated system apps list a factory copy under `Hidden system packages:`. The helper reads the active entry only.

Journalled settings are limited to Bluetooth and Wi-Fi scanning and Private DNS (`ble_scan_always_enabled`, `wifi_scan_always_enabled`, `private_dns_mode`, `private_dns_specifier`). The helper records the prior value and restores it, including deleting a value that was unset. Set `private_dns_specifier` before `private_dns_mode hostname`, and restore in the reverse order. Change other settings through the Settings app with the owner. Open the exact page with a known intent when one exists, for example `am start -a com.google.android.gms.settings.ADS_PRIVACY`, and let the owner tap.

For a batch, run one package first and check launcher, System UI and Play services are running before continuing. Then call the helper once per package and stop on the first failure other than a vendor refusal. Never pipe the helper's output into another command inside a loop without checking its own exit status: a masked failure keeps the loop going while the helper refuses every later write. The helper checks role holders, original enabled state, build, profile and identity. Verify with the owner that each app is unused, its data is safe and nothing important depends on it. Use --approved only for an authorised change. A list in a CSV is never consent. The helper restores only a disable it recorded, respecting prior default vs explicitly enabled states. Test single changes before increasing batch size. For apps outside the list, prefer the device's App info screen after assessing consequences. Never extend the allowlist solely to defeat a refusal. Do not infer that all preinstalled packages can be turned off safely.

Store a private progress note alongside STATE with date, owner priorities, protected dependencies, app versions, backup coverage, tested fallbacks, observed prior and final settings, verification method, rollback, open decisions and next step. No passwords, recovery codes or raw personal data. Use secure platform credential storage for tokens. Do not auto-persist this information to unrelated memory systems.

## Results table and score

`summary` prints a markdown table of every helper change since the previous summary (`--all` for the whole journal), with totals and the undo command per row, then the score. Show it after each batch. `score` prints the meter only. Both use the latest audit, so audit first.

The score is a game for motivation, not a security rating. It has two meters from observed configuration: **De-Google** (account 30, Google apps disabled 25, default apps not held by Google 20, privacy settings 10, replacement apps from [alternatives.csv](alternatives.csv) 15) and **De-maker** for makers with a catalogue (maker extras disabled 60, maker account 25, maker diagnostics 15). The headline is two thirds Google, one third maker. Protected packages never cost points. Keeping an app the owner needs costs points by design; say so, and never push removal of a protected dependency to raise the score. Manual changes count only after the owner confirms them with `confirm`. Account data is read as types and counts only.

`report` adds a score card with share text and an optional link to post the score to the public leaderboard as a GitHub issue. Sharing is opt-in. Explain that posting shows the owner's GitHub username, and never post on their behalf. The shared block contains score, badge, meters, maker, Android version and date only.

## Recovery

If a hard interruption leaves .running or state.tmp behind, confirm no helper is running, preserve both the existing state.json and any temporary file, then move stale files aside before auditing. Never discard the only copy of the journal. Do not run two copies against the same phone.

A failed or interrupted write can leave an unresolved entry. Audit again. If the journal shows pending, compare actual enabled state and package override with the saved prior and requested values. Check for actions by the user or an update. Never repeat a write just because a command timed out. If the saved state is restored or the target was reached, use the documented reconcile command after checking provenance.

    python3 SCRIPT reconcile --serial SERIAL --state STATE --package PACKAGE --approved

If neither state matches, do not rewrite history. Explain the discrepancy and use the phone's App info or vendor support for recovery. A build change requires a fresh assessment. The helper blocks new disables across builds and permits restoring a recorded change after checking the target and current state. For a lost key, stop changes, preserve any remaining pairing and consult the car maker. Do not lock the car, sign out, clear wallet data or reset devices to test it.

## Finish

- Check calls, SMS, emergency features without calling emergency numbers, notifications, alarms, accessibility, Wi-Fi, Bluetooth and app updates. Ask the owner to test driving, MFA, banking, work and payment functionality privately. Do not count package presence as a functional test.
- Re-query intended changes. Report separately packages still disabled, absent, restored, enabled, unresolved and previously disabled. Avoid counting missing packages as successful disables. State that Google account removal and elimination of network traffic are different outcomes.
- Run report to create a local, printable HTML record of helper changes. It excludes serials, full package inventories and account names. Review before sharing. Add a human summary of approved changes outside the helper, replacements, backup coverage, risks and tests. Only include personal counts or app names if appropriate. If requested, print to PDF locally with browser headers and footers off. Check page breaks and remove private paths or IDs. Never upload the report automatically.
- Remove temporary exports or tokens only as agreed and retain the verified backups and rollback log. Do not leave USB debugging or debugging authorisations enabled unnecessarily. Restore previous security settings with the owner at completion. Never disable the only recovery channel mid-task.
