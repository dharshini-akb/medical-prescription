# Medical Prescription Analyzer

A comprehensive AI-powered system for analyzing and validating medical prescriptions using IBM Watsonx.ai Granite models. This project was built for the CognitiveX GenAI Hackathon and helps patients, doctors, and pharmacists by validating prescribed medicines against a curated dataset of standard drugs, dosages, and alternatives.

## Features

- **Prescription Parsing**: Automatically extracts medication details from prescription text
- **Drug Database Validation**: Validates medications against a comprehensive drug database
- **Drug Interaction Checking**: Identifies potential drug interactions and contraindications
- **AI-Powered Analysis**: Uses IBM Watsonx.ai for advanced prescription analysis
- **Web Interface**: User-friendly web application for easy prescription analysis
- **Comprehensive Logging**: Detailed logging for debugging and monitoring

## Architecture

The system uses a modern **FastAPI + Streamlit** architecture:

### Backend (FastAPI)
- **PrescriptionParser**: Extracts structured data from prescription text
- **DrugDatabase**: Manages the drug database with medication information
- **PrescriptionValidator**: Validates prescriptions and checks for issues
- **WatsonxAnalyzer**: Integrates with IBM Watsonx.ai for AI analysis
- **MedicalPrescriptionAnalyzer**: Main orchestrator class
- **FastAPI REST API**: High-performance API with automatic documentation

### Frontend (Streamlit)
- **Interactive Web Interface**: Modern, responsive UI
- **Real-time Analysis**: Live prescription analysis
- **Drug Database Management**: Add, view, and manage drugs
- **API Integration**: Seamless communication with FastAPI backend

## Installation

### Prerequisites

- Python 3.8 or higher
- IBM Cloud account with Watsonx.ai access
- Git

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd medical-prescription-analyzer
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   Create a `.env` file in the project root:
   ```env
   WATSONX_API_KEY=your_api_key_here
   WATSONX_PROJECT_ID=your_project_id_here
   WATSONX_SPACE_ID=your_space_id_here
   SECRET_KEY=your_secret_key_here
   ```

5. **Initialize the drug database**
   ```bash
   python initialize_database.py
   ```

## Usage

### Quick Start (Recommended)

1. **Start both backend and frontend**
   ```bash
   python start_app.py
   ```

2. **Access the application**
   - **Frontend**: http://localhost:8501
   - **Backend API**: http://localhost:8000
   - **API Documentation**: http://localhost:8000/docs

### Individual Services

#### Backend Only
```bash
python start_backend.py
```
- API available at: http://localhost:8000
- Documentation: http://localhost:8000/docs

#### Frontend Only
```bash
python start_frontend.py
```
- Frontend available at: http://localhost:8501
- (Requires backend to be running)

### Web Application Features

1. **Prescription Analysis**
   - Enter prescription text
   - View real-time analysis results
   - See validation warnings and errors
   - Get AI-powered recommendations

2. **Drug Database Management**
   - Browse existing drugs
   - Add new drugs
   - Search and filter drugs
   - View drug interactions

### Command Line Interface

```bash
python medical_prescription_analyzer.py
```

### Programmatic Usage

```python
from medical_prescription_analyzer import MedicalPrescriptionAnalyzer

# Initialize analyzer
analyzer = MedicalPrescriptionAnalyzer(
    api_key="your_api_key",
    project_id="your_project_id"
)

# Analyze prescription
prescription_text = """
Patient: John Doe
Doctor: Dr. Smith
Date: 12/15/2024

Rx:
1. Amoxicillin 500mg - Take twice daily for 7 days with food
2. Ibuprofen 200mg - Take as needed for pain
"""

results = analyzer.analyze_prescription(prescription_text)
print(results)
```

## API Endpoints

### FastAPI Backend

- `GET /` - Root endpoint with API info
- `GET /health` - Health check endpoint
- `POST /analyze` - Analyze prescription text
- `GET /drugs` - Get all drugs in database
- `POST /drugs` - Add new drug to database
- `GET /drugs/{name}` - Get specific drug
- `DELETE /drugs/{name}` - Delete drug
- `GET /stats` - Get database statistics

### Example API Usage

```bash
# Analyze prescription
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"prescription_text": "Patient: John Doe\nDoctor: Dr. Smith\nRx: Amoxicillin 500mg twice daily"}'

# Get drug database
curl http://localhost:8000/drugs

# Get API documentation
open http://localhost:8000/docs
```

### Python API Client

```python
from api_client import PrescriptionAnalyzerClient

client = PrescriptionAnalyzerClient("http://localhost:8000")

# Analyze prescription
result = client.analyze_prescription("Patient: John Doe\nRx: Amoxicillin 500mg")

# Get all drugs
drugs = client.get_drugs()
```

## Testing

Run the test suite:

```bash
python test_analyzer.py
```

Or use pytest:

```bash
pytest test_analyzer.py -v
```

## Configuration

The application can be configured through environment variables or the `config.py` file:

- `WATSONX_API_KEY`: IBM Watsonx.ai API key
- `WATSONX_PROJECT_ID`: IBM Watsonx.ai project ID
- `WATSONX_SPACE_ID`: IBM Watsonx.ai space ID (optional)
- `SECRET_KEY`: Flask secret key
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)
- `MAX_PRESCRIPTION_LENGTH`: Maximum prescription text length

## Drug Database

The system includes a comprehensive drug database with information about:

- Generic and brand names
- Drug classes and descriptions
- Maximum dosages
- Contraindications
- Side effects
- Drug interactions

### Adding New Drugs

```python
analyzer = MedicalPrescriptionAnalyzer()
analyzer.add_drug_to_database("drug_name", {
    "generic_name": "Generic Name",
    "drug_class": "Drug Class",
    "description": "Description",
    "max_dosage": "1000",
    "contraindications": ["contraindication1", "contraindication2"],
    "side_effects": ["side_effect1", "side_effect2"],
    "drug_interactions": ["interaction1", "interaction2"]
})
```

## Sample Prescriptions

The `samples/` directory contains example prescription files for testing:

- `sample_prescription_1.txt` - Simple antibiotic prescription
- `sample_prescription_2.txt` - Diabetes and hypertension management
- `sample_prescription_3.txt` - Cardiac medication prescription

## Error Handling

The system includes comprehensive error handling:

- Input validation
- Database connection errors
- Watsonx.ai API errors
- Prescription parsing errors
- Network connectivity issues

## Logging

The application uses Python's logging module with configurable levels:

- DEBUG: Detailed information for debugging
- INFO: General information about program execution
- WARNING: Warning messages for potential issues
- ERROR: Error messages for serious problems

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Run the test suite
6. Submit a pull request

## Acknowledgments

- IBM Watsonx.ai for providing the AI capabilities
- CognitiveX for organizing the GenAI Hackathon
- The medical community for providing valuable feedback

## Support

For support and questions:

1. Check the documentation
2. Run the test suite to identify issues
3. Check the logs for error messages
4. Create an issue in the repository

## Roadmap

Future enhancements planned:

- [ ] Image-based prescription analysis (OCR)
- [ ] Multi-language support
- [ ] Advanced drug interaction algorithms
- [ ] Integration with electronic health records
- [ ] Mobile application
- [ ] Real-time prescription monitoring
- [ ] Machine learning model improvements
