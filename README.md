# 🎯 Portfolio Site

A full-stack personal portfolio website built with Flask, MySQL, and Docker. Showcase your professional experience, hobbies, travels, and connect with visitors through an interactive timeline.

**Live Example:** Check out the deployment to see it in action!

## ✨ Features

- **📝 Personal Profile Page** - Display work experience, education, and professional background
- **🗺️ Interactive Travel Map** - Visualize travels using Google Maps
- **🎨 Hobbies Showcase** - Share your interests and passions
- **💬 Timeline/Guestbook** - Interactive timeline where visitors can leave messages and comments
- **📱 Responsive Design** - Works perfectly on desktop, tablet, and mobile devices
- **🐳 Docker Support** - Easy containerization for production deployment
- **🔐 Secure** - Input validation and CORS protection
- **📊 REST API** - Built-in API endpoints for programmatic access
- **🏥 Health Checks** - Monitoring and health status endpoints

## 🛠️ Tech Stack

| Component            | Technology                      |
| -------------------- | ------------------------------- |
| **Backend**          | Flask 2.0.1 (Python)            |
| **Database**         | MySQL 8.0 / SQLite (testing)    |
| **ORM**              | Peewee 3.14.10                  |
| **Frontend**         | HTML5, CSS3, Vanilla JavaScript |
| **Containerization** | Docker & Docker Compose         |
| **Environment**      | Python 3.9-3.11                 |

## 📁 Project Structure

```
portfolio-site/
├── app/
│   ├── __init__.py           # Flask app initialization & routes
│   ├── data/                 # JSON data files
│   │   ├── about.json        # Homepage content
│   │   ├── footer.json       # Footer links
│   │   ├── hobbies.json      # Hobbies list
│   │   ├── map.json          # Travel locations
│   │   └── profile.json      # Work experience & education
│   ├── static/               # Static assets
│   │   ├── img/              # Images (avatar, etc.)
│   │   ├── js/               # JavaScript files
│   │   │   ├── map.js        # Map functionality
│   │   │   ├── theme.js      # Theme switching
│   │   │   └── timeline.js   # Timeline interaction
│   │   └── styles/           # CSS stylesheets
│   │       └── main.css
│   └── templates/            # Jinja2 HTML templates
│       ├── layout.html       # Base template
│       ├── index.html        # Homepage
│       ├── profile.html      # Profile page
│       ├── map.html          # Travel map page
│       ├── hobbies.html      # Hobbies page
│       └── timeline.html     # Timeline page
├── tests/                    # Test suite
│   ├── test_app.py          # Application tests
│   └── test_db.py           # Database tests
├── user_conf.d/              # Nginx configuration (deployment)
│   └── myportfolio.conf
├── Dockerfile                # Docker image definition
├── docker-compose.yml        # Local development
├── docker-compose.prod.yml   # Production setup
├── requirements.txt          # Python dependencies
├── example.env              # Environment variables template
├── redeploy-site.sh         # Deployment script
└── README.md                # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.9 - 3.11 (3.13+ may have compatibility issues with `cffi==1.15.0`)
- pip and virtualenv
- MySQL 8.0+ (or Docker)
- Google Maps API Key (optional, for map functionality)

### Local Development Setup

#### Step 1: Clone and Setup Environment

```bash
# Clone the repository
git clone <repository-url>
cd portfolio-site

# Create virtual environment
python -m venv python3-virtualenv
source python3-virtualenv/bin/activate  # On Windows: python3-virtualenv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

#### Step 2: Configure Environment Variables

```bash
# Create .env file from template
cp example.env .env

# Edit .env with your configuration
# Required variables:
#   - MYSQL_DATABASE
#   - MYSQL_USER
#   - MYSQL_PASSWORD
#   - MYSQL_HOST
#   - API_KEY (for Google Maps - get from https://developers.google.com/maps/documentation/embed/get-api-key)
#   - URL (your website URL)
```

#### Step 3: Setup Database

```bash
# If using MySQL locally, ensure it's running
# The app will create tables automatically on startup

# For testing, set:
export TESTING=true
```

#### Step 4: Run Application

```bash
# Set Flask environment
export FLASK_ENV=development

# Start development server
flask run

# Application will be available at http://127.0.0.1:5000
```

### Docker Setup (Recommended)

#### Development with Docker Compose

```bash
# Start all services (Flask + MySQL)
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

#### Production Deployment

```bash
# Build and deploy using production compose file
docker-compose -f docker-compose.prod.yml up -d

# Run deployment script
./redeploy-site.sh
```

## 📚 API Documentation

### Timeline Endpoints

#### GET `/api/timeline_post`

Retrieve all timeline posts

**Response:**

```json
{
  "timeline_posts": [
    {
      "id": 1,
      "name": "John Doe",
      "email": "john@example.com",
      "content": "Great portfolio!",
      "created_at": "2025-06-15 10:30:00"
    }
  ]
}
```

#### POST `/api/timeline_post`

Create a new timeline post

**Request:**

```
Content-Type: application/x-www-form-urlencoded

