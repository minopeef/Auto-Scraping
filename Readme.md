# Premiere Automation Tool

An automated web scraping and video creation tool that extracts content from Japanese blog sites, processes it, and automatically generates Adobe Premiere Pro projects with text-to-speech audio and images.

## Overview

This tool automates the process of:
- Scraping articles from multiple Japanese blog sites
- Downloading and processing images
- Generating text-to-speech audio files
- Uploading all content to Google Drive
- Creating Adobe Premiere Pro project files with automated sequencing

## Features

- Automated web scraping from multiple sources
- Image processing and format conversion (GIF to JPG)
- Text-to-speech audio generation
- Google Drive integration for cloud storage
- Adobe Premiere Pro automation via pymiere
- Web-based control interface
- Support for both automatic and manual operation modes

## Prerequisites

### Required Software

1. Python 3.10 or higher
2. Adobe Premiere Pro (installed and accessible)
3. Adobe ExtendScript Toolkit (for pymiere integration)

### Python Dependencies

All required Python packages are listed in requirement/requirements.txt:
- Flask (web interface)
- requests (HTTP requests)
- beautifulsoup4 (HTML parsing)
- pymiere (Premiere Pro automation)
- pillow (image processing)
- mutagen (audio file handling)
- pandas (data management)
- matplotlib (text-to-image conversion)
- pydrive (Google Drive API)

## Installation

### Step 1: Install Python Dependencies

Install all required packages using pip:

```
pip install -r requirement/requirements.txt
```

### Step 2: Setup Adobe Premiere Pro Integration

#### For Windows:
Run the initialization script:
```
requirement\windows\init.bat
```

#### For macOS:
Run the initialization script:
```
requirement/macos/init.sh
```

Note: You may need to run the extend scripts separately depending on your Premiere Pro version.

### Step 3: Setup Google Drive Integration

1. Create a Google Cloud Project in the Google Cloud Console
2. Enable the Google Drive API for your project
3. Create OAuth 2.0 credentials (Desktop application type)
4. Download the credentials JSON file
5. Place the credentials file in the project root directory
6. Rename it to `client_secrets.json`

The first time you run the application, it will open a browser window for authentication. After authentication, credentials will be saved locally.

### Step 4: Initialize Drive Structure

Run the drive initialization script to create the necessary folder structure:

```
python drive.py
```

This creates local directories and corresponding Google Drive folders for each configured site.

### Step 5: Prepare Premiere Pro Template

Ensure that `default.prproj` exists in the project root. This template file will be used as the base for all generated projects.

## Project Structure

```
Auto-Scraping/
├── app.py                 # Flask web application
├── main.py                # Main automation logic
├── store.py               # State management
├── drive.py               # Google Drive initialization
├── init_drive.py          # Drive setup helper
├── automation/            # Automation classes
│   ├── Base.py           # Base class with common functionality
│   ├── Rock.py           # なんJ PRIDE scraper
│   ├── Yakiusoku.py      # 日刊やきう速報 scraper
│   ├── Livejupiter2.py   # なんJ（まとめては）いかんのか？ scraper
│   ├── Nanjstu.py        # なんじぇいスタジアム scraper
│   └── I6496.py          # MLB NEWS scraper
├── templates/             # HTML templates
│   ├── index.html        # Main web interface
│   ├── about.html        # About page
│   └── error.html        # Error page
├── static/                # Static web assets
│   ├── style.css         # Stylesheet
│   └── custom.js         # JavaScript functionality
├── requirement/           # Requirements and setup scripts
│   ├── requirements.txt  # Python dependencies
│   ├── windows/          # Windows setup scripts
│   └── macos/            # macOS setup scripts
├── default.prproj        # Premiere Pro template
├── gen.ttf               # Font file for text rendering
└── drive_info.csv        # Drive folder mapping (generated)

```

## Usage

### Starting the Application

#### Windows:
```
start.bat
```

#### macOS/Linux:
```
./start.sh
```

Or run directly:
```
python app.py
```

The web interface will be available at `http://localhost:8080`

### Web Interface

The application provides a web-based control interface with two modes:

#### Automatic Mode

1. Select the "自動" (Auto) tab
2. Enter the time interval in minutes (default: 10)
3. Click "Run" to start automated scraping
4. The system will cycle through all configured sites at the specified interval
5. Click "Stop" to halt the automation

