ObjC.import('Foundation');
const rd=f=>JSON.parse($.NSString.stringWithContentsOfFileEncodingError(f,4,null).js);
const fix=rd('bpm_fix.json'), lists=rd('vibes2.json');
const M=Application('Music'), lp=M.libraryPlaylists[0];
const ids=lp.tracks.id(), dbs=lp.tracks.databaseID(); const pid={}; dbs.forEach((d,i)=>pid[d]=ids[i]);
const get=d=>{ const t=lp.tracks.byId(pid[d]); if (t.databaseID()!=d) throw 'mismatch'; return t; };
let ok=0, bad=0;
for (const d in fix) { try { get(+d).bpm=fix[d]; ok++; } catch(e){ bad++; } }
const out=['bpm fixed '+ok+', failed '+bad];
const folder=M.playlists.whose({name:'Vibes'})()[0];
for (const name in lists) {
  let p=M.userPlaylists.whose({name})(); p=p.length?p[0]:M.make({new:'userPlaylist',at:folder,withProperties:{name}});
  M.delete(p.tracks);
  let a=0,f=0; for (const d of lists[name]) { try { M.duplicate(get(d),{to:p}); a++; } catch(e){ f++; } }
  out.push(name+': '+a+' added, '+f+' failed');
}
out.join('\n');
