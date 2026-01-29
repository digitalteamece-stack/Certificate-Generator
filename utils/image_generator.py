from reportlab.pdfgen import canvas
from PIL import Image
import io

def generate_certificate_from_image(image_bytes, layout_config, student_name):
    """
    Generates a PDF from image bytes and layout config.
    """
    # 1. Get Image Dimensions from bytes
    img = Image.open(io.BytesIO(image_bytes))
    img_width, img_height = img.size
    
    # 2. Create PDF Canvas
    output_stream = io.BytesIO()
    c = canvas.Canvas(output_stream, pagesize=(img_width, img_height))
    
    # 3. Draw background image
    # Note: reportlab drawImage can take a PIL object or a path. 
    # To be safe with bytes, we use the image_bytes directly or the PIL object if supported.
    # reportlab can handle Image objects since v3.x
    c.drawInlineImage(img, 0, 0, width=img_width, height=img_height)
    
    if not layout_config:
        layout_config = {}

    pct_x = float(layout_config.get('xPercent', 0.5))
    pct_y = float(layout_config.get('yPercent', 0.5))
    layout_width_pct = float(layout_config.get('widthPercent', 0.5))
    
    # Text Content
    text_content = student_name
    if layout_config.get('textTransform') == 'uppercase':
        text_content = text_content.upper()
        
    # Font
    is_bold = layout_config.get('fontWeight') == 'bold'
    is_italic = layout_config.get('fontStyle') == 'italic'
    font_name = "Helvetica"
    if is_bold and is_italic: font_name = "Helvetica-BoldOblique"
    elif is_bold: font_name = "Helvetica-Bold"
    elif is_italic: font_name = "Helvetica-Oblique"
        
    container_height = float(layout_config.get('containerHeight', 600))
    scale_factor = img_height / container_height
    font_size = float(layout_config.get('fontSize', 30)) * scale_factor
    c.setFont(font_name, font_size)
    
    # Color
    hex_color = layout_config.get('color', '#000000').lstrip('#')
    if len(hex_color) == 6:
        r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        c.setFillColorRGB(r/255, g/255, b/255)
    
    # Position
    box_x = pct_x * img_width
    box_y_top = pct_y * img_height
    pdf_y = img_height - box_y_top - font_size
    box_width = layout_width_pct * img_width
    
    align = layout_config.get('textAlign', 'left')
    if align == 'center':
        c.drawCentredString(box_x + (box_width / 2), pdf_y, text_content)
    elif align == 'right':
        c.drawRightString(box_x + box_width, pdf_y, text_content)
    else:
        c.drawString(box_x, pdf_y, text_content)
    
    c.save()
    output_stream.seek(0)
    return output_stream
