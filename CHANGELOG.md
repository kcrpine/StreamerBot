# Changelog

Every change gets a number in square brackets. Numbers only ever go up and are
never reused, so `[004]` refers to one change permanently and can be cited in an
issue or a commit message. Numbering continues across releases. A major version
(2.0, 3.0 and so on) has "New major version!" at the end of its heading.

## Unreleased

## StreamerBot 2.4.5 (2026-12-02)

- **[110]** The deployment tests now pass on NixOS. 22 of the 223 failed there, and the pre-push hook refused every push, although nothing was wrong with the scripts under test. The stub commands and harness scripts the tests write started with `#!/bin/bash`, which NixOS does not have, so they now start with `#!/usr/bin/env bash`. `test_update_channel.py` ran its scripts with `PATH` set to `/usr/bin:/bin:/usr/local/bin` only, where NixOS has no `git` or coreutils, so it now adds the directories that `git` and `bash` are really in. Checked on NixOS: all 223 pass, 4 skipped, the same as on a normal Linux layout.

- **[109]** The git hooks in `.githooks/` now start with `#!/usr/bin/env bash` instead of `#!/bin/bash`. NixOS has no `/bin/bash`, so on a NixOS machine git refused every commit and push with "cannot exec '.githooks/pre-commit': No such file or directory". `/usr/bin/env bash` finds bash wherever it is installed, so nothing changes on other Linux systems, WSL or Git Bash.

- **[108]** The contributor notes in README.md and CLAUDE.md now say which development setup to use. On a native Linux machine, WSL does not apply: use the normal `git`, and install Docker, `jq` and `bash` on the machine itself so the pre-push hook runs both halves of the test suite. On Windows nothing changes: Docker runs inside WSL, and `git`, including `git push`, is run from WSL. Documentation only.

## StreamerBot 2.4.4 (2026-11-26)

- **[107]** Apple Music downloads no longer fail with "That track needs a decryption device file the bot does not have." After [104], gamdl 4.1.1 signed in and then stopped at every track with "Widevine backend not installed; install gamdl[widevine]". gamdl 3.8.5 always included its Widevine decryption library, but gamdl 4 makes it an optional add-on. requirements.txt now installs , which adds pywidevine, and gamdl uses the default device it ships with, so no device file has to be supplied. Checked in a throwaway container: with the add-on, gamdl 4.1.1 builds its decryption module from that default device, the step that failed on danielBot. A real download through it is not verified yet.

- **[106]** An update now gives each bot 5 seconds, up from 1.5, to post its "update is in progress" message before it is stopped. When 2.4.3 went out, nobody in the channel saw the warning, and with only a second and a half between asking for the message and stopping the bot there was little margin for it to reach the channel. The restart itself is otherwise unchanged. The warning still goes out only after the new image has built, so a failed build never announces a restart that does not happen.

- **[105]** The bot's log now says when it has sent its update messages to the channel: "[update] sent the update-in-progress message to channel N" just before an update restarts it, and "[update] sent the back-after-update message to channel N" once it is back. A successful send used to leave nothing in the log, so after the 2.4.3 update, when someone saw no warning in the channel, there was no way to tell whether the bot had sent one. The updater stops each bot about 1.5 seconds after asking it to send the warning. A channel number of 0 in these lines would mean the bot was not in a channel when it sent the message.

## StreamerBot 2.4.3 (2026-11-26)

- **[104]** Apple Music downloads work again, and no longer say the sign-in has expired when it has not. `requirements.txt` named gamdl without a version, so the image rebuilt on 2026-11-23 installed gamdl 4.1.1 instead of 3.8.5. gamdl 4 moved downloading under a `rip` subcommand and renamed `--output-path` and `--no-config-file`, so every `dl`, `dlp` and `dla` failed with "No such option '--cookies-path'". The bot turned any gamdl error that mentioned cookies into "The Apple Music sign-in has expired. To connect it again, send: li am", and it never logged gamdl's real words, so disconnecting and reconnecting changed nothing. This was seen on 95aliveStreamer, redschoolbus and danielBot. The bot now runs `gamdl --no-config rip --auth-mode cookies --output-dir …`, and gamdl is pinned to 4.1.1, so a new release cannot change the command line unnoticed again. It also passes `--no-database`: gamdl 4 keeps an index of what it has downloaded and skips those tracks next time, which in the bot's empty job folders would mean a repeat download produced no files. "Sign-in has expired" now comes only from gamdl 4's own authentication messages, taken from its source (for example "Authentication failed (check cookies or wrapper login)" and HTTP 401 or 403). A rejected option is a plain "The download failed." Every gamdl failure now logs gamdl's output. gamdl 4 exits with an error when any one track fails, so an album keeps the tracks that did download, as artist downloads already did. Checked live: gamdl 4.1.1 in the running image accepts every option the bot now sends. **Not verified:** a real download through the new command. That waits on the updated image reaching a bot.

## StreamerBot 2.4.2 (2026-11-22)

Re-tagged on 2026-11-23. The first 2.4.2 (commit 5cc5724) held only [097], whose sign-in fix did not work against the live site; this 2.4.2 adds [098] to [103], which make sign-in work and stop YouTube from cutting long videos off after about a minute while signed in.

- **[103]** The cookie file the bridge plays from is now kept signed in, not just the bot's Chrome. On 2026-11-23 the first checks from [101] found both captianbubblebot's and private-bot's files signed out while both bots' Chrome profiles were still signed in: Google keeps rotating the short-lived sign-in cookies inside the browser, and a file written from it stopped working within about forty minutes (captianbubblebot's import at 03:24 read signed in at about 03:45 and signed out by 04:06), while the keeper refreshed it only every six hours. Everything resolved in between was resolved as if signed out, which is how a bot that `li` called connected still played a minute of each long video and moved on. The keeper now asks youtube.com every ten minutes, and when the file has stopped signing in it fetches fresh cookies from Chrome first and marks the session ended only if Chrome says so too; a refresh like that starts a new sign-in in the sense of [102], so addresses resolved from the stale file are resolved again. Without Chrome (arm64) youtube.com's answer is the only one, and the session is marked ended at once.
- **[102]** A stream address resolved before the sign-in changed is no longer reused. captianbubblebot resolved an 84-minute video while it was signed out; Google capped that address at about 1 MB, so it stopped at 69.5 seconds. After the session was imported, `r 2` played the same address again in 0.04 ms and stopped at the same byte, because the bot's own resolve cache in `youtube_bridge.py` was keyed by video ID alone. The bridge's cache was not the problem: its key already includes the cookie file. Each bot now numbers its sign-ins (an import, a browser sign-in, YouTube ending the session, or a sign-out each start a new one, while routine cookie rotation does not). The resolve cache and every resolved YouTube track remember the number they were resolved under; a track from an older one resolves again when played, and a track that stops early while playing such an address is resolved again however far in it got, instead of being abandoned. The number starts at a random value in each process, so a track saved by an earlier run cannot match by coincidence.
- **[101]** Whether a bot is signed in to YouTube is now YouTube's answer, not whether a cookie file exists. On captianbubblebot Google ended the session on 2026-11-19, and at its next start the bot still logged "signed in to YouTube with a browser session"; `li` and the portal could say "connected" the same way. The bridge's `/auth/status` now sends the stored cookies to youtube.com/account with redirects off and reads the reply: a live session gets 200 with ytcfg's `LOGGED_IN` true and the account's DataSync ID, and an ended, forged or absent one is redirected to Google's ServiceLogin (measured on 2026-11-23 against both stored sessions on this host, a scrambled copy of each and none at all). Anything else, such as an outage or a consent page, counts as unknown and is never reported as signed out. The session keeper asks shortly after start-up and logs what YouTube said, and `li`, the portal and admin commands ask before they show "connected", at most every five minutes. A session YouTube has ended is marked ended straight away, and where Chrome is available a refresh then runs in the background in case the profile holds a newer session. The first check found that private-bot's stored session had already ended while its files still said connected. A DataSync ID that differs from the stored one is logged, because a playback token bound to the wrong one is silently ignored. One finding was left unchanged. The InnerTube API cannot answer the sign-in question through youtubei.js for a session like captianbubblebot's. Its file holds only the `__Secure-3P*` sign-in cookies, with no plain `SAPISID`, and youtubei.js signs a request only when `SAPISID` is present, so every API call the bridge makes for that bot goes out unsigned and YouTube answers `loggedOut`. Adding `SAPISID` with the `__Secure-3PAPISID` value, as yt-dlp does, made `/browse` and `/account/account_menu` signed in, but it also broke the IOS player client, which the playback chain falls back to. Playback already works through MWEB, so the player's sign-in was left as it is until it can be measured properly.

- **[100]** YouTube sign-in now gets past Google's passkey page. When the bot's Google account has a passkey, Google skips the password and asks for the passkey instead, which the bot's browser cannot provide, so the sign-in stopped with "Google asked for a kind of verification the bot cannot complete". This was the first live try of [099], on private-bot on 2026-11-23: the email address was accepted, so [099] works, and the passkey page was the next thing in the way. The bot now presses "Try another way" on that page and chooses "Enter your password", the same as a person would, then signs in as usual. Each is pressed at most once, so a page that does not change cannot keep the bot going round in circles. If Google offers no password at all, the message now says so, and says how to stop Google asking for a passkey first: turn off "Skip password when possible" in the bot account's Google security settings, or import a session from your own browser. A passkey asked for after the password, as a second step, still cannot be answered and still says so. The new tests walk a fake page from the passkey prompt through the list of ways to sign in to the password box, and they fail on the code private-bot ran. Not yet tried against Google's live page, so the bot looks for the wording Google's English sign-in pages normally use, "Try another way" and "Enter your password", which has not yet been seen on this account.

- **[099]** YouTube sign-in now follows Google's pages by where it is, not by what the page says, so the "Google did not accept that email address: Welcome" failure that [097] meant to fix is gone. It still happened on kuhao-bot on 2026-11-22, running 2.4.2. Google's sign-in is one page: pressing Next changes the address and animates the next step in, and the step just left stays in the page, hidden. [097] compared the announcement with the page's heading, but it took the first heading in the page, which at that moment is the hidden "Sign in" of the email step, so "Welcome" still read as an error. Its tests passed because each one showed a finished step, never the moment between two. The bot now goes by the page's address. Once it shows the password step, it waits for the password box and reads no errors. An email error counts only while the email box is still showing and the error stays unchanged for a second, and an announcement matching any step's heading, shown or hidden, is never an error. Two related gaps are closed as well. If Google goes straight to a phone prompt or a passkey without asking for a password, the bot follows it instead of failing after 30 seconds with "Google did not ask for a password". And a wrong password is now reported as Google words it ("Google did not accept those details: Wrong password…"), where before it waited and then said Google "did not finish signing in". Each failure now logs the page address and heading. The new tests move a fake page through each change the way Google's does, and the one for the email-to-password moment fails on 2.4.2's code with kuhao-bot's exact message. Not yet tried against Google's live sign-in.

- **[098]** New code now goes to a `testing` branch before it reaches `main` or `stable`. Every server on the latest channel rebuilds and restarts all its bots within five minutes of a push to `main`, so pushing there meant trying new code on every user at once, and a fix could ship and still fail at its first live try, as [097] did. Work is pushed to `testing`, where CI runs the full suite, can be tried on one test bot from a separate image, and is merged into `main` only once it has been checked. `testing` is not an update channel: no server installs from it. CLAUDE.md describes the steps. Work happens in the repository's own directory with `streamerbot-updater.service` stopped, because the updater switches that directory back to `main` and deletes uncommitted work every five minutes. A separate `git worktree` was tried first and is ruled out: pushing from it let the deployment tests' git commands reach the real repository, which put fixture commits on `testing` and set `core.bare = true` in the shared config.
- **[097]** YouTube sign-in no longer fails at Google's password page with "Google did not accept that email address: Welcome". Google's sign-in page tells screen readers the heading of each new step through an assertive live region, which the bot also watched for error messages. So when the password page appeared, its "Welcome" announcement was read as Google rejecting the address, and every sign-in stopped there. Live-region text that only repeats the page's heading is now ignored, and the bot looks for the password box before it looks for errors, so a page that has clearly moved on cannot be mistaken for a refusal. Real errors such as "Couldn't find your Google Account" are still reported. Found on ash-kuhao on 2026-11-22.

## StreamerBot 2.4.1 (2026-11-05)

- **[096]** Apple Music playback events are now logged. In an album or playlist, Apple's own player moves to the next song by itself, so a song cut off a minute in (danielBot, November 2026) left nothing in the bot's log. The player page now records song changes, state changes, playback errors and stalls. The browser thread reads that record every 5 seconds while it is otherwise idle, because Playwright only delivers page events during a call. Each song change says how far the previous song got and how long it was, and a song left more than 5 seconds before its end is logged as a warning, so a cut-off song can be told from one that finished. This adds logging only: the cause of the skipping is not known yet, and the fix waits on what these lines show.
- **[095]** `dla` now finds an artist when Apple Music's search shows no Artist card. Apple shows one for some searches only: "Celtic Thunder" and "Elvis Presley" came back as songs and albums alone, so `dla` said no artist was found while `p` played their music. The search now keeps the artist link on each song and album, and `dla` falls back to it. It prefers a result whose artist matches what was asked, including the part after "by" in "My Gift by Carrie Underwood", and otherwise uses the top result's artist. The artist's name is still read out in dla's question before anything downloads, so a wrong guess can be cancelled. When no artist is found at all, the log now says how many results there were and of which kinds; before, it said nothing.
- **[094]** YouTube no longer cuts every video off after about a minute on a signed-in bot. From 2026-11-04, every video danielBot played stopped between 962,500 and 1,181,250 bytes, about 60 seconds in, and then skipped to the next. Each stream URL still carried the video-bound token that [055] found lifts Google's ~1 MB cap, and Google ignored it. Rather than swap one hard-coded guess for another, the bridge now checks the cap itself: it asks for one kilobyte just past 1.3 MB with each candidate token (bound to the video, the session's own token already on the URL, or bound to visitorData) and keeps the first one Google serves. It remembers that choice for the session, so the usual cost is one small extra request per video. If every token is cut off, the next client is tried. If none does better, the capped stream is still used, because a minute of a track beats skipping it, and the log now says so.

