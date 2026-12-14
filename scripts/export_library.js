const M = Application('Music');
const t = M.libraryPlaylists[0].tracks;
const cols = [t.databaseID(), t.name(), t.artist(), t.genre(), t.playedCount(), t.favorited(), t.bpm()];
const out = [];
for (let i=0;i<cols[0].length;i++) out.push(cols.map(c=>String(c[i]).replace(/\t|\n/g,' ')).join('\t'));
out.join('\n');
