# De-Google My Phone

**Point your AI at your phone and ask it to de-Google (and de-Samsung) it, to the level you want.** Tools to debloat phones already exist: [Canta](https://github.com/samolego/Canta) and [Universal Android Debloater](https://github.com/Universal-Debloater-Alliance/universal-android-debloater-next-generation) are good ones, if you know which apps are safe to switch off. This one needs no app and no package lists. Say "fix it" and the assistant audits, asks what must keep working, makes reversible changes and shows a results table and a "How de-Googled are you?" score after every batch.

A set of skills for Claude Code and Codex for reducing Google and Samsung dependencies on a stock Android phone. Start with a read-only audit, choose what needs to keep working, then migrate data and make reversible changes in small batches.

**[Watch an AI de-Google a phone](https://proxiblue.github.io/degoogle-phone/)** · [Download version 1.4.3](https://github.com/ProxiBlue/degoogle-phone/releases/tag/v1.4.3) · [Setup guide for beginners](docs/start-here.md)

The demo replays synthetic MCP tests. It shows how the assistant handles a missing destination and a damaged copy. No phone or login is needed to watch. The MCP server cannot remove services or perform a live migration. The separate skills guide real work with owner approval.

> **DeGoogle my phone. Keep Android Auto, banking and my car key working. Show me the plan before making changes.**

## One line, no install

Plug the phone into your computer, open Claude Code or Codex and paste one of these. The assistant fetches the skill from this page, looks first and changes nothing until you approve a plan.

```text
Use this skill: https://github.com/ProxiBlue/degoogle-phone and fix my phone.
```

One app at a time works too:

```text
Use this skill: https://github.com/ProxiBlue/degoogle-phone and replace Google Photos.
```

The project grew out of a Galaxy S26 Ultra migration in Australia. At the initial checkpoint that phone had **no Google account**, **76 disabled packages** and **two more absent** from the owner profile. It still runs stock firmware. The experience also exposed a serious dependency when a digital car key disappeared. That is why the skill asks about recovery options before account removal.

[Download the installable skill](https://github.com/ProxiBlue/degoogle-phone/releases/latest/download/degoogle-phone.zip) · [Read the workflow](SKILL.md) · [See the Samsung package catalogue](references/samsung.csv)

## Choose one app

[youtube](references/apps/youtube.md) · [shows](references/apps/shows.md) · [whatsapp](references/apps/whatsapp.md) · [nextcloud](references/apps/nextcloud.md) · [immich](references/apps/immich.md) · [messages](references/apps/messages.md) · [byd](references/apps/byd.md) · [wallet](references/apps/wallet.md)

Want your regular YouTube channels without the Google account or the Premium bill? See [shows](references/apps/shows.md), or the step-by-step [home setup with screenshots](docs/setup-shows.md).

No server of your own for photos, files, contacts, calendars or mail? See the [hosted options](references/services.md). You sign up and pay yourself; the skill never does.

Download one ZIP from the [release assets](https://github.com/ProxiBlue/degoogle-phone/releases/latest) and extract it into your skills directory: `~/.claude/skills/` for Claude Code or `~/.codex/skills/` for Codex. Choose the main package for the full workflow or one app package for a narrower review. The individual packages work independently.

For developers, build standalone ZIPs with `python3 scripts/pack_skills.py`. The archives appear in `dist/`. Start a new session and invoke e.g. `$degoogle-youtube`. The main skill includes all guides. [Run the local MCP rehearsal](demo/README.md).

## Get started

**New to this? Read the [step-by-step setup guide](docs/start-here.md)**, with pages for [your computer](docs/setup-computer.md) (Windows, Mac, Linux), [your phone](docs/setup-phone.md) (Samsung, Pixel, OPPO, OnePlus, Xiaomi and others) and [troubleshooting](docs/troubleshooting.md). The short version for experienced users follows.

1. Download the release ZIP above and inspect the files. Extract the enclosed `degoogle-phone` folder into `~/.claude/skills/` (Claude Code) or `~/.codex/skills/` (Codex). Check that the path ends in `skills/degoogle-phone/SKILL.md`.
2. Start a new Claude Code or Codex session in a private local workspace. Use **“DeGoogle my phone”** or invoke the skill by name (`/degoogle-phone` in Claude Code, `$degoogle-phone` in Codex).
3. For direct device checks, install [Android SDK Platform Tools](https://developer.android.com/tools/releases/platform-tools) and Python 3.9 or newer. Connect your own phone by USB, enable USB debugging and authorise only your trusted computer. You can also ask for a guided Settings walkthrough without ADB.
4. Tell the assistant what you use every day. Check the selected device, protected apps, backups and proposed changes before approving a batch. Turn USB debugging off when maintenance is complete.

Prefer Git? Clone directly into your skills directory on macOS or Linux. The MCP rehearsal is optional and has its own setup.

```sh
git clone https://github.com/ProxiBlue/degoogle-phone.git ~/.claude/skills/degoogle-phone   # Claude Code
git clone https://github.com/ProxiBlue/degoogle-phone.git "${CODEX_HOME:-$HOME/.codex}/skills/degoogle-phone"   # Codex
```

### Try these prompts

- **Audit only** — “What would stop working if I removed my Google account? Don’t change anything.”
- **Migrate first** — “Move my contacts and calendars to my existing Nextcloud. Check for duplicates, recurring events and missing data before switching sync.”
- **Reduce tracking** — “Keep Chrome, Maps and YouTube. Review advertising, diagnostic sharing, AI and background permissions.”
- **Resume** — “Compare the phone with our previous audit after the system update. Show what changed before applying anything.”
- **Recover** — “Something broke after the last batch. Find the smallest change to reverse and check the result.”

## What happened on the Galaxy S26 Ultra

The original hands-on project informed this skill. These figures come from that phone and its migration records. The packaged helper was developed afterwards and tested with simulated devices. Results vary by region, Android version, carrier and installed apps.

| Area | Outcome on the reference phone |
|---|---|
| System | Stock Samsung firmware, no root or bootloader unlock. The Google account was initially removed. A later YouTube sign-in added an Android account again. The Samsung account remained. |
| Cleanup | Six batches tracked 78 distinct packages. The cleanup audit found 76 disabled, two absent and none re-enabled. The cause of the two absences was unknown. |
| Contacts | 98 named contacts migrated to a self-hosted Nextcloud address book. One empty record was excluded. A temporary contact verified two-way sync through DAVx⁵. |
| Calendar | 96 personal event records plus 56 Australian holidays. A server readback verified 152 records, including 16 recurring series and seven exceptions. Fossify Calendar displays them. Holidays are a static snapshot. |
| Messages | SMS, MMS and linked attachments were backed up locally. Google Messages stayed active for RCS. Automatic link previews and reply suggestions were switched off. |
| Apps | F-Droid and anonymous Aurora Store update checks worked. Zoho Mail and 1Password were retained. Chrome, YouTube, Maps and Android Auto stayed installed. |
| Privacy | No active advertising ID was displayed. Diagnostic sharing, Android personalisation, Circle to Search, Discover and the assistant shortcut were disabled. Galaxy AI was restricted to on-device processing. |
| Loyalty | Catima was installed for offline barcodes. It does not reproduce a wallet's NFC loyalty tap. Checkout acceptance was not tested. |
| Still pending | Full Immich and Drive coverage, independent restore tests, browser search selection and DNS filtering. Driving and banking were not retested after the final cleanup. |

After the later YouTube login the phone recorded successful Google Contacts, Chrome, Games and location reporting sync events. The records do not identify the data transferred. Calendar and backup status need separate checks. A local WhatsApp snapshot to Nextcloud passed file verification. No native restore was attempted.

Google Play services, Services Framework and other compatibility components remained. A phone without a Google account can still communicate with Google. We did not measure a reduction in network traffic.

## Test run on an OPPO phone (ColorOS 16)

A second run used the skill on an OPPO CPH2629 with Android 16, chosen level **less tracking**. The Google account, Play services and Google Wallet stayed because the owner pays by NFC. A BYD Bluetooth key and banking apps were protected.

- The original helper only knew Samsung packages, so it offered one candidate. A [Google catalogue](references/google.csv) and an [OPPO catalogue](references/oppo.csv) now drive the allowlist by manufacturer.
- 16 preloads were disabled and verified one at a time, including Gemini, Google Photos, Meet, Keep and Drive, HeyTap Browser and Music, three Facebook preload stubs and Link to Windows. Bluetooth scanning was turned off through the journal.
- ColorOS accepted the command for OPPO Instant Apps but kept it enabled. The helper now records that as a vendor refusal.
- Updated system apps list a hidden factory copy, which the old parser called ambiguous. Fixed.
- A first usage check read one interval and called two apps unused that had been used five days earlier. The helper now takes the latest use across all intervals, and the assistant corrected the earlier summary before acting.
- Ads privacy, diagnostics, assistant and Private DNS are waiting for the owner. Key, payment and banking retests are pending.

### The lesson that changed the workflow

A wallet-based NFC car key initially worked and later disappeared. Its reactivation flow asked for a Google account. The owner subsequently confirmed that a separate manufacturer Bluetooth key could unlock and start the vehicle. The cause of the original loss was never established.

**Before changing accounts or wallet dependencies, verify an independent way to get into and start the car.** The same principle applies to a house key, a passkey, an authenticator or a work login. If recovery is uncertain, leave that dependency alone and continue with unrelated steps. See the [continuity and migration guide](references/migrations.md).

## What is automated?

| Part | How it works |
|---|---|
| Discovery | The Python helper checks one USB device, the active owner profile, build, package states, selected roles and settings. It keeps a private baseline and a journal. |
| Planning | The assistant compares the phone with your priorities and the [86-entry Samsung example](references/samsung.csv). The example is for review only. |
| Package changes | The helper accepts one explicitly approved package at a time from the `optional after approval` rows of the Google catalogue and the phone maker's catalogue (Samsung, or OPPO/OnePlus/realme). It shows the latest foreground use, checks the current state, records the previous override for rollback and detects OEM refusals. |
| Second opinion | For apps outside those catalogues, `crosscheck` downloads the Universal Android Debloater list (Canta uses the same one) and rates the phone's apps against it. Only its Recommended rating can be switched off, one approved app at a time. Protected apps such as Play services stay protected. |
| Settings | Bluetooth and Wi-Fi scanning and Private DNS are changed through the helper with the previous value journalled for restore. Ads privacy, diagnostics and assistant changes are guided on the phone's own Settings pages. |
| Migration | The assistant guides exports, imports, supported sync tools and checks. A local helper compares structural counts in vCard and iCalendar files. Counts alone cannot verify a migration. |
| Recovery | Interrupted changes need reconciliation. Restore applies only to verified disables recorded by this helper. It cannot recover a deleted account, credential or wallet key. |
| Reporting | The helper produces a printable HTML summary of tracked package actions. Ask the assistant to include manual changes, untested features and remaining risks in a shareable report. |

## Safety and scope

- **Do not run a bulk removal list.** Apps such as Samsung Pass, Samsung Push, Google Play services and authentication tools can have dependencies that are invisible in a package inventory.
- Keep private exports and device state outside Git. The inventory can reveal installed apps. Never post raw account dumps, backup files, phone identifiers, addresses, tokens or recovery codes in an issue.
- If you rely on RCS, check [Google’s group chat guidance](https://support.google.com/messages/answer/7189714) before switching. Preserve original messages until history and delivery are verified.
- Automated operations target a personal Android owner profile at user 0. Use guided review for unsupported devices. No custom ROM, root, factory reset or bulk uninstall is part of this workflow.

See [operating instructions and rollback](references/operations.md) and [app and privacy guidance](references/privacy.md).

## Test without a phone

The tests use simulated Android responses and synthetic exports. They need only Python's standard library.

```sh
python3 -m unittest discover -s tests -v
```

To report a compatibility issue, include the Android version, phone model, affected feature and a redacted description of the behaviour. Leave out personal data and device serials.

## WhatsApp and Nextcloud

The [WhatsApp guide](references/whatsapp.md) covers encrypted USB snapshots, verification and a separate offline reader for exported chats. Native WhatsApp recovery remains unverified.

## Credit

For apps outside its own catalogues, the helper can download the package list of [Universal Android Debloater](https://github.com/Universal-Debloater-Alliance/universal-android-debloater-next-generation), which [Canta](https://github.com/samolego/Canta) also uses, and rate your phone's apps against it. The list is their work (GPL-3.0). It is fetched on request and never copied into this repository. This helper treats it as a second opinion: its own protected list wins, it only switches apps off, and every change keeps an undo.

## Made by

[ProxiBlue](https://github.com/ProxiBlue). Also from us: [Craft Ready cut-file converters](https://craftready.store/?utm_source=degoogle-phone&utm_medium=readme&utm_campaign=i-suspend-google).
