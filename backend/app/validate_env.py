import os
import sys
from dotenv import load_dotenv


def validate_environment():
    """Validate that all required environment variables are set"""
    # Load .env for local/non-container runs before checking os.environ
    load_dotenv()

    required_vars = [
        "REDIS_URL",
        "MINIO_ENDPOINT",
        "MINIO_ACCESS_KEY",
        "MINIO_SECRET_KEY",
        "JWT_SECRET",
    ]
    
    missing = []
    for var in required_vars:
        if not os.getenv(var):
            missing.append(var)
    
    if missing:
        print(f"ERROR: Missing required environment variables: {', '.join(missing)}", file=sys.stderr)
        print("Please set them in .env file or environment", file=sys.stderr)
        return False
    
    # Validate JWT_SECRET strength
    jwt_secret = os.getenv("JWT_SECRET", "")
    if jwt_secret == "change-me-in-production":
        print("WARNING: JWT_SECRET is set to default value. Change it in production!", file=sys.stderr)
    elif len(jwt_secret) < 32:
        print("WARNING: JWT_SECRET should be at least 32 characters for security", file=sys.stderr)
    
    return True


if __name__ == "__main__":
    if validate_environment():
        print("✓ All required environment variables are set")
        sys.exit(0)
    else:
        sys.exit(1)
