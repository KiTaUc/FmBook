@echo off
echo ======================================================
echo   FmBook - Automatic Build System (By KiTaUc)
echo ======================================================
echo.

:: Проверка наличия Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python не найден! Установите Python с сайта python.org
    pause
    exit /b
)

:: Установка зависимостей
echo [1/3] Установка необходимых библиотек...
pip install pyinstaller pillow
echo.

:: Сборка EXE
echo [2/3] Сборка основного файла FmBook.exe...
pyinstaller --onefile --windowed --icon=fmbook_icon.png --add-data "fmbook_icon.png;." --add-data "parchment_bg.png;." fmbook.py
if %errorlevel% neq 0 (
    echo [ERROR] Ошибка при сборке EXE!
    pause
    exit /b
)
echo.

:: Попытка найти Inno Setup и собрать инсталлер
echo [3/3] Поиск Inno Setup для создания установщика...
set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"

if exist "%ISCC%" (
    echo [INFO] Inno Setup найден. Собираю установщик...
    "%ISCC%" fmbook_setup.iss
    echo.
    echo ======================================================
    echo   УСПЕХ! Установщик создан в папке Output или текущей.
    echo ======================================================
) else (
    echo [WARNING] Inno Setup не найден! 
    echo EXE файл готов в папке 'dist', но для создания Установщика
    echo пожалуйста, установите Inno Setup с сайта jrsoftware.org
    echo и запустите этот скрипт снова.
)

echo.
echo Нажмите любую клавишу для выхода...
pause >nul
