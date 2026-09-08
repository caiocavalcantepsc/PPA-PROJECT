from ppa import app, db
from flask import render_template, url_for, request, redirect, flash
from ppa.forms import LoginForm, CadastroProfessorForm, CadastroAlunoForm, MateriaForm, ModuloForm, PerguntaForm, RespostaForm
from ppa.models import Professor, Aluno, Materia, Modulo, Pergunta, Matricula, Desempenho, Progresso, Tentativa
from flask_login import login_user, logout_user, current_user, login_required
from datetime import date, timedelta    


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


@app.route('/dashboard/')
@login_required
def dashboard():
    if isinstance(current_user, Professor):
        materias = Materia.query.filter_by(id_professor=current_user.id_professor).all()
        return render_template('dashboard_professor.html', materias=materias)
    else:
        matriculas = Matricula.query.filter_by(id_aluno=current_user.id_aluno).all()
        progresso = Progresso.query.filter_by(id_aluno=current_user.id_aluno).first()
        if not progresso:
            progresso = None
        return render_template('dashboard_aluno.html', matriculas=matriculas, progresso=progresso)


@app.route('/materia/criar/', methods=['GET', 'POST'])
@login_required
def criar_materia():
    if not isinstance(current_user, Professor):
        flash('Apenas professores podem criar matérias', 'danger')
        return redirect(url_for('dashboard'))
    
    form = MateriaForm()
    if form.validate_on_submit():
        materia = Materia(
            nome_materia=form.materia.data,
            codigo_sala=form.codigo_sala.data,
            id_professor=current_user.id_professor
        )
        db.session.add(materia)
        db.session.commit()
        flash(f'Matéria "{materia.nome_materia}" criada com sucesso!', 'success')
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
    
    modulos = Modulo.query.filter_by(id_materia=id).all()
    return render_template('materia.html', materia=materia, modulos=modulos)


@app.route('/modulo/criar/<int:materia_id>/', methods=['GET', 'POST'])
@login_required
def criar_modulo(materia_id):
    if not isinstance(current_user, Professor):
        flash('Apenas professores podem criar módulos', 'danger')
        return redirect(url_for('dashboard'))
    
    materia = Materia.query.get_or_404(materia_id)
    if materia.id_professor != current_user.id_professor:
        flash('Você não tem permissão', 'danger')
        return redirect(url_for('dashboard'))
    
    form = ModuloForm()
    if form.validate_on_submit():
        modulo = Modulo(
            nome=form.nome.data,
            descricao=form.descricao.data,
            id_materia=materia_id
        )
        db.session.add(modulo)
        db.session.commit()
        flash('Módulo criado com sucesso!', 'success')
        return redirect(url_for('ver_materia', id=materia_id))
    
    return render_template('criar_modulo.html', form=form, materia=materia)


@app.route('/modulo/<int:id>/')
@login_required
def ver_modulo(id):
    modulo = Modulo.query.get_or_404(id)
    
    if isinstance(current_user, Professor):
        if modulo.materia.id_professor != current_user.id_professor:
            flash('Sem permissão', 'danger')
            return redirect(url_for('dashboard'))
    else:
        matricula = Matricula.query.filter_by(id_aluno=current_user.id_aluno, id_materia=modulo.id_materia).first()
        if not matricula:
            flash('Você não está matriculado nesta matéria', 'danger')
            return redirect(url_for('dashboard'))
    
    perguntas = Pergunta.query.filter_by(id_modulo=id).all()
    return render_template('ver_modulo.html', modulo=modulo, perguntas=perguntas)

@app.route('/pergunta/criar/<int:modulo_id>/', methods=['GET', 'POST'])
@login_required
def criar_pergunta(modulo_id):
    if not isinstance(current_user, Professor):
        flash('Apenas professores podem criar perguntas', 'danger')
        return redirect(url_for('dashboard'))
    
    modulo = Modulo.query.get_or_404(modulo_id)
    if modulo.materia.id_professor != current_user.id_professor:
        flash('Sem permissão', 'danger')
        return redirect(url_for('dashboard'))
    
    form = PerguntaForm()
    if form.validate_on_submit():
        pergunta = Pergunta(
            opcoes=form.opcoes.data,
            descricao=form.descricao.data,
            nota=form.nota.data,
            id_modulo=modulo_id
        )
        db.session.add(pergunta)
        db.session.commit()
        flash('Pergunta criada com sucesso!', 'success')
        return redirect(url_for('ver_modulo', id=modulo_id))
    
    return render_template('criar_pergunta.html', form=form, modulo=modulo)


