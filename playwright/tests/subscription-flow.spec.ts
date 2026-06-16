import { test, expect, APIRequestContext } from "@playwright/test";

/**
 * End-to-end API tests for the subscription purchase flow plus payment-gateway
 * scenarios. Each test uses a unique email so runs are independent against a
 * persistent database.
 */

function uniqueEmail(): string {
  return `qa_${Date.now()}_${Math.floor(Math.random() * 1e6)}@test.com`;
}

async function registerUser(request: APIRequestContext, email: string) {
  const res = await request.post("/users/register", {
    data: {
      first_name: "John",
      last_name: "Smith",
      address: "221B Baker Street, London",
      email,
      password: "password123",
    },
  });
  expect(res.status()).toBe(201);
  return (await res.json()).user_id as string;
}

async function login(request: APIRequestContext, email: string) {
  const res = await request.post("/auth/login", {
    data: { email, password: "password123" },
  });
  expect(res.status()).toBe(200);
  return (await res.json()).access_token as string;
}

async function tokenize(request: APIRequestContext, cardNumber: string) {
  const res = await request.post("/payments/tokenize", {
    data: {
      card_number: cardNumber,
      cvv: "123",
      expiry_month: "12",
      expiry_year: "2030",
      cardholder_name: "John Smith",
    },
  });
  expect(res.status()).toBe(201);
  return (await res.json()).card_token as string;
}

test("plans are available", async ({ request }) => {
  const res = await request.get("/plans");
  expect(res.status()).toBe(200);
  expect((await res.json()).length).toBe(3);
});

test("happy path: register -> login -> tokenize -> subscribe", async ({ request }) => {
  const email = uniqueEmail();
  await registerUser(request, email);
  const token = await login(request, email);
  const cardToken = await tokenize(request, "4111111111111111"); // SETTLED

  const res = await request.post("/subscriptions", {
    headers: { Authorization: `Bearer ${token}` },
    data: { plan_id: "plan2", card_token: cardToken },
  });
  expect(res.status()).toBe(201);
  const body = await res.json();
  expect(body.payment_status).toBe("SETTLED");
  expect(body.amount).toBe(50);
});

test("registration rejects duplicate email", async ({ request }) => {
  const email = uniqueEmail();
  await registerUser(request, email);
  const res = await request.post("/users/register", {
    data: {
      first_name: "John",
      last_name: "Smith",
      address: "221B Baker Street, London",
      email,
      password: "password123",
    },
  });
  expect(res.status()).toBe(409);
});

test("declined card returns 402 on subscribe", async ({ request }) => {
  const email = uniqueEmail();
  await registerUser(request, email);
  const token = await login(request, email);
  const cardToken = await tokenize(request, "4000000000000002"); // DECLINED

  const res = await request.post("/subscriptions", {
    headers: { Authorization: `Bearer ${token}` },
    data: { plan_id: "plan1", card_token: cardToken },
  });
  expect(res.status()).toBe(402);
});

test("profile requires a bearer token", async ({ request }) => {
  const res = await request.get("/profile");
  expect(res.status()).toBe(401);
});
