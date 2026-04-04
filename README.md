# 🚀 Finance Data Processing & Access Control System

[![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql)](https://www.postgresql.org/)
[![Redis](https://img.shields.io/badge/redis-%23DD0031.svg?style=for-the-badge&logo=redis&logoColor=white)](https://redis.io/)
[![Docker](https://img.shields.io/badge/docker-%230db7ed.svg?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)

A high-performance, secure, and scalable finance dashboard backend built with **FastAPI**. This system implements granular **Role-Based Access Control (RBAC)**, real-time financial analytics, and robust data persistence with PostgreSQL and Redis caching.

---

## ✨ Detailed Features List

### 🚀 Core Backend Capabilities
- **High-Performance API**: Written in FastAPI, leveraging Python's `asyncio` for blistering fast I/O bound operations.
- **Strict Data Validation**: Deep integration with Pydantic v2 to guarantee strict data contracts and self-documenting APIs.
- **Server-Side Rendering Ready**: Fully optimized endpoints providing pagination, date-filtering, and categorical search directly from the database level.
- **Resiliency & Soft Deletes**: Zero data-loss architecture utilizing `is_deleted` flags to retain critical financial history safely.

### 🔐 Enterprise-Grade Security (RBAC)
- **Role Hierarchy Model**: Distinct permission tiers (Viewer, Analyst, Admin) mapped to integer scales for future-proof granular scaling.
- **Dynamic JWT Authentication**: Safe, stateless access tokens coupled with stateful refresh tokens stored in the DB (allowing forced logouts of remote devices).
- **Endpoint Protection**: Customized FastAPI dependencies `require_min_role()` to block unauthorized requests before they hit controllers.

### ⚡ Sub-Millisecond Caching Strategy
- **Redis Integration**: Write-through/invalidation caching ensures the dashboard aggregation queries hit the cache instantly for active users.
- **Automated Invalidation**: The cache is surgically purged the moment a user creates, edits, or deletes a transaction.

### 👥 Admin Command Center
- **System-wide Omniscience**: Admin-dedicated endpoints (`/records/all`, `/users/`) allowing complete platform administration.
- **Role Management & Account Freezing**: Immediate backend access to elevate user roles or block malicious accounts by toggling `is_active`.

---

## 👤 Author Information
- **Name:** Asutosh Sidhya
- **Role:** Backend Developer Intern (Assignment)
- **Backend Repo:** [GitHub | finance-backend-zorvyn](https://github.com/sidhyaashu/finance-backend-zorvyn.git)
- **Frontend Repo:** [GitHub | finance-frontend-zorvyn](https://github.com/sidhyaashu/finance-frontend-zorvyn)

---

## 🖼️ User Interface Preview

### Main Dashboard
![Main Dashboard](images/dashboard-1.png)

### Analytics Overview
![Analytics Overview](images/analytic-dashboard.png)

### User Management
![Admin User Management](images/admin-usermanagement.png)

### Financial Records
![Financial Records Management](images/admin-record.png)

### Role-Based Views
![Role-Specific Record View](images/analytic-record.png)

---

## 🏗️ System Architecture

### 1. High-Level System Architecture
```mermaid
flowchart TD
    Client[Client / Frontend] -->|HTTP Request| Nginx[Nginx Reverse Proxy]

    Nginx --> FastAPI[FastAPI App]

    FastAPI --> AuthService[Auth Service]
    FastAPI --> RecordService[Record Service]
    FastAPI --> DashboardService[Dashboard Service]

    AuthService --> Postgres[(PostgreSQL)]
    RecordService --> Postgres
    DashboardService --> Postgres

    RecordService --> Redis[(Redis Cache)]
    DashboardService --> Redis

    FastAPI --> Middleware[Middleware<br/>Logging • Rate Limit]

    Postgres --> Alembic[Alembic Migrations]

    style Client fill:#1abc9c
    style FastAPI fill:#6c5ce7
    style Postgres fill:#0984e3
    style Redis fill:#e17055
    style Nginx fill:#2d3436
```

### 2. Internal Backend Request Lifecycle
```mermaid
sequenceDiagram
    participant Client
    participant API as FastAPI Router
    participant Middleware
    participant Deps as Dependencies (Auth)
    participant Service
    participant Repo
    participant DB as PostgreSQL
    participant Cache as Redis

    Client->>API: HTTP Request
    API->>Middleware: Process Request (logging, rate limit)

    Middleware->>Deps: Validate Token
    Deps-->>Middleware: User Context / Reject

    Middleware->>Service: Call Business Logic

    Service->>Cache: Check Cache
    alt Cache Hit
        Cache-->>Service: Return Cached Data
    else Cache Miss
        Service->>Repo: Fetch Data
        Repo->>DB: Query
        DB-->>Repo: Result
        Repo-->>Service: Data
        Service->>Cache: Store Result
    end

    Service-->>API: Response
    API-->>Client: HTTP Response
```

### 3. FastAPI Internal Layered Architecture
```mermaid
flowchart TD
    A[API Layer<br/>routes/endpoints] --> B[Dependencies<br/>auth, permissions]
    B --> C[Service Layer<br/>business logic]
    C --> D[Repository Layer<br/>DB operations]
    D --> E[Database<br/>PostgreSQL]

    C --> F[Cache Layer<br/>Redis]
    A --> G[Middleware<br/>logging, rate limit]

    style A fill:#6c5ce7
    style C fill:#00b894
    style D fill:#fdcb6e
    style E fill:#0984e3
    style F fill:#e17055
```

> **💡 Architecture Insight:** The system follows a layered architecture where the API handles requests, dependencies enforce authentication and RBAC, services contain business logic, repositories abstract database operations, and the data layer includes PostgreSQL and Redis. Cross-cutting concerns like logging and rate limiting are handled via middleware.

---

## 🔐 Security & RBAC Flow

The system implements a strict **RBAC (Role-Based Access Control)** model using JWT access tokens and database-backed refresh tokens.

```mermaid
sequenceDiagram
    participant User
    participant API
    participant AuthService
    participant DB
    participant Redis

    User->>API: Login (email, password)
    API->>AuthService: Validate Credentials
    AuthService->>DB: Fetch User
    DB-->>AuthService: User Data

    AuthService->>AuthService: Verify Password
    AuthService->>AuthService: Generate JWT + Refresh Token
    AuthService->>DB: Store Refresh Token

    AuthService-->>API: Tokens
    API-->>User: Access + Refresh Token

    User->>API: Request (with JWT)
    API->>AuthService: Verify Token
    AuthService-->>API: User + Role

    API->>API: Check Permissions (RBAC)
    alt Authorized
        API-->>User: Success Response
    else Unauthorized
        API-->>User: 403 Forbidden
    end
```

> **💡 Auth Insight:** Authentication uses JWT-based access tokens and refresh tokens. On login, the system verifies credentials, issues tokens, and stores the refresh token in the database. For each request, the JWT is validated and RBAC is enforced based on user role. If the access token expires, a new one can be generated using a valid refresh token.

### Access Levels
| Role | Capabilities |
| :--- | :--- |
| **Viewer** | Read-only access to own dashboard and personal records. |
| **Analyst** | Can view records/insights and create/update personal financial entries. |
| **Admin** | Full system access: User management, global record modification, and aggregate analytics. |

---

## 🗄️ Database Schema (ERD)

```mermaid
erDiagram

    USERS {
        UUID id PK
        STRING email UK
        STRING hashed_password
        STRING full_name
        ENUM role
        BOOLEAN is_active
        TIMESTAMP created_at
        TIMESTAMP updated_at
        TIMESTAMP deleted_at
    }

    RECORDS {
        UUID id PK
        UUID user_id FK
        NUMERIC amount
        ENUM type
        STRING category
        DATE date
        TEXT notes
        TIMESTAMP created_at
        TIMESTAMP updated_at
        TIMESTAMP deleted_at
    }

    AUDIT_LOGS {
        UUID id PK
        UUID user_id FK
        STRING action
        STRING resource
        UUID resource_id
        JSON detail
        TIMESTAMP created_at
    }

    REFRESH_TOKENS {
        UUID id PK
        UUID user_id FK
        STRING token_hash UK
        TIMESTAMP expires_at
        BOOLEAN revoked
        TIMESTAMP created_at
    }

    USERS ||--o{ RECORDS : owns
    USERS ||--o{ AUDIT_LOGS : generates
    USERS ||--o{ REFRESH_TOKENS : holds
```

---

## ⚡ Caching Strategy (Redis)

To ensure sub-millisecond response times for dashboard aggregates, we implement a **Write-Through/Invalidation** caching strategy.

```mermaid
flowchart TD
    Client --> API
    API --> Service

    Service -->|Check| Redis[(Redis)]

    Redis -->|Hit| Service
    Redis -->|Miss| DB[(PostgreSQL)]

    DB --> Service
    Service -->|Store Cache| Redis

    Service --> API
    API --> Client

    subgraph Cache Keys
        K1["user:{id}:records"]
        K2["dashboard:summary:{user_id}"]
        K3["rate_limit:{user_id}"]
    end

    style Redis fill:#e17055
    style DB fill:#0984e3
```

> **💡 Cache Strategy:**
> * **What is cached:** Dashboard summaries and recent records.
> * **Key format:** `user:{id}:records`, `dashboard:summary:{user_id}`.
> * **Invalidation:** On record create/update/delete → invalidate user-specific cache keys to ensure data consistency.

- **Cached Items:** Personal dashboard summaries, recent activity.
- **Invalidation:** Automatically purged on any `CREATE`, `UPDATE`, or `DELETE` operation for that user.

---

## 🛠️ Installation & Setup

### 🐳 Method 1: Docker (Recommended)
The fastest way to get everything running including PostgreSQL, Redis, and Nginx.

```bash
# 1. Clone & Enter
git clone https://github.com/sidhyaashu/finance-backend-zorvyn.git
cd finance-backend

# 2. Environment Setup
cp .env.example .env
# Open .env and adjust if necessary

# 3. Spin up Services
docker-compose up -d --build

# 4. Seed Data (Admin, Analyst, Viewer)
docker exec -it finance-backend-api-1 python -m scripts.seed_data
```

### 💻 Method 2: Local Development
Ensure you have **Python 3.10+**, **PostgreSQL**, and **Redis** installed.

```bash
# 1. Create Virtual Environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 2. Install Dependencies
pip install -r requirements.txt

# 3. Setup Database
# Ensure PostgreSQL is running and DATABASE_URL in .env is correct
alembic upgrade head

# 4. Seed Initial Data
python -m scripts.seed_data

# 5. Run API Server
uvicorn app.main:app --reload
```

---

## 🧪 Testing Suite
We maintain high code quality through a comprehensive test suite (Unit + Integration).

```bash
# Run all tests (Uses in-memory SQLite)
pytest

# View coverage
pytest --cov=app tests/
```

---

## 📐 Key Design Decisions

1.  **Repository Pattern:** Decouples business logic from database operations, making the service layer cleaner and easier to test.
2.  **Soft Deletion:** Financial records use an `is_deleted` flag. This ensures we never lose historical data even if a user "deletes" a record.
3.  **Stateless JWT:** Authentication is handled via JWTs, but we track refresh tokens in the DB to allow for remote session revocation (logout all devices).
4.  **Numerical Role Hierarchy:** Roles are mapped to integers (`Viewer=10, Analyst=20, Admin=30`). This allows for elegant range-based permission checks (e.g., `role >= 20`).
5.  **Pydantic V2:** Extensive use of Pydantic for request validation and response serialization, ensuring strict data contracts.

---

## 🤔 Assumptions
- **Currency Scope:** All financial records are currently assumed to represent a single base currency, as real-time multi-currency conversion is outside the MVP scope.
- **Data Deletion:** "Deleted" records are never actually removed from the database immediately. We employ soft-deletion to ensure financial compliance and prevent accidental permanent loss.
- **Timezones:** All dates and times are stored and processed purely in UTC to eliminate regional discrepancies.

---

## ⚖️ Trade-offs
- **Relational vs. NoSQL:** Chose PostgreSQL over a NoSQL document database to enforce strict ACID compliance and guarantee referential integrity across the financial ledger, trading off some theoretical horizontal scaling speed for absolute data safety.
- **Redis Write-Through Caching:** This strategy drastically speeds up dashboard load times read requests (essential for a dashboard). However, it slightly increases the latency of write operations (create/update/delete) as they must simultaneously invalidate the cache to prevent stale data.

---

## 💻 API Example

Here is a quick example of interacting with the API to create a new financial record.

**POST** `/api/v1/records/`
*Headers: `Authorization: Bearer <your_jwt_token>`*

**Request Payload:**
```json
{
  "amount": 1500.00,
  "type": "income",
  "category": "Salary",
  "date": "2023-10-01",
  "notes": "October Base Salary"
}
```

**Response Example (200 OK):**
```json
{
  "id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
  "user_id": "123e4567-e89b-12d3-a456-426614174000",
  "amount": 1500.00,
  "type": "income",
  "category": "Salary",
  "date": "2023-10-01",
  "notes": "October Base Salary",
  "created_at": "2023-10-01T12:00:00Z",
  "updated_at": "2023-10-01T12:00:00Z"
}
```

---

## 📡 API Documentation
Once running, you can explore the interactive API documentation at:
- **Swagger UI:** [http://localhost:8000/docs](http://localhost:8000/docs)
- **Redoc:** [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## 🤝 Contact
**Asutosh Sidhya**  
📧 [sidhyaasutosh@gmail.com](mailto:sidhyaasutosh@gmail.com)  
📞 +91 9749571885  
🔗 [LinkedIn](https://www.linkedin.com/in/asutoshsidhya8170/) | [Portfolio](https://sidhya-profile.vercel.app/) | [Frontend UI](https://github.com/sidhyaashu/finance-frontend-zorvyn)
