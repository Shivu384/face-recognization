# MinIO Setup for Face Image Storage

## Quick Setup (Windows)

### Option 1: Docker (Recommended)
```powershell
# Pull MinIO image
docker pull minio/minio

# Run MinIO
docker run -p 9000:9000 -p 9001:9001 --name minio -d minio/minio server /data --console-address ":9001"

# Access MinIO Console: http://localhost:9001
# Default credentials: minioadmin / minioadmin
```

### Option 2: Download MinIO Executable
1. Download from: https://min.io/download?platform=windows
2. Extract to a folder (e.g., `C:\minio`)
3. Run:
```powershell
cd C:\minio
minio.exe server C:\minio-data --console-address ":9001"
```

### Option 3: Skip MinIO (Development Only)
If you just want to test without MinIO, the backend will warn but continue working. Face registration will fail with storage errors, but other features work.

## After MinIO is Running
- MinIO will be available at `http://localhost:9000`
- Console UI at `http://localhost:9001`
- The backend will automatically create the `face-images` bucket
- Restart the backend after starting MinIO

## Verify MinIO is Working
```powershell
# Check if MinIO responds
curl http://localhost:9000/minio/health/live
```

Once MinIO is running, the warnings will disappear and face registration will work properly.
