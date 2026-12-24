# YouTube shows without Google

Use when the owner wants to drop YouTube Premium, watch their regular channels without a Google account, or build a home library of their shows that works on phone, TV and browser.

1. Ask what should go: the Premium bill, the adverts, the Google account on the device, or YouTube itself. Ask where they watch (phone, TV or TV box model, computer), who else watches, and whether a computer at home stays switched on. Keep Premium, the YouTube app and the login until step 7 passes.
2. Ask the owner to export in private at Google Takeout: YouTube only, history and subscriptions only, history format JSON. Run `python3 scripts/shows.py EXPORT --out FOLDER`, with FOLDER outside any project repository. It reads the export offline and lists channels by plays. The list is private: no tickets, reports or commits. If recent months are thin, ask whether watch history was paused or the TV uses another account before trusting it.
3. Sort the list with the owner into rows they would know from a TV screen, such as news, comedy and science. Mark each channel keep, maybe or drop. For each keep, look for the maker's own outlet first: their site, a podcast feed, a broadcaster's app, Nebula or PeerTube.
4. Offer the routes below, easiest first. They stack. Name the catch of each. Offer two or three, never the whole page.
5. Set up one route on one device with three keep channels. Add `--feeds` in step 2 for a feed list (`feeds.opml`) that feed readers import.
6. Let the owner use it for a week next to YouTube. Note what they went back to YouTube for.
7. Check on every device they named: a new episode shows up, a half-watched episode resumes on a second device, watched marks agree, and storage stays under the agreed cap. Report what was tested by the owner, what was only seen in settings and what is unknown.
8. Only the owner cancels Premium, signs out or removes the app. For what a sign-in or sign-out does to the phone's Google account, use the YouTube sign-in guide.

## Routes

| Route | The owner gets | Needs | Catch |
|---|---|---|---|
| Same videos, no account | [NewPipe](https://f-droid.org/en/packages/org.schabi.newpipe/) on the phone, [SmartTube](https://github.com/yuliskov/SmartTube) on an Android TV box, [FreeTube](https://github.com/FreeTubeApp/FreeTube) on a computer. Subscriptions live in the app. No Google account, no Play services. | Nothing to host. | Each device keeps its own list and watched marks. These apps break when YouTube changes. NewPipe is not on Play. SmartTube is on no store and does not run on phones. |
| One feed in Nextcloud | The Nextcloud [News](https://apps.nextcloud.com/apps/news) app holds one feed per channel. New and read marks sync between browser and phone. A tap opens the video in the app from the first route. | The owner's Nextcloud with News and system cron. A [phone client](https://f-droid.org/en/packages/de.luhmer.owncloudnewsreader/). | A feed, not a player. No resume point. TV not covered. YouTube's feed address refuses requests at times, so a large import can drop feeds: count them after the import and add the missing ones later. |
| Home library | A fetcher saves new episodes of chosen channels to a folder. A media server shows them as series on phone, TV and browser, with watched marks and resume kept on the server. | A computer that stays on, disk space, Docker. | Saving videos breaks YouTube's terms, see Limits. Upkeep is the owner's. |
| Other places | The maker's site or podcast feed, a broadcaster's app, [Nebula](https://nebula.tv/), [PeerTube](https://f-droid.org/en/packages/org.framasoft.peertube/). | Nothing to host. | Only some channels are there. Nebula is paid. |

Two more, each keeping something of Google's: [iSponsorBlockTV](https://github.com/dmunozv04/iSponsorBlockTV) runs at home, leaves the normal YouTube TV app in place, skips sponsor segments and presses skip on adverts. [Grayjay](https://grayjay.app/) is one app for Android and computers that follows makers across several video sites.

## Home library parts

Pick one fetcher and one server. Keep a server the owner already runs.

| Part | Choice | Fits | Know before choosing |
|---|---|---|---|
| Fetcher | [TubeSync](https://github.com/meeb/tubesync) | Web page to add channels. Tells Plex or Jellyfin when new files land. | Runs in a container. Its page has no password until the owner sets one. The first check of a channel reads its whole list, even when only new episodes are kept. |
| Fetcher | [ytdl-sub](https://github.com/jmbannon/ytdl-sub) | One text file lists the channels. Writes names and artwork that Jellyfin, Plex, Kodi and Emby read with no plugin. | No web page. Someone edits the file. |
| Fetcher and player | [Tube Archivist](https://github.com/tubearchivist/tubearchivist) | Its own searchable web player, with add-ons for Jellyfin and Plex. | Wants 2 GB of memory for a small library and 4 GB for a large one. |
| Fetcher | [Pinchflat](https://github.com/kieraneglin/Pinchflat) | Simplest to set up. Can delete old episodes on its own. | Last release was September 2025. Check it still works before choosing. |
| Server | [Jellyfin](https://jellyfin.org/downloads/clients/) | Free and open source. Apps for Android and Android TV on F-Droid and Play, plus iOS and Roku. | No account with any company. |
| Server | Plex | Owners who already run it. | Closed source. Apps on Play. |

- Set a cap before the first download. Two hours of new video a day at 3 Mbps is about 2.7 GB a day: 19 GB for a week kept, 81 GB for a month, 243 GB for three months.
- Give each row its own keep time: days for news, weeks for comedy, months for documentaries. Favourites stay until the owner removes them.
- Put the files on the computer that runs the server, so playing at home does not pass through a second machine.
- Start with three channels and new episodes only. Never fetch a whole back catalogue unasked.
- Simplest start: name files by date and title, and use a plain video library on the server. Series with season and episode numbers need more setup.
- The server's own login or PIN stays with the owner. The owner adds the library that points at the fetcher's folder.
- Keep the fetcher's page on the home network. Give it a memory and processor cap when the computer also runs other services.

## Where Nextcloud fits

Nextcloud is the feed and the storage, not the player. Its Files app plays a video but keeps no watched marks and has no TV app. The media server can read a folder that Nextcloud also shows, so one copy serves both. [Folder Video Player](https://apps.nextcloud.com/apps/folder_video_player) says it resumes across devices inside Nextcloud. Its first release was on 2026-12-18: test it before relying on it.

## Limits

- [YouTube's terms](https://www.youtube.com/static?template=terms) do not allow downloading or automated access without permission. Tell the owner in plain words before the home library route. The choice is theirs. Never share or re-upload what was saved.
- Never enter the owner's Google login into a third-party app. The routes above work without one.
- Install SmartTube only from its own repository. Its README says its signing keys may have been compromised once and were replaced.
- Makers earn from adverts and Premium views. Point out memberships and the maker's own site for the channels the owner values most.
- Facts here were read on each project's own pages on 2026-12-24. Check the release date of any tool again before installing it.

## Not checked

- Whether NewPipe, SmartTube or FreeTube import the Takeout subscriptions file directly. Look in each app's settings.
- Prices for Nebula and Plex.
- How each fetcher copes when YouTube blocks or slows downloads.
- Whether date-based episode numbers clash on the server for channels that post several clips a day.
