# Setup Python 3.14 environment for FastAPI project

# 1. Remove old virtual environment if exists
if (Test-Path -Path ".\venv") {
    Remove-Item -Recurse -Force .\venv
}

# 2. Create new virtual environment
python -m venv venv

# 3. Activate virtual environment
. .\venv\Scripts\Activate.ps1

# 4. Upgrade pip, setuptools, wheel
python -m pip install --upgrade pip setuptools wheel

# 5. Install dependencies from requirements.txt
pip install -r requirements.txt

Write-Host " Environment setup complete! Activate with: .\venv\Scripts\Activate.ps1"
