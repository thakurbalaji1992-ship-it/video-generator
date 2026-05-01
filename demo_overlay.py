from video_agent import VideoEditor
import os

def run_overlay_demo():
    editor = VideoEditor(output_dir="output")
    
    # 1. Create a quick base video (1 slide, 2 seconds)
    print("Generating base video...")
    base_slides = [{'text': 'Base Video', 'duration': 2, 'bg_color': (0, 100, 200)}]
    base_video = editor.generate_slideshow(base_slides, output_filename="base_video.mp4")
    
    # 2. Add Overlay
    print("Adding overlay...")
    editor.add_overlay(
        base_video, 
        text="OVERLAY TEST", 
        position="bottom", 
        fontsize=80, 
        color=(255, 255, 0), 
        bg_color=(0, 0, 0)
    )
    
    print("✅ Overlay test complete!")

if __name__ == "__main__":
    run_overlay_demo()
