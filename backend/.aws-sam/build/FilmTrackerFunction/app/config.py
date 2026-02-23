import os

# Environment variables
TABLE_NAME = os.environ.get('TABLE_NAME', 'FilmTracker-dev')
ENVIRONMENT = os.environ.get('ENVIRONMENT', 'dev')
USER_POOL_ID = os.environ.get('USER_POOL_ID', '')
USER_POOL_CLIENT_ID = os.environ.get('USER_POOL_CLIENT_ID', '')
AWS_REGION = os.environ.get('AWS_REGION', 'eu-west-2')

# Single user partition key
USER_PK = "USER#ME"

# Timezone
TIMEZONE = "Europe/London"
