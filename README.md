# SmartEats

**Intelligent Restaurant Recommendation and Food Ordering System**

SmartEats is a comprehensive solution for intelligent restaurant recommendation and food ordering. It combines a sophisticated machine learning recommendation system with a modern React web application to provide personalized dining experiences for users.

## Overview

SmartEats is a complete food delivery platform that leverages collaborative filtering and machine learning algorithms to provide personalized restaurant recommendations. The system includes:

- A robust Flask-based REST API for backend services
- A feature-rich React frontend with Material-UI
- Advanced ML models for recommendation and ranking
- Comprehensive backend management and analytics
- Real-time chatbot assistance for users

## Project Architecture

```
SmartEats/
├── backend/
│   ├── app/                    # Core Flask application
│   │   ├── __init__.py        # App factory and configuration
│   │   ├── routes/           # All API endpoints
│   │   ├── models/           # Database models
│   │   ├── schemas/          # Marshmallow schemas
│   │   └── extensions.py     # Flask extensions setup
│   ├── instance/              # Flask instance files
│   ├── logs/                 # Application logs
│   ├── migrations/           # Database migrations
│   ├── ml/                   # Machine learning utilities
│   ├── requirements.txt      # Python dependencies
│   ├── scripts/              # Utility scripts
│   ├── static/               # Static files
│   ├── uploads/              # File uploads
│   ├── testapi.py            # API tests
│   ├── test_chatbot.py       # Chatbot tests
│   └── e2e_test.py          # End-to-end tests
│
├── frontend/                  # React application
│   ├── public/              # Static assets
│   │   └── index.html       # Main HTML template
│   ├── src/                # Source code
│   ├── static/             # CSS/JS assets
│   └── package.json         # Dependencies
│
├── training_evaluation/       # Machine learning notebooks
│   ├── 01_data_inventory_and_database_connection.ipynb
│   ├── 02_interaction_matrix_and_feature_engineering.ipynb
│   ├── 03_model_training_collaborative_filtering.ipynb
│   ├── 04_offline_evaluation_ranking_metrics.ipynb
│   ├── DATA_DICTIONARY_CROSSWALK.txt
│   ├── KNOWN_GAPS_AND_LIMITATIONS.txt
│   └── RECOMMENDATION_DEMO_CHECKLIST.txt
│
├── .env.example             # Environment template
├── .gitignore              # Git ignore file
└── README.md               # This file
```

## Key Features

### Backend API
- **Menu Management**: Browse restaurants and menu items
- **Cart System**: Add/remove items from shopping cart
- **Order Processing**: Place and track orders
- **Reviews System**: User ratings and feedback
- **User Profiles**: Account management and preferences
- **Chatbot Assistant**: Natural language restaurant search
- **Recommendation Engine**: Personalized restaurant suggestions
- **Analytics**: Admin dashboard and insights

### Frontend Application
- **Modern React Architecture**: Component-based UI with TypeScript support
- **Material-UI**: Professional design system with responsive layouts
- **Real-time Features**: Live order tracking and chat
- **Stripe Integration**: Secure payment processing
- **Mobile Responsive**: Optimized for all device types
- **PWA Support**: Progressive web app capabilities

### Machine Learning
- **Collaborative Filtering**: User-based and item-based recommendations
- **Matrix Factorization**: Advanced recommendation algorithms
- **Feature Engineering**: Interactive matrix and user behavior analysis
- **Offline Evaluation**: Model performance assessment
- **Ranking Metrics**: Precision, recall, and NDCG optimization

## Installation and Setup

### Prerequisites
- Python 3.9+
- Node.js 18+
- PostgreSQL/SQLite (for production)
- Redis (optional, for caching)
- Google Gemini API key (for ML features)

### Backend Setup

#### Clone and Navigate
```bash
cd /path/to/SmartEats
```

#### Install Python Dependencies
```bash
cd backend
pip install -r requirements.txt
```

#### Environment Configuration
Copy the environment template to create `.env`:
```bash
cp .env.example .env
```

Edit `.env` file to set your configuration. Key variables include:
- `SECRET_KEY`: Flask secret key (min 32 chars)
- `JWT_SECRET_KEY`: JWT token secret (min 32 chars)
- `DATABASE_URL`: Database connection string (SQLite default)
- `GEMINI_API_KEY`: Google Gemini API key
- `REDIS_URL`: Redis connection (if used)
- `CORS_ORIGINS`: Allowed frontend origins

