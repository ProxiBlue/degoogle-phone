# WhatsApp to Nextcloud on stock Android

This path preserves locally generated encrypted files without connecting a Google account to the copy process. WhatsApp still controls whether and how it can recover a chat history. A verified ZIP alone cannot guarantee recovery. Keep the working phone and existing backups intact.

## Check the phone

1. Select one authorised personal Android device by serial and verify its model and primary profile. Open WhatsApp → Settings → Chats → Chat backup. Record the last successful backup and selected destination privately. A scheduled time alone proves nothing. A manual backup may also upload to a configured cloud provider.
2. Check shared storage under Android/media/com.whatsapp/WhatsApp. Look for a nonempty Databases/msgstore.db.crypt* plus any increments and the Backups folder. Media alone does not contain the chat database. If files are absent, check again after the next local backup window. On the S26 Ultra case device the folders appeared overnight. The timing and format can vary.
3. Confirm the owner, destination account, retention and scope before transferring. Get separate approval for recurring copies, media or readable exports. Never collect keys or attempt to decrypt the database.
4. Use a new private Nextcloud folder without shared parents. Keep the directory layout and all increments together. Media needs a separate backup if wanted. Never mirror deletions from the phone.

## Verified USB method for a self-hosted Nextcloud administrator

The optional Python 3 helper uses a trusted workstation, ADB and an existing SSH host with a verified host key in ~/.ssh/known_hosts and permission to run Nextcloud's occ through sudo Docker. It needs files:mkdir, files:list, files:put and files:get. It was tested with Nextcloud 35.0.4. Do not grant admin rights just for this helper. A normal Nextcloud user can instead upload the two complete directories into a new dated folder and download them for comparison.

From the skill directory, substitute your own values. The first run creates a new WhatsApp Backups folder in the selected account. Omit --create-folder on subsequent runs. Never reuse a shared directory.

    python3 scripts/whatsapp_snapshot.py --serial "$SERIAL" --model "$MODEL" \
      --host "$SSH_HOST" --container "$NC_CONTAINER" --user "$NC_USER_ID" --create-folder

The helper only accepts recognised encrypted file paths, up to 128 MiB total. It reads each file twice, rejects changes, builds a ZIP in memory, copies it through SSH, downloads it and compares the archive and each member byte for byte. The ZIP itself adds no encryption. File names and sizes are visible. Identical sets reuse an existing snapshot. Changed sets get a new archive. The archive date is the workstation copy date. Check source dates separately. There is no automatic pruning. Maintain a second independent backup.

USB automation requires the workstation to be running and the exact phone connected with debugging authorised. Restrict trust to your own workstation. Schedule only with explicit ongoing consent. Check successful copies regularly. To stop, disable the chosen scheduler and revoke debugging trust when no longer needed.

## Recovery checks

Download a copy into a private folder and verify its integrity. Preserve the originals, including prior snapshots. A ZIP cannot be selected directly as a WhatsApp cloud restore. Check [WhatsApp's current recovery guidance](https://faq.whatsapp.com/589979312881396/?cms_platform=android) before attempting a restore. Re-registering a number can disrupt the active phone. Never uninstall, clear data or activate another primary device as a test without a separate recovery plan and approval. Verify chats and media in WhatsApp before calling recovery successful.

## Optional readable archive

Use [WhatsApp's Export chat](https://faq.whatsapp.com/1180414079177245/?cms_platform=android) on selected conversations. Choose without media for text and save privately. Exports can omit older messages. Extract the UTF-8 .txt files from any export ZIP into their own folder. These readable copies expose participants and messages to anyone with access, including server administrators and indexers. They cannot be imported as WhatsApp backups.

    python3 scripts/whatsapp_reader.py "/private/chat-exports" "/private/new-reader"

The destination must be new. The tool processes every top-level .txt file in the source. Open index.html locally to filter lines across chats. Download it first if stored in Nextcloud. No web server or network is required. Each .eml is a local message containing one export, with a placeholder sender and no recipient. Open it in a compatible email reader. Nothing is sent. Importing into a synced mailbox can upload it to the mail provider.

For search within Nextcloud, store approved text exports in a separate, unshared folder. Search within an opened text file or use an explicitly configured content index. Filename search alone does not search messages. Test indexing with dummy content before entrusting real conversations. Never add private exports to this repository.
