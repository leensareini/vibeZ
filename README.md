# vibeZ

A full-stack social media platform built with Django REST Framework and vanilla JavaScript, featuring Firebase Authentication.

## Features

- **Authentication** - Firebase Auth (email/password, Google sign-in)
- **Posts** - Create, view, and delete posts with optional image uploads
- **Reactions** - Like, love, haha, wow, sad, angry reactions on posts
- **Comments** - Threaded comments with reply support
- **Bookmarks** - Save posts to view later
- **Stories** - 24-hour expiring stories with view tracking
- **Follow System** - Follow/unfollow users with private account support and follow requests
- **Direct Messages** - Real-time conversations between users
- **Notifications** - Likes, comments, follows, replies, and follow request alerts
- **User Profiles** - Bio, avatar, website, privacy toggle, followers/following lists
- **Explore** - Search and discover users
- **Dark Mode** - Theme toggle with page transitions

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Django 6.0, Django REST Framework |
| Frontend | HTML, CSS, Vanilla JavaScript |
| Auth | Firebase Authentication |
| Database | SQLite (development) |
| Media | Pillow for image processing |

## Project Structure

```
vibeZ/
├── core/               # Django project settings & root URL config
├── users/              # Custom user model, profiles, search, privacy
├── posts/              # Posts, bookmarks, reactions
├── social/             # Comments, likes, follows, stories, DMs, notifications
├── frontend/           # Static HTML/JS/CSS frontend
│   ├── index.html      # Landing page
│   ├── feed.html       # Main feed
│   ├── profile.html    # User profiles
│   ├── explore.html    # User discovery
│   ├── chat.html       # Conversations list
│   ├── conversation.html  # DM thread
│   ├── create-post.html   # New post form
│   └── ...
├── media/              # User-uploaded files (avatars, posts, stories)
└── manage.py
```

## Setup & Installation

### Prerequisites

- Python 3.11+
- Firebase project with Authentication enabled

### Backend

```bash
# Clone the repository
git clone https://github.com/leensareini/vibeZ.git
cd vibeZ

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
echo "SECRET_KEY=your-secret-key" > .env
echo "DEBUG=True" >> .env
echo "FIREBASE_CREDENTIALS=firebase-credentials.json" >> .env

# Add your firebase-credentials.json file to the project root

# Run migrations
python manage.py migrate

# Start server
python manage.py runserver
```

### Frontend

Open the project in VS Code and click **Go Live** (Live Server extension) to serve the frontend on port 5500.

Then open: `http://127.0.0.1:5500/frontend/`

## API Endpoints

### Users

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET/PUT | `/api/users/me/` | Get or update own profile |
| GET | `/api/users/search/` | Search users |
| POST | `/api/users/privacy/` | Toggle account privacy |
| GET | `/api/users/{username}/` | View user profile |
| GET | `/api/users/{username}/followers/` | List followers |
| GET | `/api/users/{username}/following/` | List following |

### Posts

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET/POST | `/api/posts/` | List or create posts |
| GET/DELETE | `/api/posts/{id}/` | Get or delete a post |
| POST | `/api/posts/{id}/bookmark/` | Toggle bookmark |
| POST | `/api/posts/{id}/reaction/` | Add/update reaction |
| GET | `/api/posts/bookmarked/` | List bookmarked posts |

### Social

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET/POST | `/api/social/{post_id}/comments/` | List or create comments |
| DELETE | `/api/social/{post_id}/comments/{id}/` | Delete a comment |
| POST | `/api/social/{post_id}/like/` | Toggle like |
| POST | `/api/social/follow/{username}/` | Follow or unfollow user |
| GET/POST | `/api/social/stories/` | List or create stories |
| DELETE | `/api/social/stories/{id}/` | Delete a story |
| GET | `/api/social/stories/{id}/viewers/` | View story viewers |
| GET | `/api/social/notifications/` | List notifications |
| GET | `/api/social/follow-requests/` | List follow requests |
| POST | `/api/social/follow-requests/{id}/` | Accept/reject request |
| GET/POST | `/api/social/conversations/` | List or start conversations |
| GET/POST | `/api/social/conversations/{id}/messages/` | List or send messages |

## Author

Leen Sareini
GitHub: [@leensareini](https://github.com/leensareini)

---

Built with ❤️ as an internship project
