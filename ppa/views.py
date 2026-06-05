from ppa import app, db
from flask import render_template, url_for, request, redirect, flash
from ppa.forms import LoginForm, CadastroProfessorForm, CadastroAlunoForm, MateriaForm, AtividadeForm, RespostaForm
from ppa.models import Professor, Aluno, Materia, Atividade, Matricula, Desempenho
from flask_login import login_user, logout_user, current_user, login_required
from sqlalchemy import inspect

# ==================== PÁGINA INICIAL E AUTENTICAÇÃO ====================

@app.route('/', methods=['GET', 'POST'])
def homepage():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = form.login()
        if user:
            login_user(user, remember=True)
            flash(f'Bem vindo(a) {user.nome}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('E-mail ou senha inválidos', 'danger')
    
    return render_template('index.html', form=form)

@app.route('/login/', methods=['GET', 'POST'])
def login():
    return homepage()

@app.route('/logout/')
@login_required
def logout():
    logout_user()
    flash('Você saiu do sistema', 'info')
    return redirect(url_for('homepage'))

# ==================== CADASTROS ====================

@app.route('/cadastro/professor/', methods=['GET', 'POST'])
def cadastro_professor():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = CadastroProfessorForm()
    if form.validate_on_submit():
        user = form.save()
        login_user(user, remember=True)
        flash('Cadastro realizado com sucesso!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('cadastro_professor.html', form=form)

@app.route('/cadastro/aluno/', methods=['GET', 'POST'])
def cadastro_aluno():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = CadastroAlunoForm()
    if form.validate_on_submit():
        user = form.save()
        login_user(user, remember=True)
        flash('Cadastro realizado com sucesso!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('cadastro_aluno.html', form=form)

# ==================== DASHBOARD ====================

@app.route('/dashboard/')
@login_required
def dashboard():
    if isinstance(current_user, Professor):
        materias = Materia.query.filter_by(id_professor=current_user.id_professor).all()
        return render_template('dashboard_professor.html', materias=materias)
    else:
        matriculas = Matricula.query.filter_by(id_aluno=current_user.id_aluno).all()
        return render_template('dashboard_aluno.html', matriculas=matriculas)

# ==================== MATÉRIAS (PROFESSOR) ====================

@app.route('/materia/criar/', methods=['GET', 'POST'])
@login_required
def criar_materia():
    if not isinstance(current_user, Professor):
        flash('Apenas professores podem criar matérias', 'danger')
        return redirect(url_for('dashboard'))
    
    form = MateriaForm()
    if form.validate_on_submit():
        materia = Materia(
            materia=form.materia.data,
            codigo_sala=form.codigo_sala.data,
            id_professor=current_user.id_professor
        )
        db.session.add(materia)
        db.session.commit()
        flash(f'Matéria "{materia.materia}" criada com sucesso!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('criar_materia.html', form=form)

@app.route('/materia/<int:id>/')
@login_required
def ver_materia(id):
    if not isinstance(current_user, Professor):
        flash('Acesso restrito a professores', 'danger')
        return redirect(url_for('dashboard'))
    
    materia = Materia.query.get_or_404(id)
    
    if materia.id_professor != current_user.id_professor:
        flash('Você não tem permissão para ver esta matéria', 'danger')
        return redirect(url_for('dashboard'))
    
    atividades = Atividade.query.filter_by(id_materia=id).all()
    return render_template('materia.html', materia=materia, atividades=atividades)

# ==================== MATÉRIAS (ALUNO) ====================

@app.route('/materia/aluno/<int:id>/')
@login_required
def ver_materia_aluno(id):
    if not isinstance(current_user, Aluno):
        flash('Acesso restrito a alunos', 'danger')
        return redirect(url_for('dashboard'))
    
    # Verifica se o aluno está matriculado
    matricula = Matricula.query.filter_by(id_aluno=current_user.id_aluno, id_materia=id).first()
    if not matricula:
        flash('Você não está matriculado nesta matéria', 'danger')
        return redirect(url_for('dashboard'))
    
    materia = Materia.query.get_or_404(id)
    atividades = Atividade.query.filter_by(id_materia=id).all()
    
    return render_template('ver_materia_aluno.html', materia=materia, atividades=atividades)

# ==================== ATIVIDADES (PROFESSOR) ====================

@app.route('/atividade/criar/<int:materia_id>/', methods=['GET', 'POST'])
@login_required
def criar_atividade(materia_id):
    if not isinstance(current_user, Professor):
        flash('Apenas professores podem criar atividades', 'danger')
        return redirect(url_for('dashboard'))
    
    materia = Materia.query.get_or_404(materia_id)
    if materia.id_professor != current_user.id_professor:
        flash('Você não pode criar atividades para esta matéria', 'danger')
        return redirect(url_for('dashboard'))
    
    form = AtividadeForm()
    if form.validate_on_submit():
        atividade = Atividade(
            tipo=form.tipo.data,
            descricao=form.descricao.data,
            nota=form.nota.data,
            id_materia=materia_id
        )
        db.session.add(atividade)
        db.session.commit()
        flash('Atividade criada com sucesso!', 'success')
        return redirect(url_for('ver_materia', id=materia_id))
    
    return render_template('criar_atividade.html', form=form, materia=materia)

@app.route('/atividade/<int:id>/')
@login_required
def ver_atividade(id):
    if not isinstance(current_user, Professor):
        flash('Acesso restrito a professores', 'danger')
        return redirect(url_for('dashboard'))
    
    atividade = Atividade.query.get_or_404(id)
    
    # Verifica se o professor é dono da matéria
    if atividade.materia.id_professor != current_user.id_professor:
        flash('Você não tem permissão para ver esta atividade', 'danger')
        return redirect(url_for('dashboard'))
    
    desempenhos = Desempenho.query.filter_by(id_atividade=id).all()
    
    return render_template('ver_atividade.html', atividade=atividade, desempenhos=desempenhos)

# ==================== ATIVIDADES (ALUNO) ====================

@app.route('/atividade/responder/<int:id>/', methods=['GET', 'POST'])
@login_required
def responder_atividade(id):
    if not isinstance(current_user, Aluno):
        flash('Apenas alunos podem responder atividades', 'danger')
        return redirect(url_for('dashboard'))
    
    atividade = Atividade.query.get_or_404(id)
    
    # Verifica se o aluno está matriculado na matéria
    matricula = Matricula.query.filter_by(id_aluno=current_user.id_aluno, id_materia=atividade.id_materia).first()
    if not matricula:
        flash('Você não está matriculado nesta matéria', 'danger')
        return redirect(url_for('dashboard'))
    
    # Verifica se o aluno já respondeu
    desempenho = Desempenho.query.filter_by(id_aluno=current_user.id_aluno, id_atividade=id).first()
    
    form = RespostaForm()
    
    if form.validate_on_submit():
        if desempenho:
            flash('Você já respondeu esta atividade!', 'warning')
        else:
            # Salva a resposta (como texto simples por enquanto)
            resposta = form.resposta.data
            
            # Cria o desempenho com status 'Concluida' (sem nota ainda)
            novo_desempenho = Desempenho(
                id_aluno=current_user.id_aluno,
                id_atividade=id,
                nota=None,  # Professor avalia depois
                status='Concluida'
            )
            db.session.add(novo_desempenho)
            db.session.commit()
            
            flash('Resposta enviada com sucesso! Aguarde a correção do professor.', 'success')
            return redirect(url_for('dashboard'))
    
    return render_template('atividade_aluno.html', atividade=atividade, form=form, desempenho=desempenho)

# ==================== MATRÍCULA (OPCIONAL) ====================

@app.route('/matricular/', methods=['GET', 'POST'])
@login_required
def matricular_aluno():
    if not isinstance(current_user, Aluno):
        flash('Apenas alunos podem se matricular', 'danger')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        codigo = request.form.get('codigo_sala')
        
        materia = Materia.query.filter_by(codigo_sala=codigo).first()
        if not materia:
            flash('Código de sala inválido', 'danger')
        else:
            # Verifica se já está matriculado
            existe = Matricula.query.filter_by(id_aluno=current_user.id_aluno, id_materia=materia.id_materia).first()
            if existe:
                flash('Você já está matriculado nesta matéria', 'warning')
            else:
                matricula = Matricula(id_aluno=current_user.id_aluno, id_materia=materia.id_materia)
                db.session.add(matricula)
                db.session.commit()
                flash(f'Matriculado em {materia.materia} com sucesso!', 'success')
        
        return redirect(url_for('dashboard'))
    
    return render_template('matricular.html')