import pandas as pd
import io

def validate_excel_bytes(file_bytes):
    """
    Validates Excel data from bytes.
    Returns (bool, message)
    """
    try:
        df = pd.read_excel(io.BytesIO(file_bytes))
        df.columns = [str(c).strip().lower() for c in df.columns]
        
        required_columns = {'register number', 'name'}
        missing_cols = [col for col in required_columns if col not in df.columns]
        
        if missing_cols:
            return False, f"Missing required columns: {', '.join(missing_cols)}"
            
        return True, f"Loaded {len(df)} participants."
    except Exception as e:
        return False, f"Error processing file: {str(e)}"

def find_student_bytes(file_bytes, reg_no):
    """
    Searches for a student by Register Number from Excel bytes.
    Returns (bool, actual_name)
    """
    try:
        df = pd.read_excel(io.BytesIO(file_bytes))
        df.columns = [str(c).strip().lower() for c in df.columns]
        
        reg_no_str = str(reg_no).strip()
        reg_col = 'register number'
        name_col = 'name'
        
        if reg_col not in df.columns or name_col not in df.columns:
             return False, None

        df[reg_col] = df[reg_col].astype(str).str.strip()
        match = df[df[reg_col] == reg_no_str]
        
        if not match.empty:
            record = match.iloc[0]
            record_name = str(record[name_col]).strip()
            return True, record_name
            
        return False, None
    except Exception as e:
        print(f"Search Error: {e}")
        return False, None
