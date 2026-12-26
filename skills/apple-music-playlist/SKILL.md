---
name: apple-music-playlist
description: Complete and sort Apple Music playlists. Finds every release of an artist, game, anime or series, compares it with an existing playlist, adds the missing songs through the Apple Music web player, and builds a copy sorted by release date with the macOS Music app. Use when the user wants to fill in, update, check for missing songs or duplicates, or sort an Apple Music playlist by release date.
license: MIT
compatibility: Python 3.9+. Adding songs needs an Apple Music subscription and a tool that can run JavaScript in the user's signed-in browser. Sorting needs macOS with the Music app.
---

# Apple Music playlist

Reply in the user's language. The scripts are in `scripts/` next to this file. Write working files (catalogue, IDs, plan) to a temporary folder, not to the skill folder.

Do only the steps the user needs. Sorting alone starts at step 5.

## 1. Agree on the scope

Find out the playlist name, the storefront (the country code in the user's Apple Music URL, such as `tw` or `jp`) and what belongs in the playlist. Ask only about what you cannot find out. Common open points: songs by guest artists, collaborations with other works, remixes, covers.

## 2. Build the catalogue

```
python3 scripts/catalog.py --artist ARTIST_ID --search "SERIES NAME" --match "REGEX" --country tw --out catalog.json
```

- Combine sources. An artist page alone misses compilations and albums released under another artist.
- `--match` is tested on album name, artist and copyright line. The copyright line is often the most reliable sign that a release is official.
- Read the printed list. Leave out fan covers and unrelated works with the same name (`--exclude ALBUM_ID`), and add single albums with `--album ALBUM_ID`.
- Check the result against an independent source, such as an official discography or a fan wiki. Search for the titles that are missing before you say that they are not available.
- `!! only N tracks returned` means the API hides some tracks. Check that album on its web page.

## 3. Compare with the playlist

Open the playlist on `music.apple.com` in the signed-in browser and run `scripts/read_playlist.js` on the page until it returns `done: true`. Save the text of all `chunks` to `ids.txt`. The number of rows must equal the song count at the bottom of the page.

```
python3 scripts/diff.py catalog.json ids.txt --out plan.json
```

Show the user what is missing, and any `duplicates`, before you add anything. Do not remove songs unless the user asks. If the user's request already covers adding everything that is missing, go on without a second question.

## 4. Add the missing songs

Read [references/web-player.md](references/web-player.md) first. In short:

- One album page at a time: `scripts/add_album.js` for whole albums, `scripts/add_songs.js` for single songs.
- Go slowly, about 15 to 20 seconds per album. Apple blocks fast bulk edits.
- After a time-out or an error, read the playlist again before you continue. The page may have finished the work, and adding twice creates duplicates.
- At the end, reload the playlist, run step 3 again and confirm that nothing is missing and that there are no new duplicates.

## 5. Sort by release date

The Music app's sort menu has "Year" but no release date, so songs from one year come out mixed. The script makes a sorted copy and leaves the original alone. Songs must have synced to the Music app first: compare the song counts.

```
python3 scripts/sort_playlist.py "SOURCE" "TARGET" --dry-run
python3 scripts/sort_playlist.py "SOURCE" "TARGET"
```

- Order: release date, then album name, then disc and track number. `--newest-first` reverses the dates.
- Look at the dry run for dates that are obviously wrong and for many albums on one day, which usually means a bulk upload. Correct them with `--config`:

```json
{
  "dates": {"Album name prefix": "2024-05-01"},
  "album_order": ["First album of that day (", "Second album of that day ("]
}
```

- Prefixes match every album that starts with them. `"Lost Sector"` also matches `"Lost Sector Battle Section"`, so include the next character, as in `"Lost Sector ("`.
- About 1.5 songs per second. For long playlists run it in the background. If it stops, run the same command again and it continues.
- The script verifies the order at the end. Tell the user to select "Playlist Order" and "Ascending" in the Music app.

## 6. Report

Say how many songs were added, the new total, what you left out and why, and anything you decided for the user, such as which of two versions you chose.
