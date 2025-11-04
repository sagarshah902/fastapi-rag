FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Upgrade pip first
RUN python -m pip install --upgrade pip setuptools wheel

# Install CPU-only torch first
RUN pip install torch --index-url https://download.pytorch.org/whl/cpu

# Copy requirements
COPY requirements.txt .

# Install the rest of the dependencies (sentence-transformers will now work)
RUN pip install --no-cache-dir -r requirements.txt

# Copy app code
COPY ./app ./app

# Expose FastAPI port
EXPOSE 8000

# Command to run FastAPI
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
