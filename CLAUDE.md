# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

### Backend
```bash
cd backend
pip install -r src/requirements.txt
sam build
sam deploy --guided

# Run all unit tests
python -m pytest tests/

# Run individual test files
python tests/test_keys.py
python tests/test_cursor.py
python tests/test_validation.py

# Local development (requires Docker + DynamoDB Local on port 8000)
sam local start-api --env-vars env.json
```

### Frontend
```bash
cd frontend
npm install
npm run dev        # Dev server at http://localhost:5173
npm run build
npm run lint       # ESLint with --max-warnings 0 (strict)
```

### Local DynamoDB Setup
```bash
# Start DynamoDB Local
docker run -p 8000:8000 amazon/dynamodb-local

# Create table (or use the dynamo.sh helper script at repo root)
bash dynamo.sh
```

## Architecture

### Overview
Single-user film photography tracker. Backend is a single AWS Lambda function (Python 3.12, arm64) fronted by API Gateway HTTP API. Frontend is a React 18 SPA built with Vite, hosted on S3 + CloudFront. Auth uses Cognito with PKCE flow; the Lambda itself does no auth — token validation is entirely handled by the API Gateway JWT authorizer.

### Backend Routing Pattern
There is no web framework. `backend/src/app/main.py` is the single Lambda entry point. It manually dispatches requests by matching `httpMethod` + `path` using a series of `if/elif` statements, then delegates to handler functions in `backend/src/app/routes/`. When adding endpoints, follow this dispatch pattern and register the route in `main.py`.

All route modules receive `(event, user_id, db)` where `user_id` is extracted from JWT claims (`auth.py`) and `db` is a `DynamoDB` wrapper instance (`dynamo.py`).

### DynamoDB Single-Table Design
**Table name**: `FilmTracker-{Environment}` (e.g. `FilmTracker-dev`)

All entities share `PK=USER#ME`. The sort key prefix determines entity type:

| Entity | SK prefix | GSI attributes |
|--------|-----------|----------------|
| Shoot | `SHOOT#YYYY-MM-DD#{shootId}` | GSI1PK=`CAMERA#{id}`, GSI1SK=`date#id`, GSI2PK=`FILM#{id}`, GSI2SK=`date#id` |
| Camera | `CAMERA#{id}` | — |
| Lens | `LENS#{id}` | — |
| Film | `FILM#{id}` | — |
| Developer | `DEV#{id}` | — |
| Stock | `STOCK#FILM#{id}` | — |

**GSI1** (`GSI1PK`/`GSI1SK`) enables querying shoots by camera. **GSI2** (`GSI2PK`/`GSI2SK`) enables querying shoots by film. Key construction logic lives in `backend/src/app/keys.py` — always use these helpers rather than building key strings inline.

IDs are ULIDs. Pagination uses cursor-based encoding (base64url of `LastEvaluatedKey`) implemented in `dynamo.py`.

### Frontend Auth Flow
`frontend/src/api/auth.js` implements PKCE. On login, a code verifier is stored in sessionStorage and the user is redirected to Cognito. The `/callback` page exchanges the authorization code for tokens using the stored verifier. Tokens are kept in sessionStorage and injected as `Authorization: Bearer` headers by the `ApiClient` class in `frontend/src/api/client.js`. A 401 response triggers automatic logout.

### Key Files
- `backend/src/app/main.py` — Lambda handler and route dispatch table
- `backend/src/app/keys.py` — DynamoDB key construction helpers
- `backend/src/app/dynamo.py` — DynamoDB wrapper (query, paginate, update helpers)
- `backend/src/app/models.py` — Pydantic request/response models
- `backend/template.yaml` — SAM/CloudFormation infrastructure definition
- `backend/samconfig.toml` — SAM deployment config (update `CognitoDomainPrefix` before first deploy — must be globally unique)
- `frontend/src/api/client.js` — Centralized API client
- `frontend/src/App.jsx` — React Router setup with private route guard

### Referential Integrity
Before deleting a camera or film, the backend checks that no shoot references it. This logic is in `routes/refs.py`. Stock items are linked to films; use `POST /api/stock/reconcile` to create missing stock records after adding new films.
