from flask import Flask, request, jsonify
from flask_cors import CORS
from models import db, User, Feedback
import pickle

app = Flask(__name__)
CORS(app)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
db.init_app(app)

with app.app_context():
    db.create_all()

model = pickle.load(open('sentiment_model.pkl', 'rb'))

@app.route('/signup', methods=['POST'])
def signup():
    data = request.json
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'User already exists'}), 400
    user = User(username=data['username'], password=data['password'], email=data['email'])
    db.session.add(user)
    db.session.commit()
    return jsonify({'message': 'User created'})

@app.route('/signin', methods=['POST'])
def signin():
    data = request.json
    user = User.query.filter_by(username=data['username'], password=data['password']).first()
    if user:
        return jsonify({'message': 'Login successful', 'user_id': user.id})
    return jsonify({'error': 'Invalid credentials'}), 401

@app.route('/feedback', methods=['POST'])
def feedback():
    data = request.json
    sentiment = model.predict([data['comment']])[0]
    fb = Feedback(user_id=data['user_id'], rating=data['rating'], comment=data['comment'], sentiment=sentiment)
    db.session.add(fb)
    db.session.commit()
    return jsonify({'message': 'Feedback submitted', 'sentiment': sentiment})

@app.route('/admin/login', methods=['POST'])
def admin_login():
    data = request.json
    if data['username'].strip() == 'admin' and data['password'].strip() == 'admin123':
        return jsonify({'message': 'Admin login successful'})
    return jsonify({'error': 'Invalid credentials'}), 403

@app.route('/admin/feedbacks', methods=['GET'])
def get_feedbacks():
    feedbacks = Feedback.query.all()
    result = [{'user_id': f.user_id, 'rating': f.rating, 'comment': f.comment, 'sentiment': f.sentiment} for f in feedbacks]
    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True)