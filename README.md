# Film Tracker

A single-user film photography tracker web application built with AWS SAM, DynamoDB, Cognito, and React.

## Architecture

- **Frontend**: React SPA hosted on S3 + CloudFront
- **Backend**: AWS SAM + API Gateway (HTTP API) + Lambda (Python 3.12) + DynamoDB
- **Auth**: Cognito User Pool + JWT authorizer
- **Database**: DynamoDB single-table design with GSIs

## Features

- **Shoots Management**: Track film photography shoots with full CRUD operations
- **Reference Data**: Manage cameras, lenses, films, and developers
- **Stock Management**: Track film stock quantities
- **Dashboard**: View yearly statistics, monthly counts, top cameras, and top films
- **Authentication**: Secure login via Cognito Hosted UI with PKCE

## Repository Structure

```
film-tracker/
├── backend/
│   ├── template.yaml           # SAM template
│   ├── samconfig.toml          # SAM configuration
│   ├── src/
│   │   ├── app/
│   │   │   ├── main.py         # Lambda handler
│   │   │   ├── config.py       # Configuration
│   │   │   ├── auth.py         # JWT helpers
│   │   │   ├── dynamo.py       # DynamoDB helpers
│   │   │   ├── models.py       # Pydantic models
│   │   │   ├── keys.py         # Key generation
│   │   │   └── routes/         # API route handlers
│   │   └── requirements.txt
│   └── tests/                  # Unit tests
└── frontend/
    ├── package.json
    ├── vite.config.js
    ├── index.html
    └── src/
        ├── main.jsx
        ├── App.jsx
        ├── api/                # Auth & API client
        └── pages/              # React pages
```

## Prerequisites

- AWS CLI configured with appropriate credentials
- AWS SAM CLI installed
- Node.js 18+ and npm
- Python 3.12+

## Backend Setup & Deployment

### 1. Install Dependencies

```bash
cd backend
pip install -r src/requirements.txt
```

### 2. Configure SAM

**IMPORTANT**: Edit `backend/samconfig.toml` and replace `YOUR-UNIQUE-ID` in the `CognitoDomainPrefix` parameter with a globally unique value.

The Cognito domain prefix must be:
- Globally unique across ALL AWS accounts (not just your account)
- Lowercase letters, numbers, and hyphens only
- Example: `film-tracker-dev-yourname123` or `film-tracker-dev-$(date +%s)`

If you see an error like "Invalid request provided: AWS::Cognito::UserPoolDomain", it means the domain prefix is already taken. Choose a different value.

### 3. Build and Deploy

```bash
cd backend
sam build
sam deploy --guided
```

During guided deployment, provide:
- Stack name (e.g., `film-tracker-dev`)
- AWS Region (e.g., `eu-west-2`)
- CognitoDomainPrefix (unique value)
- FrontendCallbackURL (for dev: `http://localhost:5173/callback`)
- FrontendLogoutURL (for dev: `http://localhost:5173`)

### 4. Note the Outputs

After deployment, SAM will output:
- `ApiEndpoint`: API Gateway URL
- `UserPoolId`: Cognito User Pool ID
- `UserPoolClientId`: Cognito App Client ID
- `UserPoolDomain`: Cognito Hosted UI domain
- `CloudFrontURL`: Frontend distribution URL
- `FrontendBucketName`: S3 bucket name

### 5. Create a User

```bash
aws cognito-idp admin-create-user \
  --user-pool-id <UserPoolId> \
  --username <email> \
  --user-attributes Name=email,Value=<email> Name=email_verified,Value=true \
  --temporary-password <TempPassword>
```

## Frontend Setup & Deployment

### 1. Install Dependencies

```bash
cd frontend
npm install
```

### 2. Configure Environment

Copy `.env.example` to `.env` and fill in values from SAM outputs:

```bash
cp .env.example .env
```

Edit `.env`:
```
VITE_API_ENDPOINT=<ApiEndpoint from SAM outputs>
VITE_USER_POOL_ID=<UserPoolId from SAM outputs>
VITE_USER_POOL_CLIENT_ID=<UserPoolClientId from SAM outputs>
VITE_USER_POOL_DOMAIN=<UserPoolDomain from SAM outputs>
VITE_CALLBACK_URL=http://localhost:5173/callback
VITE_LOGOUT_URL=http://localhost:5173
```

### 3. Build Frontend

```bash
npm run build
```

### 4. Deploy to S3

```bash
aws s3 sync dist/ s3://<FrontendBucketName>/ --delete
```

### 5. Invalidate CloudFront Cache

```bash
aws cloudfront create-invalidation \
  --distribution-id <DistributionId> \
  --paths "/*"
```

Get DistributionId from CloudFront console or:
```bash
aws cloudfront list-distributions --query "DistributionList.Items[?Origins.Items[?DomainName=='<FrontendBucketName>.s3.amazonaws.com']].Id" --output text
```

## Local Development

### Backend

#### Option A: SAM Local with DynamoDB Local

1. Start DynamoDB Local:
```bash
docker run -p 8000:8000 amazon/dynamodb-local
```

2. Create local table:
```bash
aws dynamodb create-table \
  --table-name FilmTracker-dev \
  --attribute-definitions \
    AttributeName=PK,AttributeType=S \
    AttributeName=SK,AttributeType=S \
    AttributeName=GSI1PK,AttributeType=S \
    AttributeName=GSI1SK,AttributeType=S \
    AttributeName=GSI2PK,AttributeType=S \
    AttributeName=GSI2SK,AttributeType=S \
  --key-schema \
    AttributeName=PK,KeyType=HASH \
    AttributeName=SK,KeyType=RANGE \
  --global-secondary-indexes \
    "[{\"IndexName\":\"GSI1\",\"KeySchema\":[{\"AttributeName\":\"GSI1PK\",\"KeyType\":\"HASH\"},{\"AttributeName\":\"GSI1SK\",\"KeyType\":\"RANGE\"}],\"Projection\":{\"ProjectionType\":\"ALL\"}},{\"IndexName\":\"GSI2\",\"KeySchema\":[{\"AttributeName\":\"GSI2PK\",\"KeyType\":\"HASH\"},{\"AttributeName\":\"GSI2SK\",\"KeyType\":\"RANGE\"}],\"Projection\":{\"ProjectionType\":\"ALL\"}}]" \
  --billing-mode PAY_PER_REQUEST \
  --endpoint-url http://localhost:8000
```

