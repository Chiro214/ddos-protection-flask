from flask import Blueprint, render_template

bp = Blueprint('frontend', __name__)

@bp.route("/")
def index():
    return render_template("dashboard.html")

@bp.route("/email-setup")
def email_page():
    return render_template("email_alert.html")
