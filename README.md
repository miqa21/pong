# OCR Document Reader

A web application built with FastHTML and Google Gemini AI for extracting text from images and PDF files.

## Features

- Upload images (JPG, PNG, GIF, BMP, WebP) or PDF files
- Extract text using Google Gemini AI OCR capabilities
- Modern, responsive web interface
- Docker support with Debian base image

## Setup

### Local Development

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python app.py
```

The application will be available at `http://localhost:5000`

### Docker

1. Build the Docker image:
```bash
docker build -t ocr-app .
```

2. Run the container:
```bash
docker run -p 5000:5000 ocr-app
```

## Usage

1. Open your browser and go to `http://localhost:5000`
2. Click "Choose File" and select an image or PDF
3. Click "Extract Text" to process the file
4. View the extracted text in the results section

## API Key

The application uses the provided Gemini API key. Make sure to keep it secure in production environments.

## Dependencies

- FastHTML: Web framework
- Google Generative AI: OCR processing
- Pillow: Image processing
- PyMuPDF: PDF processing
