
from app import app


app.config["TESTING"] = True

client = app.test_client()


# ----------------------------------------
# Homepage security headers
# ----------------------------------------

response = client.get("/")

assert response.status_code == 200

assert response.headers["X-Content-Type-Options"] == "nosniff"
print("PASS: MIME-type sniffing protection")

assert response.headers["X-Frame-Options"] == "DENY"
print("PASS: Clickjacking protection")

assert response.headers["Referrer-Policy"] == "no-referrer"
print("PASS: Referrer privacy protection")

permissions = response.headers["Permissions-Policy"]

assert "camera=()" in permissions
assert "microphone=()" in permissions
assert "geolocation=()" in permissions

print("PASS: Unnecessary browser permissions disabled")


# ----------------------------------------
# Sensitive API response caching
# ----------------------------------------

for endpoint in [
    "/upload",
    "/analyze",
    "/chat"
]:

    response = client.post(
        endpoint,
        json={}
    )

    assert response.status_code == 400

    assert response.headers["Cache-Control"] == "no-store"

    assert response.headers["X-Content-Type-Options"] == "nosniff"

    print(f"PASS: Security headers applied to {endpoint}")


# ----------------------------------------
# Static file compatibility
# ----------------------------------------

response = client.get("/static/css/style.css")

assert response.status_code == 200

assert response.headers["X-Content-Type-Options"] == "nosniff"

print("PASS: Static files remain accessible")


# ----------------------------------------
# Error response protection
# ----------------------------------------

response = client.get("/nonexistent-page")

assert response.status_code == 404

assert response.headers["X-Frame-Options"] == "DENY"

print("PASS: Security headers applied to error responses")


print("\nAll security header tests passed.")
