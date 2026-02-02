# book-to-llm

Minimal utility to convert PDFs into Markdown using `marker` and optional LLM support.

## Quick CLI example ✅

Basic conversion:

```bash
python main.py path/to/input.pdf
```

Specify a page range and output directory, and enable LLM:

```bash
python main.py path/to/input.pdf --page_range "1-3" --output_dir ./out --use_llm
```

Disable image extraction:

```bash
python main.py path/to/input.pdf --disable_image_extraction
```

Outputs:
- Markdown: `./out/<input_stem>.md` (defaults to `.` when `--output_dir` is omitted)
- Images: `./out/<input_stem>_images/` (unless `--disable_image_extraction` is set)

Run `python main.py -h` to see full help and available flags.
