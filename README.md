# 📚 P.A.D. - Plataforma de Agendamento Discente

Plataforma educacional para ensino de Física, onde professores criam matérias, módulos e perguntas, e alunos respondem e acompanham seu desempenho.

---

## 🛠️ Tecnologias

- Python + Flask
- MariaDB
- SQLAlchemy
- Flask-Login / Flask-Bcrypt
- Bootstrap 5
- Git & GitHub

---

## 🚀 Como rodar

```bash
# 1. Clonar o repositório
git clone https://github.com/seu-usuario/PPA-Project.git
cd PPA-Project

# 2. Criar e ativar ambiente virtual
python3 -m venv venv
source venv/bin/activate  # Linux/Mac

# 3. Instalar dependências
pip install -r requirements.txt
pip install pymysql

# 4. Configurar .env
# Crie um arquivo .env com:
DATABASE_URI=mysql+pymysql://usuario:senha@localhost/ppa3
SECRET_KEY=sua-chave-secreta

# 5. Criar banco de dados
# Execute o script SQL no DBeaver para criar as tabelas

# 6. Rodar
python3 main.py
Acesse: http://127.0.0.1:5000

🗄️ Banco de Dados
Tabelas principais:
professor / aluno - usuários

materia / modulo / pergunta - conteúdo

matricula - alunos nas matérias

tentativa / desempenho - respostas e notas

progresso - XP e nível

👥 Equipe
Scrum Master: Álipher Rian

Devs: Caio, Isabela, Anna Luísa, 

BD: Kiara, Ian

Docs: Eloah, Esthefany

