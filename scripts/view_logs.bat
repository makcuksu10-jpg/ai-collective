@echo off
chcp 65001 >nul
echo ============================================
echo   OZON AI Team - Просмотр логов
echo ============================================
echo.

REM Проверяем наличие папки logs
if not exist backend\data\logs (
    echo [ОШИБКА] Папка с логами не найдена: backend\data\logs
    echo Убедитесь что backend был запущен хотя бы раз
    pause
    exit /b 1
)

echo Доступные лог-файлы:
echo.
dir /b /o-d backend\data\logs\*.log 2>nul
if errorlevel 1 (
    echo [ИНФО] Лог-файлы не найдены
    echo Логи создаются при работе backend
    pause
    exit /b 0
)

echo.
echo ============================================
echo Выберите действие:
echo 1. Показать последние 50 строк лога
echo 2. Показать все логи (с пагинацией)
echo 3. Поиск по логам
echo 4. Очистить логи
echo 5. Выход
echo ============================================
echo.

set /p choice="Введите номер (1-5): "

if "%choice%"=="1" goto :show_last
if "%choice%"=="2" goto :show_all
if "%choice%"=="3" goto :search_logs
if "%choice%"=="4" goto :clear_logs
if "%choice%"=="5" goto :exit
goto :invalid_choice

:show_last
echo.
echo ============================================
echo Последние 50 строк лога:
echo ============================================
echo.
for /f "delims=" %%f in ('dir /b /o-d backend\data\logs\*.log 2^>nul ^| findstr /n "^" ^| findstr "^1:"') do (
    set "latest_log=%%f"
)
if defined latest_log (
    powershell -Command "Get-Content backend\data\logs\%latest_log:~2% -Tail 50"
) else (
    echo Логи не найдены
)
pause
goto :exit

:show_all
echo.
echo ============================================
echo Все логи (нажмите Q для выхода):
echo ============================================
echo.
for /f "delims=" %%f in ('dir /b /o-d backend\data\logs\*.log 2^>nul ^| findstr /n "^" ^| findstr "^1:"') do (
    set "latest_log=%%f"
)
if defined latest_log (
    more backend\data\logs\%latest_log:~2%
) else (
    echo Логи не найдены
)
goto :exit

:search_logs
echo.
set /p search_term="Введите текст для поиска: "
echo.
echo ============================================
echo Результаты поиска "%search_term%":
echo ============================================
echo.
for /f "delims=" %%f in ('dir /b /o-d backend\data\logs\*.log 2^>nul ^| findstr /n "^" ^| findstr "^1:"') do (
    set "latest_log=%%f"
)
if defined latest_log (
    findstr /i "%search_term%" backend\data\logs\%latest_log:~2%
) else (
    echo Логи не найдены
)
pause
goto :exit

:clear_logs
echo.
echo [ВНИМАНИЕ] Это удалит все лог-файлы!
set /p confirm="Вы уверены? (y/n): "
if /i "%confirm%"=="y" (
    del /q backend\data\logs\*.log 2>nul
    echo [OK] Логи очищены
) else (
    echo [ОТМЕНА] Операция отменена
)
pause
goto :exit

:invalid_choice
echo [ОШИБКА] Неверный выбор
pause

:exit
