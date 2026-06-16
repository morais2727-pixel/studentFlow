import streamlit as st

from services.auth_service import (
    AuthError,
    get_session_user,
    login_user,
    logout_user,
    register_user,
    set_session_user,
)
from services.animations import inject_custom_css, add_animated_divider

st.set_page_config(page_title="Perfil | StudentFlow", page_icon="👤", layout="centered")

# Injetar animações
inject_custom_css()

st.title("👤 Perfil")
st.caption("Cadastre-se ou entre para acompanhar seus estudos.")
add_animated_divider()

current_user = get_session_user(st.session_state)

if current_user:
    st.success(f"Você está logado como **{current_user.name}**.")
    st.write(f"**E-mail:** {current_user.email}")
    st.write(f"**Membro desde:** {current_user.created_at.strftime('%d/%m/%Y %H:%M')}")

    if st.button("Sair", type="primary", use_container_width=True):
        logout_user(st.session_state)
        st.rerun()
else:
    tab_login, tab_register = st.tabs(["Login", "Cadastro"])

    with tab_login:
        with st.form("login_form", clear_on_submit=False):
            login_email = st.text_input("E-mail", placeholder="seu@email.com")
            login_password = st.text_input("Senha", type="password")
            login_submitted = st.form_submit_button("Entrar", use_container_width=True)

        if login_submitted:
            try:
                user = login_user(login_email, login_password)
                set_session_user(st.session_state, user)
                st.success("Login realizado com sucesso!")
                st.rerun()
            except AuthError as exc:
                st.error(str(exc))

    with tab_register:
        with st.form("register_form", clear_on_submit=False):
            register_name = st.text_input("Nome", placeholder="Seu nome")
            register_email = st.text_input("E-mail", placeholder="seu@email.com")
            register_password = st.text_input("Senha", type="password")
            register_confirm = st.text_input("Confirmar senha", type="password")
            register_submitted = st.form_submit_button("Criar conta", use_container_width=True)

        if register_submitted:
            try:
                user = register_user(
                    register_name,
                    register_email,
                    register_password,
                    register_confirm,
                )
                set_session_user(st.session_state, user)
                st.success("Conta criada com sucesso!")
                st.rerun()
            except AuthError as exc:
                st.error(str(exc))
