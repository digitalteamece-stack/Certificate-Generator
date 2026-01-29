import pandas as pd
from PIL import Image, ImageDraw, ImageFont
import os

def create_sample_data():
    # Create directory
    os.makedirs('sample_data', exist_ok=True)
    
    # 1. Create Sample Excel
    data = {
        'Register Number': ['91001', '91002', '91003'],
        'Name': ['Alice Johnson', 'Bob Smith', 'Charlie Brown']
    }
    df = pd.DataFrame(data)
    excel_path = 'sample_data/participants.xlsx'
    df.to_excel(excel_path, index=False)
    print(f"Created {excel_path}")
    
    # 2. Create Sample Image Template
    img_path = 'sample_data/certificate_template.png'
    
    # Create a blank white image (Landscape A4-ish ratio: 800x600 for screen sample)
    width, height = 800, 600
    image = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(image)
    
    # Draw border
    draw.rectangle([20, 20, width-20, height-20], outline='black', width=5)
    
    # Helper to draw centered text (basic approximation)
    def draw_centered_text(y, text, size=40):
        # Default font is very small, load default large if possible or use default
        # Since we can't guarantee a ttf file exists, we'll try to default
        try:
             font = ImageFont.truetype("arial.ttf", size)
        except IOError:
             font = ImageFont.load_default()
             # Scale isn't possible with default bitmap font easily in older PIL, 
             # but let's just stick to default logic or assume a system font
             # Using default is ugly but safe. 
             pass
        
        # Calculate width
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        x = (width - text_width) / 2
        draw.text((x, y), text, fill='black', font=font)

    # Draw Text
    # Note: On many servers 'arial.ttf' might not work directly without path.
    # We will just draw a simple rectangle for the "Name Area" to indicate where to drag.
    
    # Header
    draw.text((width/2 - 100, 50), "Certificate of Participation", fill='blue') # Simple text
    
    # Body
    draw.text((width/2 - 80, 150), "This is to certify that", fill='black')
    
    # Placeholder Visual Guide (Dashed box logic hard in PIL, just use gray box)
    draw.rectangle([width/2 - 150, height/2 - 20, width/2 + 150, height/2 + 20], outline='lightgray')
    draw.text((width/2 - 60, height/2 - 10), "(Place Name Here)", fill='gray')
    
    # Footer
    draw.text((width/2 - 100, height - 100), "has successfully completed the event.", fill='black')
    
    image.save(img_path)
    print(f"Created {img_path}")

if __name__ == "__main__":
    try:
        create_sample_data()
        print("Success! Sample data created in 'sample_data' folder.")
    except Exception as e:
        print(f"Error: {e}")
