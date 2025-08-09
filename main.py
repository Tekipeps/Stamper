#!/usr/bin/env python3
"""
PDF Stamper - Add stamp images to all pages of a PDF

This script allows you to add a stamp image to all pages of a PDF file
with configurable positioning and transparency.
"""

import argparse
import sys
from pathlib import Path
from typing import Tuple, Optional

from PIL import Image
from pypdf import PdfReader, PdfWriter
from io import BytesIO


class PDFStamper:
    """A class to handle PDF stamping operations."""
    
    def __init__(self, pdf_path: str, stamp_path: str, output_path: str):
        """Initialize the PDF stamper.
        
        Args:
            pdf_path: Path to the input PDF file
            stamp_path: Path to the stamp image file
            output_path: Path for the output PDF file
        """
        self.pdf_path = Path(pdf_path)
        self.stamp_path = Path(stamp_path)
        self.output_path = Path(output_path)
        
        # Validate input files
        self._validate_inputs()
    
    def _validate_inputs(self) -> None:
        """Validate that input files exist and are accessible."""
        if not self.pdf_path.exists():
            raise FileNotFoundError(f"PDF file not found: {self.pdf_path}")
        
        if not self.stamp_path.exists():
            raise FileNotFoundError(f"Stamp image not found: {self.stamp_path}")
        
        # Check if PDF is readable
        try:
            with open(self.pdf_path, 'rb') as f:
                PdfReader(f)
        except Exception as e:
            raise ValueError(f"Invalid PDF file: {e}")
        
        # Check if image is readable
        try:
            Image.open(self.stamp_path)
        except Exception as e:
            raise ValueError(f"Invalid image file: {e}")
    
    def _prepare_stamp_image(self, target_width: Optional[int] = 100, target_height: Optional[int] = 100, 
                           opacity: float = 0.5, use_original_size: bool = False) -> Tuple[bytes, int, int]:
        """Prepare the stamp image with specified dimensions and opacity.
        
        Args:
            target_width: Target width for the stamp (ignored if use_original_size is True)
            target_height: Target height for the stamp (ignored if use_original_size is True)
            opacity: Opacity level (0.0 to 1.0)
            use_original_size: If True, use the original image dimensions
            
        Returns:
            Tuple of (processed image as bytes, actual width, actual height)
        """
        # Open and process the image
        with Image.open(self.stamp_path) as img:
            # Convert to RGBA if not already
            if img.mode != 'RGBA':
                img = img.convert('RGBA')
            
            # Get original dimensions
            original_width, original_height = img.size
            
            # Resize the image if not using original size
            if not use_original_size and target_width and target_height:
                img.thumbnail((target_width, target_height), Image.Resampling.LANCZOS)
            
            # Get final dimensions after potential resizing
            final_width, final_height = img.size
            
            # Apply opacity
            if opacity < 1.0:
                # Create a new image with adjusted alpha
                alpha = img.split()[-1]  # Get alpha channel
                alpha = alpha.point(lambda p: int(p * opacity))  # Adjust opacity
                img.putalpha(alpha)
            
            # Save to bytes
            img_bytes = BytesIO()
            img.save(img_bytes, format='PNG')
            return img_bytes.getvalue(), final_width, final_height
    
    def stamp_pdf(self, position: str = 'bottom-right', 
                  stamp_width: Optional[int] = 100, stamp_height: Optional[int] = 100,
                  opacity: float = 0.5, margin: int = 20, use_original_size: bool = False,
                  vertical_padding: int = 0) -> None:
        """Add stamp to all pages of the PDF.
        
        Args:
            position: Position of the stamp ('top-left', 'top-right', 'bottom-left', 'bottom-right', 'center')
            stamp_width: Width of the stamp in points (ignored if use_original_size is True)
            stamp_height: Height of the stamp in points (ignored if use_original_size is True)
            opacity: Opacity of the stamp (0.0 to 1.0)
            margin: Margin from edges in points
            use_original_size: If True, use the original image dimensions
            vertical_padding: Extra vertical padding for top-* and bottom-* positions in points
        """
        # Prepare the stamp image
        stamp_bytes, actual_width, actual_height = self._prepare_stamp_image(
            stamp_width, stamp_height, opacity, use_original_size)
        
        # Read the input PDF
        with open(self.pdf_path, 'rb') as pdf_file:
            reader = PdfReader(pdf_file)
            writer = PdfWriter()
            
            # Process each page
            for page_num, page in enumerate(reader.pages):
                print(f"Processing page {page_num + 1}/{len(reader.pages)}...")
                
                # Get page dimensions
                page_width = float(page.mediabox.width)
                page_height = float(page.mediabox.height)
                
                # Calculate stamp position using actual dimensions
                x, y = self._calculate_position(position, page_width, page_height, 
                                              actual_width, actual_height, margin, vertical_padding)
                
                # Create a temporary PDF with the stamp
                stamp_pdf = self._create_stamp_pdf(stamp_bytes, x, y, actual_width, actual_height)
                
                # Merge the stamp with the page
                page.merge_page(stamp_pdf.pages[0])
                writer.add_page(page)
            
            # Write the output PDF
            with open(self.output_path, 'wb') as output_file:
                writer.write(output_file)
        
        print(f"Successfully created stamped PDF: {self.output_path}")
    
    def _calculate_position(self, position: str, page_width: float, page_height: float,
                          stamp_width: int, stamp_height: int, margin: int, vertical_padding: int = 0) -> Tuple[float, float]:
        """Calculate the x, y coordinates for the stamp based on position.
        
        Args:
            position: Position string
            page_width: Width of the PDF page
            page_height: Height of the PDF page
            stamp_width: Width of the stamp
            stamp_height: Height of the stamp
            margin: Margin from edges
            vertical_padding: Extra vertical padding for top-* and bottom-* positions
            
        Returns:
            Tuple of (x, y) coordinates
        """
        # Base position calculations
        position_map = {
            'top-left': (margin, page_height - stamp_height - margin),
            'top-center': ((page_width - stamp_width) / 2, page_height - stamp_height - margin),
            'top-right': (page_width - stamp_width - margin, page_height - stamp_height - margin),
            'bottom-left': (margin, margin),
            'bottom-center': ((page_width - stamp_width) / 2, margin),
            'bottom-right': (page_width - stamp_width - margin, margin),
            'center': ((page_width - stamp_width) / 2, (page_height - stamp_height) / 2)
        }
        
        if position not in position_map:
            raise ValueError(f"Invalid position: {position}. Valid options: {list(position_map.keys())}")
        
        x, y = position_map[position]
        
        # Apply vertical padding only to top-* and bottom-* positions
        if vertical_padding > 0:
            if position.startswith('top-'):
                # For top positions, subtract padding from y (move down from top)
                y -= vertical_padding
            elif position.startswith('bottom-'):
                # For bottom positions, add padding to y (move up from bottom)
                y += vertical_padding
        
        return x, y
    
    def _create_stamp_pdf(self, stamp_bytes: bytes, x: float, y: float, 
                         width: int, height: int) -> PdfReader:
        """Create a temporary PDF with the stamp image.
        
        Args:
            stamp_bytes: Image data as bytes
            x: X coordinate for the stamp
            y: Y coordinate for the stamp
            width: Width of the stamp
            height: Height of the stamp
            
        Returns:
            PdfReader object with the stamp
        """
        from reportlab.pdfgen import canvas
        from reportlab.lib.utils import ImageReader
        
        # Create a temporary PDF with the stamp
        temp_buffer = BytesIO()
        c = canvas.Canvas(temp_buffer)
        
        # Add the image to the canvas
        img_reader = ImageReader(BytesIO(stamp_bytes))
        c.drawImage(img_reader, x, y, width=width, height=height, mask='auto')
        c.save()
        
        # Return as PdfReader
        temp_buffer.seek(0)
        return PdfReader(temp_buffer)


