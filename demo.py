from video_agent import VideoEditor
import random

def run_demo():
    print("Initializing Video Agent...")
    editor = VideoEditor(output_dir="output")

    # Define a storyboard
    storyboard = [
        {'text': 'HELLO WORLD', 'duration': 2, 'bg_color': (46, 204, 113)},
        {'text': 'This is an AI Video', 'duration': 3, 'bg_color': (52, 152, 219)},
        {'text': 'Generated automatically', 'duration': 2, 'bg_color': (155, 89, 182)},
        {'text': 'Without complex software', 'duration': 2, 'bg_color': (52, 73, 94)},
        {'text': 'Enjoy!', 'duration': 3, 'bg_color': (231, 76, 60)},
    ]

    print(f"Generating video with {len(storyboard)} slides...")
    output = editor.generate_slideshow(storyboard, output_filename="demo_video.mp4")
    
    print(f"✅ Video generated successfully: {output}")
    print("Instructions to view: Go to 'd:\\AntiGra\\Video Generater\\output\\demo_video.mp4'")

if __name__ == "__main__":
    run_demo()
