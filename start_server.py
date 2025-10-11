"""Simple script to start the DataDoctor.AI API server."""
import os
import sys

# Set environment variables
os.environ["MASTER_API_KEY"] = "dd_cY5MKqg40fs_IySJTQRwpQ6brCwSwOpbZADS6apCNyI"
os.environ["REQUIRE_API_KEY"] = "false"  # Disable auth for demo
os.environ["RATE_LIMIT_ENABLED"] = "false"  # Disable rate limiting for demo
os.environ["DEBUG"] = "true"

print("="*60)
print(" DataDoctor.AI API Server")
print("="*60)
print()
print("Server starting at: http://localhost:8000")
print("API Documentation: http://localhost:8000/docs")
print("Master API Key: dd_cY5MKqg40fs_IySJTQRwpQ6brCwSwOpbZADS6apCNyI")
print()
print("Press CTRL+C to stop")
print("="*60)
print()

# Start server
import uvicorn

uvicorn.run("datadoctor.api.server:app", host="0.0.0.0", port=8000, reload=False)
