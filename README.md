## Login

`POST /users/login` accepts a JSON body containing `email` and `password`. On
successful authentication it returns a bearer access token that expires after
30 minutes.

Set `JWT_SECRET_KEY` in your local `.env` file before using the endpoint. Generate
a signing key with:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Keep the generated key private and do not commit `.env`.