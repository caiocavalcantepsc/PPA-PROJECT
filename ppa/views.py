from ppa import app, db
from flask import render_template, url_for, request, redirect, flash
from ppa.forms import LoginForm, CadastroProfessorForm, CadastroAlunoForm, MateriaForm, AtividadeForm, RespostaForm, QuestaoForm, AlternativaForm, RespostaObjetivaForm
from ppa.models import Professor, Aluno, Materia, Atividade, Matricula, Desempenho, Questao, Alternativa, Progresso, Tentativa, AlunoConquista
from flask_login import login_user, logout_user, current_user, login_required
from sqlalchemy import inspect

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

# ========== MATÉRIAS (PROFESSOR) ==========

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

# ==================== NOVAS ROTAS: QUESTÕES (PROFESSOR) ====================

@app.route('/atividade/<int:atividade_id>/questao/criar/', methods=['GET', 'POST'])
@login_required
def criar_questao(atividade_id):
    if not isinstance(current_user, Professor):
        flash('Acesso restrito a professores', 'danger')
        return redirect(url_for('dashboard'))
    
    atividade = Atividade.query.get_or_404(atividade_id)
    if atividade.materia.id_professor != current_user.id_professor:
        flash('Você não tem permissão', 'danger')
        return redirect(url_for('dashboard'))
    
    # Pega a próxima ordem
    ultima_ordem = db.session.query(db.func.max(Questao.ordem)).filter_by(id_atividade=atividade_id).scalar() or 0
    
    form = QuestaoForm()
    if form.validate_on_submit():
        questao = Questao(
            id_atividade=atividade_id,
            enunciado=form.enunciado.data,
            ordem=ultima_ordem + 1
        )
        db.session.add(questao)
        db.session.commit()
        flash('Questão criada! Agora adicione as alternativas.', 'success')
        return redirect(url_for('criar_alternativas', questao_id=questao.id_questao))
    
    return render_template('criar_questao.html', form=form, atividade=atividade)


@app.route('/questao/<int:questao_id>/alternativas/', methods=['GET', 'POST'])
@login_required
def criar_alternativas(questao_id):
    if not isinstance(current_user, Professor):
        flash('Acesso restrito a professores', 'danger')
        return redirect(url_for('dashboard'))
    
    questao = Questao.query.get_or_404(questao_id)
    if questao.atividade.materia.id_professor != current_user.id_professor:
        flash('Você não tem permissão', 'danger')
        return redirect(url_for('dashboard'))
    
    # Verifica quantas alternativas já existem
    alternativas_existentes = Alternativa.query.filter_by(id_questao=questao_id).count()
    
    if alternativas_existentes >= 5:
        flash('Limite máximo de 5 alternativas atingido!', 'info')
        return redirect(url_for('ver_materia', id=questao.atividade.id_materia))
    
    form = AlternativaForm()
    if form.validate_on_submit():
        # Verifica se a letra já existe
        existe = Alternativa.query.filter_by(id_questao=questao_id, letra=form.letra.data).first()
        if existe:
            flash(f'Alternativa {form.letra.data} já existe!', 'danger')
        else:
            alternativa = Alternativa(
                id_questao=questao_id,
                texto=form.texto.data,
                correta=form.correta.data,
                letra=form.letra.data
            )
            db.session.add(alternativa)
            db.session.commit()
            flash(f'Alternativa {form.letra.data} adicionada!', 'success')
            
            # Se já tem 4 alternativas, pergunta se quer finalizar
            if Alternativa.query.filter_by(id_questao=questao_id).count() >= 4:
                return redirect(url_for('finalizar_questao', questao_id=questao_id))
        
        return redirect(url_for('criar_alternativas', questao_id=questao_id))
    
    return render_template('criar_alternativas.html', 
                         form=form, 
                         questao=questao, 
                         alternativas=alternativas_existentes)


