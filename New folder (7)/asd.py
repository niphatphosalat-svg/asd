import customtkinter as ctk
from tkinter import filedialog, messagebox
import yt_dlp
import threading
import os

class YouTubeConverter(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("YouTube Converter")
        self.geometry("700x600")
        self.resizable(False, False)
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        self.download_path = os.path.join(os.path.expanduser("~"), "Downloads")
        self.is_downloading = False
        
        # Set FFmpeg path
        self.ffmpeg_path = r"C:\ffmpeg\bin"
        if self.ffmpeg_path not in os.environ.get("PATH", ""):
            os.environ["PATH"] = self.ffmpeg_path + os.pathsep + os.environ.get("PATH", "")
        
        self.create_widgets()
        
    def create_widgets(self):
        # Main Container
        main_container = ctk.CTkFrame(self, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header
        title_label = ctk.CTkLabel(main_container, text="YouTube Converter",
            font=ctk.CTkFont(size=24, weight="bold"))
        title_label.pack(pady=(0, 20))
        
        # URL Input
        url_label = ctk.CTkLabel(main_container, text="Video URL:", anchor="w")
        url_label.pack(fill="x", padx=10, pady=(0, 5))
        
        self.url_entry = ctk.CTkEntry(main_container, placeholder_text="Paste YouTube URL here...", height=40)
        self.url_entry.pack(fill="x", padx=10, pady=(0, 15))
        
        # Format Selection
        format_label = ctk.CTkLabel(main_container, text="Format:", anchor="w")
        format_label.pack(fill="x", padx=10, pady=(0, 5))
        
        self.format_var = ctk.StringVar(value="mp4")
        
        format_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        format_frame.pack(fill="x", padx=10, pady=(0, 15))
        
        mp4_btn = ctk.CTkRadioButton(format_frame, text="Video (MP4)", variable=self.format_var,
            value="mp4", command=self.on_format_change)
        mp4_btn.pack(side="left", padx=(0, 20))
        
        mp3_btn = ctk.CTkRadioButton(format_frame, text="Audio (MP3)", variable=self.format_var,
            value="mp3", command=self.on_format_change)
        mp3_btn.pack(side="left")
        
        # Quality Settings
        quality_label = ctk.CTkLabel(main_container, text="Quality:", anchor="w")
        quality_label.pack(fill="x", padx=10, pady=(0, 5))
        
        # Video Quality
        self.video_quality_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        self.video_quality_frame.pack(fill="x", padx=10, pady=(0, 15))
        
        self.quality_menu = ctk.CTkOptionMenu(self.video_quality_frame, 
            values=["Best Quality", "1080p", "720p", "480p", "360p"], height=35)
        self.quality_menu.set("Best Quality")
        self.quality_menu.pack(fill="x")
        
        # Audio Quality
        self.audio_quality_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        
        self.audio_quality_menu = ctk.CTkOptionMenu(self.audio_quality_frame,
            values=["320 kbps", "256 kbps", "192 kbps", "128 kbps"], height=35)
        self.audio_quality_menu.set("192 kbps")
        self.audio_quality_menu.pack(fill="x")
        
        # Save Location
        path_label = ctk.CTkLabel(main_container, text="Save Location:", anchor="w")
        path_label.pack(fill="x", padx=10, pady=(0, 5))
        
        path_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        path_frame.pack(fill="x", padx=10, pady=(0, 15))
        
        path_button = ctk.CTkButton(path_frame, text="Choose Folder", command=self.select_path, height=35, width=120)
        path_button.pack(side="left", padx=(0, 10))
        
        self.path_label = ctk.CTkLabel(path_frame, text=self.download_path, anchor="w")
        self.path_label.pack(side="left", fill="x", expand=True)
        
        # Progress
        self.status_label = ctk.CTkLabel(main_container, text="Ready")
        self.status_label.pack(pady=(10, 5))
        
        self.progress_bar = ctk.CTkProgressBar(main_container, height=20)
        self.progress_bar.pack(fill="x", padx=10, pady=(0, 5))
        self.progress_bar.set(0)
        
        self.percent_label = ctk.CTkLabel(main_container, text="0%")
        self.percent_label.pack(pady=(0, 15))
        
        # Download Button
        self.download_button = ctk.CTkButton(main_container, text="Start Download",
            command=self.start_download, height=50, font=ctk.CTkFont(size=16))
        self.download_button.pack(fill="x", padx=10)
        
    def on_format_change(self):
        if self.format_var.get() == "mp3":
            self.video_quality_frame.pack_forget()
            self.audio_quality_frame.pack(fill="x", padx=10, pady=(0, 15))
        else:
            self.audio_quality_frame.pack_forget()
            self.video_quality_frame.pack(fill="x", padx=10, pady=(0, 15))
        
    def select_path(self):
        path = filedialog.askdirectory()
        if path:
            self.download_path = path
            self.path_label.configure(text=self.download_path)
            
    def progress_hook(self, d):
        if d['status'] == 'downloading':
            try:
                total = d.get('total_bytes') or d.get('total_bytes_estimate', 0)
                downloaded = d.get('downloaded_bytes', 0)
                if total > 0:
                    percent = downloaded / total
                    self.progress_bar.set(percent)
                    self.percent_label.configure(text=f"{int(percent * 100)}%")
                    self.status_label.configure(text="Downloading...")
            except:
                pass
        elif d['status'] == 'finished':
            self.status_label.configure(text="Processing...")
            self.progress_bar.set(1)
            self.percent_label.configure(text="100%")
            
    def get_quality_format(self):
        quality = self.quality_menu.get()
        if "Best" in quality:
            return 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best'
        elif "1080p" in quality:
            return 'bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080][ext=mp4]/best'
        elif "720p" in quality:
            return 'bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720][ext=mp4]/best'
        elif "480p" in quality:
            return 'bestvideo[height<=480][ext=mp4]+bestaudio[ext=m4a]/best[height<=480][ext=mp4]/best'
        elif "360p" in quality:
            return 'bestvideo[height<=360][ext=mp4]+bestaudio[ext=m4a]/best[height<=360][ext=mp4]/best'
        return 'best'
    
    def get_audio_quality(self):
        quality = self.audio_quality_menu.get()
        return quality.split()[0]  # Extract number like "320"
            
    def download_video(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showerror("Error", "Please enter a YouTube URL")
            self.download_button.configure(state="normal")
            return
        
        try:
            format_type = self.format_var.get()
            if format_type == "mp4":
                video_format = self.get_quality_format()
                ydl_opts = {
                    "format": video_format, 
                    "outtmpl": os.path.join(self.download_path, "%(title)s.%(ext)s"),
                    "progress_hooks": [self.progress_hook], 
                    "merge_output_format": "mp4"
                }
            else:
                audio_quality = self.get_audio_quality()
                ydl_opts = {
                    "format": "bestaudio/best", 
                    "outtmpl": os.path.join(self.download_path, "%(title)s.%(ext)s"),
                    "postprocessors": [{
                        "key": "FFmpegExtractAudio", 
                        "preferredcodec": "mp3", 
                        "preferredquality": audio_quality
                    }],
                    "progress_hooks": [self.progress_hook],
                    "ffmpeg_location": r"C:\ffmpeg\bin"
                }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                self.status_label.configure(text="Fetching video info...")
                info = ydl.extract_info(url, download=False)
                title = info.get("title", "Unknown")
                
                self.status_label.configure(text=f"Downloading: {title[:30]}...")
                ydl.download([url])
            
            self.progress_bar.set(1)
            self.percent_label.configure(text="100%")
            self.status_label.configure(text="Download Complete!")
            
            messagebox.showinfo("Success", f"Download completed!\n\nSaved to: {self.download_path}")
        except Exception as e:
            self.progress_bar.set(0)
            self.percent_label.configure(text="0%")
            self.status_label.configure(text="Error")
            messagebox.showerror("Error", f"An error occurred:\n{str(e)}")
        finally:
            self.download_button.configure(state="normal")
            self.is_downloading = False
            
    def start_download(self):
        if self.is_downloading:
            messagebox.showwarning("Downloading", "Please wait for the current download to finish")
            return
        self.download_button.configure(state="disabled")
        self.progress_bar.set(0)
        self.percent_label.configure(text="0%")
        self.is_downloading = True
        thread = threading.Thread(target=self.download_video, daemon=True)
        thread.start()

if __name__ == "__main__":
    app = YouTubeConverter()
    app.mainloop()