# Vidara CLI Downloader

VidaraCLI is an advanced command-line utility designed to extract metadata and download HLS video streams directly from Vidara (vidara.so). By interfacing directly with Vidara's streaming API, this tool enables high-performance, ad-free downloads of hosted video content.

## Features

- **Direct API Extraction**: Bypasses web-based players and custom ads to directly extract the underlying HLS stream.
- **Automated Metadata Parsing**: Retrieves comprehensive video metadata including title, unique file code, thumbnail links, and default subtitle language.
- **High-Speed HLS Downloading**: Utilizes FFmpeg for robust, direct-stream copying, ensuring zero bandwidth throttling.
- **Rich User Interface**: Built with the `rich` library for elegant, real-time terminal feedback, progress spinners, and debugging logs.

## Installation

Ensure you have Python 3.7+ and `ffmpeg` installed on your host system.

1. Clone the repository and navigate into the directory:
   
   ```bash
   git clone https://github.com/RozhakDev/VidaraCLI.git
   cd VidaraCLI
   ```

2. Install the required Python dependencies:
   
   ```bash
   pip install -r requirements.txt
   ```

## Usage

You can launch the CLI downloader by executing `main.py` with a target Vidara URL.

**Standard Download:**

```bash
python main.py "https://vidara.to/e/WJ0DOTFNCx4cg"
```

**Custom Output Directory:**

```bash
python main.py "https://vidara.to/e/WJ0DOTFNCx4cg" -o /path/to/downloads
```

**Debug Mode (Verbose Networking Logs):**

```bash
python main.py "https://vidara.to/e/WJ0DOTFNCx4cg" --debug
```

## Example Output

![CLI Execution Demo](assets/screenshots/cli_usage_example.png)

## Project Structure

```text
VidaraCLI/
├── src/vidara/              # Core application source code
│   ├── core/                # Network handling and FFmpeg orchestration
│   └── interface/           # CLI presentation and logging utilities
├── main.py                  # Primary application entry point
├── .env.example             # Environment configuration template
└── requirements.txt         # Python dependencies
```

## Disclaimer

> This tool is provided for educational and personal archiving purposes only. VidaraCLI acts as an independent client interfacing with Vidara's public endpoints. The developers of this tool are not affiliated with Vidara.so. Users must comply with Vidara's Terms of Service and respect all applicable copyright policies when downloading content.

## License

MIT License
