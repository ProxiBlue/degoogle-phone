# Hosted options for owners with no server

Use when the owner wants to move photos, files, contacts, calendars or mail off Google and has no Immich, Nextcloud or mail service of their own. Offer two or three rows that fit what they said matters. Never offer the whole page.

- The owner chooses, signs up and pays in private. Never create an account, start a trial, enter payment details or accept terms for them.
- Keep an existing non-Google provider if they have one. Do not suggest a switch they did not ask for.
- Prices and limits were read on each provider's own pages on 2026-12-24. They change. Read the provider's pricing page again before quoting a figure, and say which currency it is in.
- Rows that work with this skill's own guides come first.
- After sign-up, go back to the matching guide and run its sample, backup and restore checks. A paid host does not replace the owner's own second copy.
- Keep the Google copy, subscription and login until the owner has checked the new copy.

## Photos

| Service | Fits | Lowest paid plan | Know before choosing |
|---|---|---|---|
| [PixelUnion](https://pixelunion.eu/) | Hosted Immich, so the Immich guide applies and the Immich app from F-Droid works. Imports Google Takeout files in the browser. | 150 GB €2.95 a month. Free 16 GB. Every plan can add family members. | Encrypted on the server only, not end to end: the host holds the keys. Data in Germany with a copy in Finland. |
| [Ente Photos](https://ente.com/) | End-to-end encrypted, files and metadata. Open source app and server. On F-Droid and Play. Takeout import through its desktop app. | 50 GB US$2.49, 200 GB US$4.99, 1 TB US$9.99 a month. Five family members included. | Own apps only, no Immich or WebDAV. A free account is deleted after 12 months without use. |
| [Proton Drive](https://proton.me/drive) | Owners who already use Proton. End-to-end encrypted, camera backup in the app. | Paid plans start at 200 GB. Free 5 GB. Price not confirmed here: read its pricing page. | Not on F-Droid. Google Photos comes in through Takeout and a computer upload. |

More hosted Immich, each with a catch:

| Service | Fits | Lowest paid plan | Know before choosing |
|---|---|---|---|
| [CoreHost](https://corehost.io/apps/immich) | Immich run for the owner with a server region in Australia (also the USA and Poland). An Australian business. Daily backups, files reachable over SFTP. | US$3.90 a month with 20 GB, plus US$1.20 for each extra 25 GB. About US$13.50 a month for 200 GB. | No face recognition and no smart search: it runs Immich without machine learning. A small team. |
| [PikaPods](https://www.pikapods.com/) | The owner gets their own Immich and is its admin. Face recognition and search are on. Data in Germany or Finland, or the USA. | From US$6.80 a month with 10 GB. The price for more storage was not readable here. | The owner must set up their own backup. The host's backups are for its whole server, not for restoring one customer. |
| [ImmichCloud](https://immichcloud.com/) | Storage plans like PixelUnion, any number of users, servers in Spain. | 75 GB €1.99, 250 GB €3.99, 1 TB €7.99 a month. | New in late 2026. Names no company. Runs a changed Immich. Gives no detail on backups. Check it again before trusting a whole library to it. |

Immich has no official hosted service. Every host here is a separate company, not run or endorsed by the Immich project. Do not use the Immich name or logo to promote one.

Also seen: Filen (end-to-end encrypted, no Google import, a free account is deleted after 3 months without a login), pCloud (private encryption is a paid extra), Stingle Photos (one Android release between October 2023 and July 2026).

## Files

| Service | Fits | Lowest paid plan | Know before choosing |
|---|---|---|---|
| [Hetzner Storage Share](https://www.hetzner.com/storage/storage-share/) | A managed Nextcloud with the owner as its admin. The Nextcloud guide applies, so one account covers files, contacts and calendars. | 1 TB €4.29 a month before VAT, no minimum term, unlimited users. | Not end-to-end encrypted. The owner runs the admin settings. Sign-up can ask for ID or prepayment. Data in Germany. |
| [The Good Cloud](https://thegood.cloud/) | Managed Nextcloud with less to set up. WebDAV, CalDAV and CardDAV. | 2 TB €9.99 a month paid yearly. A plan for up to 5 people at the same price. | Encrypted on the server only. No refund for unused time. Data in the Netherlands. |
| [Proton Drive](https://proton.me/drive) | End-to-end encrypted. Imports Google Drive directly. | Paid plans start at 200 GB. Price not confirmed here: read its pricing page. | No WebDAV found, so it works through its own apps only. |
| [Filen](https://filen.io/) | End-to-end encrypted, open source apps, data in Germany. | Price not confirmed here: read its pricing page. | No Google import. No family plan found. |

Nextcloud's F-Droid app has no push notifications, because push needs Google Play services. File sync and automatic photo upload still work.

## Contacts and calendar

The Nextcloud guide needs CalDAV and CardDAV with DAVx⁵. These have both:

| Service | Fits | Lowest paid plan | Know before choosing |
|---|---|---|---|
| A Nextcloud host from Files | One account for files, contacts and calendars. | See Files. | See Files. |
| [mailbox.org](https://mailbox.org/en/) | Mail, calendar and address book in one account. | Light, €1 a month, yearly payment only, 2 GB mail. | Calendar and contacts are not end-to-end encrypted. |
| [Posteo](https://posteo.de/en) | As above. The address book and calendar can be encrypted with the owner's password. No personal details at sign-up. | €1 a month. | No family plan. No free trial. |
| [Fastmail](https://www.fastmail.com/) | One-step import of Google contacts and calendars. | Individual, A$9 a month. | The cheaper Basic plan has no CalDAV, CardDAV or IMAP. An Australian company, but the data sits in the USA or the EU. |

These do **not** work with DAVx⁵:

- **Proton Calendar** has no CalDAV. Its own app only.
- **Tuta** has no CalDAV or IMAP. Its apps are on F-Droid and get push without Google.
- **EteSync** is end-to-end encrypted and on F-Droid. It adds its own sync account to Android in place of DAVx⁵. About US$2 a month paid yearly.

## Mail

| Service | Fits | Lowest paid plan | Know before choosing |
|---|---|---|---|
| [Fastmail](https://www.fastmail.com/) | Easiest move: imports Gmail directly, works with any mail app, family plans. | Individual, A$9 a month. | Not end-to-end encrypted. Play only. |
| [Proton Mail](https://proton.me/mail) | Free plan, Gmail import, message bodies end-to-end encrypted. | Mail Plus. Price not confirmed here: read its pricing page. | Subject lines are not end-to-end encrypted. Other mail apps need a desktop bridge on a paid plan. Push on Android uses Google Play services. |
| [Tuta](https://tuta.com/) | Encrypts subject lines too. On F-Droid. Push without Google. | €3 a month paid yearly. | No IMAP, so its own apps only. No direct Gmail import on that plan. |
| [Posteo](https://posteo.de/en) | €1 a month, standard IMAP, calendar and contacts included. | €1 a month. | Web mail and standard apps, no app of its own. |
| [mailbox.org](https://mailbox.org/en/) | €1 a month, standard IMAP, calendar and contacts included. | Light, €1 a month, yearly payment only. | Fixed terms cannot be cut short. |

## Data kept in Australia

Two options were found: CoreHost for photos (see Photos) and Serversaurus for the rest. [Serversaurus](https://serversaurus.com.au/) hosts Nextcloud in Australian data centres for A$49.95 a year with 1 GB, plus A$0.30 for each extra GB a month. That is about A$64 a month for 200 GB, so it suits contacts, calendars and documents, not a photo library. For photos in Australia see CoreHost under Photos. Its mail service is A$2 a mailbox a month and needs the owner's own domain.

## Not checked

- Whether each app works on a phone with Google Play services switched off. Only Tuta says it does. Test on the owner's phone before switching Play services off.
- Security breaches, and the contents of the audit reports the providers mention.
- Prices in currencies other than the one shown, and the tax added at checkout.
- Whether a provider's Google import brings albums, shared items and edits across intact. Use the guide's sample check.