## StreamerBot 2.4.0 (2026-10-31)

- **[093]** New service: AudioVault (audiovault.net), which hosts audio-description tracks for films and TV shows. It is audio only, with no video. Connect an account with `li av`: the sign-in page asks for the AudioVault email address and password. Then send `av` and a title, for example `av family guy`. Films and shows are listed together, with the count last after a colon: "AudioVault results for family guy: 2". A film asks 1 to stream it in the channel or 2 to download it to the channel's files as a zip file. A show lists its seasons. Send a season's number to stream it, `d` and a number to download that season, or `all` to download every season, each as its own zip file, one after another. 0 cancels at every step. AudioVault lists every season as a separate download, so the bot groups seasons under their show. The live Family Guy listing also has one season in lower case ("season 24"), season 9 twice (once marked "Not Described"), and two single episodes ("Family Guy S09E09 Road to the North Pole Pt 2"); all of them are grouped under the show, and the episodes are labelled with their season and episode numbers. AudioVault serves files rather than streams, so streaming downloads the file first and unpacks it if it is a zip, then plays the episodes in order, with one message when it starts and one when playback begins. A zip is checked before anything is written: an entry that points outside its folder, or a total over `services.av.max_download_mb` (8192 by default), is refused. What is downloaded is not audio or a zip, such as a web page, is refused by name. The files being streamed stay until the next AudioVault stream replaces them; everything else is removed when the job ends. Downloading every season says at the end how many zip files are in the channel's files and names any season that failed; if none succeeded, it says so with the reason. When AudioVault's session ends, the bot signs in again with the stored details once before asking you to connect again. AudioVault signs in with a plain web form, so unlike the browser services it works on ARM too. Tags in brackets are read without the brackets, and "[TTS]" is read as "text-to-speech narration". The chat wording was reviewed for screen readers before it was written. Measured against the live site while signed out: search, the sign-in form, and the redirect to the sign-in page for downloads. **Not verified:** what AudioVault sends for a download when signed in (one audio file or a zip; both are handled), and a real sign-in. No AudioVault account was available on the machine this was built on. The bot logs the type and size of every download, so the first real one shows which it is. The search pages saved on 2026-10-31 are kept as test fixtures.

- **[092]** Apple Music downloads now ask which file format you want. After `dl`, `dlp` or `dla` (for `dla`, after its releases question), the bot asks: 1 for M4A, the original Apple Music file, 2 for MP3, 3 for Opus, 4 for Ogg, 5 for FLAC, 6 for WAV, 7 for AAC, 0 to cancel. The start message names the format, and the files arrive in it. gamdl 3.8.5 only ever writes M4A: its other codecs (ALAC, Atmos and the rest) need a Widevine device file the image does not ship, so every other format is an ffmpeg conversion of gamdl's M4A once it has finished. FLAC and WAV make larger files but cannot sound better than the M4A they came from, and the question says so. MP3 and FLAC keep the album cover; all formats keep the tags. A track that will not convert stays M4A instead of being thrown away, and the finish message says "Some tracks could not be converted to Opus, so they are M4A files instead." What to download is still settled when the command is sent, so the song that was playing is the one downloaded even if the next one starts while you answer. A download already running is refused before the question, not after it. Format names are in capitals in every message because a synth reads "aac", "ogg" and "flac" as words. The start messages now say the files go to "the channel's files". The wording was reviewed for screen readers before it was written. The conversion is tested with a real ffmpeg into all seven formats; a real Apple Music download in each format is not verified, since no Apple Music account is reachable from the machine this was built on.

## StreamerBot 2.3.2 (2026-10-30)

- **[091]** The remaining Apple Music messages now end with the command to send, after a colon, the same as [090]. Starting a `dl` during an album now says "To download the whole album or playlist instead, send: dlp". The download errors say "To connect the account first, send: li am" and "To connect it again, send: li am", and so does Apple Music's "cannot play full songs" message. The message every browser service gives when it is not connected, such as "Apple Music is not connected", now ends "To connect an account, send: li am", with each service's own code. Translated into all seven languages. The "cannot play full songs" message is English in every language because it has never been translatable; that is unchanged.

## StreamerBot 2.3.1 (2026-10-30)

- **[090]** Two Apple Music download messages that `dl`, `dlp` and `dla` share now end with the command to send, after a colon, so the review cursor finds it at the end of the line. When a download is already running, the bot used to say "Please send this again when it has finished". Once `dla`'s question had closed, "this" pointed at nothing, and it never named a command. It now ends "To try again when it has finished, send: dl" (or `dlp`, or `dla`, whichever was refused). The sign-in message "Send li am to connect it." is now "To connect it, send: li am". Both were found by the screen reader review of [089] and are translated into all seven languages.

## StreamerBot 2.3 (2026-10-30)

- **[089]** New command `dla` downloads every album by an Apple Music artist and uploads them to the channel as one zip file. Inside the zip is one folder named after the artist, with a folder for each album. Send `dla Coldplay` or `dla` with an Apple Music artist link. Nothing has to be playing first, as the user asked. `dla` alone asks for the artist's name or link, and 0 cancels. A name is searched on Apple Music and the first artist result is used. The bot then asks "What do you want to download by Coldplay?", which names the artist so a wrong match can be cancelled before anything downloads: 1 for main albums only, 2 for everything including singles, EPs, live albums and compilations, 3 for singles and EPs only, 0 to cancel. If another Apple Music download is already running, `dla` says so before asking rather than after. There is one message when the download starts and one when it is in the channel's files, and nothing in between. The finish message gives the albums and tracks on lines of their own, each number last after a colon. It does not say "Coldplay is in the channel", because in TeamTalk that means a user called Coldplay is there. The wording was reviewed for screen readers before release. If some tracks fail and others download, the ones that downloaded are uploaded and the message says some are missing, rather than throwing away a long download. gamdl 3.8.5's `--artist-auto-select` makes the choice without its interactive prompt, which nobody can answer from a subprocess. The album folder templates are set to `{album}`, because gamdl's default would put compilations under "Various Artists" instead of inside the artist's folder. An artist download may run for up to six hours, where a single album still stops at thirty minutes. The three numbered questions (`dlp`'s playlist question, `cf`'s settings menu and this one) now share one routing helper instead of two copies of the same block. Translated into all seven languages. Not verified: a real artist download, since no Apple Music account is reachable from the machine this was built on. Also unverified: how gamdl's exit code reads when some albums fail, and whether a whole discography, which can be several gigabytes, fits the TeamTalk server's file limit. Main albums is option 1 for that reason.

## StreamerBot 2.2 (2026-10-27)

- **[088]** Every language the bot speaks is now complete. Arabic, Spanish, Hungarian, Indonesian, Brazilian Portuguese, Russian and Turkish were each missing the same 257 strings, which is 43 percent of everything the bot says. Most of them are the account portal's web pages and the sign-in, Apple Music, Netflix, Spotify, podcast and playlist messages. Another 31 in each were marked fuzzy: Babel's guess from a similar older string, which gettext ignores at runtime. A user who picked any of those languages therefore got these messages in English. All 592 strings are now translated in all seven catalogs, with none empty and none fuzzy. Each translation was checked to keep its placeholders, command names such as `li yt` and `dlp`, and file names unchanged, and each catalog was checked to serve the text through gettext. README.md now lists the supported languages, and its Contributing section says that contributors can write in their own language: before anything ships, Claude translates their messages into English and every other language, and a language the bot does not speak yet is added as a new one. The plan records the same rules. The translations were written by Claude, not by native speakers, so a native speaker's corrections are welcome.

- **[087]** Bot admins can now change a bot's settings in a private message, with `config` or its short form `cf` (`/config` works too). Until now, the server address, ports, login, channel, startup commands and file-deletion timer could only be changed by editing `config.json` on the server or by running `streamerbot.sh` there. The commands that did change settings from chat (`cn`, `cs`, `cm`, `sr`) only changed memory, so the change was lost at the next restart unless someone also sent `sc`. The menu is numbered and has eight groups: server connection, bot identity (nickname, status, gender, language), startup commands, playback, files and downloads, messages, services on or off, and the account portal. Each change is written to `config.json` the moment it is made. Only that one key is written, and the file is replaced atomically: `sc` writes the whole in-memory model, which would quietly undo an edit made with `streamerbot.sh` while the bot was running. Nickname, status, gender and language apply at once. A setting the bot reads only at startup says so, and from then on every menu ends with "99. Restart now to apply changes". The number is 99, not 9, because the services group has eleven entries and a number must never mean two things. Before restarting after a change to the server details, the bot asks once, because if they are wrong it cannot reconnect, and they can then only be fixed on the server. Once it is back, it tells the admin who restarted it. Passwords are shown in the menu, as asked, and the TeamTalk server password, channel password and license key are now registered with the log redaction filter at startup and whenever they change. Before this, every incoming message was logged in full, so a password typed into the menu would have reached the log file. The wording was reviewed for screen readers before it was written: a confirmation and the menu that follows it go in one message, confirmation first; clearing a value is "send a single dash: -", because a lone full stop is silent at a screen reader's usual punctuation level; and the startup commands are not numbered beside the numbered actions. Translated into all seven languages. Not verified: a live TeamTalk round trip, including the restart and the "Restarted" message, because no server was reachable from the machine this was built on.

## StreamerBot 2.1.1 (2026-10-27)

- **[086]** Two tests added with [085] no longer fail CI's in-image run. They read `streamerbot.sh` and `update.sh` directly, but `.dockerignore` keeps those scripts out of the image, so the Docker job crashed on a missing file and the 2.1 release went out red on `main`, the tag and `stable`. They now skip when the scripts are absent, as every other host-only test does, and still run on the host and in the unit-test job. The bot itself is unchanged.

## StreamerBot 2.1 (2026-10-27)

- **[085]** Disney Plus and Paramount Plus can go out through a residential proxy, set once per server for every bot, because both refuse data-centre addresses outright. Measured on 2026-10-27 from the `stefani` bot on an OVH server: Disney's page answers its first call, `registerDevice`, with "Forbidden location", so it shows "Sorry, an unexpected error has occurred" and no sign-in form, and Paramount Plus answers "406 Not Acceptable" for every page. From a home connection both sign-in pages load normally. Copying a session signed in elsewhere was considered and dropped, since every Disney token comes from the same service that refuses the address. `streamerbot.sh` has a new main menu option 10, "Disney Plus and Paramount Plus Proxy", which explains which proxy to buy (static residential, sold per address, because the browser downloads the whole video at 1 to 3 GB an hour, which makes per-gigabyte plans cost 5 to 20 dollars a film) with three providers and their October 2026 list prices, tests an address through ipinfo.io and against Paramount's sign-in page, saves it to the untracked `browser_proxy.env` (0600), and recreates every bot. `streamerbot.sh` and `update.sh` pass `BROWSER_PROXY_URL` and `BROWSER_PROXY_SERVICES` into every bot container. `BrowserEngine` gives the proxy only to the listed services' Chrome profiles, `dp,pp` by default and `*` for all, so the other services keep the server's own address and do not run up proxy traffic. The proxy password is registered for log redaction. A SOCKS5 address with a username is refused with the reason, because Chrome cannot send one. The sign-in now also says when a site refused the server's address, instead of "the sign-in page did not look as expected" or "rejected that email address or password", since the password never reached the site. README.md has a "Disney+ and Paramount Plus on a server" section. Not verified: playback through a residential proxy, since no proxy has been bought yet, and whether Disney accepts any of the three providers' addresses.

## StreamerBot 2.0.2 (2026-10-26)

- **[084]** The auto-updater no longer gets stuck failing the same update every five minutes after journald restarts, and a failed update no longer tells every channel that the bot is about to restart. The updater's output is a stream to journald, and `update.sh` inherits it. When journald restarted on 2026-10-22 that stream was left with nobody reading it, so every write failed: the updater went silent, and `docker build` cancelled itself on its first line of output. From the push of 2.0.1 onward the image was out of date, so `update.sh` ran every five minutes, touched `update_in_progress` for each running bot, and failed to build. Each bot then said "an update is in progress and I will restart in a few moments", and no restart came. Nothing reached the log. Two changes fix it. The updater now exits when it cannot write its own log line before running `update.sh`, and systemd's `Restart=always` starts it again on a working stream. `update.sh` now tells the bots only after the image has built, so a build that fails for any reason says nothing in the channels.

## StreamerBot 2.0.1 (2026-10-26)

- **[083]** A bot now reconnects within a second of losing its TeamTalk server, and keeps trying every second until the server is back. The `teamtalk` section of config.json has two new settings in place of the old pair: `reconnect_delay_seconds` (the wait between attempts, default 1, fractions such as 0.25 allowed) and `reconnect_max_attempts` (failed attempts in a row before the bot stops, -1 for forever, the default). The wait is fixed and never grows. The old `reconnection_timeout` was the wait before every attempt, the first one included, and configs carried over from TTMediaBot held 3600. So when the server was restarted, ana-bot logged "Lost the connection" and was not due to try again for an hour, and the log never said so. Each "Lost the connection" line now ends with "Trying again in N seconds." Configuration version 3 drops the old timeout rather than carrying it across, since every value was set under the old meaning, and moves the attempt limit across unchanged. The event loop also waits no longer than the next attempt is due, so a delay under a second really is under a second. A limited number of attempts now also applies when the bot first starts: before, a bot with a limit gave up on the first failure if the server was down at startup.
- **[082]** README.md has a "New major versions" section near the top: the big changes of each major version, newest first, written for someone using the bot rather than someone reading the code. 2.0 is the first entry. Every major release adds one in the same commit (recorded in CLAUDE.md and the plan). The README's service table, its terms-of-service warning and its connect instructions now include Paramount Plus, Hulu, Tubi and podcasts, which 2.0 added and the README did not yet mention.

## StreamerBot 2.0 (2026-10-12) - New major version!

