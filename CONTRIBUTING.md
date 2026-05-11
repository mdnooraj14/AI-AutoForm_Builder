# Contributing to Autoform Builder

Thank you for considering contributing to Autoform Builder! Here's how you can help:

## Code of Conduct

Be respectful and constructive in all interactions.

## Ways to Contribute

### 1. Report Bugs
- Check if bug already exists
- Include steps to reproduce
- Provide expected vs actual behavior
- Include environment details

### 2. Suggest Features
- Describe the use case
- Explain why it's needed
- Provide mockups/examples if applicable

### 3. Submit Code
- Fork the repository
- Create feature branch: `git checkout -b feature/my-feature`
- Follow code style guidelines
- Add tests for new functionality
- Commit with clear messages
- Submit pull request

## Development Setup

```bash
# Clone your fork
git clone https://github.com/your-username/autoform-builder.git
cd autoform-builder

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r backend/requirements.txt
cd frontend && npm install

# Set up pre-commit hooks
# pre-commit install (if using pre-commit)
```

## Code Style

### Backend (Python)
- Follow PEP 8
- Use Black for formatting: `black .`
- Use type hints
- Docstrings for functions/classes

### Frontend (TypeScript/React)
- Use Prettier: `npx prettier --write .`
- Follow ESLint rules: `npm run lint`
- Use functional components with hooks
- Add TypeScript types for all variables

## Testing

### Backend
```bash
cd backend
pytest
```

### Frontend
```bash
cd frontend
npm test
```

## Pull Request Process

1. Update documentation if needed
2. Add tests for new functionality
3. Ensure all tests pass
4. Update CHANGELOG.md
5. Create descriptive pull request title
6. Link related issues
7. Wait for review

## Commit Messages

Use clear, descriptive commit messages:

```
feat: add field mapping feature
fix: resolve OCR timeout issue
docs: update API documentation
refactor: simplify extraction logic
test: add extraction service tests
```

## Issues & Discussions

- Bug reports: https://github.com/yourusername/autoform-builder/issues
- Feature requests: https://github.com/yourusername/autoform-builder/discussions
- Q&A: https://github.com/yourusername/autoform-builder/discussions

## Licensing

By contributing, you agree your code will be licensed under MIT License.

Thank you! 🙏
