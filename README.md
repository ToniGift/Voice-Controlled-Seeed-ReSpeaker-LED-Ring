# Voice-Controlled Seeed ReSpeaker LED Ring

![Project overview: voice commands are recognized as text, processed by Python on a Raspberry Pi 4, and used to change the Seeed ReSpeaker LED ring color](docs/images/project-overview.png)

Control a Seeed ReSpeaker LED ring using spoken color names and lighting commands. The main application is [`python color_detector.py`](<python color_detector.py>); the `pixel_ring/` directory contains the supporting hardware library.

The project is written in **Python**. The color detector recognizes spoken color names through a microphone.

## How it works

1. The application starts with the Seeed ReSpeaker LED ring set to blue.
2. It listens through the default microphone at 16 kHz, using `seeed-voicecard` for the Seeed ReSpeaker audio input and adjusting for ambient noise before each command.
3. SpeechRecognition sends captured audio to Google's speech recognition service and returns text. An internet connection is required.
4. The script matches the text to a color or effect command and controls the LEDs through `pixel_ring`.
5. Effects run in a background thread so the script can continue listening.

## Voice commands

| Say | Action |
| --- | --- |
| `red`, `green`, or another supported color | Stop the active effect and set a solid color |
| `off` | Stop the active effect and turn the lights off |
| `blink` | Blink the current color |
| `blink blue` | Set the current color to blue and blink it |
| `blink all` | Cycle through all supported colors with off intervals |
| `spin` | Start the spinning effect using the current color |
| `spin green` | Start the spinning effect using green |
| `stop` | Stop the effect and restore the current solid color |

Supported colors: **red, green, blue, yellow, purple, orange, white, pink, and cyan**. The `off` command sets all RGB values to zero.

Effects continue until another command changes or stops them. Saying `stop` keeps the application listening. Press **Ctrl+C** in the terminal to exit and turn the ring off.

### Spinning behavior

The script attempts to move a single light around a 12-LED ring using `set_pixel()` and `show()`. The bundled `PixelRing` wrapper does not expose `set_pixel()`, so the script falls back to rapidly flashing the whole ring in the selected color. A moving single-LED effect requires a compatible per-LED interface.

## Requirements

### Hardware setup

![Seeed Studio ReSpeaker 6-Mic Circular Array Kit: microphone array, Voice Accessory HAT, and ribbon cable](docs/images/seeed-respeaker-6mic-kit.png)

