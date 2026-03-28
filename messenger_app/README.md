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
│   ├── main.py                   # Application entry point
│   ├── config.py                 # Configuration management
│   ├── database/                 # Database layer
│   │   ├── __init__.py
│   │   ├── connection.py         # SQLAlchemy connection management
│   │   ├── init_db.py            # Schema initialization & seeding
│   │   └── models.py             # SQLAlchemy ORM models
│   ├── auth/                     # Authentication & Authorization
│   │   ├── __init__.py
│   │   ├── authentication.py     # Login, register, JWT tokens
│   │   └── authorization.py      # RBAC, permissions, decorators
│   ├── models/                   # Domain models (dataclasses)
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── message.py
│   │   ├── group.py
│   │   └── bot.py
│   ├── services/                 # Business logic layer
│   │   ├── __init__.py
│   │   ├── user_service.py
│   │   ├── message_service.py
│   │   ├── group_service.py
│   │   └── bot_service.py
│   └── ui/                       # PyQt6 UI components (TODO)
│       └── __init__.py
├── tests/                        # Test files
├── .env.example                  # Environment variables template
├── requirements.txt              # Python dependencies
└── README.md
```

## Requirements

- Python 3.10+
- PostgreSQL 12+
- PyQt6
- SQLAlchemy 2.0+

## Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd messenger_app
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure database:**
   ```bash
   cp .env.example .env
   # Edit .env with your database credentials
   ```

5. **Initialize database:**
   ```python
   from app.database import initialize_database
   initialize_database()
   ```

6. **Run the application:**
   ```bash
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
