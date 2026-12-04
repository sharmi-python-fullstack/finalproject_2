# Create Superuser for Production (Without Render Shell)

Since Render Free doesn't include Shell access, create your superuser by connecting to your Neon database locally.

## Steps:

### 1. Update Your Local `.env` File

Create or update `backend/.env` with your **production Neon database URL**:

```env
DATABASE_URL=postgresql://your-neon-connection-string-here
```

**⚠️ Important:** This is TEMPORARY - you'll revert this after creating the user.

### 2. Run the Command in VS Code Terminal

```bash
cd backend
python manage.py createsuperuser
```

Enter:
- **Username:** (your choice)
- **Email:** (your email)  
- **Password:** (your password)
- **Password (again):** (confirm)

### 3. Revert Your Local `.env`

After creating the superuser, change your `backend/.env` back to local settings:

```env
# Remove or comment out the Neon URL
# DATABASE_URL=postgresql://...

# Django will use SQLite for local development
```

Or simply delete the DATABASE_URL line entirely.

### 4. Test Login

Go to your production admin:
```
https://luma-gatherings-api.onrender.com/admin/
```

Login with the credentials you just created.

---

## Alternative: Use Django Shell via SSH

If you want to avoid changing `.env`, you can use this approach:

```bash
cd backend
python manage.py shell
```

Then paste this:

```python
from django.contrib.auth import get_user_model
User = get_user_model()
User.objects.create_superuser('admin', 'admin@example.com', 'your-password-here')
exit()
```

---

## Security Note

✅ The superuser is created in your **production Neon database**
✅ This is safe - you're just connecting to Neon temporarily
✅ Revert your `.env` after to avoid confusion
