// Run on an album page of music.apple.com. Adds single songs to a playlist.
// Set both constants first. Use at most 4 IDs per run (about 9 s per song).
const PLAYLIST = 'My Playlist', IDS = [];
const wait = t => new Promise(r => setTimeout(r, t + Math.random() * 1200));
const all = s => [...document.querySelectorAll(s)];
const added = [];
const until = async (what, find) => {
  for (let i = 0; i < 30; i++) {
    const found = find();
    if (found) return found;
    await new Promise(r => setTimeout(r, 500));
  }
  throw Error(`timed out waiting for ${what}; added so far: ${added}`);
};
for (const id of IDS) {
  const row = await until(`row ${id}`, () => all('.songs-list-row')
    .find(r => [...r.querySelectorAll('a')].some(a => a.pathname.endsWith('/' + id))));
  row.scrollIntoView({ block: 'center' });
  await wait(700);
  (await until(`More button of ${id}`,
    () => row.querySelector('.songs-list-row__context-menu button'))).click();
  await wait(1500);
  const items = await until(`menu item ${PLAYLIST}`, () => {
    const hit = all('amp-contextual-menu-item button').filter(b => b.title === PLAYLIST);
    return hit.length && hit;
  });
  if (items.length > 1) throw Error(`${items.length} playlists are named ${PLAYLIST}; added so far: ${added}`);
  items[0].click();
  await wait(5000);
  added.push(id);
}
added
