import os
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from moviepy import *
from stock_agent import StockAgent

class VideoEditor:
    def __init__(self, output_dir="output", pexels_api_key=None):
        self.output_dir = output_dir
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
        self.stock_agent = StockAgent(api_key=pexels_api_key)

    def create_text_image(self, text, size=(1920, 1080), bg_color=(0, 0, 0), text_color=(255, 255, 255)):
        """Creates an image with centered text using PIL."""
        img = Image.new('RGB', size, color=bg_color)
        draw = ImageDraw.Draw(img)
        
        # Load default font
        # Try to load a better font if available, else default
        try:
            font = ImageFont.truetype("arial.ttf", size[1] // 10)
        except IOError:
            font = ImageFont.load_default()

        # Calculate text position (centering)
        # Pillow >= 10 uses textbbox
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        x = (size[0] - text_width) // 2
        y = (size[1] - text_height) // 2
        
        draw.text((x, y), text, font=font, fill=text_color)
        return np.array(img)

    def generate_slideshow(self, slides_data, background_audio=None, output_filename="generated_video.mp4", fps=24):
        """
        Generates a video from a list of slide data.
        slides_data: list of dicts {'text': str, 'duration': int, 'bg_color': tuple}
        """
        clips = []
        for slide in slides_data:
            text = slide.get('text', '')
            duration = slide.get('duration', 3)
            bg_color = slide.get('bg_color', (0, 0, 0))
            
            # Create image using PIL
            img_array = self.create_text_image(text, bg_color=bg_color)
            
            # Create MoviePy clip
            clip = ImageClip(img_array).with_duration(duration)
            
            # Add a simple fadein/fadeout effect
            clip = clip.with_effects([vfx.CrossFadeIn(0.5), vfx.CrossFadeOut(0.5)])
            
            clips.append(clip)

        # Concatenate all clips
        final_video = concatenate_videoclips(clips, method="compose")

        # Add Audio if provided
        if background_audio and os.path.exists(background_audio):
            audio = AudioFileClip(background_audio)
            # Loop audio if video is longer, or cut if audio is longer
            if audio.duration < final_video.duration:
                audio = afx.AudioLoop(audio, duration=final_video.duration)
            else:
                audio = audio.subclipped(0, final_video.duration)
            
            final_video = final_video.with_audio(audio)

        # Write output
        output_path = os.path.join(self.output_dir, output_filename)
        print(f"Writing video to {output_path}...")
        final_video.write_videofile(output_path, fps=fps, codec='libx264')
        return output_path

    def add_overlay(self, video_path, text, duration=None, start_time=0, position='center', fontsize=50, color=(255, 255, 255), bg_color=None):
        """
        Overlays text on an existing video.
        """
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Video not found: {video_path}")

        video = VideoFileClip(video_path)
        if duration:
            video = video.subclipped(0, duration)
        
        # Create PIL image for text (transparent background)
        img = Image.new('RGBA', video.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        try:
            font = ImageFont.truetype("arial.ttf", fontsize)
        except IOError:
            font = ImageFont.load_default()
            
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        # Calculate position
        W, H = video.size
        x, y = (W - text_width) // 2, (H - text_height) // 2
        
        if position == 'bottom':
            y = H - text_height - 50
        elif position == 'top':
            y = 50
            
        # Draw background if requested
        if bg_color:
             draw.rectangle([x-10, y-10, x+text_width+10, y+text_height+10], fill=bg_color)

        draw.text((x, y), text, font=font, fill=color)
        
        txt_clip = ImageClip(np.array(img)).with_duration(video.duration)
        
        # specific duration for text?
        # For now, let's say text is visible for the whole clip or we can fade it
        # Let's make it simple: overlay for full duration
        
        final = CompositeVideoClip([video, txt_clip])
        
        output_filename = f"overlay_{os.path.basename(video_path)}"
        output_path = os.path.join(self.output_dir, output_filename)
        
        print(f"Writing overlay video to {output_path}...")
        final.write_videofile(output_path, codec='libx264', preset='ultrafast')
        return output_path

    def generate_short(self, text_script, background_video=None, output_filename="short.mp4"):
        """
        Generates a vertical 9:16 short video.
        text_script: List of strings (one per scene/sentence)
        background_video: Path to background video (e.g., parkour, slime) or 'auto' for stock.
        """
        target_size = (1080, 1920)
        
        # 1. Prepare Background
        bg_clip = None
        
        if background_video == "auto":
             # Extract better keywords from the script
             # We want to skip generic words like "a", "video", "having"
             stop_words = {"a", "an", "the", "video", "having", "with", "is", "of", "and", "in", "on", "at", "to", "for", "with"}
             words = text_script[0].lower().replace(",", "").replace(".", "").split()
             keywords = [w for w in words if w not in stop_words]
             
             # Take top 3 descriptive words
             query = " ".join(keywords[:3]) if keywords else "background"
             print(f"🤖 Auto-Stock: Searching for keywords: '{query}'...")
             
             stock_path, stock_error = self.stock_agent.search_and_download(query)
             if stock_path:
                 background_video = stock_path
             else:
                 print(f"⚠️ Stock search failed: {stock_error}. Falling back to solid color.")
                 background_video = None

        if background_video and os.path.exists(background_video):
            bg_clip = VideoFileClip(background_video)
            # Resize to fill vertical screen (crop center)
            bg_clip = bg_clip.resized(height=1920)
            if bg_clip.size[0] < 1080:
                 bg_clip = bg_clip.resized(width=1080)
            bg_clip = bg_clip.cropped(x1=bg_clip.size[0]//2 - 540, y1=0, width=1080, height=1920)
        else:
            # Create a solid color background if no video provided
            bg_clip = ColorClip(size=target_size, color=(20, 20, 20), duration=5)

        # 2. Create Text Clips
        text_clips = []
        current_time = 0
        read_speed = 0.5 # seconds per word roughly
        
        for sentence in text_script:
            # Estimate duration based on word count
            word_count = len(sentence.split())
            duration = max(2.0, word_count * read_speed)
            
            # Create Text Image using PIL with wrapping
            img = Image.new('RGBA', target_size, (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            
            try:
                font = ImageFont.truetype("arial.ttf", 80)
            except IOError:
                font = ImageFont.load_default()
            
            # Simple word wrap
            lines = []
            words = sentence.split()
            current_line = []
            for word in words:
                current_line.append(word)
                # Check width
                bbox = draw.textbbox((0, 0), " ".join(current_line), font=font)
                if bbox[2] - bbox[0] > 900: # Padding
                    current_line.pop()
                    lines.append(" ".join(current_line))
                    current_line = [word]
            if current_line:
                lines.append(" ".join(current_line))
                
            # Draw lines centered
            total_height = len(lines) * 90 # approx height per line
            y_start = (1920 - total_height) // 2
            
            for i, line in enumerate(lines):
                bbox = draw.textbbox((0, 0), line, font=font)
                x = (1080 - (bbox[2] - bbox[0])) // 2
                
                # Draw black outline/shadow for readability
                shadow_offset = 4
                draw.text((x+shadow_offset, y_start + i*90 + shadow_offset), line, font=font, fill=(0,0,0))
                draw.text((x, y_start + i*90), line, font=font, fill=(255, 255, 255))
            
            txt_clip = ImageClip(np.array(img)).with_duration(duration).with_start(current_time)
            text_clips.append(txt_clip)
            current_time += duration

        # 3. Loop Background to match text duration
        total_duration = current_time
        if bg_clip.duration < total_duration:
            # Use with_effects for Loop in MoviePy 2.x
            bg_clip = bg_clip.with_effects([vfx.Loop(duration=total_duration)])
        else:
            bg_clip = bg_clip.subclipped(0, total_duration)

        # 4. Composite
        final_video = CompositeVideoClip([bg_clip, *text_clips])
        
        output_path = os.path.join(self.output_dir, output_filename)
        print(f"Writing short to {output_path}...")
        # Optimization: use ultrafast preset and lower fps for speed
        final_video.write_videofile(output_path, fps=24, codec='libx264', preset='ultrafast', threads=4)
        return output_path

    def animate_images(self, image_paths, audio_path=None, duration_per_image=3, transition_duration=1, output_filename="slideshow.mp4"):
        """
        Creates a slideshow from images with crossfade transitions and audio.
        """
        if not image_paths:
            raise ValueError("No images provided")
            
        clips = []
        for path in image_paths:
            if os.path.exists(path):
                # Resize to standard HD or maintain aspect ratio?
                # For simplicity, let's use HD 1920x1080 and black bars if needed, or just resize
                # MoviePy's ImageClip
                img_clip = ImageClip(path).with_duration(duration_per_image)
                # Resize to fit 1920x1080 (contain)
                img_clip = img_clip.resized(height=1080)
                if img_clip.size[0] > 1920:
                     img_clip = img_clip.resized(width=1920)
                
                # Center on black background
                bg = ColorClip(size=(1920, 1080), color=(0,0,0), duration=duration_per_image)
                img_clip = CompositeVideoClip([bg, img_clip.with_position("center")])
                
                clips.append(img_clip)
        
        if not clips:
             raise ValueError("No valid images found")

        # Concatenate with transitions
        # concatenate_videoclips with padding for crossfade
        # Simplest way: composite nicely?
        # MoviePy 2.0+ uses a different transition mechanism logic usually, 
        # but let's stick to simple concatenation for robustness first, or manual crossfade
        
        # We can use 'compose' method with padding
        final_video = concatenate_videoclips(clips, method="compose", padding=-transition_duration)
        
        # Add Audio
        if audio_path and os.path.exists(audio_path):
            audio = AudioFileClip(audio_path)
            if audio.duration < final_video.duration:
                audio = afx.AudioLoop(audio, duration=final_video.duration)
            else:
                audio = audio.subclipped(0, final_video.duration)
            final_video = final_video.with_audio(audio)
            
        output_path = os.path.join(self.output_dir, output_filename)
        print(f"Writing slideshow to {output_path}...")
        final_video.write_videofile(output_path, fps=24, codec='libx264', preset='ultrafast')
        return output_path

if __name__ == "__main__":
    # Simple test
    editor = VideoEditor()
    slides = [
        {'text': 'Welcome to AntiGravity', 'duration': 2, 'bg_color': (20, 20, 40)},
        {'text': 'AI Video Generation', 'duration': 2, 'bg_color': (100, 50, 50)},
        {'text': 'Created with MoviePy', 'duration': 2, 'bg_color': (50, 100, 50)},
    ]
    editor.generate_slideshow(slides)
