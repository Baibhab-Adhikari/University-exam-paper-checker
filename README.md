# Answer Sheet Evaluation Backend

A comprehensive backend system for evaluating handwritten school answer sheets using OCR, NLP, and marking scheme matching.

## Features

- **Multi-format OCR**: Extract text from PDFs, images (JPG/PNG), and DOCX documents
- **Handwriting Recognition**: Specialized OCR for handwritten content
- **Image Processing**: Auto-enhance, deskew, denoise, and contrast enhancement
- **NLP Pipeline**: Keyword extraction, synonym expansion, fuzzy matching
- **Intelligent Scoring**: Compare student answers against marking schemes with partial credit support
- **Diagram Detection**: Extract and match diagram labels
- **Multiple Export Formats**: JSON, CSV output options

## Project Structure

\`\`\`
/app
  /ocr/
    - image_processor.py      # Image enhancement and preprocessing
    - ocr_engine.py           # Text extraction with Tesseract
  /nlp/
    - keyword_extractor.py    # Keyword extraction and concept analysis
    - matcher.py              # Fuzzy and semantic matching
  /parsers/
    - question_parser.py      # Parse question papers
    - marking_scheme_parser.py # Parse marking schemes
    - answer_sheet_parser.py  # Parse student answers
  /scoring/
    - scoring_engine.py       # Scoring and evaluation logic
  /document_handlers/
    - pdf_handler.py          # PDF processing
    - docx_handler.py         # DOCX processing
  /routes/
    - upload.py               # File upload endpoints
    - evaluate.py             # Evaluation endpoints
  /utils/
    - logger.py               # Logging configuration
    - file_handler.py         # File utilities
  - config.py                 # Configuration settings
  - main.py                   # FastAPI application entry point
  - requirements.txt          # Python dependencies
\`\`\`

## Installation

1. **Clone the repository**
\`\`\`bash
git clone <repository-url>
cd answer-sheet-eval
\`\`\`

2. **Install dependencies**
\`\`\`bash
pip install -r requirements.txt
\`\`\`

3. **Install Tesseract OCR**
   - **Windows**: Download from https://github.com/UB-Mannheim/tesseract/wiki
   - **Linux**: `sudo apt-get install tesseract-ocr`
   - **macOS**: `brew install tesseract`

4. **Configure environment**
   - Update `config.py` with your settings
   - Adjust OCR settings, scoring thresholds, etc.

## API Endpoints

### Upload Endpoints

**Upload Question Paper**
\`\`\`
POST /api/upload-question-paper
Content-Type: multipart/form-data
Body: file (PDF, JPG, PNG, DOCX)
\`\`\`

**Upload Marking Scheme**
\`\`\`
POST /api/upload-marking-scheme
Content-Type: multipart/form-data
Body: file (PDF, JPG, PNG, DOCX)
\`\`\`

**Upload Answer Sheet**
\`\`\`
POST /api/upload-answer-sheet
Content-Type: multipart/form-data
Body: file (PDF, JPG, PNG)
\`\`\`

### Evaluation Endpoint

**Evaluate Answer Sheet**
\`\`\`
POST /api/evaluate
Content-Type: application/json
Body: {
  "question_paper_id": "file_id",
  "marking_scheme_id": "file_id",
  "answer_sheet_id": "file_id"
}
\`\`\`

Response:
\`\`\`json
{
  "status": "success",
  "evaluation": {
    "scores": {
      "Q1": {
        "score": 4.5,
        "out_of": 5,
        "percentage": 90.0,
        "matched_keywords": ["photosynthesis", "chloroplast"],
        "missing_keywords": ["glucose", "light"],
        "details": "Matched 2/4 keywords"
      }
    },
    "total_obtained": 7.5,
    "total_possible": 8,
    "percentage": 93.75,
    "grade": "A"
  }
}
\`\`\`

### Export Endpoint

**Export Results**
\`\`\`
GET /api/export/{evaluation_id}?format=json
\`\`\`

Supported formats: `json`, `csv`

## Running the Application

\`\`\`bash
python main.py
\`\`\`

The API will be available at `http://localhost:8000`

API documentation: `http://localhost:8000/docs`

## Running Tests

\`\`\`bash
python scripts/test_example.py
\`\`\`

## Configuration

Edit `config.py` to customize:

- **OCR Settings**: Language, PSM modes
- **NLP Settings**: Keyword extraction method, fuzzy matching threshold
- **Scoring**: Weights for keywords, diagrams, partial credit
- **File Limits**: Maximum upload size, allowed formats
- **Logging**: Log level and output file

## Key Components

### OCR Engine
- Image enhancement (denoising, contrast, skew correction)
- Text extraction with confidence scores
- Handwritten text specialized processing
- Diagram label extraction

### NLP Pipeline
- TF-IDF keyword extraction
- Frequency-based fallback
- WordNet synonym expansion
- Fuzzy string matching with FuzzyWuzzy

### Scoring Engine
- Keyword-based scoring
- Partial credit calculation
- Diagram requirement validation
- Grade calculation

## Future Enhancements

- Plagiarism detection
- Advanced diagram recognition (CNN-based)
- Database integration for persistent storage
- Batch processing support
- Machine learning-based scoring optimization
- Multi-language support
- Real-time feedback generation

## Dependencies

- **FastAPI**: Web framework
- **Tesseract**: OCR engine
- **OpenCV**: Image processing
- **NLTK**: Natural language processing
- **scikit-learn**: Machine learning utilities
- **FuzzyWuzzy**: Fuzzy string matching
- **python-docx**: DOCX parsing
- **PyPDF2**: PDF processing

## License

MIT License

## Support

For issues or questions, please refer to the documentation or open an issue in the repository.
