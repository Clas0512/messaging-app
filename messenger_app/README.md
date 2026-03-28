# Messenger App

A desktop messaging application built with Python, PyQt6, and PostgreSQL.

## Features

- **Authentication**: Secure login/register with JWT tokens
- **Authorization**: Role-based access control (RBAC) for system and group roles
- **Direct Messaging**: One-on-one conversations between users
- **Group Messaging**: Community/group chat functionality
- **Bot Configuration**: Create and configure bots for groups with pluggable features
- **User Profiles**: Profile photos, nicknames, and unique special IDs (e.g., *12345)

## Project Structure

```
messenger_app/
├── app/                          # Main application package
│   ├── __init__.py
│   ├── main.py                   # Application entry point (Qt launcher)
│   ├── config.py                 # Configuration (env vars, DB, auth settings)
│   ├── database/                 # Database layer (SQLAlchemy)
│   │   ├── __init__.py           # Exports: connection, models, init functions
│   │   ├── connection.py         # Engine, sessions, connection pooling
│   │   ├── init_db.py            # create_tables(), initialize_database(), seed_test_data()
│   │   └── models.py             # ORM models: User, Group, Message, Bot, etc.
│   ├── auth/                     # Authentication & Authorization
│   │   ├── __init__.py
│   │   ├── authentication.py     # register(), login(), generate_token()
│   │   └── authorization.py      # has_permission(), require_permission(), roles
│   ├── models/                   # Domain models (clean dataclasses)
│   │   ├── __init__.py
│   │   ├── user.py               # UserModel, UserProfileModel
│   │   ├── message.py            # DirectMessageModel, GroupMessageModel
│   │   ├── group.py              # GroupModel, GroupMemberModel
│   │   └── bot.py                # BotModel, BotFeatureModel
│   ├── services/                 # Business logic layer
│   │   ├── __init__.py
│   │   ├── user_service.py       # User lookup, profile updates
│   │   ├── message_service.py    # Send/receive DMs and group messages
│   │   ├── group_service.py      # Group CRUD, membership management
│   │   └── bot_service.py        # Bot creation, feature configuration
│   └── ui/                       # PyQt6 UI components (TODO: not implemented)
│       └── __init__.py
├── tests/                        # Test files (add your tests here)
├── uploads/                      # Uploaded files (profile photos, attachments)
├── .env                          # Your local config (git-ignored)
├── .env.example                  # Template for environment variables
├── requirements.txt              # pip install -r requirements.txt
└── README.md                     # This file
```

### Module Navigation

| Import Path | Purpose |
|-------------|---------|
| `app.config` | Get/set configuration, env vars |
| `app.database` | DB connection, ORM models, schema init |
| `app.auth` | AuthenticationService, AuthorizationService |
| `app.services` | UserService, MessageService, GroupService, BotService |
| `app.models` | Domain dataclasses (UserModel, etc.) |

### Key Entry Points

- **App start:** `python -m app.main`
- **DB init:** `from app.database import initialize_database; initialize_database()`
- **Register user:** `from app.auth import AuthenticationService; AuthenticationService.register(...)`
- **Send message:** `from app.services import MessageService; MessageService.send_direct_message(...)`

## Requirements

- Python 3.10+
- PostgreSQL 12+
- PyQt6
- SQLAlchemy 2.0+

## Installation

### Prerequisites

- Python 3.10 or higher
- PostgreSQL 12 or higher (must be running)
- pip (Python package manager)

### Setup Steps

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd messenger_app
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   # On Linux/macOS:
   source venv/bin/activate
   # On Windows:
   venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure database connection:**
   
   Copy the example environment file and edit it with your PostgreSQL credentials:
   ```bash
   cp .env.example .env
   ```
   
   Then edit `.env` and set:
   ```
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=messenger_db
   DB_USER=postgres
   DB_PASSWORD=your_secure_password
   SECRET_KEY=generate-a-secure-random-string
   ```

