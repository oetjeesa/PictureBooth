# PictureBooth

A DIY, button-operated photo booth built on a Raspberry Pi. A guest picks a
themed background, gets photographed with a spoken countdown, is composited onto
the chosen background (green-screen style), and the result is printed. All voice
prompts are in **Dutch**.

## Hardware

- **Raspberry Pi** with the **PiCamera** (captured via `rpicam-still`)
- **GPIO buttons**:
  - "Take picture" trigger — GPIO pin 3
  - Four background-selection buttons — GPIO pins 6, 13, 19, 26
- **Flash light** controlled via GPIO pin 4
- **Canon Selphy CP910** photo printer (via CUPS `lp`)
- Speakers for the spoken Dutch prompts

## Software dependencies

- Python with the [`gpiozero`](https://gpiozero.readthedocs.io/) library
  (backed by `lgpio`) for the buttons and flash
- [`mpg321`](https://mpg321.sourceforge.net/) — plays the `.mp3` voice prompts
- `rpicam-still` — captures the photo from the PiCamera (part of the
  `libcamera` / `rpicam-apps` stack on Raspberry Pi OS Bookworm and later; use
  `libcamera-still` on Bullseye)
- [ImageMagick](https://imagemagick.org/) (`convert`) — crops the snapshot,
  removes the green background, and composites it onto the chosen background
- [CUPS](https://www.cups.org/) (`lp`) — sends the final image to the printer

## Usage

Run on the Raspberry Pi from this directory (so the `.jpg` and `.mp3` assets are
found):

```bash
python main.py
```

The script loops idle until the "take picture" button is pressed.

## How it works (`main.py`)

1. Idle loop waits for the "take picture" button (pin 3).
2. Plays `welkom.mp3` (welcome), then prompts the guest to select a background
   by playing each option name aloud.
3. Waits for one of the four background buttons, then confirms the choice.
4. Runs a spoken 5→1 countdown (`vijf, vier, drie, twee, een`), enables the
   flash, and snaps the photo with `rpicam-still`.
5. Processes the image with ImageMagick (`convert`):
   - Resizes and crops the snapshot
   - Removes the green background (chroma key)
   - Composites the cut-out person onto the chosen background, saved to a
     timestamped file (`snapshot_YYYYMMDD_HHMMSS.jpg`)
6. Plays `klaar.mp3` ("done"). Printing via CUPS is available but currently
   commented out.

### Background themes

| Button | File          | Theme        |
| ------ | ------------- | ------------ |
| 1      | `1kerst`      | Christmas    |
| 2      | `2strand`     | Beach        |
| 3      | `3harrypotter`| Harry Potter |
| 4      | `4leeuwen`    | Lions        |

## Scripts

- **`main.py`** — full green-screen booth: background selection + chroma-key
  compositing onto a themed background (printing line commented out).
- **`portrait.py`** — simpler variant: skips background selection and
  compositing; just takes the photo and prints it directly to the Canon Selphy.

## Layout

- `main.py`, `portrait.py` — the two booth modes
- `images/` — background images
  (`1kerst.jpg`, `2strand.jpg`, `3harrypotter.jpg`, `4leeuwen.jpg`)
- `sounds/` — Dutch voice prompts (welcome, countdown numbers, select, wait,
  done, etc.)
- `snapshot.jpg` — the most recently captured frame (written by `rpicam-still`)

The scripts are run from the project root and reference assets via the
`SoundDir` and `ImageDir` paths, so keep that working directory when launching.

## Configuration

Pin assignments, playback volume, the background list, and the `sounds/` /
`images/` folder names are set in the `CONFIG` block at the top of
`main.py` / `portrait.py`.

## Notes

- This project is Raspberry-Pi-specific (`gpiozero`, `rpicam-still`) and will
  not run on a desktop OS — the source is synced here via OneDrive.
- `gpiozero` works on all Raspberry Pi models including the Pi 5; the older
  `RPi.GPIO` library that this project previously used does not work on the
  Pi 5.
