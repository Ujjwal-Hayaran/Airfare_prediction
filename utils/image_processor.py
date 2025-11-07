from PIL import Image
import os
from typing import Optional, Tuple
import io

class ImageProcessor:
    """Utility for processing uploaded images"""
    
    def __init__(self, upload_dir: str = "data/uploads"):
        self.upload_dir = upload_dir
        os.makedirs(upload_dir, exist_ok=True)
    
    def save_uploaded_image(
        self,
        image_file,
        user_id: int,
        prefix: str = "conversation"
    ) -> str:
        """
        Save an uploaded image file
        
        Args:
            image_file: Uploaded file object
            user_id: User ID for organizing files
            prefix: Prefix for filename
        
        Returns:
            Path to saved image
        """
        
        # Create user directory
        user_dir = os.path.join(self.upload_dir, str(user_id))
        os.makedirs(user_dir, exist_ok=True)
        
        # Generate filename
        timestamp = int(os.times().elapsed * 1000)
        filename = f"{prefix}_{timestamp}.png"
        filepath = os.path.join(user_dir, filename)
        
        # Save image
        if hasattr(image_file, 'read'):
            # File-like object
            image_data = image_file.read()
            with open(filepath, 'wb') as f:
                f.write(image_data)
        else:
            # PIL Image or path
            if isinstance(image_file, str):
                image = Image.open(image_file)
            else:
                image = image_file
            image.save(filepath)
        
        return filepath
    
    def resize_image(
        self,
        image_path: str,
        max_width: int = 1200,
        max_height: int = 1200
    ) -> str:
        """
        Resize image to maximum dimensions while maintaining aspect ratio
        
        Args:
            image_path: Path to image
            max_width: Maximum width
            max_height: Maximum height
        
        Returns:
            Path to resized image
        """
        
        image = Image.open(image_path)
        
        # Calculate new dimensions
        width, height = image.size
        aspect_ratio = width / height
        
        if width > max_width or height > max_height:
            if aspect_ratio > 1:
                # Landscape
                new_width = max_width
                new_height = int(max_width / aspect_ratio)
            else:
                # Portrait
                new_height = max_height
                new_width = int(max_height * aspect_ratio)
            
            image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            image.save(image_path)
        
        return image_path
    
    def analyze_image_quality(self, image_path: str) -> dict:
        """
        Analyze image quality metrics
        
        Returns:
            Dictionary with quality metrics
        """
        
        try:
            image = Image.open(image_path)
            width, height = image.size
            
            # Basic quality checks
            is_high_res = width >= 800 and height >= 800
            aspect_ratio = width / height
            is_good_aspect = 0.5 <= aspect_ratio <= 2.0
            
            # Check if image is too dark or too bright
            grayscale = image.convert('L')
            pixels = list(grayscale.getdata())
            avg_brightness = sum(pixels) / len(pixels)
            
            is_good_brightness = 50 <= avg_brightness <= 200
            
            quality_score = 0
            if is_high_res:
                quality_score += 40
            if is_good_aspect:
                quality_score += 30
            if is_good_brightness:
                quality_score += 30
            
            return {
                "width": width,
                "height": height,
                "aspect_ratio": round(aspect_ratio, 2),
                "is_high_res": is_high_res,
                "is_good_aspect": is_good_aspect,
                "avg_brightness": round(avg_brightness, 2),
                "is_good_brightness": is_good_brightness,
                "quality_score": quality_score,
                "format": image.format
            }
        
        except Exception as e:
            print(f"Error analyzing image: {e}")
            return {
                "error": str(e),
                "quality_score": 0
            }
    
    def extract_text_from_image(self, image_path: str) -> Optional[str]:
        """
        Extract text from image using OCR
        
        Args:
            image_path: Path to image
        
        Returns:
            Extracted text or None
        """
        
        try:
            import pytesseract
            image = Image.open(image_path)
            text = pytesseract.image_to_string(image)
            return text.strip()
        except ImportError:
            print("pytesseract not available - OCR disabled")
            return None
        except Exception as e:
            print(f"Error extracting text: {e}")
            return None
    
    def create_thumbnail(
        self,
        image_path: str,
        size: Tuple[int, int] = (300, 300)
    ) -> str:
        """
        Create a thumbnail of the image
        
        Args:
            image_path: Path to original image
            size: Thumbnail size (width, height)
        
        Returns:
            Path to thumbnail
        """
        
        image = Image.open(image_path)
        image.thumbnail(size, Image.Resampling.LANCZOS)
        
        # Save thumbnail with _thumb suffix
        base, ext = os.path.splitext(image_path)
        thumb_path = f"{base}_thumb{ext}"
        image.save(thumb_path)
        
        return thumb_path

# Create singleton instance
image_processor = ImageProcessor()
