# Changelog

All notable changes to this project will be documented in this file.

## [0.1.0] - 2024-01-01

### Added - Initial Release

#### Backend Features
- FastAPI framework with async support
- PostgreSQL database with SQLAlchemy ORM
- JWT authentication with role-based access
- Document upload with multiple file format support
- OCR pipeline with PaddleOCR and Tesseract support
- Ollama integration for AI-powered data extraction
- Semantic field mapping with Sentence Transformers
- Field auto-mapping engine with confidence scoring
- Form creation and management APIs
- Form submission workflow
- Extraction logging and audit trails
- Comprehensive error handling

#### Frontend Features
- Next.js 15 with React
- TypeScript for type safety
- TailwindCSS for styling
- Authentication context (login/register)
- Form creation UI with dynamic field builder
- Document upload component
- Dashboard with tabbed navigation
- API client service with interceptors
- Form context management
- Responsive design

#### Database
- User management
- Form schema storage
- Document metadata
- Extraction results and logs
- Form submissions
- Field mappings

#### Docker Support
- Docker Compose for full stack
- PostgreSQL container
- Redis container
- FastAPI backend service
- Next.js frontend service

#### Documentation
- Comprehensive README
- API documentation
- Architecture guide
- Quick start guide

### Known Limitations

- Single Ollama instance (no horizontal scaling)
- Basic field mapping (no advanced ML algorithms)
- No real-time notifications
- No form versioning UI
- Limited to single server deployment

### Future Roadmap

- [ ] Celery integration for async processing
- [ ] WebSocket support for real-time updates
- [ ] Form versioning and rollback
- [ ] Advanced field validations
- [ ] PDF signature field support
- [ ] Multi-language OCR support
- [ ] Custom LLM prompt templates
- [ ] Bulk document processing
- [ ] Export to CSV/Excel
- [ ] Mobile app support
- [ ] Kubernetes deployment
- [ ] Advanced analytics and reporting

---

## Contributing

See README.md for contribution guidelines

## License

MIT License