3. Start SAM local:
```bash
cd backend
sam local start-api --env-vars env.json
```

Create `env.json`:
```json
{
  "FilmTrackerFunction": {
    "TABLE_NAME": "FilmTracker-dev",
    "ENVIRONMENT": "dev"
  }
}
```

#### Option B: Use Deployed AWS Resources

Point your local frontend to the deployed API endpoint.

### Frontend

```bash
cd frontend
npm run dev
```

Access at `http://localhost:5173`

## Testing

### Backend Unit Tests

```bash
cd backend
python -m pytest tests/
```

Or run individual test files:
```bash
python tests/test_keys.py
python tests/test_cursor.py
python tests/test_validation.py
```

## API Endpoints

All endpoints require JWT authentication via `Authorization: Bearer <token>` header.

### Reference Data
- `GET /api/refs/all` - Get all reference data
- `GET /api/refs/cameras` - List cameras
- `POST /api/refs/cameras` - Create camera
- `PUT /api/refs/cameras/{cameraId}` - Update camera
- `DELETE /api/refs/cameras/{cameraId}` - Delete camera
- Similar endpoints for lenses, films, developers

### Shoots
- `GET /api/shoots?from=YYYY-MM-DD&to=YYYY-MM-DD&limit=100&cursor=...` - List shoots
- `GET /api/shoots/{shootId}` - Get shoot
- `POST /api/shoots` - Create shoot
- `PUT /api/shoots/{shootId}` - Update shoot
- `DELETE /api/shoots/{shootId}` - Delete shoot
- `GET /api/shoots/by-camera/{cameraId}` - List shoots by camera
- `GET /api/shoots/by-film/{filmId}` - List shoots by film

### Stock
- `GET /api/stock` - List stock
- `PUT /api/stock/{filmId}` - Update stock quantity
- `POST /api/stock/reconcile` - Reconcile stock items

### Dashboard
- `GET /api/dash/summary?year=YYYY` - Get dashboard summary

## DynamoDB Schema

### Single Table Design

**Table**: `FilmTracker-{Environment}`

**Keys**:
- `PK` (partition key)
- `SK` (sort key)

**GSIs**:
- `GSI1`: `GSI1PK` (partition), `GSI1SK` (sort) - for camera queries
- `GSI2`: `GSI2PK` (partition), `GSI2SK` (sort) - for film queries

### Entity Patterns

**Shoots**:
- `PK`: `USER#ME`
- `SK`: `SHOOT#YYYY-MM-DD#<shootId>`
- `GSI1PK`: `CAMERA#<cameraId>`
- `GSI1SK`: `YYYY-MM-DD#<shootId>`
- `GSI2PK`: `FILM#<filmId>`
- `GSI2SK`: `YYYY-MM-DD#<shootId>`

**Cameras**:
- `PK`: `USER#ME`
- `SK`: `CAMERA#<cameraId>`

**Films**:
- `PK`: `USER#ME`
- `SK`: `FILM#<filmId>`

**Stock**:
- `PK`: `USER#ME`
- `SK`: `STOCK#FILM#<filmId>`

## Production Deployment

### Update Frontend URLs

1. Update SAM parameters for production:
```bash
sam deploy --config-env prod \
  --parameter-overrides \
    FrontendCallbackURL=https://<CloudFrontURL>/callback \
    FrontendLogoutURL=https://<CloudFrontURL>
```

2. Update frontend `.env` with production values

3. Rebuild and deploy frontend

### Custom Domain (Optional)

1. Request ACM certificate in `us-east-1` for CloudFront
2. Add custom domain to CloudFront distribution
3. Update Route53 DNS records
4. Update Cognito callback URLs

## Troubleshooting

### Deployment Errors

**Error: "Invalid request provided: AWS::Cognito::UserPoolDomain"**

This error occurs when the `CognitoDomainPrefix` is already taken or invalid.

**Solution**:
1. Edit `backend/samconfig.toml`
2. Replace `YOUR-UNIQUE-ID` in the `CognitoDomainPrefix` parameter with a unique value
3. Use lowercase letters, numbers, and hyphens only
4. Try adding a timestamp: `film-tracker-dev-$(date +%s)`
5. Delete the failed stack: `aws cloudformation delete-stack --stack-name film-tracker-dev`
6. Redeploy with the new unique prefix

**Stack Rollback**

If deployment fails and stack is in `ROLLBACK_COMPLETE` state:
```bash
aws cloudformation delete-stack --stack-name film-tracker-dev
# Wait for deletion to complete
sam deploy --guided
```

### Authentication Issues

- Verify Cognito callback URLs match exactly
- Check browser console for CORS errors
- Ensure JWT token is being sent in Authorization header

### API Errors

- Check CloudWatch Logs for Lambda function
- Verify DynamoDB table exists and has correct GSIs
- Confirm IAM permissions for Lambda execution role

### Frontend Build Issues

- Clear node_modules and reinstall: `rm -rf node_modules && npm install`
- Check Node.js version: `node --version` (should be 18+)

## License

MIT

## Support

For issues and questions, please open a GitHub issue.
