from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, PasswordField, SelectField, TextAreaField, FloatField
from wtforms.validators import DataRequired, Email, ValidationError, EqualTo
from ppa.models import Aluno, Professor
from ppa import db, bcrypt


class LoginForm(FlaskForm):
    email = StringField('E-mail', validators=[DataRequired(), Email()])
    senha = PasswordField('Senha', validators=[DataRequired()])
    tipo_usuario = SelectField('Tipo de Usuário', choices=[('aluno', 'Aluno'), ('professor', 'Professor')], validators=[DataRequired()])
    btnSubmit = SubmitField('Login')

    def login(self):
        if self.tipo_usuario.data == 'professor':
            user = Professor.query.filter_by(email=self.email.data).first()
        else:
            user = Aluno.query.filter_by(email=self.email.data).first()
        
        if user and bcrypt.check_password_hash(user.senha, self.senha.data.encode('utf-8')):
            return user
        return None


class CadastroAlunoForm(FlaskForm):
    nome = StringField('Nome', validators=[DataRequired()])
    email = StringField('E-mail', validators=[DataRequired(), Email()])
    nome_social = StringField('Nome Social')
    senha = PasswordField('Senha', validators=[DataRequired()])
    confirmacao_senha = PasswordField('Confirmação senha', validators=[DataRequired(), EqualTo('senha')])
    btnSubmit = SubmitField('Cadastrar Aluno')

    def validate_email(self, email):
        if Aluno.query.filter_by(email=email.data).first():
            raise ValidationError('E-mail já cadastrado')

    def save(self):
        senha_hash = bcrypt.generate_password_hash(self.senha.data.encode('utf-8'))
        aluno = Aluno(
            nome=self.nome.data,
            email=self.email.data,
            nome_social=self.nome_social.data or self.nome.data,
            senha=senha_hash
        )
        db.session.add(aluno)
        db.session.commit()
        return aluno


class CadastroProfessorForm(FlaskForm):
    nome = StringField('Nome', validators=[DataRequired()])
    email = StringField('E-mail', validators=[DataRequired(), Email()])
    nome_social = StringField('Nome Social')
    senha = PasswordField('Senha', validators=[DataRequired()])
    confirmacao_senha = PasswordField('Confirmação senha', validators=[DataRequired(), EqualTo('senha')])
    btnSubmit = SubmitField('Cadastrar Professor')

    def validate_email(self, email):
        if Professor.query.filter_by(email=email.data).first():
            raise ValidationError('E-mail já cadastrado')

    def save(self):
        senha_hash = bcrypt.generate_password_hash(self.senha.data.encode('utf-8'))
        professor = Professor(
            nome=self.nome.data,
            email=self.email.data,
            nome_social=self.nome_social.data or self.nome.data,
            senha=senha_hash
        )
        db.session.add(professor)
        db.session.commit()
        return professor


class MateriaForm(FlaskForm):
    materia = StringField('Nome da Matéria', validators=[DataRequired()])
    codigo_sala = StringField('Código da Sala')
    btnSubmit = SubmitField('Criar Matéria')


class ModuloForm(FlaskForm):
    nome = StringField('Nome do Módulo', validators=[DataRequired()])  
    descricao = TextAreaField('Descrição do Módulo', validators=[DataRequired()])
    btnSubmit = SubmitField('Criar Módulo')  


class PerguntaForm(FlaskForm):
    descricao = TextAreaField('Enunciado da Pergunta', validators=[DataRequired()])
    opcoes = StringField('Alternativas (A, B, C, D, E)', validators=[DataRequired()]) 
    nota = FloatField('Nota Máxima', validators=[DataRequired()])  
    btnSubmit = SubmitField('Criar Pergunta') 


class RespostaForm(FlaskForm):
    resposta = SelectField('Escolha a alternativa', choices=[('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D'), ('E', 'E')], validators=[DataRequired()])
    btnSubmit = SubmitField('Enviar Resposta')


# ==================== FORMS COMENTADOS (NÃO USADOS) ====================
# As classes abaixo NÃO são usadas porque as tabelas não existem no banco.
# Mantenha comentadas para referência futura.

# class AlternativaForm(FlaskForm):
#     letra = SelectField('Letra', choices=[('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D'), ('E', 'E')], validators=[DataRequired()])
#     texto = StringField('Texto da Alternativa', validators=[DataRequired()])
#     correta = BooleanField('É a resposta correta?', default=False)
#     btnSubmit = SubmitField('Adicionar Alternativa')

# class TentativaForm(FlaskForm):
#     resposta = RadioField('Escolha uma alternativa', choices=[], validators=[DataRequired()])
#     btnSubmit = SubmitField('Verificar Resposta')

# class AlternativaDinamicaForm(FlaskForm):
#     alternativas = FieldList(StringField('Alternativa'), min_entries=4, max_entries=5)
#     btnSubmit = SubmitField('Salvar Questão')