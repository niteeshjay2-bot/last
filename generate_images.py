"""
INFY Nest AI - Image Generator
Generates SVG property images for all properties in the database
"""

import os
import sqlite3
from models import get_db

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGES_DIR = os.path.join(BASE_DIR, 'static', 'images', 'properties')


def generate_property_image(filepath, image_type, property_type):
    """Generate an SVG property image"""
    colors = {
        'front': ('#2C3E50', '#3498DB', 'Front View'),
        'living': ('#1A5276', '#2ECC71', 'Living Room'),
        'bedroom': ('#4A235A', '#9B59B6', 'Bedroom'),
        'kitchen': ('#784212', '#F39C12', 'Kitchen'),
        'bathroom': ('#0E6655', '#1ABC9C', 'Bathroom'),
    }

    bg_color, accent_color, label = colors.get(image_type, ('#2C3E50', '#3498DB', 'Property'))
    width, height = 800, 600

    svg_content = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:{bg_color}"/>
      <stop offset="100%" style="stop-color:{accent_color};stop-opacity:0.8"/>
    </linearGradient>
  </defs>
  <rect width="{width}" height="{height}" fill="url(#bg)"/>
  <rect x="40" y="40" width="{width-80}" height="{height-80}" fill="none" stroke="rgba(255,255,255,0.3)" stroke-width="2" rx="10"/>
  <text x="{width//2}" y="{height//2-40}" font-family="Arial" font-size="32" fill="white" text-anchor="middle" font-weight="bold">{property_type}</text>
  <text x="{width//2}" y="{height//2+10}" font-family="Arial" font-size="24" fill="rgba(255,255,255,0.8)" text-anchor="middle">{label}</text>
  <text x="{width//2}" y="{height//2+50}" font-family="Arial" font-size="16" fill="rgba(255,255,255,0.6)" text-anchor="middle">INFY Nest AI</text>
</svg>'''

    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w') as f:
        f.write(svg_content)


def generate_all_images():
    """Generate images for all properties"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT property_id, property_type FROM properties')
    properties = cursor.fetchall()
    conn.close()

    image_types = ['front', 'living', 'bedroom', 'kitchen', 'bathroom']
    total = len(properties)
    generated = 0

    print(f"Generating images for {total} properties...")

    for i, prop in enumerate(properties):
        prop_dir = os.path.join(IMAGES_DIR, prop['property_id'])

        for img_type in image_types:
            filepath = os.path.join(prop_dir, f'{img_type}.svg')
            if not os.path.exists(filepath):
                generate_property_image(filepath, img_type, prop['property_type'])
                generated += 1

        if (i + 1) % 500 == 0:
            print(f"  Progress: {i+1}/{total} properties ({generated} images)")

    print(f"\nDone! Generated {generated} new images.")


if __name__ == '__main__':
    generate_all_images()
