from app.utils.logging import setup_logging, ai_logger


def main():
    # Minimal shim entrypoint for the top-level `app` package.
    setup_logging()
    ai_logger.info("App main (shim) starting")
    print("App main (shim) started")


if __name__ == "__main__":
    main()