- **[081]** `li` now always ends with a YouTube link, even when YouTube is connected, and `li yt` sends the
  sign-in link instead of "already connected". A stored YouTube session can stop working well before the
  bot notices, and the link's sign-in page replaces it without disconnecting first. When every account is
  connected the account page link follows it, for disconnecting. Other services are unchanged: a
  connected Netflix still says to disconnect before using a different account.
- **[080]** Spotify search works again. Since dc54ce3 (2026-09-15) the three lines that set up its search
  token sat after the `return` in the `help` property and never ran, so every search, and every Spotify
  podcast search, ended in "Error: 'SpotifyService' object has no attribute '_token'". The tests built
  the service by hand and set those fields themselves, which is why nothing failed; a new test builds it
  through its real constructor.
- **[079]** Paramount Plus (`pp`), Hulu (`hu`) and Tubi (`tb`) join the browser services, built on the
  Disney Plus pattern: `sv pp`, `sv hu` or `sv tb`, then `p` to search and play, with `li pp` or `li hu`
  to connect an account and `pf` for its profiles. Paramount Plus and Hulu share one adapter base
  (`bot/services/web/video_site.py`), each declaring only its addresses and selectors. Hulu streams only
  in the United States, which its help says, and Disney has been moving Hulu into the Disney Plus app, so
  if hulu.com stops serving a player of its own the logged page URL will show it. Tubi is free with advertisements and needs no account, so it searches
  and plays without one; `li` lists it as "plays without an account" and sends no connect link for it,
  though `li tb` still connects one for a watchlist. Both adapters accept a pasted `https://` link as well
  as their own search results. **Not yet measured against the live sites**: the sign-in, search and
  player selectors are written from each site's public page structure, as Disney's were, and the first
  live run should be read in the log (each failure logs the page URL it was on) before changing code.
  Advertisements on Tubi play in the channel; nothing tries to skip them.
- **[078]** Podcasts: search, play, download and subscribe. `pc` and a few words searches every podcast
  directory at once (Apple Podcasts, fyyd, gpodder.net and Spotify), lists each show once even when two
  directories have it, and names the directory on every line; `pcd` picks one directory instead, or
  `pcd all` goes back to all of them, and the choice is kept with the user's subscriptions. Searching all
  waits 12 seconds and lists what has answered, so one slow directory holds up nothing. fyyd is searched
  by title: searching by its "term" field took 16 to 25 seconds per query on 2026-10-11, by title about
  one. Spotify shows have no public feed: they are listed through the Spotify Web API, play through the
  Spotify engine, and cannot be downloaded, which `pd` says in words. Whether go-librespot plays an
  episode URI as it does a track URI is **not yet tried** on a paired account. `pc` with a number opens a
  show and lists its newest ten episodes; `pe` lists the next ten, `pe` with a number plays one, `pd` with a number downloads one to the
  channel, and `pd` on its own asks how many of the newest to download and uploads them as one zip, the
  way `dlp` does. A back catalogue can run past a thousand episodes, which is why the whole feed is never
  the default. `pa` subscribes to the open show, `ps` lists subscriptions and `ps` with a number opens one,
  `pu` unsubscribes. Every `services.pc.check_hours` (6) the bot reads each subscribed feed and tells each
  subscriber privately about new episodes, holding the notice until they are next online; several new
  episodes of one show become a single notice, and episodes already out when subscribing are never
  announced. Subscriptions are kept per TeamTalk account name in `data/podcasts.json`, since a user id
  changes with every connection. Episodes download through their own fetch that checks the HTTP status:
  the shared downloader writes an error page to disk and reports success, which would upload a broken
  file. Checked live on 2026-10-11: a search returned shows and a real feed read 235 episodes, newest
  first.

## StreamerBot 1.0.3.5 (2026-10-11)

- **[077]** Connect links now arrive as messages of their own. `li`, `li <service>` and `ap link` used to put
  the instructions and the link in one message, so a screen reader user copying the link had to open the
  message and pick the URL out of the sentence around it. The instructions now come first and each link
  follows alone, so copying that message copies the link and nothing else. `li sp` sends the activation
  address and the code as two more messages after the instructions. `li` on its own sends one link per
  service that is not connected, naming the services in its first message in the same order. The names
  are not put next to the links because a label in the link's message would be copied with it. A command
  can now return a list, which `CommandProcessor` sends as separate messages in order.

## StreamerBot 1.0.3.4 (2026-10-11)

