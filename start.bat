@echo off
echo Starting AI EvalPro System...
echo =======================================

echo Applying dependencies patch (fixing NumPy compatibility crash and OCR Vision)...
cd backend
python -m pip install "numpy<2.0.0" "scipy" "opencv-python-headless" --upgrade >nul 2>&1
cd ..

echo Generating system PDF documentation...
python generate_pdf.py >nul 2>&1


:: Start the Python Backend in a new terminal window
echo Starting FastAPI Backend...
start "AI Backend" cmd /k "cd backend && python main.py"

:: Start the React Frontend in a new terminal window
echo Starting React Frontend...
start "AI Frontend" cmd /k "cd frontend && npx vite"

echo.
echo Both servers are starting up!
echo The website will be available at: http://localhost:3000
echo.
echo Please leave the two new popup black terminal windows open while you are using the app.
pause
