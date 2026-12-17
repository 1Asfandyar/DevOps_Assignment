# Log Processing Application


## Prerequisites

- Python 3.10+
- Flask and pytest (`requirements.txt`)

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Running the Application

```bash
python app.py ingest --db results.db logs
python app.py serve --db results.db
```

## API Endpoints

### `GET /summary`

Returns integer counts for unique stored records:

```json
{
  "status": "success",
  "summary": {
    "total": 30,
    "INFO": 10,
    "ERROR": 10,
    "TIMEOUT": 10
  }
}
```

## Running Tests

```bash
python -m pytest -q
```

## Known Limitations

- Room for more unit test
- Room for query optimization
- Room for improvement including formatting readability and to make it DRY

## Time Spent
- Approximately 2 hours for solving the error and running the igest and serve.
- Approximately 2 hours spent on query and its optimization.
- Approximately 2 to 3 hours reading documentations.

## References

- Python documentation: <https://docs.python.org/3/> & <https://www.geeksforgeeks.org/python> 
- Flask documentation: <https://flask.palletsprojects.com/>
- pytest documentation: <https://docs.pytest.org/> & <https://pytest-with-eric.com/>
- Code references from : <https://www.w3schools.com/python/>
- Python threads error solved from referencing : <https://ricardoanderegg.com/posts/python-sqlite-thread-safety/>
- Assignment instructions: `instructions.md`

