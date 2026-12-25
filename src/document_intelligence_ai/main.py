from datetime import datetime, timezone


def get_service_info() -> dict[str, str]:

    return {
        "service": "Document Intelligence",
        "version": "0.1.0",
        "status": "running",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


if __name__ == "__main__":
    print(get_service_info())