name=John Doe&email=john@example.com&content=Great portfolio!
```

**Validation Rules:**

- `name`: Required, non-empty (cannot be "aa")
- `email`: Required, valid email format
- `content`: Required, non-empty

**Response:**

```json
{
  "id": 1,
  "name": "John Doe",
  "email": "john@example.com",
  "content": "Great portfolio!",
  "created_at": "2025-06-15 10:30:00"
}
```

**Error Responses:**

- `400 Bad Request`: Invalid input (missing or malformed data)
- `500 Internal Server Error`: Database or server error

#### DELETE `/api/timeline_post/<post_id>`

Delete a timeline post

**Response:**

```json
{
  "status": "success",
  "message": "Post deleted successfully."
}
```

**Error Responses:**

- `404 Not Found`: Post does not exist
- `500 Internal Server Error`: Database error

### Page Routes

| Route           | Description                 |
| --------------- | --------------------------- |
| `GET /`         | Homepage with about section |
| `GET /profile`  | Professional profile page   |
| `GET /timeline` | Timeline/guestbook page     |
| `GET /map`      | Interactive travel map      |
| `GET /hobbies`  | Hobbies showcase page       |
| `GET /health`   | Health check endpoint       |

## 🔧 Configuration

### Environment Variables

Create a `.env` file based on `example.env`:

```env
# Database Configuration
MYSQL_DATABASE=portfolio_db
MYSQL_USER=portfolio_user
MYSQL_PASSWORD=secure_password
MYSQL_HOST=localhost

# API Keys
API_KEY=your_google_maps_api_key

# Application
FLASK_ENV=development  # Set to 'production' for production
URL=http://localhost:5000
TESTING=false  # Set to 'true' for testing mode
```

### Data Files

Edit JSON files in `app/data/` to customize content:

- **about.json** - Homepage introduction
- **profile.json** - Work experience and education
- **hobbies.json** - Hobbies and interests
- **map.json** - Travel locations with coordinates
- **footer.json** - Social links and footer content

## ✅ Testing

Run the test suite:

```bash
# Run all tests
bash run_test.sh

# Or manually:
export TESTING=true
python -m pytest tests/ -v

# Test specific file
python -m pytest tests/test_app.py -v
```

## 📦 Installation Dependencies

If you encounter installation issues, especially with `cffi`:

```bash
# For macOS (Apple Silicon):
LDFLAGS=-L/opt/homebrew/opt/libffi/lib CPPFLAGS=-I/opt/homebrew/opt/libffi/include pip install cffi==1.15.0

# For Linux:
pip install --upgrade pip wheel setuptools
pip install -r requirements.txt
```

## 🚢 Deployment

### Using Docker

```bash
# Build image
docker build -t portfolio-site:latest .

# Run container
docker run -p 5000:5000 --env-file .env portfolio-site:latest
```

### Using docker-compose

```bash
# Production deployment
docker-compose -f docker-compose.prod.yml -p portfolio up -d

# View logs
docker-compose -p portfolio logs -f

# Stop services
docker-compose -p portfolio down
```

### Manual Deployment

```bash
# Run deployment script
./redeploy-site.sh

# Ensure Python 3.9-3.11 is installed
# Configure Nginx using user_conf.d/myportfolio.conf
# Set up SSL certificates
```

## 🔍 Troubleshooting

### "Module not found" or Import Errors

```bash
# Ensure virtual environment is activated
source python3-virtualenv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Database Connection Issues

```bash
# Check MySQL is running
mysql -u root -p

# Verify credentials in .env file
# Test connection: set TESTING=true and run tests
```

### Google Maps Not Loading

- Verify `API_KEY` in `.env`
- Check API key has Maps Embed API enabled
- Ensure key has proper restrictions set

### Port 5000 Already in Use

```bash
# Find process using port 5000
lsof -i :5000

# Kill process or use different port
flask run --port 5001
```

## 📝 Development Workflow

1. Create a feature branch: `git checkout -b feature/your-feature`
2. Make changes and write tests
3. Run test suite: `bash run_test.sh`
4. Commit changes: `git commit -am 'Add feature'`
5. Push and create pull request

## 🎯 Future Improvements

- [ ] Add commenting/reply functionality to timeline posts
- [ ] Implement admin panel for content management
- [ ] Add user authentication for timeline moderation
- [ ] Implement pagination for timeline posts
- [ ] Add email notifications for new timeline posts
- [ ] SEO optimization and meta tags
- [ ] Progressive Web App (PWA) support
- [ ] Dark mode toggle
- [ ] Blog/Article section
- [ ] Analytics integration
- [ ] CI/CD pipeline (GitHub Actions, GitLab CI)

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

**Built with ❤️ as part of the Production Engineering Fellowship Program**
