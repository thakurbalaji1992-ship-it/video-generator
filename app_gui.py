import gradio as gr
from video_agent import VideoEditor
import os

editor = VideoEditor(output_dir="output")

def generate_short_gui(text_script, bg_video, bg_type, api_key):
    """Handler for Tab 1: Shorts"""
    if bg_type == "Auto-Stock (Pexels)" and not api_key:
        return None, "❌ Error: You MUST provide a Pexels API Key for Auto-Stock mode."

    # Update API Key if provided
    if api_key:
        editor.stock_agent.api_key = api_key
        
    script_lines = [line.strip() for line in text_script.split('\n') if line.strip()]
    if not script_lines:
        return None, "❌ Error: Please enter a script."
    
    bg_path = None
    status_msg = f"Generating video with {bg_type}..."
    
    if bg_type == "Custom Video" and bg_video is not None:
        bg_path = bg_video
    elif bg_type == "Reference Video":
        bg_path = "Video Generater/assets/reference.mp4"
    elif bg_type == "Auto-Stock (Pexels)":
        bg_path = "auto"
    elif bg_type == "Solid Color":
        status_msg = "ℹ️ Note: 'Solid Color' selected. Result will have a dark background only. Switch to 'Auto-Stock' for scenery!"
    
    try:
        output = editor.generate_short(script_lines, background_video=bg_path)
        return output, f"✅ Done! {status_msg}"
    except Exception as e:
        return None, f"❌ Error: {str(e)}"

def animate_images_gui(files, audio, duration, transition):
    """Handler for Tab 2: Slideshow"""
    if not files:
        return None, "Please upload images."
    
    image_paths = [f.name for f in files]
    audio_path = audio if audio else None
    
    try:
        output = editor.animate_images(
            image_paths, 
            audio_path=audio_path, 
            duration_per_image=duration, 
            transition_duration=transition
        )
        return output, "✅ Slideshow Created!"
    except Exception as e:
        return None, f"Error: {str(e)}"

def overlay_gui(video, text, position):
    """Handler for Tab 3: Overlay"""
    if not video:
        return None, "Please upload a video."
        
    try:
        output = editor.add_overlay(video, text, position=position.lower(), fontsize=60)
        return output, "✅ Overlay Added!"
    except Exception as e:
        return None, f"Error: {str(e)}"

# --- Layout ---
with gr.Blocks(title="TubeConvert Studio", theme=gr.themes.Soft()) as app:
    gr.Markdown("# 🎬 TubeConvert AI Studio")
    
    with gr.Tab("📱 Shorts Generator"):
        gr.Markdown("Create viral 9:16 shorts from text.")
        with gr.Row():
            with gr.Column():
                txt_key = gr.Textbox(label="Pexels API Key (Required for Auto-Stock)", placeholder="Paste your key here", type="password")
                txt_script = gr.Textbox(label="Script (One sentence per line)", lines=5, placeholder="Did you know?\nOctopuses have 3 hearts.\nNature is wild!")
                radio_bg = gr.Radio(["Solid Color", "Reference Video", "Custom Video", "Auto-Stock (Pexels)"], label="Background", value="Solid Color")
                vid_bg_upload = gr.Video(label="Upload Background (Optional)")
                btn_short = gr.Button("Generate Short", variant="primary")
            with gr.Column():
                out_short = gr.Video(label="Output Video")
                lbl_status = gr.Label()
        
        btn_short.click(generate_short_gui, inputs=[txt_script, vid_bg_upload, radio_bg, txt_key], outputs=[out_short, lbl_status])

    with gr.Tab("🖼️ Image Animator"):
        gr.Markdown("Turn photo collections into smooth videos.")
        with gr.Row():
            with gr.Column():
                files_img = gr.File(file_count="multiple", file_types=["image"], label="Upload Images")
                aud_upload = gr.Audio(type="filepath", label="Background Music (Optional)")
                sld_duration = gr.Slider(1, 10, value=3, label="Duration per Image (s)")
                sld_transition = gr.Slider(0, 2, value=1, label="Crossfade Duration (s)")
                btn_anim = gr.Button("Create Slideshow", variant="primary")
            with gr.Column():
                out_anim = gr.Video(label="Slideshow")
                lbl_anim_status = gr.Label()
                
        btn_anim.click(animate_images_gui, inputs=[files_img, aud_upload, sld_duration, sld_transition], outputs=[out_anim, lbl_anim_status])

    with gr.Tab("✏️ Video Overlay"):
        gr.Markdown("Add text to existing videos.")
        with gr.Row():
            with gr.Column():
                vid_base = gr.Video(label="Base Video")
                txt_overlay = gr.Textbox(label="Text to Overlay")
                rad_pos = gr.Radio(["Center", "Top", "Bottom"], label="Position", value="Bottom")
                btn_over = gr.Button("Apply Overlay", variant="primary")
            with gr.Column():
                out_over = gr.Video(label="Result")
                lbl_over_status = gr.Label()
                
        btn_over.click(overlay_gui, inputs=[vid_base, txt_overlay, rad_pos], outputs=[out_over, lbl_over_status])

if __name__ == "__main__":
    # Removed specific port to allow auto-selection if 7860 is busy
    app.launch(server_name="127.0.0.1", share=True)
