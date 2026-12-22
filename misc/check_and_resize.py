from PIL import Image
import os
import glob

def find_and_resize_screenshots():
    """Find screenshot files and resize them to fit 1000x750 to 4000x4000 requirements"""
    
    # Common screenshot file patterns
    screenshot_patterns = [
        "screenshot*",
        "Screenshot*", 
        "Screen Shot*",
        "Capture*",
        "*.png",
        "*.jpg",
        "*.jpeg",
        "*.bmp"
    ]
    
    found_images = []
    
    # Look for image files in current directory
    for pattern in screenshot_patterns:
        found_images.extend(glob.glob(pattern))
    
    # Remove duplicates
    found_images = list(set(found_images))
    
    if not found_images:
        print("No image files found in current directory.")
        print("Please make sure your screenshot is in the same folder as this script.")
        return
    
    print(f"Found {len(found_images)} image file(s):")
    for i, img in enumerate(found_images, 1):
        print(f"{i}. {img}")
    
    # Check each image
    for img_path in found_images:
        try:
            with Image.open(img_path) as img:
                width, height = img.size
                print(f"\n📏 {img_path}: {width}x{height}")
                
                # Check if it fits requirements
                if 1000 <= width <= 4000 and 750 <= height <= 4000:
                    print(f"✅ {img_path} already fits the requirements!")
                    continue
                
                # Calculate new dimensions
                target_width = max(1000, min(width, 4000))
                target_height = max(750, min(height, 4000))
                
                # Maintain aspect ratio while fitting requirements
                if width > 4000 or height > 4000:
                    scale = min(4000/width, 4000/height)
                    target_width = int(width * scale)
                    target_height = int(height * scale)
                
                if width < 1000 or height < 750:
                    scale = max(1000/width, 750/height)
                    target_width = int(width * scale)
                    target_height = int(height * scale)
                
                # Create output filename
                name, ext = os.path.splitext(img_path)
                output_path = f"{name}_resized{ext}"
                
                # Resize and save
                resized_img = img.resize((target_width, target_height), Image.Resampling.LANCZOS)
                resized_img.save(output_path, quality=95)
                
                print(f"🔄 Resized to: {target_width}x{target_height}")
                print(f"💾 Saved as: {output_path}")
                
        except Exception as e:
            print(f"❌ Error processing {img_path}: {e}")

if __name__ == "__main__":
    try:
        import PIL
    except ImportError:
        print("Installing Pillow...")
        import subprocess
        import sys
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'Pillow'])
        from PIL import Image
    
    find_and_resize_screenshots()
