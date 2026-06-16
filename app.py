import streamlit as st
from services.animations import inject_custom_css, add_animated_divider

st.set_page_config(
    page_title="StudentFlow",
    page_icon="📚",
    layout="centered",
    initial_sidebar_state="expanded",
)

# Injetar CSS e animações
inject_custom_css()

st.title("📚 StudentFlow")
st.subheader("Organize seus estudos com foco e constância.")

add_animated_divider()

st.markdown(
    """
    O **StudentFlow** ajuda você a manter ritmo durante os estudos com técnicas
    comprovadas de gestão de tempo.

    ### O que você pode fazer
    - **Pomodoro**: ciclos de 25 minutos de foco com pausas curtas e pausa longa a cada 4 ciclos.
    - **Ultradiano**: blocos de 90 minutos de foco profundo com pausa de 20 minutos.

    Use o menu lateral para abrir a página **Foco** e iniciar uma sessão.
    """
)

st.info("Dica: mantenha a aba aberta enquanto o timer estiver rodando.")

add_animated_divider()

col1, col2 = st.columns(2)

with col1:
    st.markdown("#### Pomodoro")
    st.write("Ideal para tarefas curtas e revisões frequentes.")

with col2:
    st.markdown("#### Ultradiano")
    st.write("Ideal para estudo profundo e leitura extensa.")
