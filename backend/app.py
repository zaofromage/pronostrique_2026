from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
import os
from sqlalchemy import and_



app = Flask(__name__)
CORS(app)

# config de base
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'pronos.db')
app.config['JWT_SECRET_KEY'] = 'ton_secret_ultra_safeoqcqoizjoiqzoiqoozfqzouduo' # change ça en prod reuf

db = SQLAlchemy(app)
jwt = JWTManager(app)

# modèles pour la db
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    pseudo = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    total_points = db.Column(db.Integer, default=0)
    id_match_prono_en_cours = db.Column(db.Integer, default=1)

class Match(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    tour = db.Column(db.String(80), nullable=False)
    numero = db.Column(db.Integer, nullable=False)
    equipe1 = db.Column(db.String(80), nullable=False)
    equipe2 = db.Column(db.String(80), nullable=False)
    score1 = db.Column(db.Integer)
    score2 = db.Column(db.Integer)
    score_peno1 = db.Column(db.Integer)
    score_peno2 = db.Column(db.Integer)

class Prono(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    match_id = db.Column(db.Integer, db.ForeignKey('match.id'), nullable=False)
    prono_score1 = db.Column(db.Integer)
    prono_score2 = db.Column(db.Integer)
    prono_score_peno1 = db.Column(db.Integer)
    prono_score_peno2 = db.Column(db.Integer)
    user = db.relationship('User', backref=db.backref('prono', lazy=True))
    match = db.relationship('Match', backref=db.backref('prono', lazy=True))

def gagnant_prono(match_id, user_id):
    p = Prono.query.filter(Prono.match_id == match_id, Prono.user_id == user_id).first()
    if 

@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    if User.query.filter_by(pseudo=data['pseudo']).first():
        return jsonify({"msg": "pseudo déjà pris"}), 400
    
    hashed_pw = generate_password_hash(data['password'])
    new_user = User(pseudo=data['pseudo'], password=hashed_pw)
    db.session.add(new_user)
    db.session.commit()
    return jsonify({"msg": "user créé, propre"}), 201

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(pseudo=data['pseudo']).first()
    
    if user and check_password_hash(user.password, data['password']):
        token = create_access_token(identity=str(user.id))
        return jsonify(access_token=token), 200
    
    return jsonify({"msg": "identifiants bidon"}), 401

@app.route('/matchs', methods=['GET'])
@jwt_required()
def get_matchs():
    current_user_id = get_jwt_identity()
    
    resultats = db.session.query(Match, Prono)\
        .outerjoin(Prono, and_(Match.id == Prono.match_id, Prono.user_id == current_user_id))\
        .all()
    
    data = []
    for m, p in resultats:
        data.append({
            "match": {
                "id": m.id,
                "tour": m.tour,
                "numero": m.numero,
                "equipe1": m.equipe1,
                "equipe2": m.equipe2,
                "score1": m.score1,
                "score2": m.score2,
                "score_peno1": m.score_peno1,
                "score_peno2": m.score_peno2,
            },
            "prono": {
                "id": p.id if p else None,
                "score_prono1": p.prono_score1 if p else None,
                "score_prono2": p.prono_score2 if p else None,
                "score_prono_peno1": p.prono_score_peno1 if p else None,
                "score_prono_peno2": p.prono_score_peno2 if p else None,
            }
        })
        
    return jsonify(data), 200

@app.route('/current-prono', methods=['GET'])
@jwt_required()
def get_current_prono():
    user_id = get_jwt_identity()
    user = User.query.filter_by(id=user_id).first()
    m = Match.query.filter_by(id=user.id_match_prono_en_cours).first()
    data = {
        "match": {
            "id": m.id,
            "tour": m.tour,
            "numero": m.numero,
            "equipe1": m.equipe1,
            "equipe2": m.equipe2,
            "finished": m.score1 is not None or m.score2 is not None
        },
    }
    return jsonify(data), 200

@app.route('/set-prono', methods=['POST'])
@jwt_required()
def set_prono():
    user_id = get_jwt_identity()
    user = User.query.filter_by(id=user_id).first()
    data = request.get_json()
    m = Match.query.filter_by(id=user.id_match_prono_en_cours)
    finished = m.score1 is not None or m.score2 is not None
    new_prono = Prono(
        user_id=user_id,
        match_id=user.id_match_prono_en_cours,
        prono_score1= -1 if finished else data['prono_score1'],
        prono_score2= -1 if finished else data['prono_score2'],
        prono_score_peno1= -1 if finished else data['prono_score_peno1'],
        prono_score_peno2= -1 if finished else data['prono_score_peno2'],
    )
    db.session.add(new_prono)
    user.id_match_prono_en_cours += 1
    db.session.commit()
    return jsonify({"next": user.id_match_prono_en_cours}), 201

@app.route('/profil', methods=['GET'])
@jwt_required()
def get_profil():
    user_id = request.args.get('id', get_jwt_identity()) 
    user  = User.query.get(user_id) 
    if not user:
        return jsonify({"msg": "utilisateur introuvable"}), 404
    return jsonify({
        "pseudo": user.pseudo,
        "points": user.total_points,
    }), 200


# ADMIN
@app.route('/set-score', methods=['PUT'])
@jwt_required()
def set_score():
    # temporaire
    user_id = get_jwt_identity()
    user = User.query.filter_by(id=user_id).first()
    if user.pseudo != "zao": return jsonify({"msg": "pas de droit admin"}), 401
   
    data = request.get_json()
    m = Match.query.filter_by(id=data['match_id']).first()
    m.score1 = data['score1']
    m.score2 = data['score2']
    db.session.commit()
    return jsonify({"msg": "score changé !"}), 200

if __name__ == '__main__':
    with app.app_context():
        pass
        # db.create_all() # crée les tables si elles manquent
    app.run(debug=True, port=5000)