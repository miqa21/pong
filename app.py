from fasthtml import *
import google.generativeai as genai
import base64
import io
from PIL import Image
import fitz  # PyMuPDF for PDF processing
import os

# Configure Gemini API
genai.configure(api_key="AIzaSyB-ssyREcxmGX8KnV9JbxfEZLh6xhXC7-k")

# Initialize the model
model = genai.GenerativeModel('gemini-1.5-flash')

def process_image(image_data):
    """Process image and extract text using Gemini OCR"""
    try:
        # Convert base64 to PIL Image
        image_bytes = base64.b64decode(image_data.split(',')[1])
        image = Image.open(io.BytesIO(image_bytes))
        
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Use Gemini for OCR
        response = model.generate_content([
            "Extract all text from this image. Return only the text content, no additional formatting or explanations.",
            image
        ])
        
        return response.text
    except Exception as e:
        return f"Error processing image: {str(e)}"

def process_pdf(pdf_data):
    """Process PDF and extract text using Gemini OCR"""
    try:
        # Convert base64 to PDF bytes
        pdf_bytes = base64.b64decode(pdf_data.split(',')[1])
        
        # Open PDF with PyMuPDF
        pdf_document = fitz.open(stream=pdf_bytes, filetype="pdf")
        extracted_text = ""
        
        for page_num in range(pdf_document.page_count):
            page = pdf_document[page_num]
            # Convert PDF page to image
            pix = page.get_pixmap()
            img_data = pix.tobytes("png")
            
            # Convert to PIL Image
            image = Image.open(io.BytesIO(img_data))
            
            # Use Gemini for OCR on this page
            response = model.generate_content([
                "Extract all text from this image. Return only the text content, no additional formatting or explanations.",
                image
            ])
            
            extracted_text += f"\n--- Page {page_num + 1} ---\n"
            extracted_text += response.text + "\n"
        
        pdf_document.close()
        return extracted_text
    except Exception as e:
        return f"Error processing PDF: {str(e)}"

@get("/")
def index():
    """Main page with file upload form"""
    return html(
        head(
            title("OCR Document Reader"),
            meta(charset="utf-8"),
            meta(name="viewport", content="width=device-width, initial-scale=1"),
            style("""
                body {
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    max-width: 800px;
                    margin: 0 auto;
                    padding: 20px;
                    background-color: #f5f5f5;
                }
                .container {
                    background: white;
                    padding: 30px;
                    border-radius: 10px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                }
                h1 {
                    color: #333;
                    text-align: center;
                    margin-bottom: 30px;
                }
                .upload-area {
                    border: 2px dashed #007bff;
                    border-radius: 10px;
                    padding: 40px;
                    text-align: center;
                    margin: 20px 0;
                    background-color: #f8f9fa;
                    transition: all 0.3s ease;
                }
                .upload-area:hover {
                    background-color: #e3f2fd;
                    border-color: #0056b3;
                }
                .file-input {
                    margin: 20px 0;
                }
                input[type="file"] {
                    padding: 10px;
                    border: 1px solid #ddd;
                    border-radius: 5px;
                    width: 100%;
                    max-width: 400px;
                }
                .btn {
                    background-color: #007bff;
                    color: white;
                    padding: 12px 30px;
                    border: none;
                    border-radius: 5px;
                    cursor: pointer;
                    font-size: 16px;
                    transition: background-color 0.3s ease;
                }
                .btn:hover {
                    background-color: #0056b3;
                }
                .result {
                    margin-top: 30px;
                    padding: 20px;
                    background-color: #f8f9fa;
                    border-radius: 5px;
                    border-left: 4px solid #007bff;
                }
                .loading {
                    text-align: center;
                    color: #666;
                    font-style: italic;
                }
                .error {
                    color: #dc3545;
                    background-color: #f8d7da;
                    border-color: #f5c6cb;
                }
            """)
        ),
        body(
            div(class_="container",
                h1("OCR Document Reader"),
                p("Upload an image or PDF file to extract text using Google Gemini AI"),
                
                form(id="uploadForm", enctype="multipart/form-data",
                    div(class_="upload-area",
                        h3("Choose File"),
                        input(type="file", id="fileInput", name="file", accept="image/*,.pdf", required=True),
                        br(),
                        br(),
                        button(type="submit", class_="btn", "Extract Text")
                    )
                ),
                
                div(id="result", style="display: none;")
            ),
            
            script("""
                document.getElementById('uploadForm').addEventListener('submit', async function(e) {
                    e.preventDefault();
                    
                    const fileInput = document.getElementById('fileInput');
                    const resultDiv = document.getElementById('result');
                    
                    if (!fileInput.files[0]) {
                        alert('Please select a file');
                        return;
                    }
                    
                    const file = fileInput.files[0];
                    const formData = new FormData();
                    formData.append('file', file);
                    
                    resultDiv.style.display = 'block';
                    resultDiv.className = 'result loading';
                    resultDiv.innerHTML = 'Processing file... Please wait.';
                    
                    try {
                        const response = await fetch('/upload', {
                            method: 'POST',
                            body: formData
                        });
                        
                        const data = await response.json();
                        
                        if (data.success) {
                            resultDiv.className = 'result';
                            resultDiv.innerHTML = `
                                <h3>Extracted Text:</h3>
                                <div style="white-space: pre-wrap; background: white; padding: 15px; border-radius: 5px; border: 1px solid #ddd; max-height: 400px; overflow-y: auto;">
                                    ${data.text}
                                </div>
                            `;
                        } else {
                            resultDiv.className = 'result error';
                            resultDiv.innerHTML = `<h3>Error:</h3><p>${data.error}</p>`;
                        }
                    } catch (error) {
                        resultDiv.className = 'result error';
                        resultDiv.innerHTML = `<h3>Error:</h3><p>Failed to process file: ${error.message}</p>`;
                    }
                });
            """)
        )
    )

@post("/upload")
def upload_file(request):
    """Handle file upload and OCR processing"""
    try:
        # Get the uploaded file
        file = request.files.get('file')
        if not file:
            return {"success": False, "error": "No file uploaded"}
        
        # Read file content
        file_content = file.read()
        
        # Convert to base64 for processing
        file_base64 = base64.b64encode(file_content).decode('utf-8')
        
        # Determine file type and process accordingly
        file_extension = file.filename.lower().split('.')[-1]
        
        if file_extension in ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp']:
            # Process as image
            mime_type = f"data:image/{file_extension};base64,"
            extracted_text = process_image(mime_type + file_base64)
        elif file_extension == 'pdf':
            # Process as PDF
            mime_type = "data:application/pdf;base64,"
            extracted_text = process_pdf(mime_type + file_base64)
        else:
            return {"success": False, "error": "Unsupported file type. Please upload an image or PDF file."}
        
        return {"success": True, "text": extracted_text}
        
    except Exception as e:
        return {"success": False, "error": str(e)}

if __name__ == "__main__":
    # Run on port 5000 as specified in the FastHTML documentation
    run(port=5000)
