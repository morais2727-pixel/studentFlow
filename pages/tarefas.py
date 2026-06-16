from datetime import date

import streamlit as st

from services.auth_service import get_session_user
from services.animations import inject_custom_css, add_animated_divider
from services.task_service import (
    TaskError,
    can_create_task,
    count_tasks_today,
    create_task,
    delete_task,
    get_task,
    list_tasks,
    update_task,
)

st.set_page_config(page_title="Tarefas | StudentFlow", page_icon="✓", layout="wide")

# Injetar animações
inject_custom_css()

st.title("✓ Minhas Tarefas")
st.caption("Organize e acompanhe suas tarefas diárias.")
add_animated_divider()

# Verificar autenticação
current_user = get_session_user(st.session_state)
if not current_user:
    st.warning("Por favor, faça login para gerenciar suas tarefas.")
    st.stop()

# Estado das abas
if "task_tab" not in st.session_state:
    st.session_state.task_tab = "Lista"

# Inicializar keys de edição
if "edit_task_id" not in st.session_state:
    st.session_state.edit_task_id = None


def show_task_form(task=None):
    """Exibe formulário para criar ou editar tarefa."""
    st.subheader("✏️ Editar tarefa" if task else "➕ Nova tarefa")

    col1, col2 = st.columns(2)

    with col1:
        default_title = task.title if task else ""
        title = st.text_input(
            "Título *",
            value=default_title,
            max_chars=200,
            key=f"form_title_{task.id if task else 'new'}",
        )

    with col2:
        default_due_date = task.due_date if task else None
        due_date = st.date_input(
            "Data de vencimento",
            value=default_due_date,
            key=f"form_due_date_{task.id if task else 'new'}",
        )

    default_description = task.description if task else ""
    description = st.text_area(
        "Descrição",
        value=default_description,
        height=100,
        key=f"form_description_{task.id if task else 'new'}",
    )

    col_save, col_cancel = st.columns(2)

    with col_save:
        if st.button(
            "💾 Salvar",
            use_container_width=True,
            key=f"save_{task.id if task else 'new'}",
        ):
            try:
                if task:
                    update_task(
                        task.id,
                        current_user.id,
                        title=title,
                        description=description,
                        due_date=due_date,
                    )
                    st.success("Tarefa atualizada! ✨")
                else:
                    create_task(
                        current_user.id,
                        title=title,
                        description=description,
                        due_date=due_date,
                    )
                    st.success("Tarefa criada! 🎉")

                st.session_state.edit_task_id = None
                st.rerun()
            except TaskError as e:
                st.error(f"Erro: {e}")

    with col_cancel:
        if st.button(
            "❌ Cancelar",
            use_container_width=True,
            key=f"cancel_{task.id if task else 'new'}",
        ):
            st.session_state.edit_task_id = None
            st.rerun()


def show_task_list(status_filter=None):
    """Exibe lista de tarefas com opções de edição e deleção."""
    tasks = list_tasks(current_user.id, status=status_filter)

    if not tasks:
        st.info("Nenhuma tarefa encontrada.")
        return

    for task in tasks:
        col1, col2, col3, col4 = st.columns([3, 1, 1, 1])

        with col1:
            status_emoji = "✅" if task.status == "completed" else "⏳"
            due_info = f" | Prazo: {task.due_date.strftime('%d/%m')}" if task.due_date else ""
            st.write(f"{status_emoji} **{task.title}**{due_info}")

            if task.description:
                st.caption(task.description)

        with col2:
            new_status = "completed" if task.status == "pending" else "pending"
            button_text = "✓ Concluir" if task.status == "pending" else "↩️ Reabrir"

            if st.button(
                button_text,
                use_container_width=True,
                key=f"status_{task.id}",
            ):
                try:
                    update_task(task.id, current_user.id, status=new_status)
                    st.rerun()
                except TaskError as e:
                    st.error(f"Erro: {e}")

        with col3:
            if st.button(
                "✏️ Editar",
                use_container_width=True,
                key=f"edit_{task.id}",
            ):
                st.session_state.edit_task_id = task.id
                st.rerun()

        with col4:
            if st.button(
                "🗑️ Deletar",
                use_container_width=True,
                key=f"delete_{task.id}",
            ):
                try:
                    delete_task(task.id, current_user.id)
                    st.success("Tarefa deletada!")
                    st.rerun()
                except TaskError as e:
                    st.error(f"Erro: {e}")

        st.divider()


# Exibir limite diário
tasks_today = count_tasks_today(current_user.id)
can_add = can_create_task(current_user.id)

col_limit, col_info = st.columns([1, 3])
with col_limit:
    progress_value = tasks_today / 5
    st.metric("Tarefas hoje", f"{tasks_today}/5", delta=f"{5 - tasks_today} disponíveis")

with col_info:
    if can_add:
        st.success(f"✅ Você pode criar mais {5 - tasks_today} tarefa(s) hoje!")
    else:
        st.warning("⚠️ Limite diário de 5 tarefas atingido! Volte amanhã.")

st.divider()

# Abas de navegação
tab_list, tab_add, tab_completed = st.tabs(["📋 Lista", "➕ Nova", "✅ Concluídas"])

with tab_list:
    all_tasks = list_tasks(current_user.id)
    pending_tasks = [t for t in all_tasks if t.status == "pending"]

    if not pending_tasks:
        st.info("Nenhuma tarefa pendente. Que tal criar uma? 🚀")
    else:
        st.subheader(f"Tarefas pendentes ({len(pending_tasks)})")
        show_task_list(status_filter="pending")

with tab_add:
    if st.session_state.edit_task_id:
        task_to_edit = get_task(st.session_state.edit_task_id, current_user.id)
        if task_to_edit:
            show_task_form(task=task_to_edit)
    else:
        if can_add:
            show_task_form()
        else:
            st.warning(
                f"⚠️ Limite de {5} tarefas por dia atingido!",
                icon="🚫",
            )
            st.info("Você pode criar novas tarefas a partir de amanhã.")

with tab_completed:
    completed_tasks = list_tasks(current_user.id, status="completed")

    if not completed_tasks:
        st.info("Nenhuma tarefa concluída ainda.")
    else:
        st.subheader(f"Tarefas concluídas ({len(completed_tasks)})")
        show_task_list(status_filter="completed")
