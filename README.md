#  AI Bookstore - Complete Setup Guide

A modern Flask-based bookstore application with AI-powered book recommendations, user authentication, and a Django-like admin panel.

##  Features

### 1. **Admin Panel** (Django-like Interface)
- Dashboard with statistics (Total Books, Users, Transactions, Available Copies)
- Books Management - Add, Edit, Delete books
- Users Management - View and manage users
- Transactions Tracking - Monitor all purchases
- Modern sidebar navigation with responsive design

**Access Admin Panel**: `/admin`

### 2. **User Authentication**
- User Registration with email validation
- Secure Login with JWT tokens
- Password hashing with Werkzeug
- Session management with localStorage
- User roles (admin, user)

**Routes**:
- `/register` - User registration
- `/login` - User login
- `/api/auth/register` - Registration API
- `/api/auth/login` - Login API

### 3. **AI Recommendation System**
- **Smart AI Recommendations** - Uses Groq API for intelligent recommendations
- **Fallback Keyword Search** - Works without API key
- **Book Search** - Search by title, author, or genre
- **Trending Books** - View most available books
- **Genre Browsing** - Filter by genres

**Routes**:
- `/api/ai/recommend` - Get AI recommendations (POST)
- `/api/ai/search` - Search books (POST)
- `/api/ai/trending` - Get trending books (GET)
- `/api/ai/genres` - Get all genres (GET)

##  Installation & Setup

### Prerequisites
- Python 3.8+
- pip

### Step 1: Install Dependencies

```bash
cd path/to/AI_BOOK_STORE
pip install -r requirements.txt
```

### Step 2: Environment Configuration

The `.env` file is already provided with defaults. Optionally, you can:

1. Get a **free Groq API key** (for better AI recommendations):
   - Visit: https://console.groq.com/keys
   - Sign up with Google or email
   - Copy your API key
   - Add to `.env`: `GROQ_API_KEY=your_key_here`

2. Without Groq API key: System will use keyword-based recommendations

### Step 3: Initialize Database

The database is automatically created when you first run the app. No manual migration needed!

### Step 4: Run the Application

```bash
python run.py
```

The app will start at: **http://127.0.0.1:5000**

##  Usage Guide

###  Home Page
- Browse available books
- Use main search bar to filter books
- Click "Borrow" to borrow a book (requires login)

###  AI Recommendation Engine
1. Enter a query like:
   - "Fantasy books with dragons"
   - "Self-improvement and motivation"
   - "Science fiction mysteries"
2. Click "Get Recommendations"
3. Browse recommended books and borrow them

###  User Account
1. **Register**: Click "Register" → Fill in name, email, password
2. **Login**: Click "Login" → Enter email and password
3. **Logout**: Click "Logout" in navigation

###  Admin Panel
1. **Access**: Go to `/admin` (if logged in as admin)
2. **View Stats**: See dashboard with key metrics
3. **Manage Books**: Add, edit, or delete books
4. **Manage Users**: View and delete users
5. **Track Transactions**: Monitor all purchases

**Default Admin Credentials** (configure in `.env`):
- Set `ADMIN_EMAIL` and `ADMIN_PASSWORD` in your `.env` file
- Change these before deploying to production

##  Project Structure

```
AI_BOOK_STORE/
├── app/
│   ├── __init__.py           # Flask app factory
│   ├── extensions.py         # Database & JWT setup
│   ├── models/               # Database models
│   │   ├── user.py
│   │   ├── book.py
│   │   ├── transaction.py
│   │   ├── ai_query.py
│   │   └── payment.py
│   ├── routes/               # API routes
│   │   ├── auth_routes.py    # Login/Register
│   │   ├── admin_routes.py   # Admin API
│   │   ├── ai_routes.py      # AI recommendations
│   │   ├── book_routes.py    # Books API
│   │   ├── main_routes.py    # Page routes
│   │   └── ...
│   ├── services/             # Business logic
│   │   ├── ai_service.py     # AI recommendations
│   │   └── payment_service.py
│   └── utils/
│       └── security.py       # Security utilities
├── templates/                # HTML templates
│   ├── main.html             # Home page
│   ├── admin.html            # Admin panel
│   ├── login.html
│   ├── register.html
│   └── ...
├── static/                   # CSS & Javascript
│   ├── admin.css
│   ├── auth.css
│   ├── main.css
│   └── ...
├── config.py                 # Flask configuration
├── run.py                    # Application entry point
├── requirements.txt          # Python dependencies
├── .env                      # Environment variables
└── Books.csv                 # Sample book data
```