- **[076]** YouTube downloads (`ldd`, `d`, `dv`, `dlp` and the download list) now read through the bot's windowing stream
  relay instead of handing ffmpeg the googlevideo.com URL. YouTube throttles one open-ended request to
  about real time. On 2026-10-11 `ldd` on a finished eight-hour-23-minute church broadcast on Chris-Test
  answered "Searching and downloading..." and was still converting 32 minutes later at about 2.6 times
  real time, roughly three and a quarter hours in all. The same URL fetched in 10 MB ranges came at
  14-21 MB/s. The link was a `/live/` one, but the broadcast had ended and its stream URL had no live
  marks; the bridge still reports `is_live: true` for it because it ORs in `is_live_content`.
  A broadcast that really is still on air is now refused in words ("… is a live broadcast, so it cannot
  be downloaded while it is on air. Try again after the broadcast ends, or play it now with the u
  command.") rather than recorded indefinitely. The check reads YouTube's own `live=1`/`noclen=1` marks
  on the stream URL (`stream_proxy.is_live_url`), so it does not catch a finished stream's recording.
  Every YouTube download's ffmpeg also gets a 60-second `-rw_timeout`, so a connection that stops sending
  fails into the existing "Could not download" message rather than waiting forever.

## StreamerBot 1.0.3.3 (2026-10-10)

- **[075]** A bot that loses its TeamTalk server now keeps trying to reconnect until it gets back in,
  instead of trying once and then sitting disconnected until someone restarts it. On 2026-10-10 at 04:06
  UTC chrisduffley.com dropped DaniellesMediaBot, general-bot-danielle and TestBot together; each logged
  "Lost the connection ... Attempt 1 of unlimited" and then nothing for more than sixteen hours, and every
  earlier drop on those bots ended the same way, recovering only when the container was restarted. The
  reconnect called `TT_Connect` and ignored its result. The SDK refuses to start a connection, for
  example when the hostname does not resolve for a moment, by returning FALSE and raising **no event at
  all** (measured against the real SDK: an unresolvable host returns 0 and stays silent; a server that
  accepts TCP and never answers does get a CON_FAILED, after 180 seconds). The event thread then waited
  in `getMessage(-1)` for an event that would never come; py-spy on the live process showed it there.
  `TeamTalk.connect()` now returns whether the attempt started, every attempt (startup included) goes
  through `TeamTalkThread.start_connecting`, which logs a refusal with the host and attempt number and
  schedules the next try, and `getMessage` waits at most a second so a scheduled try is never missed.
  The same hang caught a bot whose config named `paralleledition,xyz` (a comma for the dot): it now logs
  that the hostname would not resolve every `reconnection_timeout` seconds instead of saying nothing,
  and that bot's config was corrected on paralleledition.xyz.

## StreamerBot 1.0.3.2 (2026-10-08)

- **[074]** Adopting copied bot folders no longer starts each bot two or three times, and its config
  check no longer warns about a migration it has just finished. Three things combined. The updater had
  begun rebuilding the image a few minutes earlier, so adopting started the new bots on the old image,
  and the rebuild then recreated and restarted every bot a minute later; adopting now takes the
  updater's own lock, says once that it is waiting for a running update and once that it has
  finished, and changes nothing until then. Adopting also started every created-but-stopped bot on the
  host rather than only the ones it made. And the step 2 warning, "This configuration came from
  TTMediaBot or one of its other forks… 1 thing(s) worth checking. Every bot will start.", was
  describing step 1's work as still to come: the migration kept the old VK and Yandex Music sections,
  which nothing reads, and their presence alone marks a file as foreign. Both the manager's migration
  and the bot's own now drop them. That also stops every start of such a bot re-running its migration
  and rewriting config.json, which it had been doing for good. A check of a single bot now says "This
  bot will start" rather than "Every bot will start". Bots already migrated shed the sections on their
  next start.

## StreamerBot 1.0.3.1 (2026-10-07)

- **[073]** A bot folder copied in by hand is offered for adoption again after an image rebuild had
  already given it a container. Rebuilding recreated a container for every directory under `bots/`,
  adopted or not. A copy of a whole old TTMediaBot install keeps its `config.json` one level down, so
  that container found nothing at the top of its data folder, printed "Incorrect configuration file
  path" and restarted forever, while Adopt Bot Folders said there was nothing to adopt because "has a
  container" was its only test. Now a container only counts as working when `config.json` sits at the
  top of the folder; a folder without one is listed for adoption, the report says its container will be
  replaced, and adopting removes it before creating the new one. Both copies of
  `recreate_bot_containers` skip folders that have not been adopted, so a rebuild cannot hide one again.
  `update.sh`'s copy also still bind-mounted `cookies.txt`, a file nothing writes any more; where it was
  missing Docker created an empty root-owned directory in its place in every bot folder. The mount is
  gone and rebuilds and adopting remove the empty directory.

## StreamerBot 1.0.3 (2026-10-07)

- **[072]** Each server now chooses an update channel: **stable**, which only ever receives released
  versions, or **latest**, which receives every push to `main` as before. Stable is the default, so a
  server no longer picks up half-finished work minutes after it is pushed. Choose with
  `streamerbot.sh --channel stable` or `--channel latest` (no argument says which is in use), or from
  the main menu: 6, Auto-Updates and Update Channel, then 4. The choice is kept in
  `update_channel.env`, which is untracked so that an update's `reset --hard` cannot undo it;
  `project.env` gains `STREAMERBOT_STABLE_BRANCH` and `STREAMERBOT_DEFAULT_CHANNEL`.

  Stable is a real branch, `stable`, holding nothing but release commits and moved only forward. A
  release pushes it alongside the `v<version>` tag, and a new `Stable branch` workflow does the same
  when a release is published and refuses to move it anywhere but forward. The updater watches it
  exactly as it watches `main`, with one `git ls-remote` every five minutes. The releases API was
  the alternative and was not taken: it is rate limited, and a release would have to be turned back
  into something to check out. The workflow is a safety net, not the mechanism, because GitHub
  refuses a push made with the workflow's own token when it moves a branch across commits that
  change `.github/workflows/`, which most releases will do.

  **A server switched to stable is never moved backwards on its own.** A server that followed
  `latest` usually runs code newer than the last release, and older code refuses a `config.json`
  whose `config_version` a newer version raised, so its bots could fail to start. It stays on what
  it runs, and the updater says so once, until a release passes it. The menu offers to move back at
  once, with that warning; the flag never does. A repository that has not released yet has no
  `stable` branch, and a server on stable then follows `main` rather than never updating; a network
  failure is told apart from a missing branch, so it cannot flip a server onto `main` for a cycle.
  The README's Configuring section has the steps for choosing a channel. `update.sh` now checks out
  the followed branch by name (`checkout -f -B`), so `git branch` on a
  server shows its channel. The installer clones `stable` when it exists.
- **[071]** A release no longer gets a prerelease built on top of it. Every release made two: one from
  the branch push of the release commit, and one from the `v<version>` tag push that creating the
  release causes, since the Tests workflow runs on every push, tags included. Both sat above the real
  release on the releases page, so the newest download listed was never the release. The prerelease
  job now skips building and publishing when the push is a tag, or when the pushed commit changes
  `app_version` in `bot/app_vars.py`, since that is the only thing that marks a release before its tag
  exists. The job still runs and reports success, because the CI email treats a skipped job as a failure.

## StreamerBot 1.0.2 (2026-10-06)

- **[070]** Every push now asks whether it should also be released as a new version (CLAUDE.md and the
  plan). 1.0.1 and 1.0.2 went out hours apart, and the user wants new features released rather than
  left waiting under Unreleased because nobody thought to ask. Releases are public, so it is asked each
  time rather than assumed.
- **[069]** Playlist downloads say which track they are on and how much of the playlist is done:
  "Track 3 of 11, 18 percent done: Sunday Mass". Asked for by users, and it replaces [068]'s silence
  between the start and finish messages. A screen reader reads each message in full, so the pace is
  capped: a playlist of up to 20 tracks reports every track, a longer one only as it crosses each
  10 percent step, about ten lines whatever its size. Each line is a new message rather than one that
  rewrites itself, and the title goes last because it is the longest and least predictable part. The
  percent counts finished tracks, so the first line says 0. Applies to every `dlp`, not only YouTube.

## StreamerBot 1.0.1 (2026-10-06)

- **[068]** `dlp` downloads YouTube playlists again, and can fetch one video from one. On kuhao every
  playlist answered "Failed to download any tracks from this playlist". The log showed each track refused
  with `LOGIN_REQUIRED: Sign in to confirm you're not a bot`, the signed-in attempt included: the bot's
  YouTube session had gone stale. Playback commands already deal with that (`youtube_hold_or_run` renews
  the session and retries) and `u` with the same playlist a minute later renewed it and played the very
  videos `dlp` had given up on. `PlaylistUploader` never asked. Downloads now go through `DownloadSignIn`
  (`bot/modules/youtube_session_keeper.py`), which renews once per job and retries; a refusal that survives
  the renewal stops the job with one message instead of spending seven seconds failing each remaining
  track, and a session Google has ended says to send `li yt`. `dl` and the single-video pick get the same
  renewal, and a single download that fails now says so instead of failing silently in its thread.

  For a YouTube playlist, `dlp` now asks first: 1 for the whole playlist as one zip, 2 for a numbered list
  to pick one video. The list comes 20 at a time and every choice is a number: 1 to 20 are the videos on
  the page, 21 is the next 20 (back to the start on the last page), 22 the whole playlist, 0 cancels.
  Those three never move, so they are learned once by ear. Anything that is not an answer drops the
  question and runs as a command, as the audio description prompt does, and an unanswered question
  expires after half an hour. `dlp` with no link while a YouTube playlist is playing uses that playlist;
  autoplay recommendations queued after it are left out, since they carry no `playlist_title`.

  The playlist download also stopped resolving each track's stream before downloading it. The download
  plan resolves its own; the extra resolve cost a request per track and its autoplay side effect queued
  recommendations on the player. Chat is one message when it starts and one when it ends, with how many
  tracks could not be downloaded, where it used to post a line per track (every fifth on long playlists).
  `dlp` with no argument during a download still answers with how far it has got.

- **[067]** `update.sh` no longer copies the whole `bots/` folder into `/tmp` on every update. The copy
  came over from TTMediaBot as a "just in case" backup around `git reset --hard` and `git clean -fd`, but
  `/bots/` is in `.gitignore` and neither command touches an ignored path, so it protected nothing. It cost
  a great deal: on a cPanel host, whose `/tmp` is a 3.9 GB loop file, the 3.2 GB copy took `/tmp` to
  86.58% for each update and cPanel emailed disk warnings (measured from `chkservd.log`: 5.5% normally,
  80.76% and 86.58% at the two updates on 2026-10-05). The restore also wrote stale files back over
  whatever the running bots had written during the update, such as a freshly rotated `cookies.txt`.
  `tests/deployment/test_update_keeps_bots.py` pins the `.gitignore` rule the removal depends on by checking
  against a scratch repository that reset and clean leave an ignored `bots/` alone.
- **[066]** The deployment tests now run on a host whose `/tmp` is mounted `noexec`. They write stub
  commands and harness scripts into a temporary directory and execute them; on such a host the harnesses
  failed with `Permission denied`, and bash's PATH lookup silently skipped the stubs it could not execute
  and ran the host's real `date` and `ufw` instead, as root. That surfaced as twelve unrelated-looking
  failures across the updater-lock, auto-updater and firewall tests, which blocked every push from the
  host until `--no-verify` was used. `tests/deployment/__init__.py` now checks that a file in the
  temporary directory actually executes and, if not, moves `tempfile` to `/dev/shm`, `/var/tmp` or
  `~/.cache/streamerbot-tests`, whichever works first. No real firewall rules were left behind.
- **[065]** Port allocation now counts a port a bot leaves unset as the default it really binds. A bot
  made before the YouTube stream relay existed has no `player.stream_proxy_port` in its config, so it
  binds the default 4420. `bot_claimed_ports` read that missing key as claiming nothing, so when a new bot
  was allocated on its own, as creating one does, it was handed 4420 for its account portal. Measured on
  a live host: `backup`'s relay held `127.0.0.1:4420`, `Doug`'s portal logged `Address already in use`
  on every start, and `li` had no link to send. Missing keys now claim their defaults, and
  `assign_unique_bot_ports` writes any missing port into the config, so the file says what the bot binds.
  Repair All could already untangle this from the old bot's side. Allocating only the new bot could not,
  and that is the path a new bot takes. The regression test reproduces the live result exactly.
- **[064]** Shell scripts and git hooks now check out with LF line endings on Windows too. A Windows
  clone with `core.autocrlf=true` wrote every `.sh` file and `.githooks/pre-push` with CRLF, though the
  repository stores them as LF. Run from WSL against that working tree, which `CLAUDE.md` says is the
  only place the pre-push hook tests anything, bash stopped at the first line: the hook failed with
  "cannot exec '.githooks/pre-push': No such file or directory", and the 12 tests in
  `test_youtube_egress` failed because they source `youtube_egress.sh`. `project.env` had the same
  problem: the hook sourced `IMAGE_NAME=streamerbot` with a trailing carriage return, reported "No
  streamerbot image found", and skipped the whole in-image suite while still printing "OK. Pushing."
  A new `.gitattributes` pins `*.sh`, `.githooks/*` and `project.env` to `eol=lf`. The stored files are unchanged, so Linux hosts and CI see no
  difference; an existing Windows clone picks it up after those files are checked out again.

- **[063]** The portal's "Signing in" page now follows the sign-in by itself, and the YouTube import
  page explains how to get a cookies.txt file on an Android phone. The progress page had an empty status
  region and no script, so it said "Waiting for the service to confirm" until someone pressed Check
  again. On paralleledition every password sign-in looked like it hung, though Google had refused it
  within seconds: run in TestBot's container, Google sent the bot's Chrome to
  `accounts.google.com/v3/signin/rejected` ("This browser or app may not be secure") right after the
  email step, for an account that does not even exist. The page now polls a new
  `/progress/<service>/state` route (JSON; CSP gains `connect-src 'self'`) and replaces itself with the
  code, approval, success or failure page, saying which one first. Following the accessibility review,
  it never moves focus. Waiting messages give the elapsed time, so the live region never repeats
  itself, and come every 30 seconds, then every 90 after two minutes. It polls as soon as a hidden tab
  becomes visible again, says so when the link is revoked or the bot stops answering, and follows only
  same-site paths other than itself. The import page gains an h2 "How to get a cookies.txt file" with an
  h3 per device. Android uses Firefox and the cookies.txt add-on, so no computer is needed. iPhone comes
  second, because most blind phone users are on VoiceOver, and says plainly that there is no reliable
  way there. The page also gains a link straight to the file field and a warning not to sign out of
  YouTube afterwards. The file field drops its `accept` filter, which Android's picker can use to hide
  the download. **Not verified on a real phone:** that the add-on installs and exports to Downloads on
  Firefox for Android, and that its popup works with TalkBack.

- **[062]** A bot whose mpv has stopped answering now restarts itself instead of hanging silently. On
  2026-10-04 a YouTube live broadcast ended on one bot of several on a host and libmpv's core thread stopped servicing
  requests at 22:00:43. Every later call into mpv blocked inside C: nine play commands, `s`, and `rs`,
  whose restart begins by terminating mpv. TeamTalk chat kept arriving and commands kept starting, so it
  read as "the bot ignores commands" for over two hours, with nothing in the log at any level. A py-spy
  dump showed every stuck thread parked in `mpv_get_property`, `mpv_set_property` or `mpv_command`,
  PulseAudio healthy, and no hooks that could deadlock the core against the event thread. The end-file
  handler was a victim, not the cause. `bot/player/mpv_watchdog.py` asks mpv for `idle-active` every 15s
  from one thread and watches the clock from another (a blocked call cannot time itself out). After 60s
  unanswered it logs every thread's stack at CRITICAL and exits with status 70, and the container's
  `always` restart policy brings the bot back. Also, mpv's own messages were all logged at level 5, below
  DEBUG, so its errors never appeared at any configured level. Now `fatal`/`error`/`warn` reach
  CRITICAL/ERROR/WARNING and `info` reaches DEBUG, so the next freeze has mpv's last words in the log.
  Why the core stopped is still unknown: its thread runs no Python and the image has no gdb.

- **[061]** A TeamTalk event the bot does not recognise no longer leaves it deaf. Creating a user account
  on the server sends every admin-logged-in client event 410 (`CLIENTEVENT_CMD_USERACCOUNT_NEW`).
  `EventType` had no member for it, or for nine other events the 5.22 SDK defines, so `EventType(410)`
  raised `ValueError` in the TeamTalk thread and ended it. That thread is the bot's only reader of chat
  and connection events, and nothing else noticed: the player, the pre-warm timer and the process all
  kept running, so the container stayed up, `restart=always` never fired, and the bot sat in its
  channel ignoring every command until someone restarted it by hand. captianbubblebot did this three
  times, all on 410; AshWells once on 410, and Chris-Test once on 420 (account removed). Three layers
  now, because each guards against a different failure: the missing events are in `EventType`, and
  any code a future SDK adds maps to `EventType.UNKNOWN` instead of raising; an exception while
  handling one event is logged and that event skipped, rather than ending the loop; and if the thread
  does stop without being asked to, the main loop notices and exits the process, so Docker restarts
  the bot. That last one also covers the thread's own give-up paths, whose `sys.exit(1)` only ever
  ended the thread and left the same deaf bot behind while logging "The bot is stopping". The exit is
  `os._exit`, not `close()`: a bot whose player or browser is wedged can block on the way out, and a
  bot hanging in shutdown is no better than the deaf one. A test fails if an SDK upgrade adds an event
  that `EventType` does not name.
- **[060]** Manage Bots has a new option 8, Edit Bot Configuration: Create Bot's questions asked again for
  one existing bot, after a yes/no on renaming it. A rename moves the bot's folder and recreates its
  container under the new name, with `TTBOT_INSTANCE` (the YouTube bridge's id for the bot) changed to
  match. `docker rename` alone would keep the volume pointing at the old folder, and if the new
  container cannot be created, the folder is moved back and the old one restarted. Each question names that bot's current value and Enter keeps it, passwords are
  never printed (only whether one is set), and a period clears a password or removes the startup
  command. Only the changed settings are listed before you confirm, and a running bot is offered a
  restart. Bulk Update Configuration could already target one bot, but it took its "current" values from
  whichever bot sorted first, so it could not tell you what the bot you were editing had. Values reach
  jq through `--arg`, not by being pasted into the program, and are read with `read -r`, so a password
  with a quote or a backslash is saved exactly as typed. Create Bot and Bulk Update still drop
  backslashes, and Bulk Update breaks on a quote. Every Manage Bots item from the old 8 down moves one
  number later: Bulk Update is now 9, the ufw firewall item 16, and Return 17.
- **[059]** A bot left alone in its channel keeps playing. It used to stop playback the moment the last
  listener left, which threw away whatever was streaming — a radio station or a long queue had to be
  started again by whoever came back. The new `player.stop_when_solo` option restores the old behaviour
  when set to `true`; it defaults to `false`. The move back to the default channel is unchanged either
  way, so a bot that was pulled into another channel returns home still playing. Existing bots gain the
  key through the migration defaults in `streamerbot.sh`, and a `config.json` without it gets the model
  default, so no bot needs editing for the new behaviour to apply.
- **[058]** An idle bot no longer burns a quarter of a core. On kevin2 (8 threads) 26 of 30 bots sat at
  17-46% CPU each while playing nothing, about seven cores between them, which starved AzuraCast on the
  same host: load average 74, Liquidsoap falling up to 41 seconds behind real time, and stations
  answering `nextsong` with `Queue is empty!`. Sampling one such bot with py-spy put all of its Python
  code under 2% of a core, so the 10 ms `loop_timeout` polls are not it. The CPU was one native thread in
  the TeamTalk SDK, always runnable and making no system calls, created alongside PulseAudio's
  `threaded-ml` when the SDK opens its input device. Every bot used input index 0, which in the image is
  the ALSA `pulse` device: the sink's monitor reached through the ALSA plugin, and the SDK's capture
  thread busy-waits on that route. Bots that had not opened their input stayed under 1%.
  SDK 5.22a also lists the same monitor natively under `SOUNDSYSTEM_PULSEAUDIO` as
  `StreamerBotSink.monitor`, and a config that names no input device and leaves the index at 0 now
  selects it. Measured on kevin2's TestBot by setting that name in its config: 21.5% idle before, 2.2%
  after, and the capture stream now opens at the sink's own 48 kHz instead of being resampled to 44.1.
  A configured `input_device_name` or non-default `input_device` is still honoured, and where the monitor
  does not exist (outside the image) selection falls through to index 0 as before.
- **[056]** YouTube live streams play. They were not merely cut short — they produced **no audio at
  all**, while looking to the bot exactly like a track that was playing. The stream proxy asks upstream
  for a byte range, and a live broadcast is not a file: YouTube answers a byte-range request on one with
  **`206` and `Content-Length: 700000`, and then sends no body whatsoever**. Measured three times in a
  row against a live URL on 2026-09-21 — 206, a length, zero bytes, connection dropped after ~36s; held
  open for 122 seconds in a longer probe, still zero. So the relay promised mpv a body that never came,
  mpv raised no error because the stream was open and valid, and nothing anywhere logged a thing. In
  kuhao's log a real broadcast sat silent from 20:16:06 to 20:28:30 — **twelve minutes and twenty-four
  seconds**, five `start-file` events, four stream refreshes, one `track_abandoned reason=4` at the end,
  and not one warning in between. Re-resolving could never have helped: every fresh URL behaves the same.
  None of the existing nets caught it — [052] watches for a short **EOF** and mpv never reached one,
  [054] logs a **403** and this is a **206**.
  The relay now detects a live URL (YouTube marks them itself with `live=1` and `noclen=1`) and walks the
  broadcast with `&sq=N`, which is how the live endpoint is actually addressed: one complete segment per
  request, and a request for the segment after the live edge blocks until it exists, which is the
  real-time pacing a broadcast wants rather than something to time out. Verified end to end against the
  live stream that prompted this, through the real proxy with real mpv and the bot's own option set:
  3,177,203 bytes over three minutes, playback position advancing in lockstep with the clock, no
  timeouts. Live responses deliberately carry **no `Content-Length` and no `Accept-Ranges`** — a
  broadcast has no length and cannot be seeked, and a length is precisely the promise that made the
  original failure invisible. Ordinary videos are untouched: the split is on the URL, and a test pins
  that a non-live URL still takes the windowed path with a `Range` header and no `sq`.
- **[057]** The stream proxy says when upstream returns success with an empty body. A 2xx that carries no
  bytes is the one failure shape nothing downstream can see — the status says yes, so no error is raised,
  and mpv holds an open stream that never produces a sample. Both paths now log it: the live walk per
  segment, and the windowed path when a window comes back empty and the file is not yet complete, which
  means it is about to request the same bytes again. Twelve minutes of silence went unremarked at every
  log level for want of this line.
- **[055]** YouTube tracks play all the way through again, instead of stopping after about a minute.
  There are **two** proof-of-origin tokens and they are bound to different things. The *player* token is
  bound to the session — `visitorData` signed out, the account's `DATASYNC_ID` signed in — and is what
  gets a datacenter address past "Sign in to confirm you're not a bot" when the stream is resolved. The
  *GVS* token, the `&pot=` on the `videoplayback` URL that Google's CDN checks, is bound to the **video
  ID**. The bridge minted one session-bound token and used it for both roles, and a token whose binding
  does not match is not rejected — it is silently ignored. So every resolved URL behaved byte for byte
  like one carrying no token at all: the first ~1,024,000 bytes served, a flat 403 on everything past
  that, at any offset and any window size. Measured on the VPS on 2026-09-21 against freshly resolved
  URLs for three videos, with the bot confirmed signed in (`ytcfg.LOGGED_IN: true` from YouTube itself,
  using the bot's own cookie jar): the URL as resolved, the same URL with the session token removed
  entirely, and the same URL with a token bound to the trimmed `DATASYNC_ID` all 403 at byte 1,200,000;
  substituting a token bound to the video ID returns 206 at every offset, and an open-ended range from
  the middle of the file then serves the entire remainder in one request. The bridge now mints a
  video-bound token after deciphering and puts it on the URL, replacing the one YouTube supplied. **The
  two tokens are not interchangeable** — each fixes a different half of playback — which is why the
  session-bound one stays exactly where it was on the player request. This is what [052] and [054] were
  reporting rather than curing: [052] stopped a truncated stream reading as a finished track, [054] made
  the relay say so in the log, and both stand, but the tracks were never short. The stream proxy keeps
  its windowing as a safety net for a token that fails to mint, not as the remedy.
- **[052]** A YouTube stream that dies mid-track no longer reads as a track that finished. When the
  stream proxy has a later window refused upstream, it has already sent mpv a `Content-Length` for the
  whole file, so all it can do is stop writing; ffmpeg reports that as "Stream ends prematurely",
  reconnects a few times at the offset it reached, and then fires end-file with reason **EOF** — the
  same event a track that genuinely ended produces. Measured against a real libmpv: a 60s file truncated
  after 0.4s gives `reason=0`. `on_end_file` only ever special-cased `ERROR`, so every one of these went
  straight to `next()` with no refresh, no error and **no log line at any level**. On a playlist whose
  streams were all being refused, that is 282 tracks in 451 seconds — which reads as the bot picking bad
  tracks rather than every track failing the same way. `Player` now keeps the last `time-pos`/`duration`
  it saw (mpv clears both before end-file arrives) and treats an EOF that lands well short of the track's
  own length as a failed stream. A stream that died within a few seconds of the start is re-resolved, as
  an error already was; one that died further in is abandoned and **logged** rather than retried, because
  re-resolving restarts the track from the beginning against a URL subject to the same limit — the
  listener would hear that same opening minute four times and the track would be dropped anyway. Live
  streams have no duration and are unaffected; so is a seek to the end, which leaves `time-pos` near the
  duration.
- **[053]** The stream-refresh budget is reset when a track starts. The counter lives on the `Track`, and
  `track_list` holds the same objects for the life of the session, so a track that exhausted its three
  attempts once was skipped instantly every later time it came round — for a looping playlist, for ever.
  A `playback-restart` callback did write `_stream_refresh_attempted = False`, but nothing has ever read
  that name; the counter in use is `_stream_refresh_attempts`. The dead write is gone and the reset now
  happens in `_play` for a `Track`, deliberately not for the `_play(url_string)` retry — resetting there
  would let a stream that loads and then fails retry without end.
- **[054]** The stream proxy says when it truncates. `_relay_windowed` returned silently on a refused
  window, which is the one place that knows the upstream status behind a track that is about to look
  short; it now logs the status, the byte offset and the token. Without it, a run of unplayable tracks
  was indistinguishable in the log from a playlist playing through.

- **[051]** `update.sh` no longer strips the executable bit off the git hooks, which it had been doing on
  every single update. Its permissions pass flattens every tracked file to 664 and then restores `+x` for
  `*.sh` in the repository root only; `.githooks/pre-commit` and `.githooks/pre-push` match neither, so
  they were disabled again within minutes of being installed. **This corrects [049]**, which blamed a
  checkout rewriting the file — that was a guess and it was wrong. The real cause is this pass, it is
  recurring, and on a host running `streamerbot-updater.service` it fires on a timer, which is why
  `tools/install-hooks.sh` appeared to work and the hook was dead again shortly after. The restore now
  globs `.githooks/*` so a hook added later is covered without anyone remembering the line is there.
  Deliberately not restored from `git ls-files` modes, which would have been self-maintaining but reads
  from a polluted record: roughly seventy files are tracked 100755 that should not be, including
  `README.md`, `LICENSE`, `config.json` and the `.po` catalogs. That is worth fixing separately and is
  not fixed here.

- **[050]** A pre-push hook now runs the suite before a push leaves the machine, in both of the places it
  has to run. Running it only in the image is not enough and looks like it is: `tests/deployment/` and
  `test_update_shared_youtube.py` skip there and are counted as passes, so the image reports 646 tests OK
  with all 181 deployment tests sat out — which is exactly how [048] failed CI five times while the
  in-image job stayed green. The reason they skip is **not** the `.dockerignore` exclusion CLAUDE.md
  claimed, since the `-v "$PWD:/work"` mount restores the scripts; it is that the image has no `jq`.
  CLAUDE.md is corrected. Missing Docker, image or `jq` is a warning and not a refusal, so a collaborator
  without them can still push, and the hook says plainly which half went unrun rather than implying full
  coverage. Costs about two minutes; `git push --no-verify` skips it. CI now also syntax-checks and
  shellchecks `.githooks/`, which its `-name '*.sh'` filter had never matched, so neither hook was
  covered.

- **[049]** `.githooks/pre-commit` is now stored executable (mode 100755). It was stored 100644, so git
  ignored it and said so only in a hint that scrolls past above the commit's own output — the plan-drift
  and private-file checks had been silently skipped for an unknown number of commits on this clone.
  `tools/install-hooks.sh` does `chmod +x`, but that fixes only the working tree, and the next checkout
  that rewrites the file restores the stored 644 and undoes it; editing the hook in aa27873 is the likely
  moment it was lost. Storing the bit means a fresh clone gets a runnable hook and an edit cannot silently
  disable it. Note that a clone with `core.fileMode=false`, as this one has, cannot commit a `chmod` at
  all — `git update-index --chmod=+x` is the only way to change the stored mode there. Other scripts at
  644 were checked and are correct: `youtube_egress.sh` is sourced, and the rest are invoked with an
  explicit `bash` prefix.

- **[048]** Fixed the CI unit-test failure on every push. `test_the_warning_names_what_still_works` still
  asserted "YouTube and Spotify still work", which stopped being true in Phase 9 when YouTube sign-in moved
  onto the portal; the script's warning was rewritten then (correctly) and the test was not. It now pins the
  current wording: Spotify still pairs, YouTube is named as affected, an already-connected account keeps
  playing. It went unnoticed because `tests/deployment/` skips inside the Docker image, so only the
  host-runner job runs it. Test change only.

- **[047]** Recorded what ProtonVPN's free WireGuard servers did on this host: they connect, and YouTube
  still refuses every address (6 tried). No code change; the plan's Phase 13 now says a datacenter VPN is not
  the fix, so the next session goes to a residential proxy instead of trying another VPN.

- **[046]** A VPN that fails to connect now says why. A server that never answers (gluetun's
  `TLS key negotiation failed`) is reported as "not a password problem", because the login is only checked
  after the server answers and people otherwise retype passwords for an hour; a rejected login is named as
  that. For providers other than ExpressVPN (whose servers are UDP-only) a silent server is retried once
  over TCP. A failed setup removes the container and resets the saved setting to direct, where before it
  left a dead proxy saved for the next recreate. ProtonVPN gets a free-servers prompt and WireGuard steps
  in the account help. Written after ExpressVPN failed on this host with no reply to any handshake packet.

- **[045]** The plan now records Phase 13, the YouTube egress work, including what it ruled out and what is
  still unverified. Without it the next session would re-suspect the DataSync binding, which was
  measured and is not the cause, and would trust a one-video test that passes on a blocked address.
  Also brings the local plan copy in line with the repository's, which had fallen behind on the CI
  build-naming paragraph. Changes the plan only.
- **[044]** Cloudflare WARP is now a choice in the "YouTube Egress" menu, and the menu explains how to get
  a VPN account for people who have none. WARP is free and needs no account. It was run end to end
  before being added: through it, all three test videos played, including two that this server's own
  address is refused for, and its single port answers both SOCKS5 and plain HTTP proxy requests, so no
  adapter is needed. Switching WARP's address is unreliable (a fresh registration gave the same
  address once and a new one the next time), so the menu tries twice and then says what happened
  instead of claiming a switch, and points to a VPN for more choice. The account help is plain numbered
  lines a screen reader reads in order. Not tested: a paid VPN provider, which needs an account; the
  provider steps in the help follow gluetun's provider list and should be checked against its wiki.
- **[043]** YouTube traffic can now leave the host through a VPN container or a proxy, chosen from a new
  "YouTube Egress" menu (and `--youtube-egress`, `--check-youtube-egress`, `--rotate-youtube-ip`).
  From an OVH address YouTube refused most stream requests with "Sign in to confirm you're not a bot",
  signed in or not, and probing showed the cause was the address, not the sign-in or the token binding
  (both forms of the DataSync ID failed the same way). The VPN option (gluetun) restarts onto a
  different server when asked, never accepts an address it already used, and proves the new one by
  playing three videos through it, because one video is not a test: an old one resolved from OVH while
  two recent ones were refused. The proxy is applied to the bridge (Node's `NODE_USE_ENV_PROXY`) and to
  the stream relay, since a stream URL is signed for the address that resolved it. Proxy settings live
  in untracked files, not `project.env`, because they hold credentials. The proxy listens on Docker's
  bridge address only, never publicly. Also: `youtube.com/live/`, `/embed/` and `/v/` links are now
  recognised (about fifty `/live/` requests died as "Invalid YouTube URL"), and a URL the bridge cannot
  read is no longer retried. Not tested: an actual VPN or proxy, which needs credentials.

- **[042]** CI builds are now identified by the UTC time the run started, written `YYMMDD.HHMMSS` —
  the prerelease tag is `build-260920.002545` rather than `build-<run number>-<short sha>`, and the
  same stamp names the zip, the unit-test and in-image test reports, the CI Docker image tag, the
  release notes, and the CI email's subject and body. A commit hash identifies a commit, which Git
  and GitHub already do better than a build tag can; what a releases page or an email subject has to
  answer is which build this is and whether it is newer than the one you have, and a timestamp
  answers that on sight. The commit hash is still in the release notes and the email as detail.
- **[041]** The rule that every coding task publishes an artifact page now applies only where a
  browser exists: Windows hosts and Linux desktops publish; a headless Linux command-line session
  does not, and reports in the terminal instead. The page is opened in a browser, and a headless
  server has none, so the page was work nobody could open. Changes CLAUDE.md and the plan.

- **[040]** The manager can now allow each bot's account portal port through ufw, from
  Manage Bots, option 15, or `streamerbot.sh --firewall`.

  A free port was only half of reachability: with ufw on, the portal bound
  correctly and the link still would not open, and the only advice was "allow it
  through your firewall" with no help doing so. It checks whether ufw is
  installed and active, says per bot whether the portal port is allowed, prints
  the exact `ufw` command it runs and what ufw answered, and asks before
  changing anything. When a bot's port has changed it offers to remove the old
  rule; only rules it created (commented `StreamerBot portal <bot>`) are ever
  removed. After ports are handed out on create, restore, Start All and
  Restart All it adds missing rules by itself, but only if ufw is already active.

  Only the portal port is opened. go-librespot's API port and the stream relay
  are loopback-only on purpose. A portal listening on 127.0.0.1 or switched off
  is reported and skipped, since opening its port would do nothing. ufw is never
  enabled from here: on a remote host that can cut off the SSH session running it.
  Tested against a stub ufw; the real ufw's output format is assumed from 0.36.

- **[039]** Creating a bot, and editing bots, now ask whether the account portal
  should be reachable from other computers.

  `auth_portal.host` has always decided this: `127.0.0.1` is the machine the bot
  runs on and nothing else, `0.0.0.0` is every interface. The setting worked. The
  only way to reach it was to edit JSON by hand, over SSH, on a headless server —
  while the bot itself printed "set auth_portal.host to 0.0.0.0 in this bot's
  config.json" whenever it detected the problem
  (`bot/modules/public_address.py::reachability_warning`). A workaround the
  software tells you to perform is a question it should have asked.

  It is asked rather than defaulted to `0.0.0.0`, and the question says what the
  choice costs. The portal takes account passwords and one-time codes and has no
  login page by design: a link is minted only by a TeamTalk command from a user
  who already passed `check_access`, and the token in it is the proof. That is
  sound against someone guessing a URL and it is not encryption, so opening the
  portal to the network puts those links, and what is typed into them, on it in
  plain HTTP. Choosing to open it also prints the firewall sentence, because a
  free port is only half of reachability. Pressing Enter still gives loopback.

  One function, `ask_portal_host`, serves both callers. Two copies of this
  question would drift, and the sentence about what it costs is the half most
  likely to be dropped from the copy. In Bulk Update Configuration it is option
  7, and "Everything" moved from 7 to 8.

- **[038]** A restore, or a bot folder copied in by hand, now keeps the YouTube
  sign-in it arrives with instead of deleting it, and no longer gives advice
  about a device code that no longer exists.

  This reversed twice and the messages went stale with it. The old TTMediaBot
  played YouTube from a `cookies.txt` in the top of the bot's folder. Phase 2
  replaced that with an OAuth device code, so the migration deleted the file and
  said "This version signs in with a code instead. Send li yt." Phase 9 then
  retired the device code as well, because YouTube answers 400 to every
  OAuth-authenticated player request and refuses anonymous playback from
  datacenter addresses. Cookies are how it signs in again. So the migration was
  destroying a working account and, on the way out, directing people to a screen
  that had been removed two phases earlier.

  The file is now staged as `youtube_auth/imported_cookies.txt` and imported by
  the bot a couple of minutes after it starts. It is deliberately **not** written
  straight to `youtube_auth/cookies.txt`, where the bridge reads: that file and
  the bot's own Chrome profile have to agree, because the keep-alive asks Chrome
  whether YouTube still considers it signed in, and a session present only in the
  file answers no — a perfectly good session would be marked expired on its first
  refresh. Importing goes through `YouTubeSessionKeeper.import_text`, the same
  path as a session pasted into the portal, which loads it into the profile
  first, and which already handles arm64 having no Chrome at all.

  Three rules the staging keeps. A file carrying no Google sign-in is not kept,
  checked the same way `bot/auth/cookies.py::has_google_session` checks it — one
  of SAPISID or a `__Secure-` twin *and* one of SID or a twin, since either alone
  is not signed in. A bot that is already signed in keeps the account it is
  using, because the staged file came out of a backup and can only be the older.
  And a session YouTube refuses is renamed rather than deleted: a restore does
  not destroy what it was given, and a file named for the reason it was refused
  is something a user can act on.

  Signing out removes a staged file too. Without that, a bot signs itself back in
  minutes after someone deliberately signed it out, with nothing on screen to
  explain it.

  The port-conflict note was wrong in the same way and is corrected. It told
  people "YouTube and Spotify sign-in are unaffected: those use a code in the
  channel rather than the portal." YouTube's sign-in *is* a portal page now —
  `li yt` mints a `/connect/yt` or `/import/yt` link — so a portal that cannot
  bind does stop it, and the note sent people looking in the wrong place. Spotify
  genuinely is unaffected, and that distinction is now what the note makes.

- **[037]** Spotify and Amazon Music search for albums, artists and playlists as
  well as songs, and a bare `p QUERY` still plays the song.

  Spotify asked `/search` for `type=track` only, so however well the list
  labelled its results there were never any albums or artists in it to label. It
  now asks for all four types in one request. Selecting a container with `sl`
  expands it into its tracks through the same `get()` a pasted link already uses,
  rather than handing the daemon an album URI where it expects a track — an
  artist URI in particular names nothing that can be played at all. The list
  reads "Album: Lifer, by MercyMe" while `Playing` still says
  "MercyMe - Even If", because the queue, the recents list and every existing
  message use that second form and changing it was not part of this.

  Amazon Music already returned the four kinds, and ordering containers first
  therefore meant a bare `p QUERY` started whichever album or artist the page
  rendered first. Both services now promote their best single song to a top
  result, which is what Apple Music gets from its own search page, so the
  containers can lead the list without the bare command losing the song.

  Two more defects in the Amazon search, found while there. Its URL interpolated
  the query raw into a path segment, so "AC/DC" asked for the album listing of an
  artist called AC and anything after a question mark was dropped; it is encoded
  now. And it waited a flat 3.5 seconds before scraping, which on a slow host
  returned nothing and on a fast one could catch a partial render — the same
  failure Apple Music was measured hitting, where the settled top result was
  absent from the set read too early. It now reads until the list stops changing.
  It also picks up the artist from the surrounding row, so its lines name one.

  The ordering, labelling and top-result rules moved to `bot/services/results.py`.
  They lived in `browser_service.py` while the four browser services were the
  only users; Netflix borrowed them, then Spotify, and a third borrower is where
  shared vocabulary stops being a detail of one module. Apple Music's own copy of
  the spoken-title wording is gone with it.

- **[036]** Every coding task now publishes an auto-updating Artifact page and
  hands back the link, recorded as a convention in `CLAUDE.md` and the plan.
  Terminal scrollback is the worst medium for this project's users: it cannot be
  navigated by heading, a long tool result buries the one sentence that matters,
  and re-reading it means arrowing through output written for a machine. The
  page is republished to the same URL as the work moves, is held to the same
  screen reader standard as the web portal, names what is still unverified
  rather than only what passed, and ends with a summary that stands on its own.
  It is a view of the work; `CHANGELOG.md` and the plan remain the record.

- **[035]** `python tools/compile_locales.py` works again on a checkout whose
  path contains a space. It built one interpolated string per babel command and
  ran it with `shell=True`, so the shell split the path and babel was handed
  half a directory name; it exited non-zero and the script reported "Bable is
  not installed" for a babel that was installed and working. The commands are
  now argument lists run without a shell. Found while regenerating the catalogs
  for the strings below, which is the documented workflow, so on such a host the
  documented workflow could not be run at all.

  The same script also wrote absolute paths into every `#:` source reference in
  the `.pot` and `.po` files. Catalogs generated inside the image said
  `/work/bot/__init__.py`, and running the documented command on a developer's
  machine rewrote all 390 of them to that machine's own path — an unreadable
  diff, and a local path committed to the repository. Babel additionally wraps a
  path containing a space in bidi isolate characters, so on such a host the
  references stopped being plain text. Paths are relative now and every babel
  command runs from the repository root, so the output is the same wherever it
  is generated. Normalising the existing `/work/` prefixes is a one-time part of
  this change and accounts for most of its diff.

- **[034]** `sv SERVICE h` now explains the service. Every service set
  `self.help = ""` in its constructor and nothing ever set it to anything else,
  so `sv am h`, `sv yt h` and `sv az h` all answered "This service has no
  additional help" — while the `sv` listing was telling users to send exactly
  that command. Each service now says what it plays, what it needs, what it
  cannot do, and the command that connects it, with its current status on the
  first line so the answer is about this bot rather than the service in general.
  Spotify's says plainly that pairing the account and being able to search by
  name are two separate things, which is the case most likely to leave someone
  concluding their pairing failed when it did not.

- **[033]** `sv` now works out whether a service is ready at the moment it is
  asked, instead of repeating a string left behind by startup. `initialize()`
  set "Apple Music is not ready yet." when no browser engine was attached yet —
  true at that instant, because the services are built before the engine exists
  — but `attach_engine()` never cleared it and nothing else ever wrote to that
  field. The warning therefore outlived its condition for the whole life of the
  process, and `sv am` reported Apple Music as not ready in the same minute
  Apple Music was streaming into the channel. `sv SERVICE` now reports disabled
  with the reason, not connected with the command that fixes it, or connected
  and ready; the sign-in state comes from the same portal lookup `li` uses, so
  the command still answers instantly. Deliberately not a live browser check:
  that is several seconds, and until [031] it would also have stopped the music
  to answer. Netflix and Spotify had the same uncleared warning and are fixed
  with it.

- **[032]** Search results mode lists every result, each named by what it is.
  Two separate limits were both 1: the `slc` count defaulted to 1, so `p QUERY`
  asked the service for a single result and read it back as a numbered list with
  one entry in it, which is not a choice. `slc` now defaults to 25 and `slc 0`
  means as many as the service returns; `services.*.search_results` keeps its
  value of 1, because that one is the bare `p` that plays the best match and
  genuinely wants one. The list also says what each entry is — "1. Album: Abbey
  Road", "2. Track: A Song" — from a formatter that was written in Phase 6,
  tested, and never actually called: the command printed bare titles, so an
  album, an artist and the song on that album were three identical-looking
  lines. Netflix is its own class rather than a browser service and its results
  carry the same kind, so it borrows the same labelling instead of being the one
  service whose list still read back as bare titles. Services whose results
  genuinely have no kinds — YouTube, Spotify — still get a plain list rather
  than every line labelled identically.

- **[031]** Searching no longer stops the music on Apple Music, Amazon Music,
  Netflix and Disney+. The browser engine kept one Chrome tab per service, and
  that tab is where the audio is: Apple Music's search navigates to the search
  page, and checking whether the service is signed in navigates to the home
  page, so both ended whatever was playing. Nothing reported it, because nothing
  failed — no exception, no end-of-track event, and `Player.state` still said
  Playing, so it could only be noticed as behaviour and described in prose. Each
  service now has a player tab that only playback may navigate and an auxiliary
  tab for search, sign-in checks, the login form, profiles and session
  export/import. Both live in the same browser profile, so they share the
  sign-in. In search results mode this is what lets `p QUERY` read out a list
  while the current track keeps playing until `sl NUMBER` picks from it.

- **[030]** Restoring or adopting a configuration from TTMediaBot now recognises
  it by shape rather than by its version number, and repairs its default service
  on disk. Two gaps, both of which let a foreign configuration through looking
  fine. First, `bot_dir_is_legacy` decided lineage from the TTMediaBot cache and
  log filenames, so a config from a fork that had renamed those but still carried
  `services.vk` or `services.yam` was reported as already current and said so to
  the user. `bot/migrators/config_migrator.py` has always decided this by shape,
  for the reason recorded there — a fork that reached its own version 2 means
  something entirely different by it — and the shell now decides it the same way.
  Second, the shell migration never touched `services.default_service`, so a
  restored bot kept `"vk"`, which this bot does not have; `ServiceManager` looks
  that up in a plain dict, so the bot died during startup with a traceback rather
  than anything a user could act on. The bot's own migration repaired this at
  startup, so it was survivable, but only after a restart and only in memory
  until the config was rewritten. It is now set to `yt` when the migration runs,
  and the change is named out loud because it changes which service a bare search
  uses.

- **[029]** A bot folder copied into `bots/` by hand can now be adopted from the
  menu: Manage Bots, then "Adopt Bot Folders Copied Into bots/". Backup and
  Restore was the only supported route, but copying the folder straight in over
  scp or a file manager is the obvious thing to do when the folder is right
  there, and it failed silently. Every menu item works from
  `docker ps -a -f label=role=streamerbot`, so a folder with no container was
  absent from all of them — no error, nothing in any log, because no code ever
  ran for it. The manager now also says so on startup rather than leaving it to
  be discovered.

  Adopting scans for folders with no container, reports what each one is
  (nickname, server, and whether it came from an older version) before anything
  is changed, and only then asks. It puts the folder through the same migration
  a restore uses, so there is one set of rules rather than two that drift: the
  new configuration sections and services are added, TTMediaBot's cache and log
  files are renamed keeping their contents, the original is kept as
  `config.json.pre-migration`, and the nickname, account, server and channel are
  never touched. The account portal, go-librespot and stream relay ports are made
  unique, because a copied folder arrives holding the ports it had on the machine
  it came from and would take them from whichever bot already has them.

  Three cases it refuses rather than guesses at: a folder name that cannot be a
  bot name (a space is the usual reason — the name becomes the `bot_id`, which is
  what stops one bot reaching another's YouTube session, so the name has to meet
  that rule rather than the rule being relaxed); a `config.json` that is not
  valid JSON; and a folder holding several `config.json` files, where there is no
  way to tell which is the bot's. Where someone copied a whole installation
  rather than one bot's data folder, the bot's own files are moved up and the
  source tree beside them is left alone.

  A folder that already has a container is never a candidate, including a stopped
  one, so a bot someone deliberately stopped is not rebuilt behind their back.

- **[028]** Translation catalogs regenerated. They had not been updated since
  Phase 0, so every string added since then, including all of Phase 9's portal
  pages and chat messages, never reached translators and appeared in English in
  every locale. The new strings are now in the `.pot` and all seven `.po` files,
  still untranslated. The compiled `.mo` files are smaller because they had been
  built from older `.po` files and held entries the code no longer uses. No
  translation the code still uses was lost. The one entry that dropped out (the
  search results count help, in Arabic and Hungarian) was already marked fuzzy,
  and its translation said the count resets to 5 when it resets to 1.
- **[027]** YouTube signs in as a real browser session (Phase 9). A bot on a VPS
  could not play YouTube at all. Its log from 10 to 13 September shows 3,577 failed
  attempts to get a stream and not one success. Signed in with the device code,
  YouTube answered 400 to every request. Signed out, every client answered
  `LOGIN_REQUIRED: Sign in to confirm you're not a bot`, because YouTube does not
  trust datacenter addresses. The one thing YouTube still plays for is a real
  browser session: its cookies, plus a proof-of-origin token tied to the account.

  - **Signing in.** `li yt` now sends a portal link instead of a device code. The
    page signs a Google account in through the bot's own Chrome, in its own
    profile. When Google asks for approval on a phone, the page says so, shows the
    number to tap if there is one, and has an "I have approved it on my phone"
    button. When Google asks for a typed code, the existing code page is used.
    Every page recommends a Google account made for the bot, because Google may
    restrict an account that plays automatically from a server. The Google
    password is not stored.
  - **Importing.** When Google refuses the bot's browser (it often refuses
    automated ones), or on ARM where there is no Chrome, `/import/yt` accepts a
    cookies.txt file exported from your own browser. You can choose the file or
    paste its contents. Where Chrome is available, the imported cookies go into
    the bot's profile, and YouTube is asked whether they are signed in before they
    are accepted. The pasted text is never shown back on an error.
  - **Keeping it alive.** Every six hours (`services.yt.session_refresh_hours`)
    the bot loads youtube.com in that profile, which is what makes Google rotate
    the session. It asks YouTube itself whether the session is still signed in
    (`ytcfg.LOGGED_IN`) and stores the new cookies. Cookie expiry dates are not
    used, because Google ends sessions long before them. The schedule counts from
    the last check saved on disk, so a bot that restarts often still gets
    refreshed. A session Google has ended is marked and not retried until someone
    connects it again.
  - **The bridge** reads `youtube_auth/cookies.txt` and `session.json`. Signed
    in, it ties the proof-of-origin token to the account's DataSync ID instead of
    `visitorData`; a token tied to the wrong one is silently ignored. Its session
    cache key includes the cookie file's modification time, so a refresh rebuilds
    that one bot's session and the shared container is never restarted. The file
    is only rewritten when the cookies actually changed. The device-code routes
    `/auth/start` and `/auth/signout` are gone.
  - **What the requester hears.** A request that YouTube refuses for want of a
    sign-in no longer gets "The selected service is currently unavailable". If the
    session looks alive, the reply is "Renewing the YouTube sign-in. <request> will
    start playing when it finishes". The renewal runs in the background, at most
    once every ten minutes, and exactly one more message follows: the request
    playing, or why it did not. A request that arrives during a refresh is held
    and played afterwards, not dropped. A session Google has ended gets "Google
    signed StreamerBot out of YouTube. To sign in again, send this command: li yt".
    With no session at all, the reply says how to connect one.
  - `yl` now only reports the sign-in state and signs the bot out.
  - The Spotify pairing page's "Check status" button posted to the YouTube page;
    it now posts to Spotify's.

  The portal pages were reviewed for accessibility before they were written. That
  review changed how the number to tap is shown: it is a plain readonly number,
  not spelled out digit by digit like a device code, because the phone's own
  screen reader says "eighty-eight" and the two must match. It also added the
  file picker to the import page.

  **Not yet tried against Google or YouTube.** Google's sign-in selectors,
  exporting the session from Chrome, and the DataSync ID binding all follow
  Google's and youtubei.js's documented behaviour. The first run on the VPS that
  answers `LOGIN_REQUIRED` is the test that confirms them. If sign-in fails, the
  bot's log names the Google page it stopped on. The bot-restart fallback described
  in the plan was not built, because nothing so far needs it.

- **[026]** Download what Apple Music is playing. `dl` downloads the song playing
  and uploads it to the channel; `dlp` with no link downloads the album or
  playlist being played as one zip. If a single song is playing, `dlp` gets the
  album that song is on. Before this, `dl` answered "Live streams cannot be
  downloaded", because an Apple Music track is the browser playing, not a file,
  and the gamdl wrapper from Phase 6 was never called by any command.

  - **The song comes from MusicKit, not the bot's queue.** `p <album>` puts one
    track in the bot's queue but eleven in MusicKit's, so only MusicKit's
    `nowPlayingItem` knows which song is playing. A song from the account's
    library has an id gamdl cannot use, so its catalog id is used instead.
  - **gamdl uses the bot's own sign-in.** It needs a cookies.txt with Apple's
    `media-user-token`. That file is now written from the signed-in Apple Music
    browser profile, so the account connected with `li am` is the one that
    downloads, and nobody exports a file by hand. It goes in a job folder under
    the bot's `data/`, readable only by the bot, and is deleted when the job ends,
    even if the download fails. With no token, the user is told to send `li am`.
  - **One message at the start, one at the end**, following the chat rules: the
    first names what is downloading (and mentions `dlp` while an album or
    playlist plays), and the last says it is in the channel or why it failed.
  - **One Apple Music download at a time per bot.** Decrypting a long album is
    heavy on a small VPS, so a second request is refused and the user is told to
    try again when the first finishes.

  `Uploader.upload_file` is now separate from downloading, so a file already on
  disk can be uploaded with the same wait, error reporting and
  `delete_uploaded_files_after` handling. Not yet tested against Apple's live
  site: the MusicKit fields and the cookie export follow Apple's and
  Playwright's documented shapes, and the first real `dl` on a signed-in bot is
  the test that confirms them.

- **[025]** Apple Music plays what you search for. With sign-in working,
  every request failed with "Apple Music did not start playing:
  Page.wait_for_function: Timeout 30000ms exceeded", and a search for "adventure
  of a Lifetime" tried to play the account's "Favorite Songs" playlist. Three
  faults, each measured against Apple's live site in the bot's own Chrome:

  - **Nothing was ever queued.** `play()` opened the item's page and called
    MusicKit's `play()` with an empty queue, which does nothing, so the 30-second
    wait always ran out. `setQueue({url})` then `play()` started a song and an
    album at once. An empty queue now fails immediately with a reason; an artist
    measured 39 seconds before and under 8 now.
  - **The search address had no storefront.** `music.apple.com/search?term=...`
    redirects to `/us/search` and turns every space into a literal plus sign, so
    Apple searched for "adventure+of+a+lifetime" and ranked an artist named
    Chubb+Bits first. The storefront is now read from MusicKit, which is the
    signed-in account's own country, and put in the address directly: the
    Coldplay song came first, "AC/DC" kept its slash and "C++" its plus signs.
  - **The scraper took every link on the page**, including the signed-in
    sidebar's library, which is where "Favorite Songs" came from. Only result
    links inside `main` are taken now, never navigation, `/library/` or music
    videos.

  Apple's own Top Results now lead, in Apple's order, each saying what it is
  ("Top result: Song: Adventure of a Lifetime, by Coldplay"), since that group's
  label alone does not. An artist never leads, because `p <query>` plays the first
  result and an artist cannot be queued. The scrape waits for the results to stop
  changing rather than a fixed delay. A playback timeout names the likely cause —
  subscription, or a signed-out session and `li am` — instead of passing a
  Playwright error to the channel.

  Verified live signed out, where Apple plays 30-second previews: `p adventure of
  a LIfetime` played Coldplay's song in 1.4 seconds and an album played. Full
  tracks need the signed-in bot, which is the test that confirms it.

- **[024]** The auto-updater no longer rebuilds and restarts every bot for a push
  that changes no bot code. When GitHub moves, it fetches and checks which files
  changed; if all of them are under `.claude/` (the plan and hooks), `.github/`
  (CI and issue forms, which run on GitHub) or are Markdown documents, it skips
  the rebuild, the restart and the announcement in every channel, and logs that it
  did so once rather than every five minutes. A push that changes code and a
  CHANGELOG entry together still updates, a skipped push followed by a code push
  updates with both, and any doubt — an unreadable or empty diff — means update.
  Tests are deliberately not on the skip list, since a needless rebuild is a far
  cheaper mistake than a skipped one. Manual updates are unchanged.

- **[023]** Apple Music sign-in finds Apple's real form. It failed every time with
  "The Apple sign-in form did not appear", because the adapter was written against
  a guess of the page and never checked. Measured in the bot's own Chrome:
  `music.apple.com/login` opens a dialog that spins for 10 to 20 seconds, then shows
  "Continue with Email" — one box and a Continue button — in a
  `commerce/authenticate` frame. Apple's own password form sits inside that on
  `idmsa.apple.com`, zero pixels tall, with the password step marked `aria-hidden`
  and its button disabled, while Playwright still calls those fields visible.

  The old code took the first frame whose address contained "auth" — on the live
  page that was a frame with no form in it at all — and gave up after 10 seconds.
  The new code waits up to a minute, looks only at fields a person could actually
  see (not inside `aria-hidden`, not `tabindex="-1"`, and in frames with real size
  on screen), types the email and presses Continue, waits for the password step to
  be exposed rather than merely present, and presses that step's own button. Checked
  against Apple's live page, typing nothing: it finds the email box, correctly does
  not report the hidden password box yet, and chooses Continue.

  Apple's error text is passed on instead of a generic failure, an address Apple does
  not recognise is explained, split six-box verification codes are typed rather than
  pasted into the first box, and "trust this browser" is accepted so the saved sign-in
  lasts. The steps after Continue could not be observed without a real Apple Account
  and are pinned by tests; the first real sign-in is what confirms them. The overall
  sign-in limit rose from 300 to 600 seconds, because the verification code alone may
  wait 300 and the old limit gave up on someone still typing it.

- **[022]** Planned, not built: Phase 9, YouTube sign-in through a real browser
  session. The test bot's log from 10 to 13 September has 3,577 failed stream
  resolution attempts and no successful fetch: the OAuth device code gets a 400
  on every playback request, and anonymous playback is refused as bot traffic
  from the VPS address. The plan replaces device-code sign-in with a Chrome
  session per bot, kept alive by a scheduled per-bot refresh, with a cookie import
  page for when Google refuses automated sign-in. It records why Chrome rather
  than a text browser, why the session is kept alive rather than "renewed", why
  cookies stay out of `config.json`, and why holding a request beats asking the
  user to resend it. It also records that this reverses the Phase 2 decision
  against cookie files.

- **[021]** YouTube and YouTube Music playback no longer hands mpv a googlevideo.com URL directly.
  A new loopback relay (`bot/services/stream_proxy.py`, port `player.stream_proxy_port`, default
  4420) fetches the stream in bounded byte-range windows and hands mpv a local URL instead, because
  Google's CDN answers a bare 403 to the single open-ended request mpv normally makes for anything
  past a per-video byte limit that isn't a fixed constant — a limit low enough that this was hitting
  ordinary, non-obscure tracks, not just edge cases. Without this, `on_end_file`'s stream-refresh retry
  saw the 403 as a normal playback error, re-resolved to an equally-doomed URL, and silently advanced
  to the next track — which looked like the bot racing through 15+ autoplay tracks in under two
  seconds. A window that still 403s is retried at half size rather than failing the track, since the
  CDN's limit was measured to vary by video/session rather than holding at one number.

- **[020]** `YtService.get()` now retries any transient bridge/CDN error up to twice before giving up,
  not only ones whose message looks auth-related. A bare bridge hiccup used to surface as "The selected
  service is currently unavailable" on the very first try.

- **[019]** The YouTube stream-refresh retry (`on_end_file` in `bot/player/__init__.py`) now backs off
  briefly and allows up to 3 attempts instead of exactly 1 with no delay, since a freshly re-resolved
  stream URL can hit the same transient failure the original did.

- **[018]** Fixed "Straemer Bot" in the update-in-progress broadcast from 6d2e477.
  It is sent to every user in the channel and read aloud, so a misspelling of the
  bot's own name is heard by everyone every time an update runs. The wording is
  otherwise untouched.

- **[017]** The auto-updater checks GitHub every five minutes instead of every
  hour. An hour is too long to sit on a fix for something that stops the bot
  working, which is the case that matters. Five minutes is also the floor
  `auto_updater.sh` already enforced, so this is as aggressive as it goes. It
  still does not react to individual pushes: it wakes on the interval, asks
  whether the branch moved, and only rebuilds if it did.

- **[016]** Netflix, Disney Plus, Apple Music and Amazon Music could not sign in
  or play on any bot container that had ever been restarted, which — since bots
  are created with `--restart always` — was all of them after their first start.
  Apple Music sign-in failed with `Target page, context or browser has been
  closed`, and underneath it Chrome had said `Missing X server or $DISPLAY`.

  `/tmp` survives a `docker restart`, so Xvfb's lock file still held the previous
  run's pid — and after a restart that low pid is alive again in the fresh pid
  namespace, so Xvfb concluded a server was genuinely running and exited. This is
  not the stale-lock case Xvfb cleans up itself, which is why a lock naming a dead
  pid does not reproduce it. Measured over four starts of one container: display
  present on the first, absent on all three restarts.

  The lock and socket are now cleared when — and only when — no X server actually
  answers, so a display genuinely in use is never pulled out from under it. Same
  test after the fix: present on all four.

  The entrypoint also printed `OK. Virtual display :99 started` on all four runs,
  including the three failures, because that line sat after the wait loop and
  never consulted it. A start-up line that is always OK is worse than none: it
  points the reader away from the fault. It now reports honestly, names the four
  services that will not work, and shows what Xvfb said.

  Second fault found on the way: Playwright *replaces* the environment when given
  `env=`, so `env={"DISPLAY": ...}` launched Chrome with no `HOME`, no
  `XDG_RUNTIME_DIR` and no `PULSE_*`. That would have been the next failure after
  the display one — a Chrome that cannot find the PulseAudio socket plays into
  nothing, which looks exactly like a site that failed to start the video. The
  environment is now merged rather than replaced.

  No change was needed to how Apple Music signs in. That flow already waits for
  Apple's verification code and asks for it through the portal
  (`apple_music.py`); it was simply never reached, because Chrome died first.

- **[015]** YouTube playback is attested properly, which is what
  `LOGIN_REQUIRED: Sign in to confirm you're not a bot` was really about. After
  [012] all five clients were tried and all five were refused — signed in with a
  400, signed out as bot traffic — so signing out was no escape and the bot
  announced a track and then played silence.

  The proof-of-origin token was bound to the wrong thing. YouTube checks that a
  token's binding matches the identity of the request it arrives on; a token bound
  to anything else is not rejected, it is ignored, and the request is then treated
  as un-attested. From a VPS that means bot detection on every client. For
  youtubei.js the token is **session**-bound — `po_token` is a session option that
  flows into `Session.getSessionData` beside `visitor_data`, and into
  `Player.create` — but it was being minted per call against the **video ID**, and
  the session itself was created with neither a token nor a matching
  `visitor_data`.

  Sessions now learn their own `visitorData` first, mint a token bound to it, and
  are created carrying both. Tokens are cached until they expire. Verified against
  the two videos from the reported log: both resolve, `po-token available=true`,
  and the stream URL returns real audio bytes. The datacenter block itself cannot
  be reproduced from a residential address, so that half is confirmed only on a
  host YouTube distrusts.

  `/health` now reports whether the token provider is reachable, because the
  symptom of it being down is a message about bot detection that reads like an
  account problem and sends you looking in the wrong place entirely.

- **[014]** Issue forms, sorted automatically. A bug report form labels itself
  `bug` and `needs investigation`; a collaboration request form labels itself
  `colab request` and asks for a GitHub username, an email address, why the
  person wants to work on this, and what they would like to work on. Blank issues
  stay enabled and a GitHub Actions workflow labels anything filed without a form
  as `other`, so nothing arrives unsorted and nobody has to remember to sort it.

  Dependabot cannot do this labelling — it only opens dependency pull requests
  and security alerts and never touches issues people file — so the mechanism is
  the forms' own `labels:` field plus that workflow. The workflow uses
  `github-script` rather than a `run:` block and never handles the issue text at
  all, because an issue title is attacker-controlled in exactly the way a commit
  message was when one executed itself in this repository's CI.

  The bug form asks separately whether a log is available, with "yes but I cannot
  share it right now" and "I do not know where to find it" as real answers, and
  says where each bot's log lives. Neither that question nor the paste box is
  required: requiring a log turns "I do not have one" into a reason not to file at
  all. Only "what happened" and "what you expected" are required.

  Both forms say plainly that the issue is public. The bug form says not to paste
  a portal link, which is a bearer credential; the collaboration form says so on
  the email field and offers wording for anyone who would rather send it another
  way, since collecting an address in a public issue without mentioning that is
  signing someone up for spam they did not agree to.

- **[013]** Every bot gets its own account portal and Spotify port, which fixes
  Apple Music sign-in and Spotify on every bot but the first. `li am` reported
  "The account portal is switched off in this bot's configuration" on a bot whose
  configuration said it was on. It was not a configuration problem: bot
  containers run with `--network host`, and `auth_portal.port` (4419) and
  `services.sp.api_port` (3678) were written into every bot as the same
  constants. The first bot to start took both, and the rest failed — the portal
  with `Address already in use`, go-librespot by exiting a second after every
  start, forever. Both failures were invisible: a portal that failed to bind was
  indistinguishable from one switched off, so the bot blamed the config and sent
  people to check a correct file, and go-librespot's output went to `/dev/null`
  so its restart loop logged no exit code and no reason.

  Ports are now allocated per bot on creation, on restore, and automatically
  before Start All and Restart All, so bots already clashing are repaired without
  anyone knowing to ask. There is also `Manage Bots` → `Repair Account Portal and
  Spotify Ports` and a `--repair-ports` flag. Allocation is sticky and
  idempotent: a bot keeps the ports it has, and a bot's own live listener is not
  treated as a clash — counting it would move the port on every restart and break
  the firewall rule and `public_url` set up for it.

  When no port can be found, the portal is switched off deliberately rather than
  left pointing at a port it cannot have, and the bot's folder gets a
  `PORT_CONFLICT.txt` naming the recovery path. It also covers the case where the
  port is free but a firewall or a router is not letting it through to the host,
  because that produces the same symptom for a different reason. Repairing turns
  the portal back on.

  `li` now distinguishes "switched off in the configuration" from "failed to
  start", and the bind failure names the port and the fix. go-librespot's stderr
  goes to `go-librespot.log` in the bot's own directory at 0600 — the reason
  `/dev/null` was chosen was to keep its credentials blob out of the shipped log,
  and that directory is already 0700 and holds `credentials.json`. Its exit code
  is logged, and a daemon that will not stay running says so once at ERROR
  instead of only repeating a warning that reads like a single restart.

- **[012]** YouTube plays again. Searching worked, and every result and every
  pasted YouTube link then failed — "The selected service is currently
  unavailable" for a search, "Cannot process stream URL" for a link — while
  Icecast and other direct streams were fine, because those need no resolving.
  Three bugs stacked up in the bridge's client fallback chain, which read
  `['YTMUSIC', 'MWEB', ClientType.TV_EMBEDDED]`:

  - The caller rewrote `'YTMUSIC'` to MWEB, so the first two entries sent an
    identical request and came back with an identical error.
  - `ClientType.TV_EMBEDDED` is the enum **value**
    `'TVHTML5_SIMPLY_EMBEDDED_PLAYER'`, but youtubei.js validates the `client`
    option against the enum **keys**, so that entry was rejected inside the
    process and had never once worked. `ClientType` is the vocabulary for
    `Innertube.create({client_type})` and the wrong one for `getBasicInfo`.
  - So one real client was ever tried — and YouTube answers 400 to an
    OAuth-authenticated player request that it serves anonymously. Signing in to
    reach age-restricted content therefore broke ordinary playback, with nothing
    behind it. The bot worked until the moment someone completed `yl`.

  The chain is now distinct, valid clients, and a signed-in bot falls back to an
  anonymous session so an account YouTube dislikes can no longer take playback
  down. Signed-in attempts still come first, because they are the only ones that
  can return age-restricted or member content. Verified against the two videos
  from the reported log: one resolved on MWEB, the other only on IOS — a client
  the old chain did not contain, so it had no route to a stream at all.

  The chain moved to `media.mjs` as a pure function, because the ordering is
  what was wrong and it was not reachable from a test where it was.

- **[011]** `loadfile`'s version gate was one mpv release too low, which broke
  playback on every mpv older than 0.40 and turned CI red. [008] correctly found
  that mpv 0.38 inserted an `<index>` argument into `loadfile` and started sending
  it, but gated that on client API `>= (2, 2)`. `(2, 2)` is mpv **0.37**, the last
  release that wants the old form — 0.38 reports `(2, 3)`. So 0.37 was handed an
  argument it rejects, and every load raised `MPV_ERROR_INVALID_PARAMETER`.

  The gate is now `(2, 3)`. Both sides were measured rather than reasoned about,
  since guessing wrong in either direction breaks all playback on one of them:
  0.37 accepts `replace start=0` and rejects `replace -1 start=0`; 0.40 does the
  exact reverse. Ubuntu 24.04 ships 0.37 and the container ships 0.40, which is
  why this passed locally and failed on every GitHub Actions run.

  The existing argument-order test could not have caught it: its condition is the
  same expression the code under test uses, so it passes for any value of the
  constant. Three tests now pin the boundary itself, and the note on that test
  says what it does and does not cover.

- **[010]** The portal link uses an address a user can actually open. It handed
  out `http://127.0.0.1:4419`, which on the remote Linux box these bots run on is
  a link to the user's own computer, where nothing is listening — so every attempt
  to connect an account died with a browser error and no explanation. The address
  now comes from `auth_portal.public_url` if set, then
  `STREAMERBOT_PUBLIC_URL`, then the address of the interface that routes to the
  internet, which on a VPS is the public IP. A third-party lookup service is
  deliberately not used: it would answer better behind NAT, but it tells someone
  else's server where the bot lives every time the portal starts.

  Detecting the address is only half of it, so `li` and `ap link` now also say
  what will stop the link working. The portal still binds to loopback by default,
  because it takes account passwords, so the advice names the exact change:
  set `auth_portal.host` to `0.0.0.0`, restart, and open the port. Bot containers
  use host networking, so no Docker port mapping is involved.

- **[009]** Configurations are checked before any bot is started, and a
  configuration from another fork is no longer taken at its word. Creating a bot
  now scans every bot on the host, not just the new one, and says which ones will
  not connect and why; restoring does the same after migrating. The check runs
  inside the image and asks `bot/config/inspection.py`, beside the model and the
  migration table that define the rules, rather than restating those rules in
  `jq` — two copies of the same rules drifting apart is what `[007]` was. It
  mounts `bots/` read-only, so it is safe to run while every bot is up.

  A server on the same box is not a complaint. Containers are created with
  `--network host`, so `localhost` inside a container is the host, and running
  the TeamTalk server alongside the bots is an ordinary way to do this. What is
  worth saying is the shipped template nobody filled in — server, account and
  nickname all still at their defaults — which is a different thing and is
  reported as such.

  The stricter part is lineage. Version numbers only mean something within one
  project: a config restored or copied from `gumerov-amir/TTMediaBot`, from
  `JoaoDEVWHADS/TTMediaBot` or from any other fork can declare a `config_version`
  this bot also uses and mean something entirely different by it. Migration used
  to return early on a matching number, so such a file passed straight through —
  keeping TTMediaBot's cache and log filenames and, worse, a `default_service` of
  `vk`, which `ServiceManager` looks up in a plain dict and dies on. That was a
  `KeyError` at startup, before TeamTalk, with a traceback instead of an
  explanation. Lineage is now decided by the shape of the file, never by its
  version number, and such a config is migrated whatever number it carries; a
  service name that has no equivalent here falls back to the default and says so.
  Nothing touches the nickname, the server or the channel.
- **[008]** Playing anything works again. mpv 0.38 inserted an `<index>`
  argument into its `loadfile` command, between the flags and the per-file
  options, and the vendored `mpv.py` still passed its options string in the old
  third position. Debian 13 ships mpv 0.40, so against the image's own libmpv
  every load was rejected with `MPV_ERROR_INVALID_PARAMETER` and the user got a
  private message reading "Invalid value for mpv parameter" instead of audio.
  `loadfile` now sends the two-argument form when there are no per-file options,
  which every mpv release accepts and which is the only form the bot itself uses,
  and inserts the index ahead of the options when there are. Tests cover both the
  arguments assembled and a real load through libmpv, because the argument test
  alone only restates the assumption that was wrong.
- **[007]** A newly created bot starts instead of exiting at once. `config.json`
  declared `config_version` 2 while `ConfigManager` still understood 1, and a
  version above what the bot knows is rejected outright — so every bot created
  since that change died during configuration loading, before it reached
  TeamTalk, and `--restart always` then restarted it forever. To a user the bot
  was running and simply never connected. The version bump on the shell side now
  has a matching migration on the Python side, the rejection message names both
  version numbers instead of saying only "invalid config_version value", and a
  configuration written before versioning existed is migrated rather than
  silently left alone. Tests now read the migrator, which nothing did before,
  including one that fails if the two version numbers drift apart again.
- **[006]** The bot's log records account sign-in outcomes. Every state change
  logged at debug before, and the default level is INFO, so a failed sign-in
  produced no log line at all — the one event someone most needs when asking why
  an account will not connect. Failures now log at error, CAPTCHAs at warning,
  and a code request that times out says how long it waited.
- **[005]** Connection and login failures to the TeamTalk server name the host,
  the port, the attempt number and the retry limit. They were already logged, but
  as "Connection failed" and "Login failed" with no detail, which told a reader
  nothing they could act on. The password is deliberately not among the details.
- **[004]** Unhandled exceptions in any thread reach the bot's log instead of
  stderr, which a container sends nowhere useful. This matters because the bot
  runs seventeen threads — the mpv event thread, the browser worker, the librespot
  monitor, one per command — and a thread dying silently is how "playback just
  stops" becomes unreportable. Tracebacks go through logging, so the secret
  redaction filter scrubs them: a traceback can carry a password in a local
  variable.
- **[003]** Creating a bot writes a log at `logs/manager.log`, with the steps it
  ran and what they returned. `docker create` sent its output to `/dev/null`, so a
  failed creation said only "Error creating" with no reason. The log sits outside
  `bots/` because a creation that fails early never gets a bot directory, which is
  exactly the case worth having a record of. Passwords are not written to it.
- **[002]** No `cookies.txt` is ever written into a bot's folder, copied when a
  bot is duplicated, or mounted into a container. Nothing has read one since
  sign-in moved to device codes, so it was a stale credential in plaintext.
- **[001]** Restoring a backup from the old TTMediaBot deletes its obsolete
  `cookies.txt` during migration, before any container starts. This reverses an
  earlier decision to keep it and merely report it: on reflection a dead YouTube
  session sitting in a directory that gets tarred into every backup is worse than
  the small loss of deleting a file nothing reads.

## StreamerBot 1.0 (unreleased)

A rewrite of TTMediaBot. The multi-bot Docker architecture is unchanged; almost
everything else moved.

### Six services instead of two

YouTube and YouTube Music are joined by **Spotify, Netflix, Disney+, Apple Music
and Amazon Music**. They do not all work the same way, and the differences are
worth knowing before choosing one:

| Service | Plays through | Needs |
| --- | --- | --- |
| YouTube, YouTube Music | mpv | Nothing. Signing in only adds age-restricted content |
| Spotify | go-librespot | Premium. A Spotify application for search by name |
| Netflix, Disney+ | Chrome | An account. **amd64 only** |
| Apple Music, Amazon Music | Chrome | An account. **amd64 only** |

**On ARM machines, including Raspberry Pi, the four browser services do not
work.** Google publishes no Chrome for linux/arm64 and only Chrome carries the
Widevine module those services need to decrypt anything. Those services disable
themselves and say so, rather than failing when someone asks for a title.
YouTube, Spotify and direct URLs work everywhere.

### No more cookies.txt

YouTube used to need a `cookies.txt` exported from a desktop browser every few
weeks. It now signs in with a device code: the bot reads out a short code, you
enter it at `google.com/device`, and the tokens refresh themselves from then on.
Spotify pairs the same way at `spotify.com/pair`.

Existing bots keep working without signing in at all — public videos never needed
an account.

### Accounts connect through a web portal

Netflix, Disney+, Apple Music and Amazon Music need a password, which does not
belong in a channel where everyone can read it. `li` gives a private link to a
portal page. Two-factor codes have their own step, so a code prompt no longer
dead-ends the sign-in.

Credentials are encrypted at rest with a per-bot key and are never written to a
log. **Each bot's accounts are entirely its own** — two bots on one machine never
share a login.

Read the honest limits in the README: the key sits beside the ciphertext, so this
protects backups and casual disclosure, not an attacker with root on the host.

### Audio description

Films and shows can play with the described audio track where the service offers
one. The bot asks first and can remember the answer: `da on`, `da off`, or `da`
to be asked each time. An unanswered prompt falls back to the default after
thirty seconds rather than leaving playback waiting.

### Apple Music downloads

`dl` on an Apple Music link downloads it and uploads it to the channel. A single
track arrives as one file; an album, artist or playlist arrives as one zip,
because forty separate uploads is forty separate announcements.

### New commands

`li` connect an account or see what is connected · `da` audio description ·
`pf` streaming profiles · `yl` YouTube sign-in · `ap` the auth portal ·
`lo` disconnect a service and delete its saved sign-in.

### The manager is easier to use without sight

`streamerbot.sh` no longer clears the screen, because scrollback is how a screen
reader user reviews what just happened. Progress is printed as discrete steps
rather than a self-rewriting line, which is read aloud continuously. Destructive
actions ask for a typed word instead of `y/N`, since capitalisation conveys
nothing when spoken. Status lines start with the word `OK`, `Warning` or `Error`
rather than relying on colour.

**Uninstall now asks what "everything" means.** The safest level removes the
containers and the image and leaves every account and all configuration intact,
so rebuilding brings the bots back as they were.

**Flags for people who would rather skip menus:** `--status`, `--services`,
`--start-all`, `--stop-all`, `--restart-all`, `--check-updates`, `--logs NAME`,
`--help`.

### Under the hood

- **Debian 13**, Python 3.13, pydantic v2.
- **TeamTalk SDK 5.22a**, with the official Python binding. The vendored copy was
  ABI-incompatible: eleven structs had the wrong size and the event union was
  missing a member, so on 5.22 every event would have been misparsed.
- `Player` became a transport over playback engines, because Spotify and Chrome
  produce audio directly into the sink and there is no URL to hand mpv.
- Update checks run **hourly** rather than every twenty seconds, and opening the
  manager no longer runs a full update — it says whether one is available.
- Sound devices can be chosen by name rather than by index, which shifts whenever
  the set of devices changes.
- Backups exclude browser caches and logs, so they stay small enough that people
  keep taking them.

### A note on terms of service

Rebroadcasting Netflix, Disney+, Apple Music or Amazon Music into a TeamTalk
channel is very likely a breach of those services' terms. That is the operator's
decision, and the README says so in its first paragraph.
