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

## How the home library works

```mermaid
flowchart TB
  subgraph once["Once, with the owner"]
    EXPORT["Takeout export<br/>history and subscriptions"] --> TALLY["shows.py<br/>channels by plays"] --> KEEP["Keep list<br/>three channels to start"]
  end

  KEEP --> LIST
  KEEP --> OPML

  subgraph home["Home computer, once a day"]
    LIST["Channel list<br/>one line and one keep time each"] --> FETCH["Fetcher<br/>new episodes only"]
    FETCH -->|"saves new, deletes old"| FOLDER["Shows folder<br/>show, season, episode"]
    FOLDER --> SERVER["Media server<br/>watched marks and resume"]
  end

  subgraph feed["Feed, optional"]
    OPML["feeds.opml"] --> NEWS["Nextcloud News<br/>what is new, all channels"]
  end

  YT(["YouTube<br/>public channel pages"]) -.->|"no Google account"| FETCH
  YT -.-> NEWS

  subgraph watch["Watch anywhere"]
    TV["TV box"]
    PHONE["Phone"]
    WEB["Browser"]
  end

  SERVER --> TV
  SERVER --> PHONE
  SERVER --> WEB
  NEWS --> PHONE
  NEWS --> WEB
```

| Step | When | Who | What happens |
|---|---|---|---|
| 1 | Once | Owner and assistant | The owner exports from Takeout. `shows.py` lists channels by plays. The owner picks what to keep. |
| 2 | Once | Assistant, after the owner agrees | The fetcher goes on the home computer with a channel list, a keep time per channel and a memory cap. A test run without downloads comes first. |
| 3 | Once | Owner | Adds one series library in the media server, pointing at the shows folder. Their login, their click. |
| 4 | Daily | Fetcher | Reads each channel from the newest episode back and stops at the first one older than the keep time. Saves what is new as show, season by year, episode by date. Pauses between requests. |
| 5 | Daily | Fetcher | Deletes episodes older than the keep time. |
| 6 | After a run | Media server | Finds the new files. Every device shows the same list, watched marks and resume point. |
| 7 | Any time | Owner | Watches on TV, phone or browser. The feed lists new videos from channels that are not saved. |
| 8 | On change | Owner or assistant | Edits one line in the channel list, then runs the test without downloads. |

Nothing here signs in to Google, and nothing saved leaves the home.

One working build of this, step by step with screenshots, config files and measured sizes: [Set up your shows at home](../../docs/setup-shows.md). It uses ytdl-sub, Plex and Nextcloud News. Show it to the owner before step 5 and follow it when their parts match.

## Home library parts

Pick one fetcher and one server. Keep a server the owner already runs.

| Part | Choice | Fits | Know before choosing |
|---|---|---|---|
| Fetcher | [ytdl-sub](https://github.com/jmbannon/ytdl-sub) | New episodes only. One text file lists the channels. Stops at the first episode older than the keep time and deletes past it. Its container runs itself on a schedule. Writes names and artwork that Jellyfin, Plex, Kodi and Emby read with no plugin. | No web page and no open port. Someone edits the file. Do not cap downloads per run with its recent-only preset: in one test that run ended in an error and saved nothing. |
| Fetcher | [TubeSync](https://github.com/meeb/tubesync) | Web page to add channels. Small channels or whole archives. Tells Plex or Jellyfin when new files land. | Its page has no password until the owner sets one. The first check reads every old episode before the first download. In one test on a small home computer that took over a minute and a half per episode, oldest first: hours for a few hundred videos, days for thousands. |
| Fetcher and player | [Tube Archivist](https://github.com/tubearchivist/tubearchivist) | Its own searchable web player, with add-ons for Jellyfin and Plex. | Wants 2 GB of memory for a small library and 4 GB for a large one. |
| Fetcher | [Pinchflat](https://github.com/kieraneglin/Pinchflat) | Simplest to set up. Can delete old episodes on its own. | Last release was September 2025. Check it still works before choosing. |
| Server | [Jellyfin](https://jellyfin.org/downloads/clients/) | Free and open source. Apps for Android and Android TV on F-Droid and Play, plus iOS and Roku. | No account with any company. |
| Server | Plex | Owners who already run it. | Closed source. Apps on Play. |

- Set a cap before the first download. Two hours of new video a day at 3 Mbps is about 2.7 GB a day: 19 GB for a week kept, 81 GB for a month, 243 GB for three months.
- Give each row its own keep time: days for news, weeks for comedy, months for documentaries. Favourites stay until the owner removes them.
- Put the files on the computer that runs the server, so playing at home does not pass through a second machine.
- Start with three channels and new episodes only. Never fetch a whole back catalogue unasked.
- Use the fetcher's by-date series naming and a series library on the server: season is the year, episode is month, day and a counter, so several clips on one day do not clash.
- Ask for H.264 video with AAC sound at 1080p first. Most TV boxes play that without the server converting it.
- Run a channel without downloads first, then with a short window. The first real run of a busy channel can take an hour.
- The server's own login or PIN stays with the owner. The owner adds the library that points at the fetcher's folder.
- In Plex the library type is TV Programmes (TV Shows in US English), the agent is Plex Personal Media and "Use local assets" stays on. The other agent, Plex Series, tries to match channels against real TV series.
- A busy channel's first run reads the whole video list before the first download. In one test that took about five minutes for 7,600 videos. Later runs stop at the first episode already saved.
- Keep a fetcher's web page on the home network. Give the fetcher a memory and processor cap when the computer also runs other services.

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
- How each media server orders and labels by-date episodes on TV and phone apps. Seen in Plex's web page only: one season per year, episodes listed as "Episode 121701" and titled with the date.
- Which of Plex's library scan settings picks up each day's new episodes soonest. Show posters appeared a few minutes after the first scan, not at once.
