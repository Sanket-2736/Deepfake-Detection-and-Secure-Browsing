# DeepSecure: Advanced Deepfake Detection & Secure Searching Platform

A production-ready Flask web application that provides advanced deepfake detection using machine learning and secure browsing capabilities with Docker containerization.

## 🚀 Features

### 1. **Deepfake Detection Module**
- Upload images (PNG, JPG, JPEG, GIF) or videos (MP4, AVI, MOV, MKV)
- CNN-based deep learning model powered by TensorFlow and OpenCV
- Real-time confidence scores (Real vs Fake)
- Processing time tracking
- Comprehensive detection history

### 2. **Secure Browsing Module**
- URL analysis for suspicious content and malware indicators
- Dockerized browser containers for isolated, sandboxed browsing sessions
- Automatic threat level assessment (Safe, Suspicious, Dangerous)
- Secure browsing history logging
- Real-time threat detection

### 3. **Real-Time Monitoring & Alerts**
- Flask-SocketIO for real-time status updates
- Automatic alerts when deepfakes or suspicious URLs are detected
- Visual analytics with Chart.js
- Detection frequency tracking
- Threat level visualization

### 4. **Admin Dashboard**
- Comprehensive statistics and analytics
- View all detections, browser logs, and users
- Monitor detection statistics and threat levels
- Manage alerts and user accounts
- Real-time charts and graphs

### 5. **User Authentication**
- JWT-based authentication
- User registration and login
- Admin role management
- Secure session handling

## 📋 Requirements

- Python 3.10 or higher
- Docker and Docker Compose (for secure browsing and deployment)
- 4GB+ RAM (recommended for ML model)
- 10GB+ free disk space

## 🛠️ Installation

### Option 1: Docker Compose (Recommended)

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd "deepfake detection adn secure browsing"
   ```

2. **Set environment variables (optional):**
   Create a `.env` file:
   ```env
   SECRET_KEY=your-secret-key-here
   JWT_SECRET_KEY=your-jwt-secret-key-here
   ```

3. **Build and run with Docker Compose:**
   ```bash
   docker-compose up --build
   ```

4. **Access the application:**
   - Open your browser and navigate to: `http://localhost:5000`
   - Default admin credentials:
     - Username: `admin`
     - Password: `admin123`

### Option 2: Local Development

1. **Create a virtual environment:**
   ```bash
   python -m venv venv
   
   # On Windows:
   venv\Scripts\activate
   
   # On Linux/Mac:
   source venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Initialize the database:**
   The database will be created automatically on first run.

4. **Run the application:**
   ```bash
   python run.py
   ```

5. **Access the application:**
   - Open your browser and navigate to: `http://localhost:5000`

## 📁 Project Structure

```
deepfake-detection-secure-browsing/
├── app/
│   ├── __init__.py          # Flask app factory
│   ├── models.py            # Database models
│   ├── routes/              # Route blueprints
│   │   ├── auth.py          # Authentication routes
│   │   ├── deepfake.py      # Deepfake detection routes
│   │   ├── secure_browser.py # Secure browsing routes
│   │   ├── admin.py         # Admin dashboard routes
│   │   └── main.py          # Main page routes
│   ├── templates/           # HTML templates
│   │   ├── base.html
│   │   ├── index.html
│   │   ├── login.html
│   │   ├── signup.html
│   │   ├── deepfake_detector.html
│   │   ├── secure_browser.html
│   │   └── admin_dashboard.html
│   ├── static/              # Static files
│   │   ├── css/
│   │   │   └── style.css    # Custom dark theme CSS
│   │   └── js/
│   │       └── main.js      # Main JavaScript utilities
│   ├── utils/               # Utility modules
│   │   ├── deepfake_detector.py  # ML model integration
│   │   └── secure_browser.py     # Docker browser management
│   ├── uploads/             # User uploaded files
│   └── models/              # Saved ML models
├── run.py                   # Application entry point
├── requirements.txt         # Python dependencies
├── Dockerfile              # Docker configuration
├── docker-compose.yml      # Docker Compose configuration
└── README.md              # This file
```

## 🔧 Configuration

### Environment Variables

- `SECRET_KEY`: Flask secret key for session management
- `JWT_SECRET_KEY`: Secret key for JWT token signing
- `DATABASE_URL`: Database connection string (default: SQLite)
- `FLASK_ENV`: Environment mode (development/production)

### Docker Configuration

The `docker-compose.yml` file configures:
- Flask web application on port 5000
- Volume mounts for persistent data
- Network configuration for container communication

## 📖 Usage Guide

