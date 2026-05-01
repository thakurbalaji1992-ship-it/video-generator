# Video Generater

An AI-powered video generation application using moviepy and PIL.

## Features

- Generate videos from images
- Add overlays and effects
- Create short videos and demos
- AI-powered stock media integration

## Installation

### Prerequisites

- Python 3.8+
- FFmpeg (for moviepy)

### Install Dependencies

```bash
pip install -r requirements.txt
```

Or using pyproject.toml:

```bash
pip install -e .
```

## Usage

### GUI Application

```bash
python app_gui.py
```

### Demo Scripts

```bash
python demo.py
python demo_short.py
python demo_overlay.py
```

## Project Structure

```
Video Generater/
├── app_gui.py           # Main GUI application
├── video_agent.py      # Video generation agent
├── stock_agent.py      # Stock media agent
├── demo.py             # Demo script
├── demo_short.py       # Short demo
├── demo_overlay.py     # Overlay demo
├── requirements.txt    # Python dependencies
├── assets/             # Media assets
├── output/             # Generated videos
└── .gradio/           # Gradio interface files
```

## Dependencies

- **moviepy** - Video editing library
- **numpy** - Numerical computing
- **pillow** - Image processing

## License

MIT License