# @app.route('/pergunta/<int:id>/responder/', methods=['GET', 'POST'])
# @login_required
# def responder_pergunta(id):
#     if not isinstance(current_user, Aluno):
#         flash('Apenas alunos podem responder', 'danger')
#         return redirect(url_for('dashboard'))
    
#     pergunta = Pergunta.query.get_or_404(id)
    
#     matricula = Matricula.query.filter_by(id_aluno=current_user.id_aluno, id_materia=pergunta.modulo.id_materia).first()
#     if not matricula:
#         flash('Você não está matriculado nesta matéria', 'danger')
#         return redirect(url_for('dashboard'))
    
#     form = RespostaForm()
    
#     if form.validate_on_submit():
#         resposta = form.resposta.data
        
#         correta = (resposta == pergunta.opcoes)
        
#         tentativa = Tentativa(
#             id_aluno=current_user.id_aluno,
#             id_pergunta=id,
#             resposta=resposta,
#             correta=correta,
#             pontuacao=10 if correta else 0
#         )
#         db.session.add(tentativa)
        
#         desempenho = Desempenho.query.filter_by(id_aluno=current_user.id_aluno, id_pergunta=id).first()
#         if not desempenho:
#             desempenho = Desempenho(
#                 id_aluno=current_user.id_aluno,
#                 id_pergunta=id,
#                 nota=10 if correta else 0,
#                 status='Concluida'
#             )
#             db.session.add(desempenho)
#         else:
#             desempenho.nota = 10 if correta else 0
        
#         db.session.commit()
        
#         if correta:
#             flash('✅ Resposta correta!', 'success')
#         else:
#             flash('❌ Resposta incorreta. A opção correta era: ' + pergunta.opcoes, 'danger')
        
#         return redirect(url_for('ver_modulo', id=pergunta.id_modulo))
    
#     if form.validate_on_submit():
#         correta = (resposta == pergunta.opcoes)
        
#         dias = atualizar_dias(current_user)
#         xp_ganho = calcular_xp_ganho(correta, dias)
#         conquista = verificar_conquista_dias(dias)
    
#     return render_template('responder_pergunta.html', form=form, pergunta=pergunta)

@app.route('/pergunta/<int:id>/responder/', methods=['GET', 'POST'])
@login_required
def responder_pergunta(id):
    if not isinstance(current_user, Aluno):
        flash('Apenas alunos podem responder', 'danger')
        return redirect(url_for('dashboard'))
    
    pergunta = Pergunta.query.get_or_404(id)
    
    matricula = Matricula.query.filter_by(id_aluno=current_user.id_aluno, id_materia=pergunta.modulo.id_materia).first()
    if not matricula:
        flash('Você não está matriculado nesta matéria', 'danger')
        return redirect(url_for('dashboard'))
    
    form = RespostaForm()
    
    if form.validate_on_submit():
        resposta = form.resposta.data
        correta = (resposta == pergunta.opcoes)
        dias = atualizar_dias(current_user)
        xp_ganho = calcular_xp_ganho(correta, dias)
        conquista = verificar_conquista_dias(dias)
        
        if conquista:
            flash(f'🏆 {conquista}', 'success')
        
        tentativa = Tentativa(
            id_aluno=current_user.id_aluno,
            id_pergunta=id,
            resposta=resposta,
            correta=correta,
            pontuacao=xp_ganho 
        )
        db.session.add(tentativa)
        
        desempenho = Desempenho.query.filter_by(id_aluno=current_user.id_aluno, id_pergunta=id).first()
        if not desempenho:
            desempenho = Desempenho(
                id_aluno=current_user.id_aluno,
                id_pergunta=id,
                nota=10 if correta else 0,
                status='Concluida'
            )
            db.session.add(desempenho)
        else:
            desempenho.nota = 10 if correta else 0
        
        progresso = Progresso.query.filter_by(id_aluno=current_user.id_aluno).first()
        if progresso:
            progresso.xp += xp_ganho
        
        db.session.commit()
        
        if correta:
            flash(f'✅ Resposta correta! +{xp_ganho} XP 🔥 {dias} dias seguidos!', 'success')
        else:
            flash(f'❌ Resposta incorreta. Dias seguidos: {dias}', 'danger')
        
        return redirect(url_for('ver_modulo', id=pergunta.id_modulo))
    
    return render_template('responder_pergunta.html', form=form, pergunta=pergunta)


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
            existe = Matricula.query.filter_by(id_aluno=current_user.id_aluno, id_materia=materia.id_materia).first()
            if existe:
                flash('Você já está matriculado nesta matéria', 'warning')
            else:
                matricula = Matricula(id_aluno=current_user.id_aluno, id_materia=materia.id_materia)
                db.session.add(matricula)
                db.session.commit()
                flash(f'Matriculado em {materia.nome_materia} com sucesso!', 'success')
        
        return redirect(url_for('dashboard'))
    
    return render_template('matricular.html')


