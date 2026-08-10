from ppa import db, login_manager
from flask_login import UserMixin
from datetime import datetime

@login_manager.user_loader
def load_user(user_id):
    if user_id.startswith('prof_'):
        return Professor.query.get(int(user_id.split('_')[1]))
    elif user_id.startswith('aluno_'):
        return Aluno.query.get(int(user_id.split('_')[1]))
    return None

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
    __tablename__ = 'professor'  
    
    id_professor = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(200), unique=True, nullable=False)
    nome_social = db.Column(db.String(200), nullable=False)
    senha = db.Column(db.String(200), nullable=False)
    
    materias = db.relationship('Materia', backref='professor', lazy=True)
    
    @property
    def id(self):
        return self.id_professor
    
    def get_tipo(self):
        return 'professor'
    
    def get_id(self):
        return f'prof_{self.id_professor}' 

class Aluno(db.Model, UsuarioMixin):
    __tablename__ = 'aluno'
    
    id_aluno = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    nome_social = db.Column(db.String(100), nullable=False)
    senha = db.Column(db.String(255), nullable=False)
    
    matriculas = db.relationship('Matricula', backref='aluno', lazy=True)
    desempenhos = db.relationship('Desempenho', backref='aluno', lazy=True)
    
    @property
    def id(self):
        return self.id_aluno
    
    def get_tipo(self):
        return 'aluno'
    
    def get_id(self):
        return f'aluno_{self.id_aluno}' 

class Materia(db.Model):
    __tablename__ = 'materia'
    
    id_materia = db.Column(db.Integer, primary_key=True)
    nome_materia = db.Column(db.String(200), nullable=False)
    codigo_sala = db.Column(db.String(200))
    id_professor = db.Column(db.Integer, db.ForeignKey('professor.id_professor'))
        
    matriculas = db.relationship('Matricula', backref='materia', lazy=True)

class Modulo(db.Model):
    __tablename__ = 'modulo'

    id_modulo = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=True)
    descricao = db.Column(db.Text, nullable=True)
    id_materia = db.Column(db.Integer, db.ForeignKey('materia.id_materia'))

    perguntas = db.relationship('Pergunta', backref='modulo', lazy=True)

    materia = db.relationship('Materia', backref='modulos', lazy=True)

class Pergunta(db.Model):
    __tablename__ = 'pergunta'
    
    id_pergunta = db.Column(db.Integer, primary_key=True)
    opcoes = db.Column(db.Enum('A', 'B', 'C', 'D', 'E'), nullable=False)
    descricao = db.Column(db.Text)
    nota = db.Column(db.Numeric(5, 2))
    id_modulo = db.Column(db.Integer, db.ForeignKey('modulo.id_modulo'))
    
    desempenhos = db.relationship('Desempenho', backref='pergunta', lazy=True)
    # modulo = db.relationship('Modulo', backref='perguntas', lazy=True)

class Mensagem(db.Model):
    __tablename__ = 'mensagem'
    
    id_mensagem = db.Column(db.Integer, primary_key=True)
    remetente = db.Column(db.Enum('professor', 'aluno'), nullable=False)
    id_remetente = db.Column(db.Integer, nullable=False)
    destinatario = db.Column(db.Enum('professor', 'aluno'), nullable=False)
    id_destinatario = db.Column(db.Integer, nullable=False)
    conteudo = db.Column(db.Text, nullable=False)
    data_envio = db.Column(db.TIMESTAMP, default=datetime.now)


class Matricula(db.Model):
    __tablename__ = 'matricula'
    # __table_args__ = (UniqueConstraint('id_aluno', 'id_materia', name='unique_matricula'))
    
    id_matricula = db.Column(db.Integer, primary_key=True)
    id_aluno = db.Column(db.Integer, db.ForeignKey('aluno.id_aluno'), nullable=False)
    id_materia = db.Column(db.Integer, db.ForeignKey('materia.id_materia'), nullable=False)
    data_matricula = db.Column(db.Date)

class Tentativa(db.Model):
    __tablename__ = 'tentativa'
    
    id_tentativa = db.Column(db.Integer, primary_key=True)
    id_aluno = db.Column(db.Integer, db.ForeignKey('aluno.id_aluno'), nullable=False)
    id_pergunta = db.Column(db.Integer, db.ForeignKey('pergunta.id_pergunta'), nullable=False)
    resposta = db.Column(db.Integer, nullable=True)
    correta = db.Column(db.Boolean, nullable=False)
    pontuacao = db.Column(db.Integer, default=0)
    data_tentativa = db.Column(db.DateTime, default=datetime.now)
    
    aluno = db.relationship('Aluno', backref='tentativas')
    # alternativa = db.relationship('Alternativa', backref='tentativas')


class Progresso(db.Model):
    __tablename__ = 'progresso'
    # __table_args__ = (UniqueConstraint('id_aluno', 'id_modulo', name='unique_modulo'))

    
    id_progresso = db.Column(db.Integer, primary_key=True)
    id_aluno = db.Column(db.Integer, db.ForeignKey('aluno.id_aluno'), unique=True, nullable=False)
    id_modulo = db.Column(db.Integer, db.ForeignKey('modulo.id_modulo'), nullable=False)
    nivel = db.Column(db.Integer, default=1)
    xp = db.Column(db.Integer, default=0)
    concluido = db.Column(db.Boolean, default=False)
    
    aluno = db.relationship('Aluno', backref='progresso', uselist=False)

class Desempenho(db.Model):
    __tablename__ = 'desempenho'
    
    id_desempenho = db.Column(db.Integer, primary_key=True)
    id_aluno = db.Column(db.Integer, db.ForeignKey('aluno.id_aluno'))
    id_pergunta = db.Column(db.Integer, db.ForeignKey('pergunta.id_pergunta'))
    nota = db.Column(db.Numeric(5, 2))
    status = db.Column(db.Enum('Concluida', 'Pendente', 'Em andamento'), default='Pendente')

class Conecta(db.Model):
    __tablename__ = 'conecta'

    id_mensagem = db.Column(db.Integer, db.ForeignKey('mensagem.id_mensagem'), primary_key=True)
    id_aluno = db.Column(db.Integer, db.ForeignKey('aluno.id_aluno'), primary_key=True)
    id_professor = db.Column(db.Integer, db.ForeignKey('professor.id_professor'), primary_key=True)