##  Configuration

Edit `.env` file to customize:

```env
# Database
DATABASE_URL=sqlite:///bookstore.db

# Security
SECRET_KEY=your_secret_key
JWT_SECRET_KEY=your_jwt_secret

# AI (Optional)
GROQ_API_KEY=your_groq_api_key

# Flask
FLASK_ENV=development
FLASK_DEBUG=True

# Admin
ADMIN_EMAIL=your_admin_email@example.com
ADMIN_PASSWORD=your_secure_password
```

##  API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user

### Books
- `GET /api/books/` - Get all books
- `GET /api/books/<id>` - Get book details
- `POST /api/books/` - Add book (admin)

### Admin
- `GET /api/admin/stats` - Dashboard statistics
- `GET /api/admin/books` - All books (admin)
- `POST /api/admin/books` - Add book (admin)
- `DELETE /api/admin/books/<id>` - Delete book (admin)
- `GET /api/admin/users` - All users (admin)
- `DELETE /api/admin/users/<id>` - Delete user (admin)

### AI & Search
- `POST /api/ai/recommend` - Get AI recommendations
- `POST /api/ai/search` - Search books
- `GET /api/ai/trending` - Get trending books
- `GET /api/ai/genres` - Get all genres

##  Security Features

-  Password hashing (Werkzeug)
-  JWT authentication
-  CORS-friendly APIs
-  Input validation
-  SQL injection prevention (SQLAlchemy ORM)
-  Email uniqueness validation

## Database Models

### User
- id, name, email, password (hashed), role, status, created_at

### Book
- id, title, author, genre, description, isbn
- available_copies, total_copies, image_url, published_year

### Transaction
- id, user_id, book_id, type, amount, status, created_at

### AIQuery
- id, user_id, query_text, response, timestamp

## Troubleshooting

### Problem: "Module not found" error
**Solution**: Install requirements again
```bash
pip install -r requirements.txt
```

### Problem: Admin panel shows blank page
**Solution**: Ensure you're logged in and navigate to `/admin`

### Problem: Login not working
**Solution**:
1. Check database exists: `ls *.db`
2. Try registering a new account first
3. Check browser console for errors (F12)

### Problem: AI recommendations not working
**Solution**:
1. System will use keyword search if no API key
2. Add Groq API key to `.env` for better results
3. Check network tab in browser (F12) for API errors

## Sample Test Data

The `Books.csv` file contains sample books. Load them using:

```bash
python load_books.py
```

## Learning Resources

- **Flask**: https://flask.palletsprojects.com/
- **SQLAlchemy**: https://docs.sqlalchemy.org/
- **JWT**: https://flask-jwt-extended.readthedocs.io/
- **Groq API**: https://console.groq.com/

## Screenshots

### Home Page with AI Search
The main page features an AI-powered recommendation engine where users can describe what they want and get personalized book suggestions.

### Admin Dashboard
Complete control panel with statistics, user management, book management, and transaction tracking.

### User Authentication
Modern login/register forms with validation and error handling.

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review error messages in browser console (F12)
3. Check Flask debug output in terminal

## License

This project is provided as-is for educational purposes.

## Future Enhancements

- [ ] Email verification for registration
- [ ] Password reset functionality
- [ ] Book reviews and ratings
- [ ] Wishlist feature
- [ ] Book reservations
- [ ] Advanced payment integration
- [ ] Email notifications
- [ ] Mobile app
- [ ] Book recommendations based on reading history

---