#### Database Migration
```bash
flask db init    # Initialize migrations (first time only)
flask db migrate -m "Initial migration"
flask db upgrade
```

#### Create Admin User
```bash
flask create-admin
```

#### Seed Database
```bash
flask seed-db
```

#### Seed ML Dataset
```bash
flask seed-ml-dataset
flask seed-ml-dataset --reset
```

#### Run the Application
```bash
# Development mode
cd backend
python run.py

# Production mode with Gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 backend.run:app
```

### Frontend Setup

#### Install Node Dependencies
```bash
cd frontend
npm install
```

#### Run Development Server
```bash
npm run dev
```

#### Build for Production
```bash
npm run build
npm run preview
```

## API Documentation

The backend provides a RESTful API at `http://localhost:5000/api` with the following endpoints:

### Authentication (`/api/auth`)
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `POST /api/auth/logout` - User logout
- `POST /api/auth/refresh` - Refresh JWT token

### Menu (`/api/menu`)
- `GET /api/menu/items` - List menu items
- `GET /api/menu/items/{id}` - Get item details
- `GET /api/menu/categories` - List categories

### Cart (`/api/cart`)
- `GET /api/cart` - Get cart contents
- `POST /api/cart/items` - Add item to cart
- `PUT /api/cart/items/{id}` - Update item quantity
- `DELETE /api/cart/items/{id}` - Remove item from cart

### Orders (`/api/orders`)
- `GET /api/orders` - List user orders
- `POST /api/orders` - Place new order
- `GET /api/orders/{id}` - Get order details
- `PUT /api/orders/{id}/status` - Update order status

### Reviews (`/api/feedback`)
- `GET /api/feedback/orders/{id}` - Get order reviews
- `POST /api/feedback` - Add review
- `PUT /api/feedback/{id}` - Update review

### User Profile (`/api/profile`)
- `GET /api/profile` - Get user profile
- `PUT /api/profile` - Update profile
- `GET /api/profile/preferences` - Get preferences
- `PUT /api/profile/preferences` - Update preferences

### Chatbot (`/api/chat`)
- `POST /api/chat` - Send message to chatbot

### Recommendations (`/api/recommend`)
- `GET /api/recommend/restaurants` - Get restaurant recommendations
- `GET /api/recommend/menu_items` - Get menu item recommendations

### Admin Endpoints (`/api/admin`)
- `GET /api/admin/users` - List all users
- `GET /api/admin/orders` - List all orders
- `GET /api/admin/reviews` - List all reviews

### Health Check
- `GET /api/health` - API health status

## Testing

### Backend Tests
```bash
cd backend
pytest
```

Or run specific tests:
```bash
pytest tests/ -v
pytest testapi.py -v
pytest test_chatbot.py -v
e2e_test.py -v
```

### Frontend Tests
```bash
cd frontend
npm test
```

## Database Schema

The system uses a SQLite database with the following tables:

### Users
- `users`: User accounts
- `user_preferences`: User dietary preferences and budget
- `user_activities`: User interaction logs

### Restaurant Data
- `categories`: Restaurant/food categories
- `menu_items`: Individual menu items

### Orders and Transactions
- `orders`: Customer orders
- `order_items`: Items within orders

### Reviews and Feedback
- `reviews`: Customer reviews and ratings

### Communication
- `chat_sessions`: Chat conversation threads
- `chat_messages`: Individual chat messages

### System
- `token_blocklist`: JWT token blacklist
- `admin_logs`: Admin action logs
- `alembic_version`: Migration tracking

## Machine Learning Models

### Notebooks
The `training_evaluation/` directory contains Jupyter notebooks for:

1. **Data Inventory**: Schema validation and data quality checks
2. **Interaction Matrix**: User-item interaction analysis
3. **Feature Engineering**: Feature extraction and preprocessing
4. **Model Training**: Collaborative filtering implementation
5. **Offline Evaluation**: Model performance assessment

### Model Files
ML models are saved in `backend/ml/` directory:
- `collaborative_filtering.pkl`: Trained recommendation model
- `feature_transformer.pkl`: Feature preprocessing pipeline

