# FilePilot — Smart File Organizer

A responsive Python web application that analyses uploaded files, groups them by type, detects exact duplicate content with SHA-256, identifies the largest files, records activity, and exports a categorized ZIP archive.

## Features
- Mobile-friendly dashboard (works in a phone browser)
- Multi-file upload
- Automatic categorization: Images, Documents, Audio, Videos, Archives, Code, Other
- Exact duplicate detection using SHA-256 content hashes
- Storage summary and largest-file list
- Download organized files as a ZIP with category folders
- Activity log and clear-workspace control
- Original files on the user's device are never moved or deleted

## Run locally
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Create and activate a virtual environment:
   - Windows: `py -m venv .venv` then `.venv\\Scripts\\activate`
   - macOS/Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
4. Install packages: `pip install -r requirements.txt`
5. Start: `python app.py`
6. Open `http://127.0.0.1:5000` in a browser.

To open it on a phone on the same Wi-Fi, run the app on the computer and visit `http://COMPUTER-LAN-IP:5000` on the phone. For college use, deploy it online first.

## Deploy free/low-cost
This project is compatible with Python web hosts that support Flask and a `Procfile` (for example, Render).
1. Push this folder to a GitHub repository.
2. Create a new Web Service on your chosen host and connect the repository.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app`
5. Set an environment variable named `SECRET_KEY` to a long random value.
6. Deploy and open the generated HTTPS URL on your phone.

**Important deployment note:** Free hosting tiers may sleep, have temporary storage, or impose upload/request limits. This demo stores uploaded data in the app's local workspace folder. Do not upload private or sensitive documents. For a real multi-user production service, add persistent private storage, authentication, quotas, malware scanning, and automatic data expiry.

## Project structure
```text
FilePilot_Project/
├── app.py
├── requirements.txt
├── Procfile
├── README.md
├── templates/
│   └── index.html
├── static/
│   └── style.css
├── instance/
└── uploads/
```

## How it works
1. Flask receives selected files through the `/upload` route.
2. Filenames are sanitized and each uploaded file receives a unique stored name.
3. `pathlib` reads file extensions to classify each file.
4. `hashlib.sha256` calculates a content hash in chunks.
5. The dashboard groups records by category and hash, calculates total size, and sorts files by size.
6. `/download-organized` creates a ZIP in memory and places each file in a category folder.
7. `/clear` clears only the FilePilot workspace copy; it does not affect the original phone/computer files.

## Limitations
- File classification is extension-based, not AI-based.
- Duplicate detection identifies byte-for-byte identical files; visually similar images are not treated as duplicates.
- The current demo is designed for a practical demonstration, not high-volume public use.
- Uploaded copies remain on the server workspace until cleared or removed by the host.

## Viva quick revision
- **What is Flask?** A lightweight Python web framework used to create web applications.
- **What is SHA-256?** A cryptographic hash function that produces a 256-bit digest; identical file contents produce the same digest.
- **Why use hashing for duplicates?** It compares file content rather than relying on filenames.
- **What is pathlib?** A Python library for filesystem paths.
- **What is a ZIP archive?** A compressed container that can hold multiple files and folders.
- **Why is the app responsive?** CSS media queries adapt the layout to different screen widths.
- **Does it delete original files?** No. It processes uploaded copies in its workspace.
