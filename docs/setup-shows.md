# Set up your shows at home

Your regular YouTube channels on TV, phone and browser, with no Google account and no Premium bill. A small program at home saves each new episode of the channels you pick. Your media server shows them as series, and remembers what you watched and where you stopped. A feed in Nextcloud lists what is new on every other channel you follow.

This page is one working setup, written down as it was built on 2026-12-24. Other fetchers, servers and routes with nothing to host are in the [shows guide](https://github.com/ProxiBlue/degoogle-phone/blob/main/references/apps/shows.md).

```mermaid
flowchart LR
  YT(["YouTube<br/>public channel pages"]) -.->|"no account"| FETCH["ytdl-sub<br/>once a day"]
  FETCH --> FOLDER["Shows folder"]
  FOLDER --> PLEX["Plex<br/>watched marks, resume"]
  PLEX --> SCREENS["TV, phone, browser"]
  YT -.-> NEWS["Nextcloud News<br/>what is new"]
  NEWS --> SCREENS
```

| Part | What we used | Job |
|---|---|---|
| Fetcher | [ytdl-sub](https://github.com/jmbannon/ytdl-sub) 2026.12.10 in Docker | Saves new episodes once a day and deletes old ones |
| Server | Plex, already running on the same computer | Shows the episodes as series on every device |
| Feed | Nextcloud 35 with the [News](https://apps.nextcloud.com/apps/news) app 30 | One list of new videos from all your channels |
| Phone | [Nextcloud News](https://f-droid.org/en/packages/de.luhmer.owncloudnewsreader/) from F-Droid, plus the Plex app | Feed and player |

The computer was a small home server running Home Assistant OS. Any computer that stays on and runs Docker will do. Jellyfin works in place of Plex: ytdl-sub writes names and artwork that both read.

## Before you start

- **Saving videos breaks [YouTube's terms](https://www.youtube.com/static?template=terms).** They do not allow downloading or automated access without permission. The choice is yours. Never share or re-upload what you save.
- Keep Premium, the YouTube app and your login until you have used the new setup for a week.
- You need a computer that stays on, Docker on it, free disk space and a media server. Nextcloud is optional: it only gives you the feed.
- Nothing here asks for your Google login. Never type it into any of these tools.
- Start with three channels and new episodes only.

## 1. Pick three channels

Export your YouTube history and subscriptions from Google Takeout (YouTube only, history format JSON). Then let the skill's script list your channels by plays. It works offline.

```
python3 scripts/shows.py takeout.zip --out ~/shows-private --feeds
```

It writes `channels.csv` (with each channel's ID) and `feeds.opml` (for step 8) into a private folder. The script refuses a folder inside a project repository. Pick three channels to start: one you watch daily, one weekly and one now and then.

## 2. Make two folders

One folder for the fetcher's settings and one for the episodes. Put the episodes on the computer that runs the media server, in a place the server can read.

```
mkdir -p /srv/shows/config /srv/media/shows/tv
```

Use your own paths. On our computer the media server saw the episode folder as `/media/shows/tv`.

## 3. Add the fetcher

Save this as `/srv/shows/compose.yaml`:

```yaml
name: home-shows
services:
  ytdl-sub:
    image: ghcr.io/jmbannon/ytdl-sub:2026.12.10
    container_name: shows_ytdl_sub
    restart: unless-stopped
    environment:
      TZ: Etc/UTC            # your own time zone
      PUID: "1000"           # the user that owns the two folders
      PGID: "1000"
      CRON_SCHEDULE: "30 17 * * *"   # once a day at 17:30
    volumes:
      - /srv/shows/config:/config
      - /srv/media/shows/tv:/tv_shows
    mem_limit: 1000m
    cpus: 2.0
    logging:
      driver: json-file
      options:
        max-size: "10m"
        max-file: "3"
```

Start it:

```
cd /srv/shows && docker compose up -d
```

- The container opens no port and has no web page.
- Once a day is enough. More runs raise the chance that YouTube slows you down.
- The memory and processor caps protect other services on the same computer. Ours used 14 MiB idle and about 150 MiB while downloading.
- Home Assistant OS has no `docker compose` in its shell. We ran the same file through the Docker command-line image: `docker run --rm -i -v /var/run/docker.sock:/var/run/docker.sock -v "$PWD:$PWD" -w "$PWD" docker:28.3.3-cli docker compose up -d`. There the folders live under `/mnt/data/supervisor/share` and `/mnt/data/supervisor/media`.

## 4. List your channels

Save this as `/srv/shows/config/subscriptions.yaml`. The names here are examples. Take each channel ID from `channels.csv`.

```yaml
__preset__:
  overrides:
    tv_show_directory: "/tv_shows"
    only_recent_date_range: "14days"
    only_recent_max_files: 0
  format: "bv*[vcodec^=avc1][height<=1080]+ba[ext=m4a]/b[ext=mp4][height<=1080]/bv*[height<=1080]+ba/b[height<=1080]"
  output_options:
    info_json_name: ""

Plex TV Show by Date | Only Recent:
  = Science:
    "~Space Hour":
      url: "https://www.youtube.com/channel/CHANNEL_ID"
      only_recent_date_range: "2months"
  = Comedy:
    "~Late Desk":
      url: "https://www.youtube.com/channel/CHANNEL_ID"
      only_recent_date_range: "7days"
    "~Weekly Desk":
      url: "https://www.youtube.com/channel/CHANNEL_ID"
      only_recent_date_range: "14days"
```

| Line | What it does |
|---|---|
| `Plex TV Show by Date \| Only Recent` | Names files so the server reads them as a series: the season is the year, the episode is month, day and a counter. Fetches only recent episodes and deletes older ones. |
| `only_recent_date_range` | The keep time. Days for news, weeks for comedy, months for documentaries. |
| `only_recent_max_files: 0` | No cap on the number of episodes. The keep time is the cap. |
| `format` | H.264 video with AAC sound at 1080p or lower first. Most TV boxes play that without the server converting it. |
| `info_json_name: ""` | Turns off a metadata file per episode. On a busy channel that file was about 35 MB each. |
| `= Science:` | The genre shown in the server. |

## 5. Test, then run once

Test without downloading. It prints what a real run would save.

```
docker exec -u abc -w /config shows_ytdl_sub ytdl-sub --dry-run sub
```

Then either wait for the daily run or start the same job by hand:

```
docker exec -d -u abc -e HOME=/config shows_ytdl_sub /config/.cron_wrapper
```

The log is `/srv/shows/config/.cron.log`. The first run of a busy channel is slow at the start: for a channel with about 7,600 videos the fetcher read the whole video list first, which took about five minutes, before the first episode arrived. It pauses between downloads and between channels on purpose. Later runs stop at the first episode they already have.

Episodes land like this:

```
/srv/media/shows/tv/
  Space Hour/
    poster.jpg
    fanart.jpg
    Season 2026/
      s2026.e112701 - Episode title.mp4
      s2026.e112701 - Episode title-thumb.jpg
```

## 6. Add the library in Plex

Sign in to Plex yourself. Your Plex login and PIN stay with you. In the left sidebar, point at your server's name and choose **Add library**.

**Type.** Choose **TV Programmes** (called **TV Shows** in US English). Give it a name, such as Shows.

![Plex Add Library, step 1: TV Programmes selected and the name Shows](images/shows-plex-1-type.png)

**Folder.** Choose **Browse For Media Folder** and enter the episode folder as the server sees it.

![Plex Add Library, step 2: the shows folder added](images/shows-plex-2-folder.png)

**Advanced.** Set **Agent** to **Plex Personal Media**. The other choice, Plex Series, tries to match your channels against real TV series. Further down, keep **Use local assets** ticked so Plex reads the artwork the fetcher saved. Then choose **Add Library**.

![Plex Add Library, step 3: Agent set to Plex Personal Media](images/shows-plex-3-agent.png)

Two choices to make on that page:

- **Visibility.** We left it on "Include in home screen and global search". ytdl-sub's own guide suggests excluding the library from both, so clips do not fill your home screen.
- **Episode sorting.** We left it on "Oldest first". Pick "Newest first" if you want today's episode at the top.

## 7. Check what Plex shows

After the scan each channel is one show, with one season per year. In our library a show's season read "Season 2026". An episode was listed as "Episode 121701" (17 December, first clip of the day) and titled with the date and the video's title. Episode pictures appeared at once. Show posters were blank at first and appeared a few minutes later with nothing done by us.

Plex only lists new episodes after it scans the folder again. While our first run was still saving, the folder held 18 episodes of one show and Plex listed 14. In Plex's settings, under Library, check that it scans your library automatically or on a timer.

Play an episode on one device, stop halfway and open it on another. It should offer to resume. Mark one as watched and check the mark on the second device.

## 8. Add the feed in Nextcloud

The feed lists new videos from every channel you follow, including the ones you do not save. It is a list, not a player.

1. Install the News app. As the Nextcloud administrator: Apps, search for News, install. Or on the server: `php occ app:install news`.
2. News needs Nextcloud's background jobs set to **Cron** (Administration settings, Basic settings).
3. Import `feeds.opml` from step 1 for your user: `php occ news:opml:import YOUR-USER feeds.opml`. The News page also has an import button in its settings.
4. Count the feeds after the import. YouTube's feed address refuses requests at times, so a large import can drop some. Add the missing ones later.

We put all channels in one News folder called Shows, by wrapping the feeds in one folder inside the OPML file before the import. Our import brought in 31 feeds.

## 9. Add the phone

1. Install [Nextcloud News](https://f-droid.org/en/packages/de.luhmer.owncloudnewsreader/) from F-Droid. If an assistant installs it for you over USB, it should download the file from F-Droid and check F-Droid's signature on it first.
2. Open it, enter your Nextcloud address and log in yourself.
3. Install your media server's app for playing the saved episodes. Plex's app is on Play. Jellyfin's is on F-Droid too.

For videos from channels you do not save, a no-account player such as [NewPipe](https://f-droid.org/en/packages/org.schabi.newpipe/) can open the link from the feed.

## 10. Use it for a week

Watch this way for a week, next to YouTube. Note what you went back to YouTube for. Then check:

- A new episode shows up the day after it is published.
- A half-watched episode resumes on a second device.
- Watched marks agree between devices.
- The episode folder stays under the disk space you set aside.

Only then decide about Premium, the YouTube app and the Google login. Only you cancel or sign out.

## Change or undo

| To | Do |
|---|---|
| Add or drop a channel | Edit one entry in `subscriptions.yaml`, then run the test from step 5. |
| Keep episodes longer or shorter | Change that channel's `only_recent_date_range`. |
| Stop fetching | `docker compose down` in `/srv/shows`. The saved episodes stay. |
| Remove everything | Stop the fetcher, delete the library in Plex, then delete the two folders. |
| Remove the feed | Delete the feeds in News, or remove the News app. |

## What we measured

One first run on a small home computer, three channels:

| | |
|---|---|
| Reading the video list of a channel with about 7,600 videos | About 5 minutes, once |
| A daily comedy show, clips from the past 7 days | 18 episodes, 2.0 GB |
| A science channel, 2 months | 1 episode, 221 MB |
| A weekly show, 14 days | Nothing published in that time, so nothing saved and no folder made |
| The next daily run, started by the schedule | About 4 minutes. It stopped at the first episode it already had and saved nothing new |
| Errors or refused requests in the log, both runs | None |
| Fetcher memory | 14 MiB idle, about 150 MiB downloading |

## Not checked

- Which of Plex's scan settings picks up each day's new episodes soonest.
- Resume and watched marks on a TV box and in the phone app.
- Logging in and reading the feed in the phone app.
- Whether a tap in the phone's feed opens NewPipe directly.
- What happens when a run is still going at the next start time.
- A daily run that deletes episodes past their keep time. Ours had none that old yet.
- Jellyfin with these same files.
