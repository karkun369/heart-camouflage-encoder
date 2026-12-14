# heart-camouflage-encoder

A small Python tool that encodes a hidden image into a transparent RGBA PNG.

On a white background you only see a decorative pattern (hearts, or a repeated
text tile). On a black background — for example after tapping an image in a
dark image viewer — the hidden image appears.

## How it works

Given the white-background appearance `W` and the black-background appearance
`B` (the hidden image, compressed to a maximum brightness of 128 by default),
each pixel is encoded as:

```
a   = 1 - (W - B) / 255
RGB = B / a
```

## Usage

Heart pattern version:

```bash
pip install -r requirements.txt
python3 heart_encoder.py input.png output.png
```

Options: `--width`, `--hidden-max`, `--heart-size`, `--heart-gray`, `--solid-gray`

Text-tile version:

```bash
python3 text_encoder.py input.png output.png --text SAMPLE
```

Options: `--text`, `--font-size`, `--angle`, `--gray`, `--width`, `--hidden-max`

Note: `text_encoder.py` expects a CJK font at
`/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc` (Debian/Ubuntu:
`fonts-noto-cjk`). Adjust the `FONT` constant if your system differs.

Alongside the encoded PNG, two preview composites are written:
`*_check_onwhite.png` and `*_check_onblack.png`.

## Notes

- The encoded image must stay a PNG end-to-end. If a platform re-encodes it
  to JPEG, the alpha channel is lost and the effect breaks.
- Uploading the PNG directly from a desktop web browser works best on X
  (Twitter); going through a phone photo library may flatten the image.

## License

MIT
