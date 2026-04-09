#!/usr/bin/env python3
"""
File Watcher - Monitor folder for new files and create action items
"""

import argparse
import hashlib
import json
import logging
import mimetypes
import os
import sys
import time
from pathlib import Path
from datetime import datetime

try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler
except ImportError:
    print("Error: watchdog not installed. Run: pip install watchdog")
    sys.exit(1)


class FileDropHandler(FileSystemEventHandler):
    def __init__(self, vault_path: str, config: dict = None):
        self.vault = Path(vault_path)
        self.needs_action = self.vault / 'Needs_Action'
        self.logs = self.vault / 'Logs'
        self.config = config or {}
        
        # Ensure directories exist
        self.needs_action.mkdir(parents=True, exist_ok=True)
        self.logs.mkdir(parents=True, exist_ok=True)
        
        # Setup logging
        self._setup_logging()
        
        # Processed files tracking
        self.processed_file = self.vault / '.file_watcher_processed.json'
        self.processed = self._load_processed()
    
    def _setup_logging(self):
        log_file = self.logs / 'file_watcher.log'
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s %(levelname)s %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def _load_processed(self) -> set:
        """Load set of processed file hashes"""
        if self.processed_file.exists():
            try:
                data = json.loads(self.processed_file.read_text())
                return set(data.get('files', []))
            except:
                pass
        return set()
    
    def _save_processed(self):
        """Save processed file list"""
        files = list(self.processed)[-1000:]  # Keep last 1000
        self.processed_file.write_text(json.dumps({'files': files}))
    
    def _calculate_checksum(self, filepath: Path) -> str:
        """Calculate file checksum"""
        hash_md5 = hashlib.md5()
        with open(filepath, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    
    def _get_mime_type(self, filepath: Path) -> str:
        """Get MIME type of file"""
        mime_type, _ = mimetypes.guess_type(str(filepath))
        return mime_type or 'application/octet-stream'
    
    def _create_metadata(self, filepath: Path) -> Path:
        """Create metadata file for dropped file"""
        stat = filepath.stat()
        checksum = self._calculate_checksum(filepath)
        mime_type = self._get_mime_type(filepath)
        
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        metadata_filename = f"FILE_{filepath.stem}_{timestamp}.md.meta.md"
        metadata_path = self.needs_action / metadata_filename
        
        content = f"""---
type: file_drop
original_name: {filepath.name}
original_path: {filepath}
size: {stat.st_size}
mime_type: {mime_type}
dropped: {datetime.now().isoformat()}
status: pending
checksum: {checksum}
---

## File Details
- **Name**: {filepath.name}
- **Size**: {self._format_size(stat.st_size)}
- **Type**: {mime_type}
- **Dropped**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Suggested Actions
- [ ] Read and analyze file content
- [ ] Extract relevant information
- [ ] Create action plan
- [ ] Move to appropriate folder
"""
        
        metadata_path.write_text(content, encoding='utf-8')
        self.logger.info(f"Created metadata: {metadata_filename}")
        return metadata_path
    
    def _format_size(self, size: int) -> str:
        """Format file size in human-readable format"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} TB"
    
    def _create_action_file(self, filepath: Path, metadata_file: Path) -> Path:
        """Create action file for processing"""
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        action_filename = f"FILE_{filepath.stem}_{timestamp}.md"
        action_path = self.needs_action / action_filename
        
        content = f"""---
type: file_processing
source_file: {filepath.name}
metadata: {metadata_file.name}
priority: medium
status: pending
---

## Task
Process dropped file: {filepath.name}

## Suggested Actions
- [ ] Read file content
- [ ] Identify document type
- [ ] Extract key information
- [ ] Create plan
- [ ] Move to /Done when complete
"""
        
        action_path.write_text(content, encoding='utf-8')
        self.logger.info(f"Created action file: {action_filename}")
        return action_path
    
    def on_created(self, event):
        """Handle file creation event"""
        if event.is_directory:
            return
        
        filepath = Path(event.src_path)
        
        # Skip hidden files and temp files
        if filepath.name.startswith('.') or filepath.suffix in ['.tmp', '.part']:
            return
        
        # Check if already processed
        try:
            checksum = self._calculate_checksum(filepath)
            if checksum in self.processed:
                self.logger.debug(f"File already processed: {filepath.name}")
                return
        except (IOError, OSError) as e:
            self.logger.warning(f"Could not calculate checksum for {filepath.name}: {e}")
            return
        
        self.logger.info(f"New file detected: {filepath.name}")
        
        try:
            # Wait a moment for file to be fully written
            time.sleep(0.5)
            
            # Create metadata
            metadata_file = self._create_metadata(filepath)
            
            # Create action file
            self._create_action_file(filepath, metadata_file)
            
            # Mark as processed
            self.processed.add(checksum)
            self._save_processed()
            
        except Exception as e:
            self.logger.error(f"Error processing file {filepath.name}: {e}")


class FileWatcher:
    def __init__(self, vault_path: str, watch_folder: str = None, config: dict = None):
        self.vault = Path(vault_path)
        self.watch_folder = Path(watch_folder) if watch_folder else self.vault / 'Files' / 'Incoming'
        self.config = config or {}
        
        # Ensure watch folder exists
        self.watch_folder.mkdir(parents=True, exist_ok=True)
    
    def run(self):
        """Start the file watcher"""
        event_handler = FileDropHandler(str(self.vault), self.config)
        
        observer = Observer()
        observer.schedule(event_handler, str(self.watch_folder), recursive=False)
        observer.start()
        
        event_handler.logger.info(f"Watching folder: {self.watch_folder}")
        print(f"File Watcher started - Watching: {self.watch_folder}")
        print("Press Ctrl+C to stop")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            event_handler.logger.info("Stopping file watcher...")
            print("\nStopping file watcher...")
            observer.stop()
        
        observer.join()
        event_handler.logger.info("File watcher stopped")


def main():
    parser = argparse.ArgumentParser(description='File Watcher')
    parser.add_argument('--vault', required=True, help='Path to Obsidian vault')
    parser.add_argument('--watch-folder', help='Folder to watch (default: /Vault/Files/Incoming)')
    parser.add_argument('--config', help='Path to config.json')
    parser.add_argument('--stop', action='store_true', help='Stop running watcher')
    
    args = parser.parse_args()
    
    if args.stop:
        import subprocess
        try:
            subprocess.run(['taskkill', '/F', '/IM', 'python*', '/FI', 'WINDOWTITLE eq file_watcher*'], 
                          shell=True, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print("File Watcher stopped")
        except Exception as e:
            print(f"Error stopping watcher: {e}")
        return
    
    # Load config
    config = {}
    if args.config and os.path.exists(args.config):
        with open(args.config, 'r') as f:
            config = json.load(f)
    
    watcher = FileWatcher(args.vault, args.watch_folder, config)
    
    try:
        watcher.run()
    except KeyboardInterrupt:
        print("\nWatcher interrupted by user")
    except Exception as e:
        print(f"Watcher error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
