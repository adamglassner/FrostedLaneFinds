# Frosted Lane Finds

A winter hidden-object mystery for Windows 10 and 11, by **Ironite**. The grown-up follow-up to
[Maple Lane Finds](https://github.com/adamglassner/maple-lane-finds).

![Frosted Lane Finds](store/hero.jpg)

Claire Whitlock inherits a house on Frosted Lane, and with it a question nobody in Alder Falls wants asked:
who took the bell money in 1962? Eight chapters, eight realistic 3D-rendered searches, eight puzzles.

## Playing

Install it from [Ironite Launcher](https://github.com/adamglassner/launcher), or download
`FrostedLaneFinds-Setup-v<version>.exe` from [Releases](https://github.com/adamglassner/FrostedLaneFinds/releases).
Windows may show "Windows protected your PC" because the game isn't code-signed: **More info**, then **Run anyway**.

Progress is saved in `%APPDATA%\Ironite\FrostedLaneFinds`.

## Building

`bash build.sh` (Go 1.24 or newer; Git Bash on Windows is fine, no C compiler needed) makes
`dist/FrostedLaneFinds/FrostedLaneFinds.exe`. For the installer: Inno Setup 6.3+, then
`ISCC.exe /DGameVersion=<version> installer\FrostedLaneFindsSetup.iss`.

## Releasing

Add a version section at the top of `CHANGELOG.md` and push to `main`. The release workflow builds the game, publishes
`FrostedLaneFinds-<version>-windows.zip` (Ironite Launcher installs and updates from it) and attaches the installer.

## Testing

- `go test .` checks the puzzle rules: the logic case has exactly one answer, the glass pane never needs a guess, every
  puzzle can be solved at every difficulty, and every key object is in its scene.
- `FLF_TOUR=shots FLF_DATA=tmp go run .` plays the whole game by itself with real clicks and saves screenshots.

## Code

| File | What it does |
| --- | --- |
| `story.go` | chapters, story pages, riddles |
| `hunt.go` | the hidden-object scenes |
| `puzzle.go`, `puzzle2.go` | the eight puzzles |
| `menu.go`, `ui.go`, `draw.go` | screens, buttons, drawing |
| `save.go` | saves and achievements |
| `tour.go`, `rules_test.go` | automatic play-through and tests |

## Art and sound

Everything is made by code in `tools/`. To re-render the scenes, run the **Render art** workflow (about half an hour); each
scene lands on a branch named `art-out/<place>`. Copy those files into one renders folder, then:

```
python tools/art/sprites.py <renders>                  # puzzle pieces (copy them to assets/art, except desk.png)
python tools/art/evidence.py assets/art                # object close-ups
python tools/art/logo.py assets/fonts/title.ttf logo_raw.png
python tools/pack.py <renders> assets
python tools/ui_art.py <renders> logo_raw.png assets installer/assets store
python tools/make_audio.py assets
```

(c) 2026 Ironite. All rights reserved. Fonts have their own licenses, see `FONT-LICENSES.txt`.