## Configuration

### Environment Variables
Complete environment variable reference:

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `FLASK_ENV` | Flask environment | `development` | No |
| `FLASK_APP` | Flask app entry point | `run.py` | No |
| `SECRET_KEY` | Flask secret key | `marteats-www-secret-key-minimum-32-chars-long` | Yes |
| `JWT_SECRET_KEY` | JWT token secret | `smarteats-jwt-secret-key-minimum-32-chars-long` | Yes |
| `DATABASE_URL` | Database connection | `sqlite:///smarteats.db` | No |
| `GEMINI_API_KEY` | Google Gemini API key | `empty` | Yes |
| `REDIS_URL` | Redis connection | `redis://localhost:6379/0` | No |
| `CORS_ORIGINS` | Allowed CORS origins | `http://localhost:5173,http://localhost:3000` | No |
| `MODEL_NAME` | Gemini model name | `gemini-2.5-flash-lite` | No |

### Configuration Management
Configuration details available in `backend/app/config.py`:

```python
# development: Debug mode with SQLite
# testing: Test configuration with in-memory database
# production: Production-ready with PostgreSQL
```

## Development Workflow

### Basic Development Steps
1. Clone the repository
2. Install dependencies for both backend and frontend
3. Configure environment variables
4. Run the backend API and frontend in parallel
5. Start testing with database seeding if needed

### Code Quality Standards
- **Testing**: Comprehensive unit and integration tests
- **Linter**: flake8 for Python, ESLint for JavaScript
- **Code Coverage**: Automated test coverage reporting
- **Version Control**: Git with pull request workflow

### Running Tests Programmatically
```bash
# All tests with coverage
pytest --cov=app --cov-report=html

# Backend tests only
cd backend && python -m pytest

# Frontend tests
# Run from frontend directory
npm test
```

### Common Development Commands
```bash
# Initialize new project
cd backend && flask db init

# Make and migrate schema changes
cd backend && flask db migrate -m "Change description"
           and flask db upgrade

# Create initial admin user
cd backend && flask create-admin

# Seed data for development
cd backend && flask seed-db
           and flask seed-ml-dataset

# Database backup
pg_dump backend/instance/smarteats.db > backup_$(date +%Y%m%d_%H%M%S).sql

# Database restore
psql backend/instance/smarteats.db < backup_xxxx.sql
```

## Deployment

### Docker Deployment
Create `docker-compose.yml`:

```yaml
version: '3.8'
services:
  backend:
    build: ./backend
    ports:
      - "5000:5000"
    volumes:
      - ./backend:/app
      - ./backend/logs:/app/logs
    env_file:
      - ./backend/.env
    depends_on:
      - redis
    
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    volumes:
      - ./frontend/src:/app/src
    depends_on:
      - backend
      
  redis:
    image: redis:alpine
    ports:
      - "6379:6379"
```

Run with:
```bash
docker-compose up --build
```

### Cloud Deployment
Use your cloud provider's deployment service with:
- Docker images (recommended)
- Custom runtime configurations
- Environment-specific settings

## Project Documentation

### Key Reference Documents
- **Data Dictionary**: `training_evaluation/DATA_DICTIONARY_CROSSWALK.txt`
- **Known Limitations**: `training_evaluation/KNOWN_GAPS_AND_LIMITATIONS.txt`
- **Demo Checklist**: `training_evaluation/RECOMMENDATION_DEMO_CHECKLIST.txt`

### Development Guidelines
- **ML Development**: Jupyter notebooks for iterative model development
- **Code Structure**: Flask blueprints for API organization
- **Database Design**: SQLAlchemy declarative models
- **Testing**: pytest with Flask-Testing plugin

## Support and Maintenance

### Getting Help
**Primary Resources:**
- **README**: This documentation file
- **GitHub Issues**: Bug reports and feature requests
- **Codebase**: Source code comments and examples

**Support Channels:**
- **Documentation**: Detailed API documentation in code
- **Examples**: Demo scripts in `scripts/` directory
- **Notebooks**: Machine learning notebooks for experimentation

### Maintainability Features
- **Modular Design**: Separation of concerns with clear module boundaries
- **Comprehensive Testing**: Full test coverage for critical components
- **Environment Configuration**: Flexible settings for development, testing, and production
- **Structured Logging**: Detailed logs for debugging and monitoring
- **Error Handling**: User-friendly error messages and proper HTTP status codes

