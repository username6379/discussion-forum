FROM python:3.14.3-trixie
EXPOSE 8000

COPY . /application

WORKDIR /application

RUN chmod +x run.sh

RUN apt update && apt install -y pipx && pipx install poetry
ENV PATH="$PATH:/root/.local/bin"

RUN poetry install

# Run server
#CMD poetry run uvicorn src.app:application --host 0.0.0.0 --port 8000 --reload
CMD ./run.sh