### Deepfake Detection

1. **Navigate to Deepfake Detector:**
   - Click on "Deepfake Detector" in the navigation menu
   - Or go to `/deepfake-detector`

2. **Upload Media:**
   - Drag and drop or click to select an image or video file
   - Supported formats: PNG, JPG, JPEG, GIF, MP4, AVI, MOV, MKV

3. **View Results:**
   - Real-time processing progress
   - Confidence scores for Real vs Fake
   - Visual progress bars
   - Detection history

### Secure Browsing

1. **Navigate to Secure Browser:**
   - Click on "Secure Browser" in the navigation menu
   - Or go to `/secure-browser`

2. **Analyze URL:**
   - Enter the URL you want to analyze
   - Click "Analyze & Browse"
   - View threat level and indicators

3. **Browse Securely:**
   - If safe/suspicious, a Docker container is created
   - Container ID and status are displayed
   - Stop container when done

### Admin Dashboard

1. **Access Dashboard:**
   - Login as admin user
   - Click on "Admin Dashboard" in the dropdown menu
   - Or go to `/admin`

2. **Monitor:**
   - View statistics and charts
   - Manage alerts
   - Review all detections and browser logs
   - Manage users

## 🔒 Security Features

- JWT-based authentication
- Password hashing with Werkzeug
- CORS protection
- File upload validation
- SQL injection protection (SQLAlchemy ORM)
- Docker container isolation for browsing
- Threat detection and blocking

## 🧪 Machine Learning Model

The deepfake detection uses a CNN-based model:
- Input: 224x224 RGB images
- Architecture: Conv2D layers with MaxPooling
- Output: Binary classification (Real/Fake) with confidence scores

**Note:** For production use, replace the mock model with a pretrained EfficientNet or similar model. The current implementation creates a basic CNN model for demonstration purposes.

## 🐳 Docker Integration

### Secure Browser Containers

The platform creates disposable Docker containers using:
- Image: `selenium/standalone-chrome:latest`
- Isolation: Dropped capabilities and security options
- Auto-removal: Containers are removed when stopped

### Requirements

- Docker daemon running
- Docker API accessible (usually via socket or TCP)

## 📊 API Endpoints

### Authentication
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `GET /api/auth/me` - Get current user (protected)

### Deepfake Detection
- `POST /api/deepfake/detect` - Detect deepfake in uploaded file (protected)
- `GET /api/deepfake/history` - Get user's detection history (protected)

### Secure Browsing
- `POST /api/browser/analyze` - Analyze URL and create browser session (protected)
- `POST /api/browser/stop-container` - Stop browser container (protected)
- `GET /api/browser/logs` - Get user's browsing logs (protected)

### Admin
- `GET /api/admin/stats` - Get dashboard statistics (admin only)
- `GET /api/admin/detections` - Get all detections (admin only)
- `GET /api/admin/browser-logs` - Get all browser logs (admin only)
- `GET /api/admin/alerts` - Get all alerts (admin only)
- `POST /api/admin/alerts/<id>/read` - Mark alert as read (admin only)
- `GET /api/admin/users` - Get all users (admin only)
- `POST /api/admin/users/<id>/disable` - Disable user (admin only)

## 🚨 Troubleshooting

### Docker Not Available

If Docker is not available, the secure browser module will still analyze URLs but won't create containers. The application will continue to function for deepfake detection.

### Model Loading Issues

If the model fails to load, a new mock model will be created automatically. For production, ensure you have a proper pretrained model.

### Port Already in Use

If port 5000 is already in use:
- Change the port in `docker-compose.yml`
- Or run: `FLASK_RUN_PORT=5001 python run.py`

### Database Issues

If you encounter database errors:
- Delete `deepsecure.db` and restart the application
- Ensure write permissions in the application directory

## 🔮 Future Enhancements

- Support for live video streaming detection
- Integration with pretrained EfficientNet models
- Enhanced malware detection using external APIs
- Multi-user collaboration features
- Export reports and analytics
- Webhook support for alerts
- API rate limiting
- Enhanced container security options

## 📝 License

This project is provided as-is for educational and development purposes.

## 🤝 Contributing

Contributions are welcome! Please ensure:
- Code follows PEP 8 style guide
- Tests are included for new features
- Documentation is updated

## 📧 Support

For issues and questions, please open an issue in the repository.

## 🙏 Acknowledgments

- TensorFlow team for ML framework
- Flask community for the web framework
- Bootstrap for UI components
- Chart.js for data visualization

---

**Built with ❤️ using Flask, TensorFlow, and Docker**

