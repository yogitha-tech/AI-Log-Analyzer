# Use a lightweight official Python image as our base.
FROM python:3.11-slim

# Set the working directory inside the container.
WORKDIR /app

# Copy only the requirements file first (this allows Docker to cache
# the pip install step, so rebuilds are much faster when only code changes).
COPY requirements.txt .

# Install Python dependencies.
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the project files into the container.
COPY . .

# Make sure the "reports" folder exists inside the container
# (used for storing generated PDF reports).
RUN mkdir -p reports

# Streamlit runs on port 8501 by default.
EXPOSE 8501

# Healthcheck so Docker knows if the app is alive and responding.
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

# Command to run the Streamlit app when the container starts.
ENTRYPOINT ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
