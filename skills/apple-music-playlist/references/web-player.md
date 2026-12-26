# Working with the Apple Music web player

Checked in December 2026. Apple can change the page at any time. If a script stops with an error, look at the page and correct the selector instead of retrying.

## Which browser tool

Any tool works if it can open pages and run JavaScript in a browser where the user is signed in to Apple Music. A fresh browser without the user's session does not work. Never ask for the user's Apple password.

With **Claude in Chrome**: use `navigate`, then `javascript_tool` with the content of the script. `browser_batch` can chain several albums.

## Pages

| Page | URL |
|---|---|
| Album | `https://music.apple.com/{country}/album/{albumId}` |
| Playlist in the library | `https://music.apple.com/{country}/library/playlist/{playlistId}` |
| All playlists | `https://music.apple.com/{country}/library/all-playlists` |

Keep the user's country in the URL. Without it the site can switch to another storefront.

## Running the scripts

- Paste the whole file. Set the constants at the top of the `add_*.js` files first.
- The scripts use top-level `await` and return the value of the last expression, like a browser console. If your tool needs a function, wrap the code in an `async` function and `return` the last expression.
- Match the playlist by its exact name. If two playlists have the same name, the script stops.

## Limits seen in practice

- About 15 to 20 seconds per album worked for more than 460 songs without a block. Faster runs were blocked before.
- At most about 7 albums in one batch, and 4 songs in one `add_songs.js` run. Longer calls can time out in the tool while the browser continues.
- Do not queue several albums inside one page: following links reloads the page and stops the script.
- Playlists load 100 songs at a time while scrolling.

## Selectors

| Element | Selector |
|---|---|
| Song row | `.songs-list-row` |
| More button of a row | `.songs-list-row__context-menu button` |
| More button of the album | `.secondary-actions button.contextual-menu__trigger` (the first button in that area is Share) |
| Playlist in the menu | `amp-contextual-menu-item button`, where `title` is the playlist name |
| Scroll container | `#scrollable-page` |