def main():
    """Main function to handle command line arguments and execute stamping."""
    parser = argparse.ArgumentParser(
        description='Add stamp images to all pages of a PDF file',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py input.pdf stamp.png output.pdf
  python main.py input.pdf logo.png output.pdf --position center --opacity 0.3
  python main.py input.pdf watermark.png output.pdf --position top-center --width 150 --height 50
  python main.py input.pdf logo.png output.pdf --use-original-size --position bottom-center
  python main.py input.pdf stamp.png output.pdf --position bottom-center --vertical-padding 30
  python main.py input.pdf logo.png output.pdf --position top-right --vpad 15 --margin 10
        """
    )
    
    parser.add_argument('pdf_file', help='Input PDF file path')
    parser.add_argument('stamp_image', help='Stamp image file path')
    parser.add_argument('output_file', help='Output PDF file path')
    
    parser.add_argument('--position', '-p', 
                       choices=['top-left', 'top-center', 'top-right', 'bottom-left', 'bottom-center', 'bottom-right', 'center'],
                       default='bottom-right',
                       help='Position of the stamp (default: bottom-right)')
    
    parser.add_argument('--width', '-w', type=int, default=100,
                       help='Width of the stamp in points (default: 100)')
    
    parser.add_argument('--height', '-ht', type=int, default=100,
                        help='Height of the stamp in points (default: 100)')
    
    parser.add_argument('--opacity', '-o', type=float, default=0.5,
                       help='Opacity of the stamp (0.0 to 1.0, default: 0.5)')
    
    parser.add_argument('--margin', '-m', type=int, default=20,
                       help='Margin from edges in points (default: 20)')
    
    parser.add_argument('--use-original-size', '--original', action='store_true',
                       help='Use the original size of the stamp image (ignores --width and --height)')
    
    parser.add_argument('--vertical-padding', '--vpad', type=int, default=0,
                       help='Extra vertical padding in points for top-* and bottom-* positions (default: 0)')
    
    args = parser.parse_args()
    
    # Validate opacity
    if not 0.0 <= args.opacity <= 1.0:
        print("Error: Opacity must be between 0.0 and 1.0")
        sys.exit(1)
    
    try:
        # Create stamper instance
        stamper = PDFStamper(args.pdf_file, args.stamp_image, args.output_file)
        
        # Perform stamping
        stamper.stamp_pdf(
            position=args.position,
            stamp_width=args.width,
            stamp_height=args.height,
            opacity=args.opacity,
            margin=args.margin,
            use_original_size=args.use_original_size,
            vertical_padding=args.vertical_padding
        )
        
        print("PDF stamping completed successfully!")
        
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
