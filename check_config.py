from app import create_app

app = create_app("testing")


print("DB:", app.config["DATABASE_PATH"])
print("TESTING:", app.config["TESTING"])