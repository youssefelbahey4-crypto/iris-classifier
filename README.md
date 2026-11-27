# Iris Full-Stack Classifier

A small full-stack machine-learning application that predicts an Iris flower species from four measurements. The project combines a trained scikit-learn model, a FastAPI prediction service, a Streamlit web interface, and PostgreSQL inference history. Docker Compose starts the complete stack with one command.

## Features

- Enter sepal length, sepal width, petal length, and petal width in centimetres in a browser form.
- Send measurements to the FastAPI `POST /predict` endpoint and display the predicted species.
- Store each prediction and its input measurements in PostgreSQL.
- Keep database records in a persistent Docker volume across container restarts.
- Explore the API through its automatically generated Swagger documentation.

## How it works

```mermaid
flowchart LR
    User --> UI[Streamlit UI :8501]
    UI -->|POST /predict| API[FastAPI :8000]
    API --> Model[Saved Iris model]
    API -->|features and prediction| DB[(PostgreSQL)]
```

The classifier accepts exactly four numeric values in this order:

1. Sepal length (cm)
2. Sepal width (cm)
3. Petal length (cm)
4. Petal width (cm)

It predicts one of three species:

| Class ID | Species |
| ---: | --- |
| 0 | Setosa |
| 1 | Versicolor |
| 2 | Virginica |

## Run with Docker Compose

You’ll need Docker Desktop with the Docker Compose plugin running. From the project root, start the application:

```sh
docker compose up --build
```

When the services are ready, open:

- **Classifier UI:** [http://localhost:8501](http://localhost:8501)
- **API documentation:** [http://localhost:8000/docs](http://localhost:8000/docs)
- **API schema:** [http://localhost:8000/openapi.json](http://localhost:8000/openapi.json)

To stop the services, press `Ctrl+C` in the Compose terminal, or run `docker compose down` from another terminal in the project root. The `postgres_data` volume keeps inference history when containers stop.

## Make a prediction with the API

The UI sends the same request format directly to the API. Example using `curl`:

```sh
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"feature_array":[5.1,3.5,1.4,0.2]}'
```

The example measurements describe an Iris setosa. The response includes the predicted class ID and species name.

## Inference history

At API startup, the service creates the `inferences` table if it does not already exist. Each successful prediction adds a row containing:

- `features`: the four input measurements
- `prediction`: the predicted class ID
- `created_at`: the time the prediction was recorded

View recent predictions with:

```sh
docker compose exec db psql -U postgres -d iris \
  -c "SELECT id, features, prediction, created_at FROM inferences ORDER BY id DESC LIMIT 10;"
```

## Services and configuration

| Service | Purpose | Host address |
| --- | --- | --- |
| `ui` | Streamlit measurement form | `http://localhost:8501` |
| `api` | FastAPI model inference | `http://localhost:8000` |
| `db` | PostgreSQL 16 database | Internal to Compose network |

The UI reaches the API at `http://api:8000` using the Compose service name. The API reads its database connection from `api/.env`; the Compose PostgreSQL settings use the matching database name, user, and password. The database stores its files in the named `postgres_data` volume.

## Project layout

```text
api/
  main.py                 FastAPI endpoint, model inference, and database logging
  model/iris_model.pkl    Trained classifier loaded by the API
  requirements.txt        API Python dependencies
  Dockerfile              API container image
  .env                    Compose database connection URL
ui/
  app.py                  Streamlit form and API client
  requirements.txt        UI Python dependencies
  Dockerfile              UI container image
compose.yaml              API, UI, PostgreSQL, and persistent volume
```
