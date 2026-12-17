"""DevMatch: discover beginner-friendly open-source issues."""
from devmatch import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