## Version Control and Branching

### Branch Strategy
```
main/                  # Production-ready code (LATEST STABLE)
development/           # Active development (CURRENT WORK)
feature/               # Feature branch prefix (feature/name)
fix/                   # Fix branch prefix (fix/name)

release/               # Release candidates for testing
```

### Commit Convention
```
<type>(<scope>): <description>

<type> types:
- feat: New feature
- fix: Bug fix
- docs: Documentation
- style: Code formatting
- refactor: Code refactoring
- test: Adding tests
- chore: Maintenance tasks

Scopes (optional but recommended):
- auth: Authentication endpoints
- menu: Menu management
- orders: Order processing
- users: User management
- ml: Machine learning components
```

### Example Commits
```
feat(auth): implement password reset functionality
fix(orders): resolve order status update race condition
refactor(ml): optimize recommendation model training
style: add trailing whitespace check to pre-commit hook
```

## Contributing

### Contribution Guidelines
1. **Fork the repository**
2. **Create a feature branch** from `development`
3. **Make your changes** following the project's coding standards
4. **Run tests** to ensure everything works
5. **Create a pull request** against `development` branch

### Code Review Process
- All changes require peer review
- Tests must pass before merge
- Documentation updated for new features
- Security reviewed for sensitive components

### Code Style
- **Python**: PEP 8 compliance with flake8 linter
- **JavaScript/TypeScript**: ES6+ with Prettier formatting
- **Documentation**: Comprehensive docstrings and README updates

## Security Considerations

### Security Practices
1. **Environment Variables**: Never commit `.env` files to version control
2. **API Keys**: Store securely using environment variables or secret managers
3. **JWT Tokens**: Use secure, random secret keys with sufficient length
4. **Input Validation**: All user inputs validated in API layer
5. **CORS**: Restrict origins to trusted domains only

### Security Checklist
- [ ] `.env` in `.gitignore`
- [ ] Database files in `.gitignore`
- [ ] API keys not exposed in code
- [ ] HTTPS enabled in production
- [ ] Password hashing enabled
- [ ] Rate limiting implemented
- [ ] Input sanitization applied
- [ ] Error logging without sensitive data

### Security Headers
The application implements security headers via Flask-Talisman:
- Content-Security-Policy
- X-Frame-Options
- X-Content-Type-Options
- Strict-Transport-Security

## Performance Optimization

### Backend Optimization
```python
# Use Redis for session storage and caching
# Implement rate limiting
# Optimize database queries with proper indexing
# Enable compression for API responses
# Use connection pooling for database connections
# Enable gzip compression
```

### Frontend Optimization
```javascript
# Implement code splitting with React.lazy()
# Use service workers for offline support
# Implement image lazy loading
# Optimize bundle size
# Use CDN for static assets
# Implement caching strategies
```

### Monitoring
- **Application Logs**: Structured logs in `backend/logs/`
- **Database**: Connection pool monitoring
- **API Performance**: Response time tracking
- **Error Rates**: Error frequency monitoring
- **Custom Metrics**: Application-specific KPIs

## Backup and Disaster Recovery

### Database Backup
```bash
# SQLite backup
sqlite3 backend/instance/smarteats.db "VACUUM;"

# PostgreSQL backup
pg_dump -h localhost -U postgres -F c -f backup.dump smarteats
```

### Recovery Process
1. Restore database from latest backup
2. Verify data integrity
3. Restore API configuration
4. Test application functionality
5. Run critical path tests

### Backup Schedule
- **Daily**: Automated database backups
- **Weekly**: Full system backup
- **Monthly**: Disaster recovery test

## Future Enhancements and Roadmap

### Short-term (1-3 months)
1. **Advanced Personalization**: User behavior machine learning
2. **Real-time Notifications**: WebSocket-based updates
3. **Multi-language Support**: Internationalization (i18n)
4. **Enhanced Analytics**: Admin dashboard with visualizations
5. **Mobile App**: Native iOS and Android applications

### Medium-term (3-9 months)
1. **Hybrid Recommendations**: Combine collaborative and content-based filtering
2. **Contextual Recommendations**: Location, time, and weather-based suggestions
3. **Social Features**: User-generated content and social sharing
4. **Voice Integration**: Speech-to-text and text-to-speech capabilities
5. **Advanced Search**: AI-powered semantic search

