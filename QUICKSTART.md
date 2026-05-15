#  AI Bookstore - Quick Start Guide

## Installation in 3 Steps

### Step 1: Install Python Packages
```bash
cd AI_BOOK_STORE
pip install flask flask-sqlalchemy flask-admin flask-jwt-extended werkzeug requests
```

### Step 2: Run the Application
```bash
python run.py
```

You should see:
```
 Starting AI Bookstore Server...
 Server running at http://127.0.0.1:5000
 Debug mode: True
 Visit http://localhost:5000 to access the bookstore
 Admin panel at http://localhost:5000/admin
```

### Step 3: Access the Application
Open your browser and go to: **http://localhost:5000**

---

##  What to Try First

### 1 **Test Registration** (5 sec)
1. Click "Register" in top navigation
2. Fill in: Name, Email, Password
3. Click "Create Account"
4. You'll be redirected to login

### 2 **Test Login** (5 sec)
1. Click "Login"
2. Enter the email and password you just created
3. Click "Login"
4. You should see "Welcome, [Your Name]!" at top

### 3 **Test AI Recommendations** (10 sec)
1. Scroll down to "AI Book Recommendation Engine"
2. Try typing: "Fantasy books" or "Science fiction"
3. Click "Get Recommendations"
4. See recommended books instantly!

### 4 **Test Admin Panel** (10 sec)
1. Click "Admin" link in navigation (only visible when logged in)
2. See dashboard with statistics
3. Click on "Books" in sidebar
4. Click "+ Add Book" to add a new book
5. Click on "Users" to see all registered users

---
##  Key Features

| Feature | Location | What It Does |
|---------|----------|-------------|
| Register | `/register` | Create new account |
| Login | `/login` | Secure login with JWT |
| Home | `/` | Browse all books |
| Search | Search bar | Find books by name |
| AI Search | Home page (purple section) | Get smart recommendations |
| Admin | `/admin` | Manage books & users |
| Logout | Top right (when logged in) | Sign out safely |

---

##  Pro Tips

###  Tip 1: AI Search Examples
Try these queries:
- "Fantasy books with dragons"
- "Mystery novels"
- "Self-improvement"
- "Science fiction"
- "Romance"

###  Tip 2: Admin Panel Features
- **Dashboard**: See total books, users, transactions
- **Books**: Add/edit/delete books
- **Users**: View/delete user accounts
- **Transactions**: Track all borrowing activity

###  Tip 3: Test Data
Load sample books:
```bash
python load_books.py
```

###  Tip 4: Enable AI Features
1. Get free API key from: https://console.groq.com/keys
2. Add to `.env`: `GROQ_API_KEY=your_key_here`
3. Restart the app
4. AI recommendations will be even smarter!

---

##  Default Credentials

### Admin Account
The default admin credentials are configured in your `.env` file. Change them before deploying to production:
- **Email**: Set via `ADMIN_EMAIL` in `.env`
- **Password**: Set via `ADMIN_PASSWORD` in `.env`

### Create Test User
- Go to `/register`
- Fill in a name, email, and password
- Test full functionality

---

##  Responsive Design

All pages work great on:
-  Desktop browsers
-  Tablets
-  Mobile phones

Just resize your browser to test!

---

##  Common Issues & Solutions

### Issue: "Command not found: python"
**Solution**: Use `python3` instead
```bash
python3 run.py
```

### Issue: "Port 5000 already in use"
**Solution**: Use different port in `.env`
```env
FLASK_PORT=5001
```

### Issue: "Database is locked"
**Solution**: Delete `bookstore.db` and restart

### Issue: CSS not loading
**Solution**: Hard refresh browser (Ctrl+Shift+R or Cmd+Shift+R)

---

##  File Locations

- **Templates**: `templates/` folder
- **Styles**: `static/` folder
- **Database**: `bookstore.db` (auto-created)
- **Config**: `.env` file
- **Code**: `app/` folder

---

##  Security Notes

1. **Never share your JWT token** (stored in browser)
2. **Password is hashed** in database (safe)
3. **Change SECRET_KEY** in `.env` for production
4. **Use a strong password** for admin account (change from defaults)

---

##  Need Help?

Check these files:
- **Setup Issues**: `README.md`
- **Details**: `FIXES_SUMMARY.md`
- **API Help**: `README.md` → API Endpoints section

---

##  You're All Set!

Your AI Bookstore is ready to use. Start with:
1. Register a user
2. Try the AI search
3. Visit the admin panel
4. Add some books


