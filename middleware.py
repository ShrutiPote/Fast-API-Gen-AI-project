from fastapi import FastAPI, Request
import time

app = FastAPI()

@app.middleware("http")
async def log_requests(request: Request, call_next):

    start_time = time.perf_counter()

    print(f"Request: {request.method} {request.url}")

    response = await call_next(request)

    process_time = time.time() - start_time

    response.headers["X-Process-Time"] = str(process_time)

    print(f"Execution time: {process_time}")

    return response