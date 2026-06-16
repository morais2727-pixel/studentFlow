"""
Módulo para gerenciar animações e estilos customizados.
VERSÃO CORRIGIDA - Com todas as issues resolvidas
"""
import streamlit as st


@st.cache_resource
def inject_custom_css():
    """Injeta CSS customizado para animações (cached para melhor performance)."""
    css = """
    <style>
    /* Animação do fundo com gradiente */
    @keyframes gradientShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    /* Animação fade-in ao scroll */
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes fadeInDown {
        from {
            opacity: 0;
            transform: translateY(-30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    /* Animação de flutuação */
    @keyframes float {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-8px); }
    }
    
    /* Animação pulse */
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.8; }
    }
    
    /* Animação glow */
    @keyframes glow {
        0%, 100% { box-shadow: 0 0 10px rgba(35, 165, 213, 0.5); }
        50% { box-shadow: 0 0 25px rgba(35, 165, 213, 0.8); }
    }
    
    /* Animação rotação lenta */
    @keyframes rotate-slow {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    
    /* Fundo limpo (sem pseudo-elementos problemáticos) */
    .stApp {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    }
    
    /* Container da página com animação */
    [data-testid="stAppViewContainer"] {
        animation: fadeInDown 0.6s ease-out;
        position: relative;
        z-index: 1;
    }
    
    /* Animar títulos - UNIFICADO (sem duplicação) */
    h1 {
        animation: fadeInDown 0.7s ease-out, float 4s ease-in-out 1s infinite;
    }
    
    h2 {
        animation: fadeInUp 0.7s ease-out 0.1s both;
    }
    
    h3 {
        animation: fadeInUp 0.7s ease-out 0.2s both;
    }
    
    /* Animar elementos */
    [data-testid="stMarkdownContainer"] {
        animation: fadeInUp 0.6s ease-out;
    }
    
    /* Cards animados - UNIFICADO (sem duplicação) */
    [data-testid="stColumn"] {
        animation: fadeInUp 0.7s ease-out;
        transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
    }
    
    [data-testid="stColumn"]:hover {
        transform: translateY(-5px);
    }
    
    /* Botões com efeito hover */
    .stButton button {
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    
    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 16px rgba(0, 0, 0, 0.2);
        animation: pulse 0.5s ease-in-out;
    }
    
    /* Inputs com foco animado */
    .stTextInput input,
    .stTextArea textarea,
    .stSelectbox select {
        transition: all 0.3s ease;
    }
    
    .stTextInput input:focus,
    .stTextArea textarea:focus {
        transform: scale(1.02);
        box-shadow: 0 0 20px rgba(35, 165, 213, 0.4) !important;
    }
    
    /* Alert com animação */
    [data-testid="stAlert"] {
        animation: fadeInUp 0.6s ease-out;
    }
    
    /* Info box */
    [data-testid="stInfo"] {
        animation: fadeInUp 0.8s ease-out 0.3s both;
    }
    
    /* Efeito glow em elementos importantes */
    .glow {
        animation: glow 2s ease-in-out infinite;
    }
    
    /* Sidebar com animação */
    [data-testid="stSidebar"] {
        animation: fadeInDown 0.8s ease-out;
    }
    
    /* Elementos da sidebar */
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
        animation: fadeInUp 0.6s ease-out;
    }
    
    /* Loading indicator com animação suave */
    .stSpinner {
        animation: pulse 1s ease-in-out infinite;
    }
    
    /* Transição suave entre páginas */
    .appview-container {
        animation: fadeInDown 0.5s ease-out;
    }
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def add_animated_divider():
    """Adiciona um divisor animado."""
    html = """
    <style>
    @keyframes slide {
        0% { width: 0; }
        50% { width: 100%; }
        100% { width: 0; }
    }
    
    .animated-divider {
        height: 2px;
        background: linear-gradient(to right, transparent, #23a6d5, transparent);
        margin: 20px 0;
        animation: slide 3s ease-in-out infinite;
    }
    </style>
    <div class="animated-divider"></div>
    """
    st.markdown(html, unsafe_allow_html=True)


# ============================================
# FUNÇÕES REMOVIDAS (CÓDIGO MORTO):
# ============================================
# - inject_scroll_animations() ❌ REMOVIDA
#   Razão: JavaScript injetado não funciona bem em Streamlit
#
# - add_floating_element() ❌ REMOVIDA
#   Razão: Função orfã não utilizada em lugar nenhum
#
# - add_decorative_background() ❌ REMOVIDA
#   Razão: Função vazia que não fazia nada
#
# ============================================
# MELHORIAS APLICADAS:
# ============================================
# 1. ✅ Adicionado @st.cache_resource a inject_custom_css()
#    Impacto: CSS injetado apenas 1 vez, não a cada render
#
# 2. ✅ Removidos pseudo-elementos .stApp::before e .stApp::after
#    Razão: Conflitavam com o container principal do Streamlit
#
# 3. ✅ Unificados seletores CSS duplicados (h1, stColumn)
#    Antes: 2 definições de h1 se sobrescreviam
#    Depois: 1 definição unificada com todas as animações
#
# 4. ✅ Removido JavaScript problemático
#    Antes: MutationObserver injetado que criava memory leak
#    Depois: Uso de CSS nativo que funciona sempre
#
# 5. ✅ Limpeza de código morto
#    Removidas 3 funções não utilizadas (50+ linhas)
# ============================================

