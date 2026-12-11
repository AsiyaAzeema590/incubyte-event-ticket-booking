from fastapi import FastAPI

app = FastAPI(
    title="Event Ticket Booking API",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "message": "Event Ticket Booking API is running"
    }