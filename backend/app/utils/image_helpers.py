from PIL import Image
import io

def validate_image(file_content: bytes) -> bool:
    """Validate that the bytes are a valid image."""
    try:
        image = Image.open(io.BytesIO(file_content))
        image.verify()
        return True
    except Exception:
        return False
