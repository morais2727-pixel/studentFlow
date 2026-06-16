"""Módulo para gerenciar animações e estilos customizados."""

from __future__ import annotations

from pathlib import Path

import streamlit as st


def inject_custom_css() -> None:
    """Carrega estilos customizados a partir de assets/style.css."""

    css_path = Path(__file__).resolve().parent.parent / "assets" / "style.css"
    try:
        css = css_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        css = ""

    st.markdown(
        f"""
        <style>
        {css}
        </style>
        """,
        unsafe_allow_html=True,
    )


def add_animated_divider() -> None:
    """Adiciona um divisor animado."""

    st.markdown('<div class="animated-divider"></div>', unsafe_allow_html=True)

