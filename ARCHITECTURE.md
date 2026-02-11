# Medical Prescription Analyzer - Architecture

## Overview

The Medical Prescription Analyzer has been refactored to use a modern **FastAPI + Streamlit** architecture, providing better performance, scalability, and user experience.

## Architecture Diagram

```
┌─────────────────┐    HTTP/REST    ┌─────────────────┐
│   Streamlit     │◄──────────────►│   FastAPI       │
│   Frontend      │                 │   Backend       │
│   (Port 8501)   │                 │   (Port 8000)   │
└─────────────────┘                 └─────────────────┘
         │                                   │
         │                                   │
         ▼                                   ▼
┌─────────────────┐                 ┌─────────────────┐
│   User          │                 │   Core          │
│   Interface     │                 │   Engine        │
└─────────────────┘                 └─────────────────┘
                                             │
                                             ▼
                                    ┌─────────────────┐
                                    │   IBM           │
                                    │   Watsonx.ai    │
                                    │   (Optional)    │
                                    └─────────────────┘
```

## Components

### 1. Frontend (Streamlit)
- **File**: `frontend/streamlit_app.py`
- **Port**: 8501
- **Features**:
  - Interactive prescription analysis
  - Drug database management
  - Real-time API communication
  - Modern, responsive UI
  - Sample prescriptions
  - Health monitoring

### 2. Backend (FastAPI)
- **File**: `backend/main.py`
- **Port**: 8000
- **Features**:
  - RESTful API endpoints
  - Automatic API documentation
  - Prescription analysis engine
  - Drug database management
  - IBM Watsonx.ai integration
  - Error handling and logging

### 3. Core Engine
- **File**: `medical_prescription_analyzer.py`
- **Components**:
  - `PrescriptionParser`: Text parsing
  - `DrugDatabase`: Data management
  - `PrescriptionValidator`: Validation logic
  - `WatsonxAnalyzer`: AI integration
  - `MedicalPrescriptionAnalyzer`: Main orchestrator

### 4. API Client
- **File**: `api_client.py`
- **Purpose**: Python client for API interaction
- **Features**: Easy-to-use methods for all endpoints

## API Endpoints

### Core Endpoints
- `GET /` - API information
- `GET /health` - Health check
- `POST /analyze` - Prescription analysis
- `GET /drugs` - List all drugs
- `POST /drugs` - Add new drug
- `GET /drugs/{name}` - Get specific drug
- `DELETE /drugs/{name}` - Delete drug
- `GET /stats` - Database statistics

### Request/Response Examples

#### Analyze Prescription
```bash
POST /analyze
{
  "prescription_text": "Patient: John Doe\nDoctor: Dr. Smith\nRx: Amoxicillin 500mg twice daily"
}
```

#### Response
```json
{
  "prescription": {
    "patient_name": "John Doe",
    "doctor_name": "Dr. Smith",
    "medications": [...]
  },
  "validation": {
    "is_valid": true,
    "warnings": [...],
    "errors": [...]
  },
  "ai_analysis": {...}
}
```

## File Structure

```
medical-prescription-analyzer/
├── backend/
│   └── main.py                 # FastAPI backend
├── frontend/
│   └── streamlit_app.py        # Streamlit frontend
├── medical_prescription_analyzer.py  # Core engine
├── api_client.py               # API client
├── start_app.py               # Start both services
├── start_backend.py           # Start backend only
├── start_frontend.py          # Start frontend only
├── requirements.txt           # Dependencies
└── README.md                  # Documentation
```

## Getting Started

### 1. Quick Start
```bash
python start_app.py
```
- Backend: http://localhost:8000
- Frontend: http://localhost:8501
- API Docs: http://localhost:8000/docs

### 2. Individual Services
```bash
# Backend only
python start_backend.py

# Frontend only (requires backend)
python start_frontend.py
```

### 3. API Client
```python
from api_client import PrescriptionAnalyzerClient
client = PrescriptionAnalyzerClient()
result = client.analyze_prescription("...")
```

## Benefits of New Architecture

### Performance
- **FastAPI**: High-performance async API
- **Streamlit**: Efficient reactive UI
- **Separation of concerns**: Better resource management

### Scalability
- **Microservices**: Independent scaling
- **API-first**: Easy integration with other systems
- **Stateless**: Better horizontal scaling

### Developer Experience
- **Auto-generated docs**: FastAPI provides interactive API docs
- **Type safety**: Pydantic models for validation
- **Hot reload**: Development-friendly
- **Clear separation**: Frontend and backend can be developed independently

### User Experience
- **Modern UI**: Streamlit provides beautiful, responsive interface
- **Real-time updates**: Live analysis results
- **Interactive features**: Better user engagement
- **Mobile-friendly**: Responsive design

## Configuration

### Environment Variables
```env
WATSONX_API_KEY=your_api_key
WATSONX_PROJECT_ID=your_project_id
WATSONX_SPACE_ID=your_space_id
API_BASE_URL=http://localhost:8000
```

### Backend Configuration
- Host: 0.0.0.0
- Port: 8000
- Auto-reload: Enabled in development
- CORS: Enabled for all origins

### Frontend Configuration
- Host: 0.0.0.0
- Port: 8501
- Auto-refresh: Enabled
- Usage stats: Disabled

## Monitoring and Health Checks

### Health Endpoints
- `GET /health` - Backend health status
- Frontend health check via API calls

### Logging
- Backend: Uvicorn + FastAPI logging
- Frontend: Streamlit logging
- Core engine: Python logging

### Error Handling
- Backend: HTTP status codes + error messages
- Frontend: User-friendly error displays
- API client: Exception handling

## Future Enhancements

### Planned Features
- [ ] Authentication and authorization
- [ ] Database persistence (PostgreSQL)
- [ ] Caching layer (Redis)
- [ ] Docker containerization
- [ ] Kubernetes deployment
- [ ] Monitoring and metrics
- [ ] Rate limiting
- [ ] API versioning

### Scalability Improvements
- [ ] Load balancing
- [ ] Database sharding
- [ ] Microservices decomposition
- [ ] Message queues
- [ ] Event-driven architecture
