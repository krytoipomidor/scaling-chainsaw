from flask import Flask, render_template, request, jsonify
from models import User, db
import secrets
import string

app = Flask(__name__)

# Налаштування бази даних
app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///test.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)


# ====================== ГЕНЕРАТОР ПАРОЛІВ ======================
@app.route('/password-generator')
def password_generator():
    # Генеруємо стартовий пароль
    password = generate_password(length=16)
    return render_template('password-generator.html', password=password)


def generate_password(length=16, uppercase=True, lowercase=True,
                      digits=True, symbols=True, exclude_ambiguous=True):
    characters = ""
    if uppercase: characters += string.ascii_uppercase
    if lowercase: characters += string.ascii_lowercase
    if digits:    characters += string.digits
    if symbols:   characters += "!@#$%^&*()_+-=[]{}|;:,.<>/?~"

    if exclude_ambiguous:
        ambiguous = "0O1Il"
        characters = ''.join(c for c in characters if c not in ambiguous)

    if not characters:
        characters = string.ascii_letters + string.digits

    return ''.join(secrets.choice(characters) for _ in range(length))


@app.route('/generate', methods=['POST'])
def generate():
    data = request.get_json() or {}
    length = int(data.get('length', 16))

    password = generate_password(length=length)

    return jsonify({
        'password': password,
        'strength': 'Сильний'
    })

@app.route('/')
def home():
    return render_template('home.html')


@app.route('/users')
def get_all_users():
    users_list = User.query.all()
    return render_template('users.html', users_list=users_list)


@app.route('/users/<int:pk>')
def user_detail(pk):
    user = User.query.get(pk)
    return render_template('users.html', user=user)


with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)