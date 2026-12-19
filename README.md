# Starglyph Orchestra

Write music in starglyphs. Each glyph of the pentagram lettering system becomes a note or a path of notes, played by an orchestra of recorded instruments (Philharmonia samples) and a studio drum kit.

**Play it:** https://orchestra.daviddavid.world/  
It installs as an app (Install in Chrome or Edge, or Share then Add to Home Screen on iPhone) and works offline once loaded.

- Type with the glyph keyboard or your own keyboard. Each glyph sounds as you type it. Enter plays and stops.
- Each channel reads its glyphs in Path (every stroke of a glyph sounds) or Tone (one note per glyph, from the star's five notes).
- Books on the shelf are saved on your device, with no login. Recordings save as MP3 on the device too.
- Six looks: Game Boy, Desktop, Hi-Fi, Paperback, HUD and Soft.

The app is a single page (`index.html`) with a web app manifest and a service worker (`sw.js`). It loads each instrument's recordings from `smp/` when a channel first needs them, and the service worker keeps them for offline use.
