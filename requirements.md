You are a Senior Backend Engineer and Test Automation Architect.
Create a complete local training project for API testing and integration testing practice.
Goal
The application must simulate a real SaaS subscription platform with a payment provider integration.
The project is intended for QA Engineers who want to practice:
• API testing
• Integration testing
• Contract testing
• Payment flow testing
• Authentication testing
• Error handling testing
• Data validation testing
• Postman collections
• Playwright API tests
• Backend debugging
The application must be runnable locally.
Tech Stack
• Python 3.13+
• FastAPI
• Pydantic
• SQLite (for simplicity)
• SQLAlchemy
• Strawberry GraphQL
• Uvicorn
• Docker support
• Swagger/OpenAPI documentation
• pytest
Main Business Flow
Subscription Purchase Flow
The application should simulate a subscription purchase process.

Subscription Plans
Predefined plans:
Plan - Amount - Currency
plan1 - 10 - USD
plan2 - 50 - USD
plan3 - 100 - USD

Endpoints:
GET /plans
GET /plans/{id}

User Registration
Endpoint:
POST /users/register
Fields:
• first_name
• last_name
• address
• email
• password
Validation requirements:
first_name:
• required
• min 2 chars
• max 50 chars
• letters only
last_name:
• required
• min 2 chars
• max 50 chars
• letters only
address:
• required
• min 5 chars
• max 200 chars
email:
• valid email format
• unique
password:
• min 8 chars
• max 64 chars
Return:
• user_id
• created_at
Create many validation scenarios.
Examples:
• duplicate email
• missing fields
• invalid email
• short password
• too long values

Login
Endpoint:
POST /auth/login
Request:
{
"email": "user@test.com",
"password": "password123"
}
Return:
{
"access_token": "...",
"token_type": "bearer"
}
Store password in plain text intentionally because this project is for testing practice.
Add:
• invalid password scenario
• user not found scenario
• locked account scenario

Payment Data Collection
Endpoint:
POST /payments/tokenize
Request:
{
"card_number": "4111111111111111",
"cvv": "123",
"expiry_month": "12",
"expiry_year": "2030",
"cardholder_name": "John Smith"
}
Behavior:
Do not store card number or CVV.
Generate:
{
"card_token": "tok_xxxxxxxxx"
}
Validation:
• card length
• Luhn algorithm
• CVV length
• expired card
• invalid cardholder name

Fake Worldpay Integration
Create a separate service module that acts as a mock payment gateway.
The service should mimic real payment provider behavior.
Endpoint:
POST /payments/charge
Input:
{
"user_id": "...",
"plan_id": "...",
"card_token": "..."
}
The application must call the mock gateway internally.

Payment Scenarios
Support all scenarios below.
Authorized
Response:
{
"status": "AUTHORIZED"
}
Settled
Response:
{
"status": "SETTLED"
}
Declined
Response:
{
"status": "DECLINED",
"reason": "INSUFFICIENT_FUNDS"
}
Invalid Card
Response:
{
"status": "DECLINED",
"reason": "INVALID_CARD"
}
Fraud Suspected
Response:
{
"status": "DECLINED",
"reason": "FRAUD_SUSPECTED"
}
3DS Challenge Required
Response:
{
"status": "3DS_REQUIRED"
}
Timeout
Response:
{
"status": "TIMEOUT"
}
Provider Internal Error
Response:
{
"status": "PROVIDER_ERROR"
}
Duplicate Payment
Response:
{
"status": "DUPLICATE_TRANSACTION"
}
Implement test card numbers that trigger each scenario.
Example:
4111111111111111 → SETTLED
4000000000000002 → DECLINED
etc.
Create at least 10 different test cards.

Subscription Creation
Endpoint:
POST /subscriptions
Flow:
1. User chooses plan.
2. User tokenizes card.
3. User creates subscription.
4. Backend calls payment provider.
5. Backend stores payment result.
6. Backend creates subscription if payment succeeds.
Response:
{
"subscription_id": "...",
"payment_status": "SETTLED",
"plan_name": "plan2",
"amount": 50,
"currency": "USD"
}

User Profile
Protected endpoint.
GET /profile
Authorization:
Bearer token required.
Return:
{
"user": {...},
"subscription": {...},
"payments": [...]
}

Payment History
GET /payments
Return list of all payments.
Add pagination.