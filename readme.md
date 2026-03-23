## About project
> A simple posts-based application—nothing overly complex. Users can create an account, confirm their email, and then create, like, or dislike posts.

> Posts are publicly accessible and can be viewed without authentication.

> Authentication is implemented using JWTs for user identification and database-stored tokens for refreshing both access and refresh tokens.

> The authentication system includes all standard features expected in a modern application: registration, login, logout, password reset, password change, and email confirmation.

> Posts can be filtered by category, author, or title, making it easy to navigate and search content. 

> Emails are handled through Mailgun.

The project has a few rough edges. One notable downside is that the routes are tightly coupled with SQLAlchemy and Redis, which impacts overall modularity and testability.

This project was built quickly within a few hours to demonstrate familiarity with FastAPI, SQL, ORM, Docker.
It is not a finished application or neither a work in progress, it was made just to show something.


## Installation
```
git clone https://github.com/username6379/discussion-forum .
```

## Start up
```
docker compose up -d
```
Doesn't exist a script to run before running server


### Used stack
- Fastapi
- SQLAlchemy
- Redis
- Docker