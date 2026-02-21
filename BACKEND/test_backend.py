from fastapi import FastAPI
import uvicorn

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Kaam kar raha hai!"}

if __name__ == "__main__":
    print("Server chal raha hai...")
    uvicorn.run(app, host="127.0.0.1", port=8000)
