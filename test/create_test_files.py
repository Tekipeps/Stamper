#!/usr/bin/env python3
"""
Script to create test files for the PDF stamper.
This creates a sample PDF and a sample stamp image for testing purposes.
"""

from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import os

def create_sample_pdf(filename="sample_document.pdf"):
    """Create a sample PDF document for testing."""
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    
    # Page 1
    c.setFont("Helvetica-Bold", 24)
    c.drawString(100, height - 100, "Sample Document")
    c.setFont("Helvetica", 12)
    c.drawString(100, height - 150, "This is a sample PDF document for testing the PDF stamper.")
    c.drawString(100, height - 180, "Page 1 of 3")
    
    # Add some content
    y_position = height - 220
    sample_text = [
        "Lorem ipsum dolor sit amet, consectetur adipiscing elit.",
        "Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua.",
        "Ut enim ad minim veniam, quis nostrud exercitation ullamco.",
        "Duis aute irure dolor in reprehenderit in voluptate velit esse.",
        "Excepteur sint occaecat cupidatat non proident, sunt in culpa.",
    ]
    
    for line in sample_text:
        c.drawString(100, y_position, line)
        y_position -= 20
    
    c.showPage()
    
    # Page 2
    c.setFont("Helvetica-Bold", 24)
    c.drawString(100, height - 100, "Page 2")
    c.setFont("Helvetica", 12)
    c.drawString(100, height - 150, "This is the second page of the sample document.")
    c.drawString(100, height - 180, "Page 2 of 3")
    
    y_position = height - 220
    for line in sample_text:
        c.drawString(100, y_position, line)
        y_position -= 20
    
    c.showPage()
    
    # Page 3
    c.setFont("Helvetica-Bold", 24)
    c.drawString(100, height - 100, "Final Page")
    c.setFont("Helvetica", 12)
    c.drawString(100, height - 150, "This is the third and final page.")
    c.drawString(100, height - 180, "Page 3 of 3")
    
    y_position = height - 220
    for line in sample_text:
        c.drawString(100, y_position, line)
        y_position -= 20
    
    c.save()
    print(f"Created sample PDF: {filename}")

def create_stamp_image(filename="sample_stamp.png"):
    """Create a sample stamp image for testing."""
    # Create a 200x100 image with transparent background
    img = Image.new('RGBA', (200, 100), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # Draw a red border
    draw.rectangle([5, 5, 195, 95], outline=(255, 0, 0, 255), width=3)
    
    # Try to use a default font, fallback to basic if not available
    try:
        font = ImageFont.truetype("arial.ttf", 20)
    except:
        try:
            font = ImageFont.load_default()
        except:
            font = None
    
    # Add text
    text = "SAMPLE\nSTAMP"
    if font:
        # Calculate text position for centering
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        x = (200 - text_width) // 2
        y = (100 - text_height) // 2
        draw.multiline_text((x, y), text, fill=(255, 0, 0, 255), font=font, align='center')
    else:
        # Fallback without font
        draw.text((70, 40), "SAMPLE", fill=(255, 0, 0, 255))
        draw.text((75, 55), "STAMP", fill=(255, 0, 0, 255))
    
    img.save(filename)
    print(f"Created sample stamp: {filename}")

def create_logo_stamp(filename="logo_stamp.png"):
    """Create a simple logo-style stamp."""
    img = Image.new('RGBA', (150, 50), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # Draw a blue rounded rectangle background
    draw.rounded_rectangle([0, 0, 149, 49], radius=10, fill=(0, 100, 200, 200))
    
    # Add white text
    try:
        font = ImageFont.truetype("arial.ttf", 16)
    except:
        font = None
    
    text = "COMPANY LOGO"
    if font:
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        x = (150 - text_width) // 2
        draw.text((x, 15), text, fill=(255, 255, 255, 255), font=font)
    else:
        draw.text((25, 20), text, fill=(255, 255, 255, 255))
    
    img.save(filename)
    print(f"Created logo stamp: {filename}")

def main():
    """Create all test files."""
    print("Creating test files for PDF stamper...")
    
    create_sample_pdf()
    create_stamp_image()
    create_logo_stamp()
    
    print("\nTest files created successfully!")
    print("\nYou can now test the PDF stamper with:")
    print("python ../main.py sample_document.pdf sample_stamp.png output_stamped.pdf")
    print("python ../main.py sample_document.pdf logo_stamp.png output_logo.pdf --position top-right")

if __name__ == '__main__':
    main()