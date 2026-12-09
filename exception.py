from fastapi import FastAPI, Request

from fastapi.responses import JSONResponse
app = FastAPI()

@app.exception_handler(Exception)
async def global_exception_handler(request,exc):
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "Internal server error"
        },
    )

@app.get("/cal")
def cal( ):
    result = 10 / 0  # This will raise a ZeroDivisionError
    return {"result": result}