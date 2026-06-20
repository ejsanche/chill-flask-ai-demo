from app import create_app
from app.config import config

app = create_app()

if __name__ == "__main__":
    app.run(
        debug=config["app"]["debug"],
        host=config["app"]["host"],
        port=config["app"]["port"]
    )
