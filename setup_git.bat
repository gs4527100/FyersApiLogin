@echo off
echo Setting up Git repository for Fyers Trading API...
echo.

REM Initialize Git repository
git init

REM Configure Git (replace with your details)
echo Configuring Git user (you may want to change these):
git config user.name "Your Name"
git config user.email "your.email@example.com"

REM Add all files to staging
echo Adding files to Git...
git add .

REM Create initial commit
echo Creating initial commit...
git commit -m "Initial commit: Fyers Trading Dashboard with configuration system"

echo.
echo ✅ Git repository initialized successfully!
echo.
echo Next steps:
echo 1. Create .env file from config_example.env
echo 2. Fill in your actual credentials in .env
echo 3. The .env file will be automatically ignored by Git
echo.
echo To connect to a remote repository:
echo git remote add origin https://github.com/yourusername/your-repo-name.git
echo git branch -M main
echo git push -u origin main
echo.
pause
