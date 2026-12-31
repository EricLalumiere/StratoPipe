# Testing StratoPipe

Set the project up as described in the [README](README.md) first.

## Automated tests

```bash
python manage.py test
cd frontend && npx next build    # type-checks and builds every page
```

There are no frontend unit tests yet.

## Manual API check

Login uses a session cookie, so keep a cookie jar. Requests that change data also need the CSRF token.

```bash
# Register and log in
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"username":"eric","email":"e@example.com","password":"test-pass-1234"}'
curl -c cookies.txt -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"eric","password":"test-pass-1234"}'
TOKEN=$(awk '/csrftoken/ {print $7}' cookies.txt)

# Create a project
curl -b cookies.txt -H "X-CSRFToken: $TOKEN" \
  -X POST http://localhost:8000/api/projects/ -d "name=Demo"

# Upload an asset (use the project id returned above)
curl -b cookies.txt -H "X-CSRFToken: $TOKEN" \
  -X POST http://localhost:8000/api/assets/upload/ \
  -F project=1 -F name=Hero -F asset_type=image -F file=@Architecture_Diagram.png

# Comment on it (use the asset id returned above)
curl -b cookies.txt -H "X-CSRFToken: $TOKEN" \
  -X POST http://localhost:8000/api/collaboration/comments/ -d "asset=1" -d "content=Looks good"

curl -b cookies.txt http://localhost:8000/api/assets/
```
