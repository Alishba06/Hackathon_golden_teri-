---
name: file-watcher
description: |
  File system watcher for monitoring drop folders. Detects new files,
  creates metadata files, and triggers AI processing. Use for document
  processing, file uploads, and batch operations.
---

# File Watcher

Monitor filesystem for new files and create actionable items.

## Architecture

The File Watcher uses the **watchdog** library for efficient file monitoring:

```
User drops file → Watcher detects → Creates metadata → /Needs_Action/
```

## Installation

```bash
# Install watchdog
pip install watchdog
```

## Usage

### Start Watcher

```bash
# Watch a specific folder
python3 file_watcher.py --vault /path/to/vault

# Watch custom folder
python3 file_watcher.py --vault /path/to/vault --watch-folder /path/to/drops

# Run in background
python3 file_watcher.py --vault /path/to/vault --daemon
```

### Stop Watcher

```bash
# Graceful shutdown
python3 file_watcher.py --stop

# Or kill process
pkill -f "file_watcher"
```

## Drop Folder Structure

```
/Vault/Files/
├── Incoming/        # Files dropped here trigger processing
├── Processing/      # Files currently being processed
└── Processed/       # Completed files
```

## Metadata File Format

When a file is detected, a companion metadata file is created:

```markdown
---
type: file_drop
original_name: invoice_january.pdf
original_path: /Vault/Files/Incoming/invoice_january.pdf
size: 245678
mime_type: application/pdf
dropped: 2026-01-07T10:30:00Z
status: pending
checksum: abc123...
---

## File Details
- **Name**: invoice_january.pdf
- **Size**: 240 KB
- **Type**: PDF Document
- **Dropped**: Jan 7, 2026 at 10:30 AM

## Suggested Actions
- [ ] Read and analyze file content
- [ ] Extract relevant information
- [ ] Create action plan
- [ ] Move to appropriate folder
```

## Configuration

Create `config.json`:

```json
{
  "vault_path": "/path/to/vault",
  "watch_folder": "/Vault/Files/Incoming",
  "check_interval": 5,
  "log_path": "/Vault/Logs/file_watcher.log",
  "supported_extensions": [".pdf", ".doc", ".docx", ".txt", ".md", ".csv", ".xlsx"],
  "max_file_size": 52428800,
  "create_metadata": true,
  "move_after_process": true
}
```

## Example Flow

### 1. User Drops File

```
User copies: invoice_january.pdf → /Vault/Files/Incoming/
```

### 2. Watcher Detects

```python
# File detected
event = FileCreatedEvent('/Vault/Files/Incoming/invoice_january.pdf')
```

### 3. Metadata Created

```markdown
---
type: file_drop
original_name: invoice_january.pdf
size: 245678
dropped: 2026-01-07T10:30:00Z
---

## File Details
- **Name**: invoice_january.pdf
- **Size**: 240 KB

## Suggested Actions
- [ ] Process file
```

### 4. Action File Created

```markdown
---
type: file_processing
source_file: invoice_january.pdf
metadata: FILE_invoice_january_20260107103000.md.meta.md
priority: medium
status: pending
---

## Task
Process dropped file: invoice_january.pdf

## Suggested Actions
- [ ] Read file content
- [ ] Identify document type
- [ ] Extract key information
- [ ] Create plan
```

### 5. Claude Processes

Claude reads the file, extracts information, creates plan, executes.

## File Watcher Script

```python
#!/usr/bin/env python3
"""
File Watcher - Monitor folder for new files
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
    from watchdog.events import FileSystemEventHandler, FileCreatedEvent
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
        checksum = self._calculate_checksum(filepath)
        if checksum in self.processed:
            self.logger.debug(f"File already processed: {filepath.name}")
            return
        
        self.logger.info(f"New file detected: {filepath.name}")
        
        try:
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
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            event_handler.logger.info("Stopping file watcher...")
            observer.stop()
        
        observer.join()
        event_handler.logger.info("File watcher stopped")


def main():
    parser = argparse.ArgumentParser(description='File Watcher')
    parser.add_argument('--vault', required=True, help='Path to Obsidian vault')
    parser.add_argument('--watch-folder', help='Folder to watch (default: /Vault/Files/Incoming)')
    parser.add_argument('--config', help='Path to config.json')
    parser.add_argument('--daemon', action='store_true', help='Run in background')
    parser.add_argument('--stop', action='store_true', help='Stop running watcher')
    
    args = parser.parse_args()
    
    if args.stop:
        import subprocess
        try:
            subprocess.run(['pkill', '-f', 'file_watcher'], check=False)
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
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| File not detected | Check folder permissions, verify watchdog installed |
| Metadata not created | Check write permissions in vault |
| Duplicate processing | Clear `.file_watcher_processed.json` |
| Large files slow | Increase check interval, exclude large files |

## Best Practices

1. **Use dedicated folder**: Don't watch entire vault
2. **Track processed files**: Prevents duplicate processing
3. **Set size limits**: Avoid processing very large files
4. **Filter extensions**: Only watch relevant file types
5. **Log everything**: Track all file operations
