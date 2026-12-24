# Troubleshooting

Ask your assistant to **"run the setup check"**. It prints one of the messages below. Find it here and follow the fix.

| You see | What it means | Fix |
|---|---|---|
| **adb: not found on PATH** | The Android tools are missing, or your terminal can't find them. | Install them: [Windows](setup-computer.md#windows), [Mac](setup-computer.md#mac), [Linux](setup-computer.md#linux). Then **open a new terminal**. If the check says *Found it in …*, add that folder to your Path. |
| **No phone found** | The computer doesn't see the phone. | Try the cable that came with the phone (many cables only charge). Use a USB port directly on the computer, not a hub. Unlock the phone. Pick **File transfer** if the phone asks. Check [USB debugging](setup-phone.md#2-turn-on-usb-debugging) is on. On Windows, install the [USB driver](setup-computer.md#windows). |
| **unauthorized** | The phone hasn't allowed this computer yet. | Unlock the phone and tap **Allow** on *Allow USB debugging?*. No box? Developer options → **Revoke USB debugging authorisations**, then unplug and replug. |
| **offline** | The connection got stuck. | Unplug, replug, unlock. Still stuck? Restart the phone. |
| **no permissions** (Linux) | Linux won't let your user talk to the phone. | Install the extra package for your system from the [Linux table](setup-computer.md#linux), then unplug and replug, or log out and back in. |
| **More than one phone is ready** | Two phones are plugged in. | Tell the assistant which model to use, or unplug the other one. It never switches phones by itself. |
| **adb … did not answer** | The tools are stuck. | Run `adb kill-server`, then try again. |
| **Python … too old** | You need Python 3.9 or newer. | Install a newer one: [Windows](setup-computer.md#windows), [Mac](setup-computer.md#mac), [Linux](setup-computer.md#linux). |

## Other questions

**My banking app says developer mode is on.** Turn Developer options off after the session. See [When you finish](setup-phone.md#when-you-finish).

**The assistant says the vendor kept an app on.** Some makers (for example OPPO) block switching off certain apps. The assistant records it and moves on. That's expected, and nothing broke.

**Something stopped working after a batch.** Tell the assistant: *"Something broke after the last batch. Find the change to undo."* Every change in the results table has an undo command.

**A Google or Samsung account came back after I removed it.** Ask the assistant: *"Why is this account on my phone?"* It reads the phone's account log and tells you when the account was added and which app asked you to sign in, for example YouTube. Signing in to that app adds the account again.

**I changed phones, reset the phone or updated the system.** Tell the assistant. It starts a fresh check and does not replay old changes blindly.

**Is it safe to tick "Always allow from this computer"?** Only on your own computer. Anyone using that computer could then control the phone over USB while debugging is on. Revoke it when you finish.

**Do I need a Google or Samsung account to do this?** No. The default level keeps your accounts. Removing an account is a separate decision the assistant asks about at the end.