Hardware image: Seeed Studio, from the [official six-microphone kit documentation](https://wiki.seeedstudio.com/ReSpeaker_6-Mic_Circular_Array_kit_for_Raspberry_Pi/), used unchanged under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

| Component | Purpose |
| --- | --- |
| Raspberry Pi 4 with microSD card and suitable power supply | Runs Python and the audio drivers |
| Seeed ReSpeaker 6-Mic Circular Array | Captures voice and displays colors through its 12 RGB LEDs |
| Seeed Voice Accessory HAT | Connects the microphone array to the Raspberry Pi GPIO header |
| Flat ribbon cable | Connects the circular array to the HAT |
| Internet connection | Provides access to Google speech recognition |

This project uses a **Raspberry Pi 4**, a **Seeed ReSpeaker Circular Array with 6 microphones**, and a **Seeed Voice Accessory HAT**. The HAT sits on the Pi's GPIO header, and a flat ribbon cable connects it to the microphone array. The array has 12 RGB LEDs around its perimeter.

The Raspberry Pi runs Raspberry Pi OS with the [`seeed-voicecard` audio drivers](https://github.com/respeaker/seeed-voicecard). The `seeed-voicecard` driver provides microphone support; the bundled `pixel_ring` Python library controls the LEDs. Connect a monitor, keyboard, and mouse for local setup, or use SSH for remote access.

### Project photos

The hardware setup below shows the six-microphone Seeed ReSpeaker circular array connected to the Voice Accessory HAT mounted above the Raspberry Pi.

<img src="docs/images/hardware-setup.jpg" alt="Raspberry Pi with Seeed Voice Accessory HAT connected by ribbon cable to the six-microphone Seeed ReSpeaker circular array" width="600">

### One ring, six colors

Speak a color and watch the ring respond. These photographs show six color outputs on the project hardware.

<table>
  <tr>
    <td align="center" width="33%"><strong>Purple</strong><br><img src="docs/images/led-purple.jpg" alt="Seeed ReSpeaker LED ring glowing purple" width="240" height="400"><br><code>Say: purple</code></td>
    <td align="center" width="33%"><strong>Blue</strong><br><img src="docs/images/led-blue.jpg" alt="Seeed ReSpeaker LED ring glowing blue" width="240" height="400"><br><code>Say: blue</code></td>
    <td align="center" width="33%"><strong>Red</strong><br><img src="docs/images/led-red.jpg" alt="Seeed ReSpeaker LED ring glowing red" width="240" height="400"><br><code>Say: red</code></td>
  </tr>
  <tr>
    <td align="center" width="33%"><strong>Green</strong><br><img src="docs/images/led-green.jpg" alt="Seeed ReSpeaker LED ring glowing green" width="240" height="400"><br><code>Say: green</code></td>
    <td align="center" width="33%"><strong>Orange</strong><br><img src="docs/images/led-orange.jpg" alt="Seeed ReSpeaker LED ring glowing warm amber-orange" width="240" height="400"><br><code>Say: orange</code></td>
    <td align="center" width="33%"><strong>White</strong><br><img src="docs/images/led-white.jpg" alt="Seeed ReSpeaker LED ring glowing white with a pink-purple cast in the photograph" width="240" height="400"><br><code>Say: white</code></td>
  </tr>
</table>

### Hardware and software

- Python 3.6 or newer for the application's f-string syntax. Compatibility with a particular Python version also depends on the installed hardware and audio packages.
- A Seeed ReSpeaker board with an LED ring, or compatible APA102 hardware.
- An available microphone input.
- Internet access for Google speech recognition.
- For SPI-connected hardware, an enabled SPI interface and access to the SPI device.

The supporting library includes drivers for Seeed ReSpeaker 4 Mic Array for Raspberry Pi, Seeed ReSpeaker V2, Seeed ReSpeaker USB 6+1 Mic Array, and Seeed ReSpeaker USB 4 Mic Array. Setup varies by board.

**Current script configuration:** `ring = pixel_ring.PixelRing()` creates the APA102/SPI controller directly. The package also provides an automatically selected controller as `pixel_ring.pixel_ring`, which tries USB drivers before falling back to SPI. The application currently creates the SPI controller explicitly.

Some boards require LED power to be enabled separately. See the board-specific scripts in `examples/` for GPIO power setup.

## Installation

First configure the microphone using the instructions in [respeaker/seeed-voicecard](https://github.com/respeaker/seeed-voicecard). If the Raspberry Pi OS image already includes working `seeed-voicecard` drivers, use that existing installation. Enable SPI for LED control and select the Seeed ReSpeaker microphone as the default recording device.

Then open a terminal in this project directory and install the Python application dependencies:

```bash
python3 -m pip install -e .
python3 -m pip install SpeechRecognition PyAudio numpy
```

The first command installs the local hardware library and its `spidev` and `pyusb` dependencies. The second installs the additional packages imported by the voice-control script. NumPy is imported but is not currently used in the script's logic.

PyAudio requires PortAudio support. If installation fails, install the PortAudio runtime/development packages and Python development tools for your operating system, then retry.

`requirements.txt` currently lists only the hardware-library dependencies, so installing it alone does not provide all application dependencies.

## Run

From the project directory:

```bash
python3 "python color_detector.py"
```

The filename includes the word `python` and a space, so keep the quotes around it. If your Python 3 executable is named `python`, use that command instead of `python3`.

Wait for the prompt, then say **"red"**, **"blink blue"**, or another command. The script uses the system's default input device; select the intended microphone before starting.

## Project structure

| Path | Purpose |
| --- | --- |
| `python color_detector.py` | Main application: speech recognition, command matching, and lighting effects |
| `pixel_ring/__init__.py` | Exposes controllers and selects a default USB or SPI device |
| `pixel_ring/apa102_pixel_ring.py` | High-level APA102 ring controller and animation handling |
| `pixel_ring/apa102.py` | Low-level APA102 LED driver using SPI |
| `pixel_ring/usb_pixel_ring_v1.py` | Seeed ReSpeaker USB 6+1 Mic Array LED driver |
| `pixel_ring/usb_pixel_ring_v2.py` | Seeed ReSpeaker USB 4 Mic Array LED driver |
| `pixel_ring/pattern.py` | Echo-style and Google Home-style animations |
| `pixel_ring/pixel_ring.py` | Placeholder interface with empty methods |
| `examples/` | Library examples and board-specific power setup |
| `docs/images/` | Hardware photographs and project illustrations |
| `setup.py` | Library package metadata and installation dependencies |
| `requirements.txt` | Hardware-library dependency list |
| `tests/` | Placeholder test; actual hardware behavior is not covered |

## Troubleshooting

- **No speech detected:** the script timed out waiting for speech. Wait for the next prompt and try again.
- **Could not understand audio:** move closer to the microphone, reduce background noise, and repeat the command.
- **Could not request results:** check internet access and availability of the speech recognition service.
- **Microphone unavailable:** check the `seeed-voicecard` driver installation, default recording device, audio permissions, and PyAudio installation.
- **SPI or LED initialization error:** check the selected controller, SPI configuration, wiring, device permissions, and board-specific LED power setup.
- **Spin flashes the whole ring:** this is the fallback when individual LED control is unavailable.

## Credits and license

Audio input uses the upstream [respeaker/seeed-voicecard](https://github.com/respeaker/seeed-voicecard) drivers. The bundled LED library is based on [Seeed ReSpeaker Pixel Ring](https://github.com/respeaker/pixel_ring). The APA102 driver credits [APA102_Pi](https://github.com/tinue/APA102_Pi). The library's package metadata declares the **GNU General Public License v2 (GPLv2)**.
