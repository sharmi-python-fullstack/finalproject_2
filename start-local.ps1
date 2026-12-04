# Start Local Development Servers

Write-Host "🚀 Starting Luma Gatherings Local Development" -ForegroundColor Green
Write-Host ""

# Create superuser if needed
Write-Host "📝 Creating admin user (if needed)..." -ForegroundColor Yellow
cd backend
python manage.py shell -c "
from django.contrib.auth import get_user_model;
User = get_user_model();
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123');
    print('✅ Admin user created: username=admin, password=admin123')
else:
    print('✅ Admin user already exists')
"
cd ..

Write-Host ""
Write-Host "🎯 Starting Django Backend on http://127.0.0.1:8000" -ForegroundColor Cyan
Write-Host "   Admin panel: http://127.0.0.1:8000/admin/" -ForegroundColor Gray
Write-Host "   Username: admin" -ForegroundColor Gray
Write-Host "   Password: admin123" -ForegroundColor Gray
Write-Host ""

# Start backend in new window
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD\backend'; python manage.py runserver"

Write-Host "⏳ Waiting for backend to start..." -ForegroundColor Yellow
Start-Sleep -Seconds 3

Write-Host ""
Write-Host "🎨 Starting React Frontend on http://localhost:5173" -ForegroundColor Cyan
Write-Host ""

# Start frontend in new window
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD\frontend'; npm run dev"

Write-Host ""
Write-Host "✅ Both servers starting!" -ForegroundColor Green
Write-Host ""
Write-Host "📋 URLs:" -ForegroundColor Yellow
Write-Host "   Frontend: http://localhost:5173" -ForegroundColor White
Write-Host "   Backend API: http://127.0.0.1:8000/api/" -ForegroundColor White
Write-Host "   Admin Panel: http://127.0.0.1:8000/admin/" -ForegroundColor White
Write-Host ""
Write-Host "🛑 To stop: Close both PowerShell windows" -ForegroundColor Red
Write-Host ""
