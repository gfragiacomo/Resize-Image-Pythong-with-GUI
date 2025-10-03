#!/usr/bin/env python3
"""
JPEG Batch Resizer - PyQt5 GUI (works perfectly on macOS!)
"""
import sys
import os
import threading
from pathlib import Path
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QLineEdit, QPushButton, 
                             QComboBox, QCheckBox, QProgressBar, QTextEdit,
                             QFileDialog, QGroupBox, QSpinBox, QMessageBox)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont

from resizer.processing import ResizeOptions, resize_image
from resizer.walker import pair_paths


class ProcessingThread(QThread):
    """Background thread for image processing"""
    progress_update = pyqtSignal(int, int)  # current, total
    log_message = pyqtSignal(str)
    finished = pyqtSignal(int, int, int)  # processed, skipped, errors
    
    def __init__(self, input_dir, output_dir, options, skip_existing):
        super().__init__()
        self.input_dir = input_dir
        self.output_dir = output_dir
        self.options = options
        self.skip_existing = skip_existing
        self.should_stop = False
    
    def stop(self):
        self.should_stop = True
    
    def run(self):
        try:
            files = list(pair_paths(self.input_dir, self.output_dir))
            total = len(files)
            self.log_message.emit(f"📂 Found {total} image(s) to process\n")
            
            processed = 0
            skipped = 0
            errors = 0
            
            for src, dst in files:
                if self.should_stop:
                    self.log_message.emit("\n⏹ Processing stopped by user\n")
                    break
                
                rel_path = os.path.relpath(src, self.input_dir)
                
                if self.skip_existing and os.path.exists(dst):
                    self.log_message.emit(f"⏭ Skip: {rel_path}")
                    skipped += 1
                else:
                    try:
                        resize_image(src, dst, self.options)
                        self.log_message.emit(f"✓ OK: {rel_path}")
                    except Exception as e:
                        self.log_message.emit(f"✗ ERROR: {rel_path}\n  {str(e)}")
                        errors += 1
                
                processed += 1
                self.progress_update.emit(processed, total)
            
            self.finished.emit(processed - skipped, skipped, errors)
            
        except Exception as e:
            self.log_message.emit(f"\n✗ FATAL ERROR: {str(e)}\n")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.processing_thread = None
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle("JPEG Batch Resizer")
        self.setGeometry(100, 100, 900, 750)
        
        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # ===== INSTRUCTIONS =====
        inst_group = QGroupBox("📖 Instructions")
        inst_layout = QVBoxLayout()
        
        instructions = QTextEdit()
        instructions.setReadOnly(True)
        instructions.setMaximumHeight(140)
        instructions.setStyleSheet("background-color: #fffef0; border: 1px solid #ccc;")
        instructions.setPlainText(
            "• Input Folder: Root folder scanned recursively for JPG/JPEG/PNG images\n"
            "• Output Folder: Resized images written here preserving subfolder structure\n"
            "• Long Side: Target size in pixels for the longer dimension (aspect ratio preserved)\n"
            "• Quality: JPEG compression quality 1-100 (recommended: 85-95)\n"
            "• Color Profile: Keep original, convert to sRGB, or convert to Adobe RGB\n"
            "• Keep EXIF: Preserve image metadata when possible\n"
            "• Skip Existing: Don't overwrite files that already exist in output folder"
        )
        inst_layout.addWidget(instructions)
        inst_group.setLayout(inst_layout)
        layout.addWidget(inst_group)
        
        # ===== FOLDERS =====
        folder_group = QGroupBox("📁 Input/Output Folders")
        folder_layout = QVBoxLayout()
        
        # Input
        input_row = QHBoxLayout()
        input_row.addWidget(QLabel("Input Folder:"))
        self.input_edit = QLineEdit()
        self.input_edit.setPlaceholderText("Select input folder...")
        input_row.addWidget(self.input_edit, 1)
        input_btn = QPushButton("Browse...")
        input_btn.clicked.connect(self.choose_input)
        input_row.addWidget(input_btn)
        folder_layout.addLayout(input_row)
        
        # Output
        output_row = QHBoxLayout()
        output_row.addWidget(QLabel("Output Folder:"))
        self.output_edit = QLineEdit()
        self.output_edit.setPlaceholderText("Select output folder...")
        output_row.addWidget(self.output_edit, 1)
        output_btn = QPushButton("Browse...")
        output_btn.clicked.connect(self.choose_output)
        output_row.addWidget(output_btn)
        folder_layout.addLayout(output_row)
        
        folder_group.setLayout(folder_layout)
        layout.addWidget(folder_group)
        
        # ===== RESIZE OPTIONS =====
        opts_group = QGroupBox("⚙️ Resize Options")
        opts_layout = QVBoxLayout()
        
        # Long Side
        long_row = QHBoxLayout()
        long_row.addWidget(QLabel("Long Side (px):"))
        self.long_side_spin = QSpinBox()
        self.long_side_spin.setRange(100, 10000)
        self.long_side_spin.setValue(2048)
        self.long_side_spin.setSingleStep(100)
        long_row.addWidget(self.long_side_spin)
        
        long_row.addWidget(QLabel("  or choose preset:"))
        self.preset_combo = QComboBox()
        self.preset_combo.addItems(["", "800", "1024", "1600", "2048", "3000", "4096"])
        self.preset_combo.currentTextChanged.connect(self.on_preset_changed)
        long_row.addWidget(self.preset_combo)
        long_row.addStretch()
        opts_layout.addLayout(long_row)
        
        # Quality
        quality_row = QHBoxLayout()
        quality_row.addWidget(QLabel("JPEG Quality:"))
        self.quality_spin = QSpinBox()
        self.quality_spin.setRange(1, 100)
        self.quality_spin.setValue(90)
        quality_row.addWidget(self.quality_spin)
        quality_row.addWidget(QLabel("  (1-100, recommended: 85-95)"))
        quality_row.addStretch()
        opts_layout.addLayout(quality_row)
        
        # Color Profile
        profile_row = QHBoxLayout()
        profile_row.addWidget(QLabel("Color Profile:"))
        self.profile_combo = QComboBox()
        self.profile_combo.addItems(["original", "srgb", "adobe-rgb"])
        self.profile_combo.currentTextChanged.connect(self.on_profile_changed)
        profile_row.addWidget(self.profile_combo)
        profile_row.addStretch()
        opts_layout.addLayout(profile_row)
        
        # Adobe ICC
        icc_row = QHBoxLayout()
        icc_row.addWidget(QLabel("Adobe ICC File:"))
        self.icc_edit = QLineEdit()
        self.icc_edit.setEnabled(False)
        self.icc_edit.setPlaceholderText("Required only for Adobe RGB conversion")
        icc_row.addWidget(self.icc_edit, 1)
        self.icc_btn = QPushButton("Browse...")
        self.icc_btn.setEnabled(False)
        self.icc_btn.clicked.connect(self.choose_icc)
        icc_row.addWidget(self.icc_btn)
        opts_layout.addLayout(icc_row)
        
        opts_group.setLayout(opts_layout)
        layout.addWidget(opts_group)
        
        # ===== CHECKBOXES =====
        check_layout = QHBoxLayout()
        self.keep_meta_check = QCheckBox("Keep EXIF Metadata")
        self.keep_meta_check.setChecked(True)
        check_layout.addWidget(self.keep_meta_check)
        
        self.skip_existing_check = QCheckBox("Skip Existing Files")
        self.skip_existing_check.setChecked(True)
        check_layout.addWidget(self.skip_existing_check)
        check_layout.addStretch()
        layout.addLayout(check_layout)
        
        # ===== PROGRESS =====
        progress_label = QLabel("Progress:")
        progress_label.setFont(QFont("Helvetica", 11, QFont.Bold))
        layout.addWidget(progress_label)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)
        
        # ===== BUTTONS =====
        btn_layout = QHBoxLayout()
        
        self.start_btn = QPushButton("▶ Start Processing")
        self.start_btn.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; font-weight: bold; padding: 8px; }")
        self.start_btn.clicked.connect(self.start_processing)
        btn_layout.addWidget(self.start_btn)
        
        self.stop_btn = QPushButton("■ Stop")
        self.stop_btn.setStyleSheet("QPushButton { background-color: #f44336; color: white; font-weight: bold; padding: 8px; }")
        self.stop_btn.setEnabled(False)
        self.stop_btn.clicked.connect(self.stop_processing)
        btn_layout.addWidget(self.stop_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        # ===== LOG =====
        log_label = QLabel("📋 Activity Log:")
        log_label.setFont(QFont("Helvetica", 11, QFont.Bold))
        layout.addWidget(log_label)
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setFont(QFont("Monaco", 9))
        self.log_text.setStyleSheet("background-color: #2b2b2b; color: #f0f0f0;")
        layout.addWidget(self.log_text, 1)
    
    def choose_input(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Input Folder")
        if folder:
            self.input_edit.setText(folder)
    
    def choose_output(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Output Folder")
        if folder:
            self.output_edit.setText(folder)
    
    def choose_icc(self):
        file, _ = QFileDialog.getOpenFileName(
            self, "Select Adobe RGB ICC Profile",
            "", "ICC Profiles (*.icc *.icm);;All Files (*)")
        if file:
            self.icc_edit.setText(file)
    
    def on_preset_changed(self, text):
        if text and text.isdigit():
            self.long_side_spin.setValue(int(text))
    
    def on_profile_changed(self, profile):
        enable = (profile == "adobe-rgb")
        self.icc_edit.setEnabled(enable)
        self.icc_btn.setEnabled(enable)
    
    def log_message(self, msg):
        self.log_text.append(msg)
    
    def start_processing(self):
        input_dir = self.input_edit.text().strip()
        output_dir = self.output_edit.text().strip()
        
        if not input_dir or not os.path.isdir(input_dir):
            QMessageBox.critical(self, "Error", "Please select a valid input directory")
            return
        
        if not output_dir:
            QMessageBox.critical(self, "Error", "Please select an output directory")
            return
        
        long_side = self.long_side_spin.value()
        quality = self.quality_spin.value()
        profile = self.profile_combo.currentText()
        adobe_icc = self.icc_edit.text().strip() or None
        
        if profile == "adobe-rgb" and not adobe_icc:
            reply = QMessageBox.question(
                self, "Warning",
                "Adobe RGB profile selected but no ICC file specified.\n"
                "Conversion may not work as expected. Continue anyway?",
                QMessageBox.Yes | QMessageBox.No)
            if reply == QMessageBox.No:
                return
        
        options = ResizeOptions(
            long_side=long_side,
            quality=quality,
            color_profile=profile,
            keep_metadata=self.keep_meta_check.isChecked(),
            adobe_icc_path=adobe_icc
        )
        
        # Start processing thread
        self.processing_thread = ProcessingThread(
            input_dir, output_dir, options, 
            self.skip_existing_check.isChecked()
        )
        self.processing_thread.progress_update.connect(self.on_progress)
        self.processing_thread.log_message.connect(self.log_message)
        self.processing_thread.finished.connect(self.on_finished)
        
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.progress_bar.setValue(0)
        self.log_text.clear()
        
        self.processing_thread.start()
    
    def stop_processing(self):
        if self.processing_thread:
            self.processing_thread.stop()
            self.stop_btn.setEnabled(False)
    
    def on_progress(self, current, total):
        self.progress_bar.setMaximum(total)
        self.progress_bar.setValue(current)
    
    def on_finished(self, processed, skipped, errors):
        self.log_message(f"\n{'='*60}")
        self.log_message(f"✓ Processing complete!")
        self.log_message(f"  Processed: {processed} | Skipped: {skipped} | Errors: {errors}")
        self.log_message(f"{'='*60}\n")
        
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        
        QMessageBox.information(
            self, "Complete",
            f"Processing finished!\n\nProcessed: {processed}\nSkipped: {skipped}\nErrors: {errors}"
        )


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')  # Modern cross-platform style
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
