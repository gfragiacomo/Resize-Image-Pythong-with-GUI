#!/usr/bin/env python3
"""
JPEG Batch Resizer - Rebuilt GUI using ttk and grid layout for macOS compatibility
"""
import threading
import queue
import os
import traceback
import tkinter as tk
from tkinter import filedialog, messagebox, ttk, scrolledtext
from resizer.processing import ResizeOptions, resize_image
from resizer.walker import pair_paths


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("JPEG Batch Resizer")
        self.geometry("900x750")
        self.configure(bg='white')
        
        # State
        self.task_thread = None
        self.stop_flag = threading.Event()
        self.msg_queue = queue.Queue()
        
        self._build_ui()
        self.after(100, self._poll_queue)
    
    def _build_ui(self):
        """Build UI using grid layout and ttk widgets"""
        # Main container with padding
        main = ttk.Frame(self, padding="20")
        main.grid(row=0, column=0, sticky="nsew")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)
        
        row = 0
        
        # ===== INSTRUCTIONS =====
        inst_frame = ttk.LabelFrame(main, text="Instructions", padding="10")
        inst_frame.grid(row=row, column=0, columnspan=3, sticky="ew", pady=(0, 15))
        
        instructions = """• Input Folder: Root folder scanned recursively for JPG/JPEG/PNG images
• Output Folder: Resized images written here preserving subfolder structure  
• Long Side: Target size in pixels for the longer dimension (aspect ratio preserved)
• Quality: JPEG compression quality 1-100 (recommended: 85-95)
• Color Profile: Keep original, convert to sRGB, or convert to Adobe RGB
• Keep EXIF: Preserve image metadata when possible
• Skip Existing: Don't overwrite files that already exist in output folder"""
        
        inst_text = tk.Text(inst_frame, height=8, width=100, wrap="word", 
                           font=("Helvetica", 10), relief="flat", bg="#f9f9f9")
        inst_text.insert("1.0", instructions)
        inst_text.config(state="disabled")
        inst_text.pack(fill="both", expand=True)
        
        row += 1
        
        # ===== INPUT/OUTPUT =====
        ttk.Label(main, text="Input Folder:", font=("Helvetica", 11, "bold")).grid(
            row=row, column=0, sticky="e", padx=(0, 10), pady=8)
        self.input_var = tk.StringVar()
        ttk.Entry(main, textvariable=self.input_var, width=60, font=("Helvetica", 11)).grid(
            row=row, column=1, sticky="ew", pady=8)
        ttk.Button(main, text="Browse...", command=self._choose_input).grid(
            row=row, column=2, sticky="w", padx=(10, 0), pady=8)
        
        row += 1
        
        ttk.Label(main, text="Output Folder:", font=("Helvetica", 11, "bold")).grid(
            row=row, column=0, sticky="e", padx=(0, 10), pady=8)
        self.output_var = tk.StringVar()
        ttk.Entry(main, textvariable=self.output_var, width=60, font=("Helvetica", 11)).grid(
            row=row, column=1, sticky="ew", pady=8)
        ttk.Button(main, text="Browse...", command=self._choose_output).grid(
            row=row, column=2, sticky="w", padx=(10, 0), pady=8)
        
        row += 1
        
        ttk.Separator(main, orient="horizontal").grid(
            row=row, column=0, columnspan=3, sticky="ew", pady=15)
        
        row += 1
        
        # ===== RESIZE OPTIONS =====
        opts_frame = ttk.LabelFrame(main, text="Resize Options", padding="15")
        opts_frame.grid(row=row, column=0, columnspan=3, sticky="ew", pady=(0, 15))
        
        opts_row = 0
        
        # Long Side
        ttk.Label(opts_frame, text="Long Side (px):", font=("Helvetica", 11)).grid(
            row=opts_row, column=0, sticky="e", padx=(0, 10), pady=8)
        self.long_side_var = tk.IntVar(value=2048)
        long_entry = ttk.Entry(opts_frame, textvariable=self.long_side_var, width=12, font=("Helvetica", 11))
        long_entry.grid(row=opts_row, column=1, sticky="w", pady=8)
        
        # Preset dropdown
        ttk.Label(opts_frame, text="or choose preset:", font=("Helvetica", 10)).grid(
            row=opts_row, column=2, sticky="e", padx=(20, 5), pady=8)
        self.preset_var = tk.StringVar()
        preset_combo = ttk.Combobox(opts_frame, textvariable=self.preset_var, 
                                    values=["800", "1024", "1600", "2048", "3000", "4096"],
                                    width=10, state="readonly", font=("Helvetica", 11))
        preset_combo.grid(row=opts_row, column=3, sticky="w", pady=8)
        preset_combo.bind("<<ComboboxSelected>>", lambda e: self.long_side_var.set(int(self.preset_var.get())))
        
        opts_row += 1
        
        # Quality
        ttk.Label(opts_frame, text="JPEG Quality:", font=("Helvetica", 11)).grid(
            row=opts_row, column=0, sticky="e", padx=(0, 10), pady=8)
        self.quality_var = tk.IntVar(value=90)
        ttk.Entry(opts_frame, textvariable=self.quality_var, width=12, font=("Helvetica", 11)).grid(
            row=opts_row, column=1, sticky="w", pady=8)
        ttk.Label(opts_frame, text="(1-100, recommended: 85-95)", font=("Helvetica", 9)).grid(
            row=opts_row, column=2, columnspan=2, sticky="w", padx=(20, 0), pady=8)
        
        opts_row += 1
        
        # Color Profile
        ttk.Label(opts_frame, text="Color Profile:", font=("Helvetica", 11)).grid(
            row=opts_row, column=0, sticky="e", padx=(0, 10), pady=8)
        self.profile_var = tk.StringVar(value="original")
        profile_combo = ttk.Combobox(opts_frame, textvariable=self.profile_var,
                                     values=["original", "srgb", "adobe-rgb"],
                                     width=15, state="readonly", font=("Helvetica", 11))
        profile_combo.grid(row=opts_row, column=1, columnspan=2, sticky="w", pady=8)
        self.profile_var.trace_add("write", lambda *args: self._on_profile_change())
        
        opts_row += 1
        
        # Adobe ICC Path
        ttk.Label(opts_frame, text="Adobe ICC File:", font=("Helvetica", 11)).grid(
            row=opts_row, column=0, sticky="e", padx=(0, 10), pady=8)
        self.adobe_icc_var = tk.StringVar()
        self.icc_entry = ttk.Entry(opts_frame, textvariable=self.adobe_icc_var, 
                                   width=40, font=("Helvetica", 10), state="disabled")
        self.icc_entry.grid(row=opts_row, column=1, columnspan=2, sticky="ew", pady=8)
        self.icc_btn = ttk.Button(opts_frame, text="Browse...", command=self._choose_icc, state="disabled")
        self.icc_btn.grid(row=opts_row, column=3, sticky="w", padx=(10, 0), pady=8)
        
        opts_frame.columnconfigure(1, weight=1)
        
        row += 1
        
        # ===== CHECKBOXES =====
        check_frame = ttk.Frame(main)
        check_frame.grid(row=row, column=0, columnspan=3, sticky="w", pady=(0, 15))
        
        self.keep_meta_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(check_frame, text="Keep EXIF Metadata", variable=self.keep_meta_var).pack(side="left", padx=(0, 20))
        
        self.skip_existing_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(check_frame, text="Skip Existing Files", variable=self.skip_existing_var).pack(side="left")
        
        row += 1
        
        # ===== PROGRESS =====
        ttk.Label(main, text="Progress:", font=("Helvetica", 11, "bold")).grid(
            row=row, column=0, sticky="w", pady=(0, 5))
        row += 1
        
        self.progress = ttk.Progressbar(main, orient="horizontal", mode="determinate")
        self.progress.grid(row=row, column=0, columnspan=3, sticky="ew", pady=(0, 10))
        
        row += 1
        
        # ===== BUTTONS =====
        btn_frame = ttk.Frame(main)
        btn_frame.grid(row=row, column=0, columnspan=3, pady=(0, 15))
        
        self.start_btn = ttk.Button(btn_frame, text="▶ Start Processing", command=self.start)
        self.start_btn.pack(side="left", padx=5)
        
        self.stop_btn = ttk.Button(btn_frame, text="■ Stop", command=self.stop, state="disabled")
        self.stop_btn.pack(side="left", padx=5)
        
        row += 1
        
        # ===== LOG =====
        ttk.Label(main, text="Activity Log:", font=("Helvetica", 11, "bold")).grid(
            row=row, column=0, sticky="w", pady=(0, 5))
        row += 1
        
        self.log = scrolledtext.ScrolledText(main, height=15, width=100, 
                                             font=("Monaco", 9), state="disabled",
                                             wrap="word")
        self.log.grid(row=row, column=0, columnspan=3, sticky="nsew", pady=(0, 0))
        
        # Configure grid weights for resizing
        main.rowconfigure(row, weight=1)
        main.columnconfigure(1, weight=1)
    
    def _choose_input(self):
        d = filedialog.askdirectory(title="Select Input Folder")
        if d:
            self.input_var.set(d)
    
    def _choose_output(self):
        d = filedialog.askdirectory(title="Select Output Folder")
        if d:
            self.output_var.set(d)
    
    def _choose_icc(self):
        f = filedialog.askopenfilename(
            title="Select Adobe RGB ICC Profile",
            filetypes=[("ICC Profiles", "*.icc *.icm"), ("All files", "*.*")])
        if f:
            self.adobe_icc_var.set(f)
    
    def _on_profile_change(self):
        """Enable/disable ICC path based on profile selection"""
        prof = self.profile_var.get()
        enable = (prof == "adobe-rgb")
        state = "normal" if enable else "disabled"
        self.icc_entry.config(state=state)
        self.icc_btn.config(state=state)
    
    def log_message(self, msg: str):
        """Thread-safe logging to message queue"""
        self.msg_queue.put(msg)
    
    def _poll_queue(self):
        """Poll message queue and update log"""
        try:
            while True:
                msg = self.msg_queue.get_nowait()
                self.log.configure(state="normal")
                self.log.insert("end", msg + "\n")
                self.log.see("end")
                self.log.configure(state="disabled")
        except queue.Empty:
            pass
        self.after(150, self._poll_queue)
    
    def start(self):
        """Start processing in background thread"""
        if self.task_thread and self.task_thread.is_alive():
            messagebox.showwarning("Busy", "Processing is already running")
            return
        
        input_dir = self.input_var.get().strip()
        output_dir = self.output_var.get().strip()
        
        if not input_dir or not os.path.isdir(input_dir):
            messagebox.showerror("Error", "Please select a valid input directory")
            return
        
        if not output_dir:
            messagebox.showerror("Error", "Please select an output directory")
            return
        
        try:
            long_side = self.long_side_var.get()
            quality = self.quality_var.get()
            
            if long_side < 100 or long_side > 10000:
                messagebox.showerror("Error", "Long side must be between 100 and 10000 pixels")
                return
            
            if quality < 1 or quality > 100:
                messagebox.showerror("Error", "Quality must be between 1 and 100")
                return
            
        except tk.TclError:
            messagebox.showerror("Error", "Please enter valid numbers for size and quality")
            return
        
        profile = self.profile_var.get()
        adobe_icc = self.adobe_icc_var.get().strip() or None
        
        if profile == "adobe-rgb" and not adobe_icc:
            messagebox.showwarning("Warning", 
                "Adobe RGB profile selected but no ICC file specified.\n"
                "Conversion may not work as expected.")
        
        options = ResizeOptions(
            long_side=long_side,
            quality=quality,
            color_profile=profile,
            keep_metadata=self.keep_meta_var.get(),
            adobe_icc_path=adobe_icc
        )
        
        self.stop_flag.clear()
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        
        self.task_thread = threading.Thread(
            target=self._process,
            args=(input_dir, output_dir, options),
            daemon=True
        )
        self.task_thread.start()
    
    def stop(self):
        """Request stop"""
        self.stop_flag.set()
        self.log_message("⏸ Stop requested, finishing current image...")
        self.stop_btn.config(state="disabled")
    
    def _process(self, input_dir, output_dir, options: ResizeOptions):
        """Background processing thread"""
        try:
            files = list(pair_paths(input_dir, output_dir))
            total = len(files)
            self.log_message(f"📂 Found {total} image(s) to process\n")
            
            self.progress.configure(value=0, maximum=total if total else 1)
            
            processed = 0
            skipped = 0
            errors = 0
            
            for src, dst in files:
                if self.stop_flag.is_set():
                    self.log_message("\n⏹ Processing stopped by user")
                    break
                
                rel_path = os.path.relpath(src, input_dir)
                
                if self.skip_existing_var.get() and os.path.exists(dst):
                    self.log_message(f"⏭ Skip: {rel_path}")
                    skipped += 1
                    processed += 1
                    self.progress.configure(value=processed)
                    continue
                
                try:
                    resize_image(src, dst, options)
                    self.log_message(f"✓ OK: {rel_path}")
                except Exception as e:
                    self.log_message(f"✗ ERROR: {rel_path}\n  {str(e)}")
                    errors += 1
                    traceback.print_exc()
                
                processed += 1
                self.progress.configure(value=processed)
            
            # Summary
            self.log_message(f"\n{'='*60}")
            self.log_message(f"✓ Processing complete!")
            self.log_message(f"  Total: {total} | Processed: {processed - skipped} | Skipped: {skipped} | Errors: {errors}")
            self.log_message(f"{'='*60}\n")
            
        except Exception as e:
            self.log_message(f"\n✗ FATAL ERROR: {str(e)}")
            traceback.print_exc()
        
        finally:
            self.start_btn.config(state="normal")
            self.stop_btn.config(state="disabled")


def main():
    app = App()
    app.mainloop()


if __name__ == '__main__':
    main()
