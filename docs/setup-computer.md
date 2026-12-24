# Set up your computer

You need four things: the Android tools (called **adb**), **Python**, an **AI assistant**, and the **skill**. Pick your system below.

- [Windows](#windows)
- [Mac](#mac)
- [Linux](#linux)
- [Install the skill](#4-install-the-skill)
- [Check it works](#5-check-it-works)

---

## Windows

Open **PowerShell**: press the Windows key, type `PowerShell`, press Enter. Paste each command and press Enter.

**1. Android tools**

```powershell
winget install Google.PlatformTools
```

No winget? Download [platform-tools for Windows](https://dl.google.com/android/repository/platform-tools-latest-windows.zip), unzip it to `C:\platform-tools`, then add that folder to your Path:
Start → type `environment variables` → **Edit the system environment variables** → **Environment Variables** → under *User variables* pick **Path** → **Edit** → **New** → `C:\platform-tools` → OK.

**2. Python**

```powershell
winget install Python.Python.3.12
```

Or install from [python.org](https://www.python.org/downloads/). If the installer asks, tick **Add python.exe to PATH**. On Windows the command is `py`.

**3. AI assistant**: Claude Code

```powershell
irm https://claude.ai/install.ps1 | iex
```

If you see `'irm' is not recognized`, you are in Command Prompt, not PowerShell. Codex users: follow the [Codex setup](https://developers.openai.com/codex).

**USB driver.** Most phones work straight away on Windows 10 and 11. If the phone is not found:
- **Samsung:** install the [Samsung Android USB driver](https://developer.samsung.com/android-usb-driver).
- **Pixel and most others:** install the [Google USB driver](https://developer.android.com/studio/run/win-usb).

Close PowerShell and open a new one so the new commands are found.

---

## Mac

Open **Terminal** (Applications → Utilities → Terminal).

**1. Android tools.** With [Homebrew](https://brew.sh):

```sh
brew install --cask android-platform-tools
```

No Homebrew? Download [platform-tools for Mac](https://dl.google.com/android/repository/platform-tools-latest-darwin.zip), unzip it into your home folder, and tell the assistant where it is.

**2. Python.** Type `python3 --version`. If your Mac offers to install developer tools, accept. You need 3.9 or newer.

**3. AI assistant**: Claude Code

```sh
curl -fsSL https://claude.ai/install.sh | bash
```

No drivers are needed on a Mac.

---

## Linux

**1. Android tools**

| System | Command |
|---|---|
| Ubuntu, Debian, Mint | `sudo apt install adb android-sdk-platform-tools-common` |
| Fedora | `sudo dnf install android-tools` |
| Arch | `sudo pacman -S android-tools android-udev` |

The extra package gives Linux permission to talk to phones. If the check below says **no permissions**, unplug and replug the phone, or log out and back in.

**2. Python.** Usually installed already: `python3 --version` should say 3.9 or newer.

**3. AI assistant**: Claude Code

```sh
curl -fsSL https://claude.ai/install.sh | bash
```

---

## 4. Install the skill

1. Download [degoogle-phone.zip](https://github.com/ProxiBlue/degoogle-phone/releases/latest/download/degoogle-phone.zip).
2. Unzip it into your assistant's skills folder:

| Assistant | Mac and Linux | Windows |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `%USERPROFILE%\.claude\skills\` |
| Codex | `~/.codex/skills/` | `%USERPROFILE%\.codex\skills\` |

3. Check the file ends up at `skills/degoogle-phone/SKILL.md`, not `skills/degoogle-phone/degoogle-phone/SKILL.md`.

Prefer git? `git clone https://github.com/ProxiBlue/degoogle-phone.git ~/.claude/skills/degoogle-phone`

## 5. Check it works

Make an empty folder for this phone, for example `my-phone`, and start your assistant there (`claude` or `codex`). Then [set up your phone](setup-phone.md), plug it in and say:

> **Check my phone setup for de-Googling.**

The assistant runs the skill's setup check. You can also run it yourself from the skills folder:

```sh
python3 degoogle-phone/scripts/phone.py doctor
```

(On Windows use `py` instead of `python3`.) When it says **Setup complete**, you are ready. Otherwise it names the problem and the page to read.

Keep this folder private. Don't put it in Dropbox, OneDrive, iCloud or Google Drive: the assistant keeps the list of changes there so it can undo them later.