@app.route('/questao/<int:questao_id>/finalizar/')
@login_required
def finalizar_questao(questao_id):
    if not isinstance(current_user, Professor):
        flash('Acesso restrito a professores', 'danger')
        return redirect(url_for('dashboard'))
    
    questao = Questao.query.get_or_404(questao_id)
    atividade_id = questao.id_atividade
    
    # Verifica se tem pelo menos uma alternativa correta
    tem_correta = Alternativa.query.filter_by(id_questao=questao_id, correta=True).first()
    if not tem_correta:
        flash('ATENÇÃO: Você não marcou nenhuma alternativa como correta!', 'warning')
    
    return redirect(url_for('criar_questao', atividade_id=atividade_id))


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
        flash('Atividade criada com sucesso! Agora adicione as questões.', 'success')
        return redirect(url_for('criar_questao', atividade_id=atividade.id_atividade))
    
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

@app.route('/atividade/<int:id>/iniciar/')
@login_required
def iniciar_atividade(id):
    if not isinstance(current_user, Aluno):
        flash('Apenas alunos podem responder atividades', 'danger')
        return redirect(url_for('dashboard'))
    
    atividade = Atividade.query.get_or_404(id)
    
    # Verifica matrícula
    matricula = Matricula.query.filter_by(id_aluno=current_user.id_aluno, id_materia=atividade.id_materia).first()
    if not matricula:
        flash('Você não está matriculado nesta matéria', 'danger')
        return redirect(url_for('dashboard'))
    
    # Verifica se já concluiu
    desempenho = Desempenho.query.filter_by(id_aluno=current_user.id_aluno, id_atividade=id).first()
    if desempenho and desempenho.status == 'Concluida':
        flash('Você já concluiu esta atividade!', 'info')
        return redirect(url_for('dashboard'))
    
    # Redireciona para a primeira questão
    primeira_questao = Questao.query.filter_by(id_atividade=id).order_by(Questao.ordem).first()
    if not primeira_questao:
        flash('Esta atividade ainda não tem questões cadastradas.', 'warning')
        return redirect(url_for('dashboard'))
    
    return redirect(url_for('responder_questao', atividade_id=id, questao_ordem=1))


@app.route('/atividade/<int:atividade_id>/questao/<int:questao_ordem>/', methods=['GET', 'POST'])
@login_required
def responder_questao(atividade_id, questao_ordem):
    if not isinstance(current_user, Aluno):
        flash('Apenas alunos podem responder', 'danger')
        return redirect(url_for('dashboard'))
    
    atividade = Atividade.query.get_or_404(atividade_id)
    
    # Verifica matrícula
    matricula = Matricula.query.filter_by(id_aluno=current_user.id_aluno, id_materia=atividade.id_materia).first()
    if not matricula:
        flash('Você não está matriculado nesta matéria', 'danger')
        return redirect(url_for('dashboard'))
    
    # Busca a questão pela ordem
    questao = Questao.query.filter_by(id_atividade=atividade_id, ordem=questao_ordem).first()
    if not questao:
        flash('Questão não encontrada!', 'danger')
        return redirect(url_for('dashboard'))
    
    # Busca alternativas
    alternativas = Alternativa.query.filter_by(id_questao=questao.id_questao).order_by(Alternativa.letra).all()
    
    form = RespostaObjetivaForm()
    
    # Popula as escolhas do RadioField dinamicamente
    form.alternativa.choices = [(str(a.id_alternativa), f"{a.letra}) {a.texto}") for a in alternativas]
    
    # Verifica se já respondeu esta questão
    tentativa_existente = Tentativa.query.filter_by(
        id_aluno=current_user.id_aluno,
        id_questao=questao.id_questao
    ).first()
    
    if form.validate_on_submit():
        alternativa_id = int(form.alternativa.data)
        alternativa = Alternativa.query.get(alternativa_id)
        
        acertou = alternativa.correta
        xp_ganho = 10 if acertou else 0
        
        # Registra tentativa
        tentativa = Tentativa(
            id_aluno=current_user.id_aluno,
            id_questao=questao.id_questao,
            id_alternativa_selecionada=alternativa_id,
            acertou=acertou,
            xp_ganho=xp_ganho
        )
        db.session.add(tentativa)
        
        # Atualiza estatísticas do aluno
        progresso = Progresso.query.filter_by(id_aluno=current_user.id_aluno).first()
        if not progresso:
            progresso = Progresso(id_aluno=current_user.id_aluno)
            db.session.add(progresso)
        
        if acertou:
            progresso.total_acertos += 1
        else:
            progresso.total_erros += 1
        
        progresso.adicionar_xp(xp_ganho)
        
        # Verifica se é a última questão
        total_questoes = Questao.query.filter_by(id_atividade=atividade_id).count()
        
        if questao_ordem >= total_questoes:
            # Conclui a atividade
            total_acertos = Tentativa.query.filter_by(
                id_aluno=current_user.id_aluno,
                acertou=True
            ).join(Questao).filter(Questao.id_atividade == atividade_id).count()
            
            nota_final = (total_acertos / total_questoes) * float(atividade.nota)
            
            desempenho = Desempenho.query.filter_by(
                id_aluno=current_user.id_aluno,
                id_atividade=atividade_id
            ).first()
            
            if not desempenho:
                desempenho = Desempenho(
                    id_aluno=current_user.id_aluno,
                    id_atividade=atividade_id,
                    nota=nota_final,
                    status='Concluida'
                )
                db.session.add(desempenho)
            else:
                desempenho.nota = nota_final
                desempenho.status = 'Concluida'
            
            progresso.total_atividades_concluidas += 1
            
            db.session.commit()
            
            flash(f'🎉 Atividade concluída! Nota: {nota_final:.1f} | XP ganho: {xp_ganho}', 'success')
            return redirect(url_for('dashboard'))
        else:
            db.session.commit()
            
            if acertou:
                flash(f'✅ Correto! +{xp_ganho} XP', 'success')
            else:
                flash(f'❌ Incorreto. A resposta certa era: {alternativa.correta}', 'danger')
            
            return redirect(url_for('responder_questao', atividade_id=atividade_id, questao_ordem=questao_ordem + 1))
    
    return render_template('responder_questao.html', 
                         questao=questao, 
                         form=form, 
                         questao_ordem=questao_ordem,
                         total_questoes=Questao.query.filter_by(id_atividade=atividade_id).count(),
                         atividade=atividade)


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


