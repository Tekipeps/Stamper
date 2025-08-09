# PDF Stamper

A Python tool to add stamp images to all pages of PDF files with configurable positioning and transparency.

## Features

- Add stamp images to all pages of a PDF document
- Configurable positioning (top-left, top-right, top-center, bottom-left, bottom-right, bottom-center, center)
- Adjustable stamp size and opacity
- Support for various image formats (PNG, JPG, etc.)
- Command-line interface with comprehensive options
- Proper error handling and validation

## Installation

This project uses [uv](https://github.com/astral-sh/uv) for dependency management. Make sure you have uv installed:

```bash
# Install uv if you haven't already
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone or download this project
cd Stamper

# Install dependencies
uv sync
```

## Usage

### Basic Usage

```bash
# Add a stamp to all pages of a PDF
python main.py input.pdf stamp.png output.pdf
```

### Advanced Usage

```bash
# Add stamp with custom position and opacity
python main.py input.pdf logo.png output.pdf --position center --opacity 0.3

# Add stamp with custom size and margin
python main.py input.pdf watermark.png output.pdf --position top-right --width 150 --height 50 --margin 30

# Show help for all options
python main.py --help
```

### Command Line Options

- `pdf_file`: Input PDF file path (required)
- `stamp_image`: Stamp image file path (required)
- `output_file`: Output PDF file path (required)
- `--position, -p`: Position of the stamp
  - Options: `top-left`, `top-right`, `bottom-left`, `bottom-right`, `center`
  - Default: `bottom-right`
- `--width, -w`: Width of the stamp in points (default: 100)
- `--height, -h`: Height of the stamp in points (default: 100)
- `--opacity, -o`: Opacity of the stamp (0.0 to 1.0, default: 0.5)
- `--margin, -m`: Margin from edges in points (default: 20)

## Examples

### Example 1: Basic Watermark

```bash
python main.py document.pdf company_logo.png watermarked_document.pdf
```

This adds a semi-transparent company logo to the bottom-right corner of all pages.

### Example 2: Centered Stamp

```bash
python main.py contract.pdf approved_stamp.png stamped_contract.pdf --position center --opacity 0.7
```

This adds an "APPROVED" stamp in the center of all pages with 70% opacity.

### Example 3: Small Corner Logo

```bash
python main.py report.pdf small_logo.png branded_report.pdf --position top-left --width 80 --height 30 --margin 10
```

This adds a small logo to the top-left corner with custom dimensions and minimal margin.

## Supported Image Formats

The tool supports various image formats including:
- PNG (recommended for transparency)
- JPEG/JPG
- GIF
- BMP
- TIFF

## Requirements

- Python 3.13+
- pypdf >= 5.9.0
- Pillow >= 11.3.0
- reportlab >= 4.4.3

## Error Handling

The tool includes comprehensive error handling for:
- Invalid or missing input files
- Corrupted PDF or image files
- Invalid parameter values
- File permission issues

## Development

### Project Structure

```
Stamper/
├── main.py              # Main application script
├── pyproject.toml       # Project configuration and dependencies
├── README.md           # This file
├── .gitignore          # Git ignore rules
├── .python-version     # Python version specification
├── uv.lock             # Dependency lock file
└── test/               # Test files and examples
    ├── create_test_files.py  # Script to generate test files
    ├── sample_document.pdf   # Sample PDF for testing
    ├── sample_stamp.png      # Sample stamp image
    ├── logo_stamp.png        # Sample logo stamp
    └── output_*.pdf          # Generated output files
```

### Running Tests

To test the application, you can create sample files:

```bash
# Create test files
cd test
python create_test_files.py

# Test with sample files (from test directory)
python ../main.py sample_document.pdf sample_stamp.png output_stamped.pdf

# Or from root directory
python main.py test/sample_document.pdf test/sample_stamp.png test/output_stamped.pdf
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source. Feel free to use and modify as needed.

## Troubleshooting

### Common Issues

1. **"PDF file not found" error**: Ensure the input PDF file path is correct and the file exists.

2. **"Invalid image file" error**: Make sure the stamp image file is in a supported format and not corrupted.

3. **Permission errors**: Ensure you have read access to input files and write access to the output directory.

4. **Memory issues with large PDFs**: For very large PDF files, consider processing them in smaller batches or using a machine with more RAM.

### Getting Help

If you encounter issues:
1. Check that all dependencies are properly installed
2. Verify that your input files are valid
3. Try with different parameter values
4. Check the error messages for specific guidance