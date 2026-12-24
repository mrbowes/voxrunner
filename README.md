# Hummingbird

A voice navigation game where you sing into your mic to steer a hummingbird. Each barrier is a musical interval from the level's root note, and your wings buzz with your voice.

It's a single `index.html` file with no build step and no dependencies.

## How to play

1. Pick your **voice type** (soprano, mezzo, alto, tenor, baritone or bass), a **difficulty**, and whether **music** is on, then press Start and allow microphone access.
2. Each level starts in a random major or minor key. You hear a 2-second **root tone**, then a 3-2-1 countdown.
3. Your hummingbird flies forward automatically. Sing **higher** than the root to climb or **lower** to dip.

### With music on (default): melody barriers

- A fast electronic arpeggio track plays in the level's key while the hummingbird cruises.
- As a barrier approaches, the music **pauses** and the game plays the barrier's **melody**. Then it is your turn: sing the notes back **in order**. Each note must be held within half a semitone for a quarter second.
- Finish the melody before the timer bar runs out and you clear the barrier. The music kicks back in and the hummingbird hops over or ducks under. Miss one and the run is over: you get "Bummer, try again?", your total is banked, and trying again starts a fresh run at level 1.
- Press **M** at any time to mute or unmute the music.

| Difficulty | Melody length | Interval range | What you see |
|---|---|---|---|
| Easy | 2 to 3 notes | 2nd to 4th | Note names, plus the target on the pitch meter |
| Medium | 3 to 4 notes | 2nd to 6th | Interval numbers only |
| Hard | 5 or more notes | Up to a full octave | Question marks until you sing each note |

Levels get more barriers, longer melodies and wider intervals as you progress.

### Themes and bloody mode

Every level picks a random environment, never the same one twice in a row, each with its own sky, scenery, weather, wildlife and obstacles. There are ten: two 80s classics (Neon Rain City, Samurai Dusk) and eight nature scenes (Appalachian Trail, California Redwoods, Jungle, Rainforest, Spring, Summer, Fall, Winter). With Music Mode off, each scene also plays quiet synthesized ambience (wind, rain, crickets, cicadas, birdsong, frogs, drips, distant thunder). There is no setting for this.

Turn **Overkill** on in the settings and a miss makes the hummingbird explode into a shower of blood that soaks the sides of the screen. It is off by default.

Turn **Do-Re-Mi** on for a robot opera singer: the root note and the melody prompts are sung as solfege words (Do, Re, Mi, Fa, Sol, La, Ti), and the lyric is shown on screen. It uses the same leaderboards as normal play.

### Scoring

- Each barrier is worth 100 points per note, plus a speed bonus of up to 200 for finishing early (up to 100 in single-note mode).
- Clearing barriers back to back in a level raises a multiplier, up to x1.5.
- Every cleared level adds a 500-point bonus times the level number.
- It's an arcade run: your score carries from level to level until you miss a barrier. Then the run ends, your total is banked and a new run starts at level 1.
- Your best score is saved in your browser for each difficulty and music setting. Scores are kept on separate boards for easy, medium and hard, with music on (melody barriers) and with music off (Flying Rings), each with a Fast variant.

### With music off: Flying Rings

Each gate is a glowing ring at the height of one note, a scale step away from the root. Your pitch sets the hummingbird's height: sing higher to fly up and lower to sink, and fly through the ring at the right moment. Easy labels every ring with its note, Medium labels only the next one, and Hard shows no labels. Go quiet and the hummingbird drops. Each clean ring earns a star, and a ribbon behind you draws the pitch you just sang.

Your wings buzz faster and louder as you sing, the nose tips up when you climb and down when you dive, and big leaps trigger a backflip. Tap the hummingbird on the menu to reroll its colors (Emerald, Rufous, Sapphire and Fiery palettes, plus hue shifts).

## Sounds

- **Do-Re-Mi Voices** (default) is a built-in formant synthesizer that sings the solfege syllables. Vibrato, vowel shape, choir, reverb and volume are adjustable in Settings.
- **Tones** plays the prompt notes on real instrument recordings: Piano, Marimba, Flute, Harp and a human Choir ("ahh"), plus a synthesized Songbird whistle and a few simple synth tones. Pick one under Settings, Sound Style, Tones.
- The instrument samples live in `samples/` (21 notes per instrument, three semitones apart, pitch-shifted in between). They load on demand and are cached on the device so they work offline after first use.

Instrument samples are from the FluidR3 GM soundfont by Frank Wen, converted by the [midi-js-soundfonts](https://github.com/gleitz/midi-js-soundfonts) project, and used under the [Creative Commons Attribution 3.0](https://creativecommons.org/licenses/by/3.0/) license.

## Install it as an app

The game is a progressive web app, so it installs from the browser and works offline after the first visit:

- **iPhone or iPad (Safari):** Share, then **Add to Home Screen**.
- **Android (Chrome):** Menu, then **Install app** or **Add to Home screen**.
- **Desktop Chrome or Edge:** Click the install icon in the address bar.

Turn the phone sideways for the best view. The service worker (`sw.js`) shows the cached copy when you are offline and refreshes it on your next online visit. If you change the core files and want every device to drop its old copy right away, bump the `V` version string at the top of `sw.js`. The online leaderboard still needs a connection.

## Online leaderboard (optional)

The page works fine without it, and shows only your local best. To turn on a shared leaderboard with Firebase's free Firestore database:

1. In the Firebase console, open **Build > Authentication > Sign-in method** and enable **Anonymous**.
2. Open **Build > Firestore Database > Rules**, paste in `firestore.rules` from this repo, and publish.
3. Open **Project settings > Your apps**, register a **Web app**, and copy its `firebaseConfig` values (`apiKey` and `appId`) into `window.FIREBASE_CONFIG` near the bottom of `index.html`. These values are meant to be public.

Cheating protections, all enforced by the security rules:

- Each anonymous user can write only their own single entry per board, and can never delete or lower it.
- A score must be below the highest total that a perfect run could reach at the level reached, worked out per board and level.
- Names are limited to 12 plain characters and the timestamp comes from the server.
- An entry can be updated at most once every 15 seconds.

These checks stop casual tampering and absurd scores, but a determined person can still post a believable fake score, since the game runs in the browser. Delete bad entries by hand in the console.

If you change the scoring or level generation, regenerate the rules with `python3 tools/gen-rules.py`.

## Run it

Open `index.html` in Chrome, Edge, or Safari. If the browser won't prompt for the mic from a local file, serve the folder instead:

```
python3 -m http.server
```

Then visit `http://localhost:8000`. Headphones work best, so the root tone doesn't leak into your mic.

## Host it with GitHub Pages

In the repo settings, open **Pages**, choose your main branch and the root folder, and save. The game will be live at `https://<your-username>.github.io/<repo-name>/`, and HTTPS means the mic prompt works.

## How it works

- Pitch detection uses autocorrelation on the Web Audio `AnalyserNode`.
- Tones and sound effects are synthesized with Web Audio oscillators.
- Everything is drawn on a 320x200 canvas with rectangles and scaled up for the pixel look.

## License

MIT. See [LICENSE](LICENSE). The Press Start 2P font is loaded from Google Fonts under the SIL Open Font License.
