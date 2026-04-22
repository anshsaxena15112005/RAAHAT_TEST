import os
import sys

# Ensure the root directory is on the path so that 'core' and 'app' packages resolve properly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import uvicorn

if __name__ == "__main__":
    uvicorn.run("app.api.server:app", host="127.0.0.1", port=8000, reload=True)
