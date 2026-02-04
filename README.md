# Image Sorter

A lightweight desktop app to quickly sort through images in a folder. View each image full-screen and decide to **keep** or **delete** it with a single click.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)

## Features

- Browse images one by one in a full-screen window
- **Left click** to keep an image
- **Right click** to permanently delete an image
- Live progress counter (e.g. `1 / 250`)
- Summary report after each folder (total, kept, deleted)
- Import multiple folders in one session — returns to home page after each folder
- Supports JPG, JPEG, PNG, GIF, BMP, and WebP formats

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/image-sorter.git
cd image-sorter
pip install -r requirements.txt
```

## Usage

```bash
python image_sorter.py
```

1. Click **Import Folder** on the home screen
2. Select a folder containing images
3. Sort images:
   - **Left Click** — Keep the image and move to the next
   - **Right Click** — Delete the image from disk and move to the next
   - **Escape** — Return to home page
4. After all images are processed, a summary is shown and you return to the home page to import another folder

## Requirements

- Python 3.8+
- Pillow

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