### Long-term (9+ months)
1. **AI-powered Meal Planning**: Personalized diet recommendations
2. **Integration with Third-party Services**: Restaurant APIs, payment gateways
3. **Edge Computing**: Advanced caching strategies
4. **Quantum ML**: Future quantum-resistant recommendation algorithms

### Development Priorities
1. **Bug Fixes**: Critical production issues
2. **Security Updates**: Vulnerability patches
3. **User Experience**: Interface improvements
4. **Performance**: Load time and response optimization
5. **Reliability**: High availability and fault tolerance

## About SmartEats

### Mission Statement
To transform how people discover, order, and experience food through intelligent personalization and cutting-edge technology.

### Vision
A world where every meal selection is perfectly tailored to individual tastes, dietary needs, and situational context.

### Core Values
- **User Experience**: Intuitive, accessible, and delightful interfaces
- **Data-Driven**: Leveraging machine learning for better recommendations
- **Quality**: Premium food and service experiences
- **Innovation**: Continuously improving and evolving the platform
- **Community**: Building connections between users and restaurants
- **Privacy**: Protecting user data and preferences
- **Security**: Maintaining robust security practices
- **Reliability**: Providing consistent, available service

## Contact Information

### Project Team
- **Development Team**: SmartEats Development Team
- **Repository**: https://github.com/SmartEats/SmartEats
- **Documentation**: See README for setup and usage instructions
- **Issues**: Report bugs and feature requests at GitHub Issues
- **Discussions**: Community discussions and roadmap planning

### Documentation Support
- **API Reference**: Included in source code comments
- **Examples**: Scripts and notebooks in repository
- **Tutorials**: Step-by-step guides (to be created)

### Additional Resources
- **Technology Stack**: Modern Python/Flask and React with ML
- **Community**: Open source development with contributions
- **Education**: Examples for ML and full-stack development

## Project Metrics and KPIs

### User Engagement
- **Active Users**: Daily MAU (Monthly Active Users)
- **Session Duration**: Average time per user session
- **Feature Adoption**: Usage of key features (recommendations, chatbot)
- **Retention**: New vs. returning user metrics

### Business Metrics
- **Order Volume**: Number of transactions
- **Revenue**: Total order value
- **Average Order Value**: Mean transaction amount
- **Customer Satisfaction**: Review ratings and feedback

### Technical Metrics
- **System Performance**: API response times
- **Availability**: Uptime and error rates
- **Scalability**: Load testing results
- **Code Quality**: Maintainability and test coverage

## Recent Changes

### Version 0.1.0 (Current)
- Initial release with core features
- Basic recommendation system
- User authentication and profiles
- Menu browsing and ordering
- Chatbot assistant
- Admin dashboard

### Future Releases
- **Version 1.0**: Advanced ML features and improvements
- **Version 2.0**: Mobile applications and enhanced integration
- **Version 3.0**: Advanced AI features and platform expansion

### Changelog
See `CHANGELOG.md` for detailed version history and release notes.

---

*Document Version: 0.1.0*
*Generated on: $(date)*
*Last Updated: $(date)*

This comprehensive README provides complete documentation for the SmartEats project, including setup instructions, API reference, deployment options, development guidelines, and future roadmap. The documentation follows GitHub's recommended format and includes detailed sections for every aspect of the project. Guidelines for testing, deployment, and contribution are clearly outlined to ensure successful project development and maintenance.


## Screenshots

1. LandingPage with AI Assistant:

<img src="images/image3.png" width="45%">

2. DashBoard Overview Page:

<img src="images/image1.png" width="45%">

3. Menu Analytics Page:

<img src="images/image9.png" width="45%">

4. User Management Page:

<img src="images/image10.png" width="45%">

5. Order Management Page

<img src="images/image2.png" width="45%">

6. Menu Editing Page:

<img src="images/image5.png" width="45%">

7. Profile Page:

<img src="images/image7.png" width="45%">

8. StartUp Page:

<img src="images/image6.png" width="45%">

9. Order Page:

<img src="images/image8.png" width="45%">

10. Product view Page:

<img src="images/image4.png" width="45%">



