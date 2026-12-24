# Start here: de-Google your phone with your AI

You plug your phone into your computer with a USB cable and ask your AI assistant to de-Google it. The assistant checks the phone, asks what must keep working, and only changes what you approve. Every change can be undone.

**Time:** about 15 minutes to set up, once.

## What you need

| | |
|---|---|
| A computer | Windows 10 or 11, a Mac, or Linux |
| A USB cable | One that carries data, not only charging. The cable that came with the phone is best. |
| Your Android phone | Unlocked by you. Not a work-managed phone. |
| An AI assistant that can run commands | [Claude Code](https://code.claude.com/docs/en/overview) or [Codex](https://developers.openai.com/codex) |

## Four steps

1. **[Set up your computer](setup-computer.md).** Install the Android tools, Python and your AI assistant.
2. **[Set up your phone](setup-phone.md).** Turn on USB debugging and allow your computer.
3. **Install the skill.** See [Install the skill](setup-computer.md#4-install-the-skill).
4. **Ask.** Open your assistant in an empty folder and say:

   > **De-Google my phone. Show me the plan before changing anything.**

The assistant runs a setup check first. If something is missing, it tells you what to fix and which page to read. Stuck? See [Troubleshooting](troubleshooting.md).

## Pick your level

Say which level you want, or let the assistant ask you.

| Level | What happens | Good for |
|---|---|---|
| **Less tracking** | Keeps your Google account. Turns off unused Google and maker apps, ads tracking, diagnostics and AI extras. | Most people. Lowest risk for banking, payments and car keys. |
| **No Google account** | Moves contacts, calendar and photos to your own service first, then removes the account. | People with Nextcloud, Immich or similar. |
| **Strict** | No account, and replacement apps for messages, browser, maps and app store. | Enthusiasts. Some things will stop working, such as tap-to-pay. |

Ask for de-Samsung (or de-OPPO, de-OnePlus) too. The assistant handles the maker's extras as well.

## Miss YouTube?

You can keep your regular channels without the Google account or the Premium bill. [Set up your shows at home](setup-shows.md) walks through one working setup with screenshots. Or ask your assistant: *"I want my YouTube shows without the Google account. What are my options?"*

## What you will see

- A **read-only check** first. Nothing changes.
- A **short plan** with questions about what must keep working: banking, car keys, payments, 2FA, work apps.
- Changes in **small batches**, only after you say yes.
- After each batch, a **results table** of exactly what changed and how to undo it.
- Your **"How de-Googled are you?" score** with a De-Google meter and a De-Samsung (or De-OPPO) meter. You can share your score on the leaderboard if you want to.

## What it never does

No rooting, no unlocking, no new operating system and no deleting apps. It does not read your messages, photos or passwords. It does not send anything anywhere without your say. Apps are switched off, not removed, so you can switch them back on.

## When you finish

[Turn USB debugging off again](setup-phone.md#when-you-finish). Some banking apps refuse to open while it is on.
