# FilePilot — Project Overview

## Abstract
FilePilot is a mobile-friendly file organization web application developed using Python and Flask. It accepts multiple user-selected files, classifies them by file extension, detects exact duplicate content using SHA-256 hashing, presents storage insights, and creates an organized ZIP archive. The application aims to make basic file organization easier while preserving the original files on the user's device.

## Problem statement
When users collect files from different sources, documents, images, videos, and other formats can become difficult to manage. Manually sorting files and checking for duplicate copies takes time. FilePilot provides a simple interface to analyse selected files and package them into categorized folders.

## Objectives
1. Build a responsive web application using Python.
2. Accept multiple file uploads from a browser.
3. Categorize files by extension.
4. Identify exact duplicate content using SHA-256.
5. Display total size, category counts, and largest files.
6. Export categorized files in a downloadable ZIP archive.
7. Maintain a simple activity history.

## Scope
The application is intended as an educational mini-project and practical demonstration. It operates on uploaded copies, not the original files stored on the user's device.

## Modules
- **Upload module:** receives multiple files and stores safe, uniquely named copies.
- **Classification module:** maps file extensions to categories.
- **Duplicate detection module:** computes SHA-256 hashes and groups matching hashes.
- **Dashboard module:** calculates file count, total size, category distribution, and largest files.
- **ZIP export module:** writes files into category folders in a downloadable archive.
- **Activity module:** records recent user actions.
- **Workspace control:** clears the uploaded copies belonging to the current browser workspace.

## Technology stack
| Technology | Purpose |
|---|---|
| Python | Main programming language and application logic |
| Flask | Web framework and routing |
| HTML | Page structure |
| CSS | Styling and responsive layout |
| JavaScript | File-selection feedback and drag-over interaction |
| pathlib / os | File and path handling |
| hashlib | SHA-256 content hashing |
| zipfile / io | ZIP archive creation |
| JSON | Lightweight workspace metadata |

## System requirements
- Python 3.10+
- Flask and Gunicorn
- Modern browser (Chrome, Firefox, Edge, Safari)
- Internet connection for online deployment; local use can run without internet after dependencies are installed
- Sufficient storage for uploaded copies and ZIP creation

## Working methodology
1. The user opens FilePilot in a browser.
2. The user chooses one or more files.
3. Flask receives the files and sanitizes their filenames.
4. The application stores a separate copy in the current workspace.
5. Each file is categorized using its extension.
6. SHA-256 is calculated in chunks and saved as metadata.
7. The dashboard displays category counts, total size, duplicate groups, and largest files.
8. The user downloads a ZIP with folders for each category.

## Algorithms
### File categorization
Read the lowercase extension from the filename. Compare it with predefined extension sets. If it matches a set, assign that category; otherwise assign `Other`.

### Duplicate detection
For each file, calculate SHA-256 over its binary contents. Files with the same hash are grouped together. A duplicate copy is counted for every file beyond the first in a group.

### Largest-file selection
Sort records by size in descending order and display the first five.

## Testing checklist
- Upload a single PDF.
- Upload multiple files of different extensions.
- Upload two copies of the same file and verify that a duplicate is reported.
- Upload files with the same name but different content.
- Download and inspect the ZIP folder structure.
- Open the interface on a narrow phone screen.
- Clear the workspace and verify the uploaded copies are removed.

## Security and privacy considerations
The application sanitizes uploaded filenames and creates unique server-side names. It does not execute uploaded files. The clear-workspace control removes only the copies stored by FilePilot. For public deployment, avoid uploading sensitive files. A production system should add authentication, persistent isolated storage, upload quotas, malware scanning, HTTPS, and automatic deletion policies.

## Limitations and future enhancements
- Classification currently uses file extensions.
- Duplicate detection checks exact binary matches, not similar images or documents.
- A future version could add user accounts, persistent cloud storage, more advanced file previews, configurable categories, and scheduled cleanup.

## Conclusion
FilePilot demonstrates how Python can be used to build a practical web application combining file handling, hashing, data processing, a responsive interface, and ZIP generation. It provides a simple workflow for analysing and organizing user-selected files.
