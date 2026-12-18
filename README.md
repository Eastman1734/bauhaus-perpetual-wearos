# Bauhaus Perpetual

**A Wear OS watch face that carries the information of a grand-complication pocket watch, drawn the Bauhaus way.**

[Русская версия](README.ru.md) · Format: Watch Face Format v4 · Target: Samsung Galaxy Watch Ultra, Wear OS 6

![Watch face](docs/preview.png)

## The idea

A grand-complication pocket watch shows an extraordinary amount of information: a perpetual calendar, a star chart, the equation of time, sunrise and sunset with the length of day and night, seasons, zodiac, leap-year cycle, a second time zone. On a 1.5-inch round display that density cannot be copied. It has to be *translated*.

The brief for this project was strict: keep **what is displayed**, ignore the mechanism, add **no decoration**. The visual language is Bauhaus: flat primary colours, circles, bars and rings, a geometric sans-serif, a pure black field (which is also what an AMOLED panel wants).

![Modes](docs/preview_modes.png)

## Design problems and how they were solved

### 1. Density without clutter
The original dial leans on tiny engraved text. On a watch that is unreadable, so information is encoded by **geometry and colour first, text second**:

- The outer year ring carries no text at all. Its meaning comes from position and colour.
- Six satellite discs sit on a regular hexagon around the main dial, each with one job and one colour.
- Functional text is 17 to 42 px on a 480 px canvas; the only smaller item is the three-letter "GMT" caption.
- Numbers are set in Jost, a geometric sans in the Futura tradition, bundled with the app.

### 2. Reading the year as one circle
The outer ring maps the **day of the year to the sun's ecliptic longitude**, with 0° at the top at the spring equinox. This makes everything line up by itself:

- the four seasons are exactly four quadrants (spring yellow, summer red, autumn paper, winter blue);
- the twelve zodiac sectors are the twelve 30° divisions;
- equinoxes and solstices fall on the vertical and horizontal axes and carry red and white marks;
- twelve small ticks give the month starts; a white arrow on the inside shows today.

(The angle is `(dayOfYear − 79) / 365.25 · 360°`, a mean-sun approximation; the true longitude differs by up to about 2°.)

### 3. Time, in several honest forms

| What | How it is drawn |
|---|---|
| Time | Bold bar hands, a red seconds hand, twelve bar markers (three are left out in the full mode to make room for the second time zone) |
| Date | A ring of 31 segments that fills up through the month, plus the number. This is the retrograde date arc of the original, reinterpreted as progress |
| Weekday | Seven segments, Monday first, today in red |
| Week | ISO-8601 week number on a 52-segment ring, including 53-week years (checked against a reference for eight years), plus four squares for the leap-year cycle |
| Day and night | Two **24-hour dials with noon at the top**: the yellow disc shows sunrise and the length of the day, the blue disc shows sunset and the length of the night. The arc is the daylight (or night) span, the dot is *now* |
| Equation of time | A ±15 minute scale under the dial with a red marker (standard approximation, accurate to about a minute) |
| Sky | A star chart needs the observer's position, which a watch face cannot read. It is replaced by a 24-hour sidereal ring with a marker for Greenwich sidereal time, and by the moon phase |
| Moon | A dark disc, a lit half drawn with a thick arc stroke, and a terminator ellipse whose width is `40·|cos(2π · age / 29.53)|`, switching colour between crescent and gibbous |
| Second time zone | A GMT window under the hub; the offset is a setting |

### 4. Sunrise and sunset from a source that only gives one of them
Wear OS exposes sunrise and sunset to watch faces only as a complication that shows **the next event**, and Samsung's own provider is the same. There is no location and no second value.

The face anchors on the real value and computes the rest:

1. read the time of the next event from the complication text (done in the watch-face expressions, character by character, in 24-hour and 12-hour formats);
2. compute the solar declination for that date (NOAA Fourier series) and the half-day angle for the chosen city's latitude (zenith 90.833°);
3. solar noon is the event ± the half-day length, so the *other* event and the day length follow, **without needing the longitude**.

A full icon means the value is the system's; a dimmed icon means it is calculated. If the text cannot be read, a fallback based on the time-zone offset takes over (accuracy up to half an hour, and both icons dim).

Checked example: system sunrise 09:30 gives sunset 16:17 and a 6:47 day for Yekaterinburg, which is what The Weather Channel showed.

### 5. Three presentations of the same clock
- **Full**: everything above.
- **Focus**: the same geometry scaled by 2.8, filled, with the seconds hand, the date number and the second time zone. All twelve markers are present.
- **Always-on display**: outline-only, the same large dial and twelve markers, the date number in its usual place, no seconds, no second time zone. The whole picture orbits by up to 3 px once a minute to protect the AMOLED panel (only in this mode). The hands stay outlined, the hub stays a small circle.

### 6. Colour as a setting
Four colour roles (yellow, red, blue, paper) are read from the selected theme: **Primary**, **Weimar**, **Itten**, **Albers**, **Kandinsky**, **Moholy**. They are palettes inspired by Bauhaus colour studies, not reproductions.

![Themes](docs/preview_themes.png)

### 7. Power
There is a switch for the seconds hand. With it off, nothing in the face depends on seconds, so the system can refresh once a minute. Parts are drawn in boxes of their own size rather than full-screen layers.

## Settings (long-press the face, then Customize)
Mode (Full or Focus) · Colours (six themes) · City for the sun calculation (26 cities, with the city name and latitude in the picker) · Second time (GMT, +1, +3, +4, +8, −5; fixed offsets, no daylight saving) · Seconds hand.

## Taps
The date and the weekday open the system Calendar. The sunrise, sunset and moon discs run the action of the complication provider (on Samsung watches, the Weather app). Complication choice is deliberately not exposed in the editor.

## Format constraints that shaped the design
- Watch Face Format has **no polygons**: arrows are built from lines, rotated groups and thick strokes; ring ticks are dashed arcs.
- There is **no tap-to-toggle state** in the format (and code watch faces can no longer be installed), so the modes are a setting rather than a tap.
- Selected values are read through `[CONFIGURATION.id]`; labels are string resources (English and Russian).
- Format v4 is the lowest version that has what the face needs (`Reference`) and matches Wear OS 6 (API 36), hence `minSdk = 36`.

## Build and install
Requires JDK 17 or 21 (not 25) and the Android SDK with platform 36.

```
gradlew.bat assembleDebug
adb install -r app\build\outputs\apk\debug\app-debug.apk
```

A signed build is attached to each GitHub release. The watch-face document is validated with Google's open-source validator (`github.com/google/watchface`) against versions 4 and 5.

`tools/` contains the generators (`gen_watchface_xml.py` builds the XML, `gen_icons.py` the picker icons, `gen_previews.py` the images).

## Known limitations
- The complication-text parser and the sun calculation were verified on one device (Galaxy Watch Ultra, SM-L705F, Wear OS 6) and on a few reference dates.
- The year ring uses a mean-sun approximation; sidereal time is a decorative marker (a few minutes of error).
- Samsung's Weather app does not give third-party faces both times (the data service is protected by a system-only permission), so one of them is always calculated.
- Not tested on other watches.

## Credits and licences
- Font: Jost, SIL Open Font License 1.1 (`FONT-LICENSE-Jost-OFL.txt`).
- Built on Google's Watch Face Format.
- Project licence: not yet chosen.
- Not affiliated with Samsung, Google or any watch maker.