5. **Create the PostgreSQL database:**
   
   Connect to PostgreSQL and create the database:
   ```sql
   CREATE DATABASE messenger_db;
   ```
   
   (Or use your preferred PostgreSQL client/tool.)

6. **Initialize the database schema:**
   
   Run this Python command to create all tables and default data:
   ```bash
   python -c "from app.database import initialize_database; initialize_database()"
   ```
   
   This will:
   - Create all tables (users, groups, messages, bots, etc.)
   - Create default roles (admin, moderator, user, guest)
   - Create default permissions
   - Create default bot features

7. **Run the application:**
   ```bash
   python -m app.main
   ```
   
   > **Note:** The UI layer is not yet implemented. Currently this will initialize the app, verify database connectivity, and print a readiness summary.

### Quick Start (Development)

```bash
cd messenger_app
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # Edit .env with your DB credentials
python -c "from app.database import initialize_database; initialize_database()"
python -m app.main
```

## Database Schema

### Core Tables

| Table | Description |
|-------|-------------|
| `users` | User accounts with special_id, email, username |
| `user_profiles` | Profile info: nickname, bio, photo path |
| `roles` | System roles (admin, moderator, user, guest) |
| `permissions` | Granular permissions for RBAC |
| `groups` | Groups/communities |
| `group_members` | Group membership with roles |
| `direct_messages` | Direct user-to-user messages |
| `group_messages` | Messages within groups |
| `bots` | Bot entities within groups |
| `bot_configs` | Bot configuration settings |
| `features` | Available bot features |
| `bot_features` | Features enabled per bot |

### User Special IDs

Each user has a unique special ID starting with `*` followed by digits (e.g., `*12345`). These are auto-generated during registration.

## Usage Examples

### Authentication

```python
from app.auth import AuthenticationService

# Register
result = AuthenticationService.register(
    email="user@example.com",
    username="johndoe",
    password="SecurePass123!",
    nickname="John Doe",
)
if result.success:
    print(f"Registered: {result.user.special_id}")
    print(f"Token: {result.token}")

# Login
result = AuthenticationService.login("johndoe", "SecurePass123!")
if result.success:
    user = result.user
    print(f"Welcome, {user.profile.nickname}")
```

### Authorization

```python
from app.auth import has_permission, require_permission

# Check permission
if has_permission(user, 'group:create'):
    # Allow group creation
    pass

# Use decorator
@require_permission('bot:create')
def create_bot(user, group_id, name):
    # Only users with bot:create permission
    pass
```

### Messaging

```python
from app.services import MessageService
from app.models.message import MessageTypeEnum

# Send direct message
dm = MessageService.send_direct_message(
    sender_id=1,
    receiver_id=2,
    content="Hello!",
)

# Send group message
gm = MessageService.send_group_message(
    sender_id=1,
    group_id=5,
    content="Hey everyone!",
)
```

### Bot Configuration

```python
from app.services import BotService
from app.models.bot import BotTypeEnum

# Create bot
bot = BotService.create_bot(
    owner_id=1,
    group_id=5,
    name="MyBot",
    bot_type=BotTypeEnum.AUTOMATION,
)

# Enable features
BotService.enable_feature(bot.id, feature_id=1, config='{"trigger": "hello"}')
```

## Development

### Running Tests

```bash
pytest tests/
```

### Database Reset (Development)

```python
from app.database import initialize_database
initialize_database(drop_existing=True)  # WARNING: Deletes all data!
```

### Seed Test Data

```python
from app.database.init_db import seed_test_data
seed_test_data()  # Only in debug mode
```

## Architecture

- **Layered Architecture**: UI → Services → Database
- **Repository Pattern**: Database access abstracted via services
- **Domain Models**: Clean dataclasses separate from ORM models
- **Modular Design**: Each feature in its own module

## Future Work

- [ ] Implement PyQt6 UI components
- [ ] Real-time messaging (WebSocket/SignalR)
- [ ] File/image uploads
- [ ] Push notifications
- [ ] Bot scripting engine
- [ ] Message encryption

## License

MIT License

## Contributing

Contributions are welcome! Please follow the existing code style and add tests for new features.
