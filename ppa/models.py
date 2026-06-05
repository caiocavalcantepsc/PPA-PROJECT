from ppa import db, login_manager
from flask_login import UserMixin
from datetime import datetime

@login_manager.user_loader
def load_user(user_id):
    # Tenta encontrar como professor primeiro, depois como aluno
    user = Professor.query.get(int(user_id))
    if not user:
        user = Aluno.query.get(int(user_id))
    return user

class UsuarioMixin(UserMixin):
    @property
    def is_authenticated(self):
        return True
    
    @property
    def is_active(self):
        return True
    
    @property
    def is_anonymous(self):
        return False
    
    def get_id(self):
        return str(self.id)

class Professor(db.Model, UsuarioMixin):
    __tablename__ = 'professor'  # Nome exato da tabela no banco
    
    id_professor = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(200), unique=True, nullable=False)
    nome_social = db.Column(db.String(200), unique=True, nullable=False)
    senha = db.Column(db.String(200), nullable=False)
    
    # Relacionamento com matérias
    materias = db.relationship('Materia', backref='professor', lazy=True)
    
    # Para Flask-Login
    @property
    def id(self):
        return self.id_professor
    
    def get_tipo(self):
        return 'professor'

class Aluno(db.Model, UsuarioMixin):
    __tablename__ = 'aluno'  # Nome exato da tabela no banco
    
    id_aluno = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(200), unique=True, nullable=False)
    nome_social = db.Column(db.String(200), unique=True, nullable=False)
    senha = db.Column(db.String(200), nullable=False)
    
    # Relacionamentos
    matriculas = db.relationship('Matricula', backref='aluno', lazy=True)
    desempenhos = db.relationship('Desempenho', backref='aluno', lazy=True)
    
    # Para Flask-Login
    @property
    def id(self):
        return self.id_aluno
    
    def get_tipo(self):
        return 'aluno'

class Materia(db.Model):
    __tablename__ = 'materia'
    
    id_materia = db.Column(db.Integer, primary_key=True)
    materia = db.Column(db.String(200), nullable=False)
    codigo_sala = db.Column(db.String(200))
    id_professor = db.Column(db.Integer, db.ForeignKey('professor.id_professor'))
    
    # Relacionamentos
    atividades = db.relationship('Atividade', backref='materia', lazy=True)
    matriculas = db.relationship('Matricula', backref='materia', lazy=True)

class Atividade(db.Model):
    __tablename__ = 'atividade'
    
    id_atividade = db.Column(db.Integer, primary_key=True)
    tipo = db.Column(db.Enum('Formulario', 'Avaliacao', 'Complementar'), nullable=False)
    descricao = db.Column(db.Text)
    nota = db.Column(db.Numeric(5, 2))
    id_materia = db.Column(db.Integer, db.ForeignKey('materia.id_materia'))
    
    # Relacionamentos
    desempenhos = db.relationship('Desempenho', backref='atividade', lazy=True)

class Matricula(db.Model):
    __tablename__ = 'matricula'
    
    id_matricula = db.Column(db.Integer, primary_key=True)
    id_aluno = db.Column(db.Integer, db.ForeignKey('aluno.id_aluno'))
    id_materia = db.Column(db.Integer, db.ForeignKey('materia.id_materia'))

class Desempenho(db.Model):
    __tablename__ = 'desempenho'
    
    id_desempenho = db.Column(db.Integer, primary_key=True)
    id_aluno = db.Column(db.Integer, db.ForeignKey('aluno.id_aluno'))
    id_atividade = db.Column(db.Integer, db.ForeignKey('atividade.id_atividade'))
    nota = db.Column(db.Numeric(5, 2))
    status = db.Column(db.Enum('Concluida', 'Pendente', 'Em andamento'), default='Pendente')

class Mensagem(db.Model):
    __tablename__ = 'mensagem'
    
    id_mensagem = db.Column(db.Integer, primary_key=True)
    remetente = db.Column(db.Enum('professor', 'aluno'), nullable=False)
    id_remetente = db.Column(db.Integer, nullable=False)
    destinatario = db.Column(db.Enum('professor', 'aluno'), nullable=False)
    id_destinatario = db.Column(db.Integer, nullable=False)
    conteudo = db.Column(db.Text, nullable=False)
    data_envio = db.Column(db.TIMESTAMP, default=datetime.now)