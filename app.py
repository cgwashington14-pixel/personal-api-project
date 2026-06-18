from flask import Flask
from config import Config
from routes import auth, main, dashboard, signing, templates_route, agreements, workflows, reports

app = Flask(__name__)
app.secret_key = Config.SECRET_KEY

app.register_blueprint(main.bp)
app.register_blueprint(auth.bp)
app.register_blueprint(dashboard.bp)
app.register_blueprint(signing.bp)
app.register_blueprint(templates_route.bp)
app.register_blueprint(agreements.bp)
app.register_blueprint(workflows.bp)
app.register_blueprint(reports.bp)

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", Config.PORT))
    app.run(debug=True, port=port)
