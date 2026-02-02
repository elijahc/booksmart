
from marker.converters.pdf import PdfConverter
from marker.models import create_model_dict
from marker.output import text_from_rendered
from marker.config.parser import ConfigParser
from pathlib import Path
from fs_utils import write_dict_to_file

import argparse
import sys


def pdf_to_md(filepath, page_range=None, use_llm=False, disable_image_extraction=False):
    """Convert a PDF to an intermediate rendered object.

    The PDF converter from `marker` may accept different kwargs depending on version.
    We attempt to pass supported options and fall back when they're unsupported.
    """

    config = {}
    if page_range is not None:
        config['page_range'] = page_range
    if use_llm:
        config['use_llm'] = True
    if disable_image_extraction:
        config['disable_image_extraction'] = True
	
    print( "Config for PDF conversion:", config)
    config_parser = ConfigParser(config)

    print(config_parser.generate_config_dict())

    try:
        converter = PdfConverter(
            artifact_dict=create_model_dict(),
            config = config_parser.generate_config_dict()
            )
    except TypeError:
        # Some PdfConverter implementations may not accept those kwargs.
        converter = PdfConverter(artifact_dict=create_model_dict())

    rendered = converter(str(filepath))
    
    return rendered


def write_md_file(content, output_path):
    out_path = Path(output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(content.markdown, encoding="utf-8")
    return out_path


def write_imgs(content, output_dir):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    for img_name, img_data in content.images.items():
        img_path = output_dir / img_name
        img_data.save(str(img_path))

    return output_dir


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Convert PDF to Markdown")
    parser.add_argument('input_pdf', help='Path to input PDF file')
    parser.add_argument('--page_range', type=str, default=None, help='Page range (e.g., "1-3,5")')
    parser.add_argument('--output_dir', type=str, default='.', help='Output directory')
    parser.add_argument('--use_llm', action='store_true', default=False, help='Use LLM for conversion')
    parser.add_argument('--disable_image_extraction', action='store_true', default=False, help='Disable image extraction')
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)

    input_pdf = Path(args.input_pdf)
    if not input_pdf.exists():
        print(f"Input file not found: {input_pdf}", file=sys.stderr)
        sys.exit(2)

    rendered = pdf_to_md(
        str(input_pdf),
        page_range=args.page_range,
        use_llm=bool(args.use_llm),
        disable_image_extraction=bool(args.disable_image_extraction),
    )

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    md_name = 'index.md'
    md_path = output_dir / md_name
    write_md_file(rendered, md_path)

    # Write metadata as JSON
    metadata_path = output_dir / '_metadata.json'
    write_dict_to_file(rendered.metadata, str(metadata_path))

    if not args.disable_image_extraction:
        imgs_dir = output_dir
        write_imgs(rendered, imgs_dir)
        print(f"Wrote markdown: {md_path}")
        print(f"Wrote images to: {imgs_dir}")
    else:
        print(f"Wrote markdown: {md_path}")

if __name__ == "__main__":
    main()
