# Operating the skill

## Local workspace and helper

Resolve SCRIPT to the absolute path of scripts/phone.py inside this skill. Use a new private local directory STATE outside source control for each phone. Reuse that same directory on resume. The helper creates its leaf directory. On Windows use a local account-private directory with restrictive ACLs. The helper needs Python 3.9+ and adb on PATH. In commands below replace SCRIPT, SERIAL, STATE and PACKAGE with the corresponding values as separate quoted arguments. Do not print raw device identifiers in user-facing output.

    python3 SCRIPT audit --serial SERIAL --state STATE
    python3 SCRIPT plan --serial SERIAL --state STATE --package PACKAGE
    python3 SCRIPT disable --serial SERIAL --state STATE --package PACKAGE --approved
    python3 SCRIPT restore --serial SERIAL --state STATE --package PACKAGE --approved
    python3 SCRIPT report --state STATE

Audit reads model, build, user, enabled and disabled package sets, selected settings and roles. It excludes accounts, app data, key material and messages. Local inventory is sensitive. The first snapshot is immutable during normal use. Compare latest against baseline and the journal. A device binding uses a local digest of ADB serial and model. A new serial, changed profile, reset or different phone needs manual reconciliation. Check `adb -s SERIAL shell pm list users` privately and verify owner scope before writes. Don't touch work, guest, cloned or Secure Folder apps. ADB commands outside the helper need the same checks.

Use the stable USB serial, not a port, IP or wireless alias. If Android hides the hardware serial or it does not match, use guided review. The helper proposes no changes by default. Only explicitly selected optional packages on its narrow allowlist can be disabled. The helper checks role holders, original enabled state, build, profile and identity. Verify with the owner that each app is unused, its data is safe and nothing important depends on it. Use --approved only for an authorised change. A list in a CSV is never consent. The helper restores only a disable it recorded, respecting prior default vs explicitly enabled states. Test single changes before increasing batch size. For apps outside the list, prefer the device's App info screen after assessing consequences. Never extend the allowlist solely to defeat a refusal. Do not infer that all preinstalled packages can be turned off safely.

Store a private progress note alongside STATE with date, owner priorities, protected dependencies, app versions, backup coverage, tested fallbacks, observed prior and final settings, verification method, rollback, open decisions and next step. No passwords, recovery codes or raw personal data. Use secure platform credential storage for tokens. Do not auto-persist this information to unrelated memory systems.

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