# ==================== PROGRESSO E RANKING ====================

@app.route('/progresso/')
@login_required
def ver_progresso():
    if not isinstance(current_user, Aluno):
        flash('Apenas alunos podem ver progresso', 'danger')
        return redirect(url_for('dashboard'))
    
    progresso = Progresso.query.filter_by(id_aluno=current_user.id_aluno).first()
    if not progresso:
        progresso = Progresso(id_aluno=current_user.id_aluno)
        db.session.add(progresso)
        db.session.commit()
    
    conquistas = AlunoConquista.query.filter_by(id_aluno=current_user.id_aluno).all()
    
    return render_template('progresso.html', progresso=progresso, conquistas=conquistas)


@app.route('/ranking/')
def ranking():
    ranking = db.session.query(
        Aluno.nome,
        Aluno.nome_social,
        Progresso.total_xp,
        Progresso.nivel,
        Progresso.streak_dias
    ).join(Progresso, Aluno.id_aluno == Progresso.id_aluno).order_by(Progresso.total_xp.desc()).limit(10).all()
    
    return render_template('ranking.html', ranking=ranking)


@app.route('/cadastro/professor/', methods=['GET', 'POST'])
def cadastro_professor():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = CadastroProfessorForm()
    
    if request.method == 'POST':
        print("=== DADOS RECEBIDOS ===")
        print(f"Nome: {request.form.get('nome')}")
        print(f"Email: {request.form.get('email')}")
        print(f"Nome Social: {request.form.get('nome_social')}")
        print(f"Senha: {request.form.get('senha')}")
        print(f"Confirmação: {request.form.get('confirmacao_senha')}")
        print(f"CSRF: {request.form.get('csrf_token')}")
        print("======================")
        print("Erros do form:", form.errors)
    
    if form.validate_on_submit():
        print("FORM VÁLIDO! Salvando...")
        user = form.save()
        login_user(user, remember=True)
        flash('Cadastro realizado com sucesso!', 'success')
        return redirect(url_for('dashboard'))
    else:
        if request.method == 'POST':
            print("FORM INVÁLIDO!")
            for field, errors in form.errors.items():
                print(f"{field}: {errors}")
    
    return render_template('cadastro_professor.html', form=form)