from ppa import db, login_manager
from flask_login import UserMixin
from datetime import datetime
from flask_sqlalchemy import UniqueConstraint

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
    nome = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(200), unique=True, nullable=False)
    nome_social = db.Column(db.String(200), nullable=False)
    senha = db.Column(db.String(200), nullable=False)
    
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
    materia = db.Column(db.String(200), nullable=False)
    codigo_sala = db.Column(db.String(200))
    id_professor = db.Column(db.Integer, db.ForeignKey('professor.id_professor'))
    
    atividades = db.relationship('Atividade', backref='materia', lazy=True)
    matriculas = db.relationship('Matricula', backref='materia', lazy=True)

class Modulo(db.Model):
    __tablename__ = 'modulo'

    id_modulo = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String, nullable=True)
    descricao = db.Column(db.String, nullable=True)
    id_materia = db.Column(db.Integer, db.ForeignKey('modulo.id_materia'))

    modulos = db.relationship('Materia', backref='modulos', lazy=True)

class Pergunta(db.Model):
    __tablename__ = 'pergunta'
    
    id_pergunta = db.Column(db.Integer, primary_key=True)
    opcao = db.Column(db.Enum('A', 'B', 'C', 'D', 'E'), nullable=False)
    descricao = db.Column(db.Text)
    nota = db.Column(db.Numeric(5, 2))
    id_modulo = db.Column(db.Integer, db.ForeignKey('modulo.id_modulo'))
    
    desempenhos = db.relationship('Desempenho', backref='pergunta', lazy=True)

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
    __table_args__ = (UniqueConstraint('id_aluno', 'id_materia', name='unique_matricula'))
    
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
    alternativa = db.relationship('Alternativa', backref='tentativas')


class Progresso(db.Model):
    __tablename__ = 'progresso'
    __table_args__ = (UniqueConstraint('id_aluno', 'id_modulo', name='unique_modulo'))

    
    id_progresso = db.Column(db.Integer, primary_key=True)
    id_aluno = db.Column(db.Integer, db.ForeignKey('aluno.id_aluno'), unique=True, nullable=False)
    id_modulo = db.Column(db.Integer, db.ForeignKey('modulo.id_modulo'), nullable=False)
    nivel = db.Column(db.Integer, default=1)
    xp = db.Column(db.Integer, default=0)
    concluido = db.Column(db.Boolean, default=False)

    # streak_dias = db.Column(db.Integer, default=0)
    # vidas = db.Column(db.Integer, default=5)
    # ultimo_acesso = db.Column(db.Date, nullable=True)
    # ultima_vida_restaurada = db.Column(db.DateTime, nullable=True)
    # total_atividades_concluidas = db.Column(db.Integer, default=0)
    # total_acertos = db.Column(db.Integer, default=0)
    # total_erros = db.Column(db.Integer, default=0)
    
    aluno = db.relationship('Aluno', backref='progresso', uselist=False)
    
    # def calcular_nivel(self):
    #     self.nivel = (self.total_xp // 100) + 1
    #     return self.nivel
    
    # def adicionar_xp(self, xp):
    #     self.total_xp += xp
    #     self.calcular_nivel()
    #     return self.total_xp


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



# class Questao(db.Model):
#     __tablename__ = 'questao'
    
#     id_questao = db.Column(db.Integer, primary_key=True)
#     id_atividade = db.Column(db.Integer, db.ForeignKey('atividade.id_atividade'), nullable=False)
#     enunciado = db.Column(db.Text, nullable=False)
#     ordem = db.Column(db.Integer, default=0)
#     created_at = db.Column(db.DateTime, default=datetime.now)
    
#     atividade = db.relationship('Atividade', backref='questoes')
#     alternativas = db.relationship('Alternativa', backref='questao', cascade='all, delete-orphan')
#     tentativas = db.relationship('Tentativa', backref='questao')


# class Alternativa(db.Model):
#     __tablename__ = 'alternativa'
    
#     id_alternativa = db.Column(db.Integer, primary_key=True)
#     id_questao = db.Column(db.Integer, db.ForeignKey('questao.id_questao'), nullable=False)
#     texto = db.Column(db.String(500), nullable=False)
#     correta = db.Column(db.Boolean, default=False)
#     letra = db.Column(db.CHAR(1), nullable=False)
    
#     def get_letra_formatada(self):
#         return f"{self.letra}) {self.texto}"




# class Conquista(db.Model):
#     __tablename__ = 'conquista'
    
#     id_conquista = db.Column(db.Integer, primary_key=True)
#     nome = db.Column(db.String(100), nullable=False)
#     descricao = db.Column(db.String(255), nullable=False)
#     icone = db.Column(db.String(50), nullable=True)
#     xp_necessario = db.Column(db.Integer, default=0)
#     streak_necessario = db.Column(db.Integer, default=0)
#     acertos_necessarios = db.Column(db.Integer, default=0)
    
#     alunos = db.relationship('AlunoConquista', backref='conquista')


# class AlunoConquista(db.Model):
#     """Relacionamento aluno-conquista (N:N)"""
#     __tablename__ = 'aluno_conquista'
    
#     id_aluno = db.Column(db.Integer, db.ForeignKey('aluno.id_aluno'), primary_key=True)
#     id_conquista = db.Column(db.Integer, db.ForeignKey('conquista.id_conquista'), primary_key=True)
#     data_obtencao = db.Column(db.DateTime, default=datetime.now)
    
#     aluno = db.relationship('Aluno', backref='conquistas_obtidas')