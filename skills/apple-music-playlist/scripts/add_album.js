// Run on an album page of music.apple.com. Adds the whole album to a playlist.
// Set both constants first. TRACKS is a safety check against the wrong page.
const PLAYLIST = 'My Playlist', TRACKS = 0;
const wait = t => new Promise(r => setTimeout(r, t + Math.random() * 1200));
const all = s => [...document.querySelectorAll(s)];
const until = async (what, find) => {
  for (let i = 0; i < 30; i++) {
    const found = find();
    if (found) return found;
    await new Promise(r => setTimeout(r, 500));
  }
  throw Error(`timed out waiting for ${what}`);
};
await until(`${TRACKS} rows`, () => all('.songs-list-row').length === TRACKS);
const more = await until('the More button',
  () => all('.secondary-actions button.contextual-menu__trigger')[0]);
await wait(800);
more.click();
await wait(1500);
const items = await until(`menu item ${PLAYLIST}`, () => {
  const hit = all('amp-contextual-menu-item button').filter(b => b.title === PLAYLIST);
  return hit.length && hit;
});
if (items.length > 1) throw Error(`${items.length} playlists are named ${PLAYLIST}`);
items[0].click();
await wait(6000);
`${document.title.slice(0, 40)} ok ${TRACKS}`
