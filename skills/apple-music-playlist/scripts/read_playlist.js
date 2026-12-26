// Run on a playlist page of music.apple.com. Read-only.
// Loads more rows for about 35 s, then returns the song IDs.
// If "done" is false, run it again on the same page.
const wait = t => new Promise(r => setTimeout(r, t));
const rows = () => [...document.querySelectorAll('.songs-list-row')];
const box = document.querySelector('#scrollable-page') || document.scrollingElement;
let same = 0, last = rows().length;
for (let i = 0; i < 8 && same < 3; i++) {
  box.scrollTop = box.scrollHeight;
  await wait(4000 + Math.random() * 500);
  const n = rows().length;
  same = n && n === last ? same + 1 : 0;
  last = n;
}
const all = rows().map(r => [...r.querySelectorAll('a')].map(a => a.pathname)
  .find(p => p.includes('/song/'))?.split('/').pop());
const ids = all.filter(Boolean);
const unique = [...new Set(ids.map(Number))].sort((a, b) => a - b);
// Shorten runs of consecutive IDs: "123+4" means 123 to 127.
const runs = [];
for (let i = 0; i < unique.length;) {
  let j = i;
  while (unique[j + 1] === unique[j] + 1) j++;
  runs.push(j > i ? `${unique[i]}+${j - i}` : `${unique[i]}`);
  i = j + 1;
}
// Some browser tools cut long strings, so return short chunks.
const chunks = [];
for (let i = 0; i < runs.length; i += 50) chunks.push(runs.slice(i, i + 50).join(' '));
const seen = {};
ids.forEach(i => seen[i] = (seen[i] || 0) + 1);
({
  done: same >= 3,
  rows: all.length,
  unique: unique.length,
  withoutId: all.length - ids.length,
  duplicates: Object.keys(seen).filter(i => seen[i] > 1),
  chunks,
})