@app.route('/progresso/')
@login_required
def ver_progresso():
    if not isinstance(current_user, Aluno):
        flash('Apenas alunos podem ver progresso', 'danger')
        return redirect(url_for('dashboard'))
    
    modulo = Modulo.query.first()
    if not modulo:
        flash('Nenhum módulo disponível para progresso.', 'warning')
        return redirect(url_for('dashboard'))
    
    progresso = Progresso.query.filter_by(
        id_aluno=current_user.id_aluno,
        id_modulo=modulo.id_modulo
    ).first()
    
    if not progresso:
        progresso = Progresso(
            id_aluno=current_user.id_aluno,
            id_modulo=modulo.id_modulo,
            nivel=1,
            xp=0,
            concluido=False
        )
        db.session.add(progresso)
        db.session.commit()
    
    return render_template('progresso.html', progresso=progresso, conquistas=[])


def atualizar_dias(aluno):
    """Atualiza a ofensiva do aluno após uma atividade"""
    hoje = date.today()
    progresso = Progresso.query.filter_by(id_aluno=aluno.id_aluno).first()
    
    if not progresso:
        progresso = Progresso(
            id_aluno=aluno.id_aluno,
            dias_seguidos=1,
            ultima_atividade=hoje
        )
        db.session.add(progresso)
        db.session.commit()
        return 1
    
    if progresso.ultima_atividade == hoje:
        return progresso.dias_seguidos
    
    elif progresso.ultima_atividade == hoje - timedelta(days=1):
        progresso.dias_seguidos += 1
    else:
        progresso.dias_seguidos = 1
    
    progresso.ultima_atividade = hoje
    db.session.commit()
    return progresso.dias_seguidos


def calcular_xp_ganho(acertou, dias):
    """Calcula XP com bônus de dias"""
    xp_base = 10 if acertou else 2
    bonus = min(dias // 7, 5)
    return xp_base + bonus


def verificar_conquista_dias(dias):
    """Verifica conquistas por dias"""
    if dias == 7:
        return "🔥 7 dias seguidos!"
    elif dias == 30:
        return "🏆 30 dias seguidos!"
    elif dias == 100:
        return "👑 100 dias seguidos!"
    return None


@app.route('/materia/aluno/<int:id>/')
@login_required
def ver_materia_aluno(id):
    if not isinstance(current_user, Aluno):
        flash('Acesso restrito a alunos', 'danger')
        return redirect(url_for('dashboard'))
    
    matricula = Matricula.query.filter_by(id_aluno=current_user.id_aluno, id_materia=id).first()
    if not matricula:
        flash('Você não está matriculado nesta matéria', 'danger')
        return redirect(url_for('dashboard'))
    
    materia = Materia.query.get_or_404(id)
    modulos = Modulo.query.filter_by(id_materia=id).all()
    
    return render_template('ver_materia_aluno.html', materia=materia, modulos=modulos)