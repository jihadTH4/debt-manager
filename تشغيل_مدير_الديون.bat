@echo off
chcp 65001 > nul
echo ============================================
echo         مدير الديون - Debt Manager
echo ============================================
echo.
python debt_manager.py
if errorlevel 1 (
    echo.
    echo خطأ: تأكد أن Python مثبت على جهازك
    echo قم بتحميله من: https://python.org
    pause
)
