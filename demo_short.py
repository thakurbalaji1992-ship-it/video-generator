from video_agent import VideoEditor
import os

def run_short_demo():
    editor = VideoEditor(output_dir="output")
    
    # Text script for the short
    script = [
        "Did you know?",
        "Octopuses have three hearts.",
        "Two pump blood to the gills,",
        "and one pumps it to the rest of the body.",
        "Nature is amazing!"
    ]
    
    # Use the reference video as background if it exists
    bg_video = "Video Generater/assets/reference.mp4"
    if not os.path.exists(bg_video):
        print("Reference video not found, using solid color.")
        bg_video = None
    else:
        print(f"Using background: {bg_video}")

    print("Generating Short...")
    editor.generate_short(script, background_video=bg_video, output_filename="demo_short.mp4")
    
    print("✅ Short generated successfully!")

if __name__ == "__main__":
    run_short_demo()
