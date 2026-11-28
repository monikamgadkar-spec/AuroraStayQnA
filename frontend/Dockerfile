
# Use a minimal base image with Python 3.13.15-slim installed
FROM python:3.13.15-slim

# Set the working directory inside the container
WORKDIR /app

COPY wheelhouse/ /tmp/wheelhouse/

# Copy all files from the current directory to the container's /app directory
COPY requirements.txt .


# Install Python dependencies listed in requirements.txt
RUN pip install --no-cache-dir \
    --no-index \
    --find-links=/tmp/wheelhouse \
    -r requirements.txt \
    && rm -rf /tmp/wheelhouse


COPY . .

# Run the Streamlit application on port 8501
EXPOSE 8501

# 0.0.0.0 makes the application accessible outside the container

# XSRF protection is disabled for easier external access
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.enableXsrfProtection=false"]