#### Manual Mode

1. Select the "手動" (Manual) tab
2. Choose a specific site from the dropdown menu:
   - なんJ PRIDE
   - なんJ（まとめては）いかんのか？
   - なんじぇいスタジアム＠なんJまとめ
   - MLB NEWS@まとめ
   - 日刊やきう速報
3. Click "Run" to process the selected site once
4. Click "Stop" if needed

### How It Works

1. **Scraping**: The tool fetches recent articles from the selected blog sites
2. **Filtering**: Only articles within the configured time interval (default: 20 minutes) are processed
3. **Content Extraction**: 
   - Article titles and metadata
   - Images from articles
   - Comments and text content
4. **Processing**:
   - Images are downloaded and converted to compatible formats
   - Animated GIFs are converted to static JPGs
   - Text content is converted to text-to-speech audio files
   - Text is rendered as images for overlay in Premiere
5. **Storage**: All files are uploaded to organized Google Drive folders
6. **Premiere Automation**: 
   - A new Premiere project is created from the template
   - Audio files are sequenced in order
   - Images are inserted with appropriate timing
   - Text overlays are added to a second video track
   - Project is saved automatically

## Configuration

### Time Interval

The default interval for checking new articles is 20 minutes. This can be modified in the `Base` class:

```python
interval = 20  # minutes
```

### Text Processing

Text rendering parameters can be adjusted in the `Base` class:

```python
line_width = 20   # characters per line
line_height = 10  # lines per image
```

### Audio Settings

Text-to-speech parameters are configured in the `save_upload_audio` method:
- Type: f1
- Speed: 150
- Volume: 100
- Maximum text length: 140 characters

## Troubleshooting

### Google Drive Authentication Issues

- Ensure `client_secrets.json` is in the project root
- Check that Google Drive API is enabled in your Google Cloud project
- Delete the `credentials` file and re-authenticate if tokens expire

### Premiere Pro Not Opening

- Verify Adobe Premiere Pro is installed
- Check that pymiere is properly configured
- Ensure `default.prproj` exists in the project root
- Check that Premiere Pro can be launched from command line

### Image Download Failures

- Check internet connectivity
- Verify image URLs are accessible
- Some sites may block automated requests - adjust User-Agent if needed

### Audio Generation Issues

- Verify the text-to-speech API endpoint is accessible
- Check network connectivity
- Ensure text content doesn't exceed character limits

### Thread Management

If the application reports "rerun 5min", a previous process may still be running. Wait 5 minutes or restart the application.

## Development

### Adding New Scrapers

To add a new site scraper:

1. Create a new class in `automation/` that inherits from `Base`
2. Implement the `__init__` method with:
   - `self.name`: Site name
   - `self.path`: Local storage path
   - `self.url`: Base URL
   - `self.driver_id`: Google Drive folder ID
3. Implement the `run()` method with site-specific scraping logic
4. Add the class to `AUTOMATION_CLASSES` in `main.py`
5. Add the site to `drive.py` sites list and run initialization

### Code Structure

- `Base` class provides common functionality for all scrapers
- Each scraper class handles site-specific HTML parsing
- Web interface uses Flask for routing and threading for background tasks
- State management is handled through the `Store` class

## Error Handling

The application includes comprehensive error handling:
- Network request timeouts (30 seconds)
- File I/O error handling
- Google Drive API error recovery
- Premiere Pro connection retries
- Graceful degradation when individual articles fail

## Logging

The application uses Python's logging module. Logs include:
- Automation start/stop events
- Scraping progress
- Error messages with context
- Thread management events

## Performance Considerations

- Image processing can be CPU-intensive for large images
- Google Drive uploads depend on network speed
- Premiere Pro automation requires Premiere to be running
- Multiple concurrent operations may impact system resources

## Security Notes

- Google Drive credentials are stored locally
- No authentication is required for the web interface (consider adding for production)
- The application makes HTTP requests to external sites
- Ensure firewall rules allow outbound connections

## Limitations

- Requires Adobe Premiere Pro to be installed
- Dependent on external text-to-speech API availability
- Site structure changes may break scrapers
- Google Drive API quotas apply
- Premiere Pro must be manually closed if automation fails

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review error messages in the console/logs
3. Verify all prerequisites are installed
4. Ensure network connectivity and API access

## License

This project is provided as-is for automation purposes.
