from importlib import import_module

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFError, CSRFProtect

# Keep routes bound to SERVER_NAME, including its port, as they were before Flask 3.1.
app = Flask(__name__, subdomain_matching=True)
app.config.from_object('config.example')
try:
    operator_config = import_module('config.default')
except ModuleNotFoundError as exc:
    if exc.name != 'config.default':
        raise
else:
    app.config.from_object(operator_config)
app.config.update(SESSION_COOKIE_SAMESITE='Lax')

app.jinja_env.globals['site_name'] = app.config['SITE_NAME']

db = SQLAlchemy(app)

# Every state-changing request must carry a CSRF token - also the bare "button"
# forms rendered by templates/bootstrap/utils.html:form_button (set admin, pass,
# su, renew, unban, regenerate password, cancel, log out).
csrf = CSRFProtect(app)


@app.errorhandler(CSRFError)
def handle_csrf_error(error):
    from flask import flash, redirect, url_for
    flash('The request was not sent from this site or the page is too old. Please try again.', 'error')
    return redirect(url_for('index'))


login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

from app.models import *


@login_manager.user_loader
def load_user(userid):
    return User.query.get(userid)


from app.views import *
