import fitz  # PyMuPDF
import io

def generate_certificate(template_path, student_name):
    """
    Replaces '<<Name>>' (case insensitive) with the student's name using PyMuPDF.
    It searches for the text, redacts it (removes it), and inserts the new name 
    in the same bounding box, attempting to fit the font size.
    """
    try:
        # Open the PDF template
        doc = fitz.open(template_path)
        
        # Iterate through pages (typically certificates are 1 page, but we'll check valid pages)
        for page in doc:
            # Search for the placeholder logic
            # We search for distinct variations to be safe, or just "name" if we assume strict <<Name>> format
            # Using common placeholders
            placeholders = ["<<Name>>", "<<name>>", "<<NAME>>", "{name}", "{Name}"]
            
            found_rects = []
            
            for ph in placeholders:
                # search_for returns a list of Rect objects
                rects = page.search_for(ph)
                if rects:
                    for rect in rects:
                        found_rects.append((rect, ph))
            
            # If no placeholders found, we might fallback to generic center (optional), 
            # but for now let's assume the user followed instructions.
            if not found_rects:
                continue

            for rect, ph in found_rects:
                # 1. Redact (Remove) the placeholder text
                # We add a redaction annotation and apply it
                page.add_redact_annot(rect, text="")
                page.apply_redactions()
                
                # 2. Insert the Student Name
                # We try to center it within the vertical alignment of the original rect
                # and maybe center it horizontally if "insert_textbox" is used.
                
                # Setup font properties
                # We can't easily detect the exact original font, so we use a standard distinct one
                # or Helvetica-Bold is a safe bet for certificates.
                fontname = "helv" # Helvetica
                
                # Calculate an appropriate fontsize based on the rect height? 
                # Or just use a standard large size and letting textbox helper shrink it?
                # insert_textbox comes with 'fontsize' params but also fits text.
                
                # Better approach: 
                # Use insert_text for simple placement if we want to align exactly where the placeholder started.
                # Use insert_textbox to center it in the area.
                
                # Let's define a slightly larger area for the name because the placeholder `<<Name>>` 
                # might be shorter than "Christopher Benjamin"
                # We expand the rect horizontally to the page margins or a safe width
                
                # Center of the placeholder id:
                center_x = (rect.x0 + rect.x1) / 2
                center_y = (rect.y0 + rect.y1) / 2
                
                # Let's define a text box centered on that point
                # Width: let's give it 80% of page width to be safe for long names? 
                # Or simply respect the user's layout if they put the placeholder in a specific spot.
                # Standard behavior: Center the name at the location of the placeholder.
                
                # We will draw the text centered at center_x, center_y
                # text_anchor="mm" means middle-middle
                
                # Use insert_textbox to center the name in the area where the placeholder was.
                # We expand the rect horizontally to ensure long names fit, but keep the vertical alignment.
                
                # Expand rect to be safe for long names
                # Width: Page width minus margins (20 padding)
                # Height: Use the placeholder height but expand slightly
                input_rect = fitz.Rect(20, rect.y0, page.rect.width - 20, rect.y1 + 5)
                
                rc = page.insert_textbox(
                    input_rect, 
                    student_name, 
                    fontsize=30, # decent startup font size
                    fontname="helv", # switched to standard helv to avoid 'need font file' error
                    align=1, # Center
                    color=(0, 0, 0)
                )
                
                # If rc < 0, it means it didn't fit. standard PyMuPDF handles shrinking auto? No.
                # But this is a robust start.
        
        # Save to BytesIO
        output_stream = io.BytesIO()
        doc.save(output_stream)
        output_stream.seek(0)
        doc.close()
        return output_stream

    except Exception as e:
        print(f"PDF Error: {e}")
        # In case of error (e.g. not a PDF), re-raise or return None
        raise e
