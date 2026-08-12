// ============================================
// 🎮 P.A.D. - INTERAÇÕES GAMIFICADAS
// ============================================

document.addEventListener('DOMContentLoaded', function() {

    // ============================================
    // 1. QUIZ - SELECIONAR OPÇÃO
    // ============================================
    const quizOptions = document.querySelectorAll('.quiz-option');
    
    quizOptions.forEach(option => {
        option.addEventListener('click', function() {
            // Remove seleção de todas as opções do mesmo grupo
            const parent = this.closest('.quiz-group');
            if (parent) {
                parent.querySelectorAll('.quiz-option').forEach(opt => {
                    opt.classList.remove('selected', 'correct', 'wrong');
                });
            }
            
            // Seleciona a opção clicada
            this.classList.add('selected');
            
            // Disparar evento para feedback
            const event = new CustomEvent('optionSelected', { 
                detail: { option: this, value: this.dataset.value || 'selecionado' } 
            });
            document.dispatchEvent(event);
        });
    });

    // ============================================
    // 2. BOTÃO PRINCIPAL COM EFEITO 3D
    // ============================================
    const primaryBtns = document.querySelectorAll('.btn-primary-pill');
    
    primaryBtns.forEach(btn => {
        btn.addEventListener('mousedown', function() {
            this.style.transform = 'scale(0.95)';
        });
        
        btn.addEventListener('mouseup', function() {
            this.style.transform = 'scale(1)';
        });
        
        btn.addEventListener('mouseleave', function() {
            this.style.transform = 'scale(1)';
        });
    });

    // ============================================
    // 3. FEEDBACK DE CLIQUE EM CARDS
    // ============================================
    const topicCards = document.querySelectorAll('.topic-card:not(.locked)');
    
    topicCards.forEach(card => {
        card.addEventListener('click', function() {
            const actionBtn = this.querySelector('.btn-circle-action');
            if (actionBtn) {
                actionBtn.style.transform = 'scale(0.8)';
                setTimeout(() => {
                    actionBtn.style.transform = 'scale(1)';
                }, 150);
            }
        });
    });

    // ============================================
    // 4. TOAST/NOTIFICAÇÃO (exemplo)
    // ============================================
    function showToast(message, type = 'success') {
        const toast = document.createElement('div');
        toast.className = `toast-notification toast-${type}`;
        toast.innerHTML = `
            <span>${message}</span>
            <button class="toast-close">&times;</button>
        `;
        
        // Estilos inline para o toast
        Object.assign(toast.style, {
            position: 'fixed',
            bottom: '24px',
            left: '50%',
            transform: 'translateX(-50%)',
            padding: '14px 24px',
            borderRadius: '16px',
            background: type === 'success' ? '#22C55E' : '#EF4444',
            color: '#FFFFFF',
            fontFamily: 'Nunito, sans-serif',
            fontWeight: '600',
            fontSize: '14px',
            boxShadow: '0px 8px 25px rgba(0,0,0,0.15)',
            zIndex: '9999',
            display: 'flex',
            alignItems: 'center',
            gap: '16px',
            opacity: '0',
            transform: 'translateX(-50%) translateY(20px)',
            transition: 'all 0.3s ease',
            minWidth: '280px',
            maxWidth: '90%',
            justifyContent: 'space-between'
        });
        
        const closeBtn = toast.querySelector('.toast-close');
        closeBtn.style.cssText = `
            background: none;
            border: none;
            color: white;
            font-size: 22px;
            cursor: pointer;
            opacity: 0.7;
            padding: 0 4px;
        `;
        closeBtn.addEventListener('click', () => removeToast(toast));
        
        document.body.appendChild(toast);
        
        // Animar entrada
        setTimeout(() => {
            toast.style.opacity = '1';
            toast.style.transform = 'translateX(-50%) translateY(0)';
        }, 100);
        
        // Auto-remover após 3s
        setTimeout(() => removeToast(toast), 3000);
    }
    
    function removeToast(toast) {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(-50%) translateY(20px)';
        setTimeout(() => toast.remove(), 300);
    }

    // Expor função para uso global
    window.showToast = showToast;

    // ============================================
    // 5. EXEMPLO DE USO: Escutar opção selecionada
    // ============================================
    document.addEventListener('optionSelected', function(e) {
        // Simula feedback do quiz
        const isCorrect = Math.random() > 0.5;
        const message = isCorrect ? '✅ Resposta correta! +10 XP' : '❌ Tente novamente!';
        showToast(message, isCorrect ? 'success' : 'error');
    });

    // ============================================
    // 6. ATUALIZAR BARRA DE PROGRESSO (exemplo)
    // ============================================
    function updateProgress(step, total = 5) {
        const steps = document.querySelectorAll('.progress-stepper .step');
        steps.forEach((s, index) => {
            s.classList.remove('active', 'completed');
            if (index + 1 < step) s.classList.add('completed');
            if (index + 1 === step) s.classList.add('active');
        });
        
        // Atualizar linhas
        const lines = document.querySelectorAll('.progress-stepper .line');
        lines.forEach((line, index) => {
            if (index < step - 1) {
                line.classList.add('filled');
            } else {
                line.classList.remove('filled');
            }
        });
    }
    
    // Exportar funções
    window.updateProgress = updateProgress;

    // ============================================
    // 7. ANIMAÇÃO DE ENTRADA DOS CARDS
    // ============================================
    const cards = document.querySelectorAll('.topic-card, .card');
    cards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.animation = 'none';
        
        setTimeout(() => {
            card.classList.add('animate-fade-in');
            card.style.opacity = '1';
        }, 100 * (index + 1));
    });

    console.log('🎮 P.A.D. Gamificado carregado com sucesso!');
});