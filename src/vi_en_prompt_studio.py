#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VI -> EN Prompt Studio (Standalone Desktop Window)
Ung dung cua so doc lap (khong phu thuoc trinh duyet) su dung thu vien chuan Python 3:
- Giao dien native desktop (tkinter / ttk)
- Goi truc tiep Gemini API (urllib.request) de chuyen prompt tieng Viet -> tieng Anh
- Nut Copy Prompt Tieng Anh (clipboard goc he dieu hanh)
- Nut chuyen nhanh prompt qua cac AI pho bien (auto-copy + mo trang AI)
- Luu cau hinh & lich su cuc bo tai ~/.vi_en_prompt_studio/config.json

Cach chay:
    python vi_en_prompt_studio.py

Dong goi thanh file .exe doc lap tren Windows (neu muon):
    pip install pyinstaller
    pyinstaller --onefile --noconsole --name "VI-EN-Prompt-Studio" vi_en_prompt_studio.py
"""

import json
import os
import sys
import threading
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import ttk
import urllib.error
import urllib.parse
import urllib.request
import webbrowser


CONFIG_DIR = Path.home() / ".vi_en_prompt_studio"
CONFIG_FILE = CONFIG_DIR / "config.json"

DEFAULT_MODELS = [
    ("gemini-3.5-flash-lite", "gemini-3.5-flash-lite (Nhanh & tiết kiệm)"),
    ("gemini-helium", "gemini-helium (Cân bằng tốc độ & chất lượng)"),
    ("gemini-4-hydrogen", "gemini-4-hydrogen (Hiệu năng cao)"),
    ("gemini-4-neon", "gemini-4-neon (Chuyên sâu, chính xác)"),
    ("gemini-2.5-flash-lite", "gemini-2.5-flash-lite (Tương thích cũ)"),
    ("custom", "Tự nhập mã model..."),
]

MODE_INFO = [
    ("accurate", "Dịch sát nghĩa"),
    ("optimize", "Tối ưu Prompt AI"),
    ("visual", "Prompt Ảnh / Video"),
    ("technical", "Code / Kỹ thuật"),
]

MODE_INSTRUCTIONS = {
    "accurate": (
        "You are an expert Vietnamese-to-English prompt translator. Translate the user's "
        "Vietnamese prompt into natural, clear, accurate English while preserving every detail, "
        "constraint, formatting request, and tone. Return ONLY the final English prompt with "
        "no explanations, quotes, or preamble."
    ),
    "optimize": (
        "You are an expert AI prompt engineer. Translate the user's Vietnamese prompt into "
        "English and refine it so it is crystal clear, well-structured, specific, and highly "
        "effective for LLMs (ChatGPT, Claude, Gemini). Keep the original intent intact without "
        "inventing contradictory requirements. Return ONLY the final English prompt with no "
        "explanations, quotes, or preamble."
    ),
    "visual": (
        "You are an expert prompt engineer for AI image and video generators (Midjourney, Veo, "
        "Imagen, Sora). Convert the user's Vietnamese description into a vivid, concrete English "
        "visual prompt covering subject, action, composition, lighting, camera angle, and style "
        "when implied. Return ONLY the final English prompt with no explanations, quotes, or preamble."
    ),
    "technical": (
        "You are a senior software engineer and translator. Translate the user's Vietnamese "
        "technical or coding prompt into precise English, preserving exact technical terminology, "
        "identifiers, code snippets, file names, and constraints. Return ONLY the final English "
        "prompt with no explanations, quotes, or preamble."
    ),
}

AI_TARGETS = [
    ("ChatGPT", "Tự điền", "#10a37f", lambda p: f"https://chatgpt.com/?q={urllib.parse.quote(p)}"),
    ("Claude", "Tự điền", "#d97757", lambda p: f"https://claude.ai/new?q={urllib.parse.quote(p)}"),
    ("Gemini", "Copy & Ctrl+V", "#4285f4", lambda p: "https://gemini.google.com/app"),
    ("Perplexity", "Tự điền", "#20b2aa", lambda p: f"https://www.perplexity.ai/?q={urllib.parse.quote(p)}"),
    ("Grok", "Tự điền", "#9ca3af", lambda p: f"https://grok.com/?q={urllib.parse.quote(p)}"),
    ("Copilot", "Tự điền", "#3b82f6", lambda p: f"https://copilot.microsoft.com/?q={urllib.parse.quote(p)}"),
    ("DeepSeek", "Copy & Ctrl+V", "#6366f1", lambda p: "https://chat.deepseek.com/"),
    ("AI Studio", "Copy & Ctrl+V", "#a855f7", lambda p: "https://aistudio.google.com/prompts/new_chat"),
]

# Theme colors (modern dark slate)
BG_ROOT = "#0b0f19"
BG_CARD = "#131a2a"
BG_INPUT = "#0d1321"
BG_BTN = "#1f293d"
BG_BTN_HOVER = "#2a3854"
BORDER = "#243047"
FG_TEXT = "#e5e7eb"
FG_MUTED = "#94a3b8"
ACCENT = "#6366f1"
ACCENT_HOVER = "#4f46e5"
SUCCESS = "#10b981"
SUCCESS_HOVER = "#059669"
DANGER = "#ef4444"
WARN = "#f59e0b"


def count_words(text: str) -> int:
    stripped = text.strip()
    return len(stripped.split()) if stripped else 0


def load_config() -> dict:
    default = {
        "api_key": "",
        "model": "gemini-3.5-flash-lite",
        "custom_model": "",
        "mode": "accurate",
        "history": [],
    }
    try:
        if CONFIG_FILE.exists():
            data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                default.update(data)
    except Exception:
        pass
    return default


def save_config(cfg: dict) -> bool:
    try:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        CONFIG_FILE.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
        return True
    except Exception:
        return False


def call_gemini_api(api_key: str, model: str, system_instruction: str, vi_text: str) -> str:
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{urllib.parse.quote(model)}:generateContent?key={urllib.parse.quote(api_key)}"
    )
    payload = {
        "systemInstruction": {"parts": [{"text": system_instruction}]},
        "contents": [{"role": "user", "parts": [{"text": vi_text}]}],
    }
    data_bytes = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data_bytes,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            body = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        raw_err = e.read().decode("utf-8", errors="replace")
        try:
            err_json = json.loads(raw_err)
            msg = err_json.get("error", {}).get("message") or f"HTTP {e.code}"
        except Exception:
            msg = f"HTTP {e.code}: {raw_err[:200]}"
        raise RuntimeError(msg) from e
    except urllib.error.URLError as e:
        raise RuntimeError(f"Lỗi kết nối mạng: {e.reason}") from e

    parsed = json.loads(body)
    candidates = parsed.get("candidates") or []
    if not candidates:
        raise RuntimeError("Gemini API không trả về kết quả (candidates trống).")
    parts = (candidates[0].get("content") or {}).get("parts") or []
    english_text = "".join(p.get("text", "") for p in parts if isinstance(p, dict)).strip()
    if not english_text:
        raise RuntimeError("Gemini API trả về nội dung rỗng. Hãy thử lại hoặc đổi model.")
    return english_text


class PromptStudioApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("VI → EN Prompt Studio (Gemini API)")
        self.geometry("1080x760")
        self.minsize(860, 620)
        self.configure(bg=BG_ROOT)

        self.cfg = load_config()
        self.current_mode = self.cfg.get("mode", "accurate")
        if self.current_mode not in MODE_INSTRUCTIONS:
            self.current_mode = "accurate"
        self.is_translating = False
        self.show_key = False
        self.settings_visible = not bool(self.cfg.get("api_key", "").strip())

        self.font_family = self._pick_font()
        self._build_styles()
        self._build_ui()
        self._apply_initial_state()
        self._bind_shortcuts()

    def _pick_font(self) -> str:
        if sys.platform == "win32":
            return "Segoe UI"
        if sys.platform == "darwin":
            return "SF Pro Text"
        return "DejaVu Sans"

    def _build_styles(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("TCombobox", fieldbackground=BG_INPUT, background=BG_BTN, foreground=FG_TEXT)
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", BG_INPUT)],
            selectbackground=[("readonly", BG_INPUT)],
            selectforeground=[("readonly", FG_TEXT)],
        )
        style.configure(
            "History.Treeview",
            background=BG_INPUT,
            foreground=FG_TEXT,
            fieldbackground=BG_INPUT,
            borderwidth=0,
            rowheight=26,
            font=(self.font_family, 9),
        )
        style.configure(
            "History.Treeview.Heading",
            background=BG_BTN,
            foreground=FG_TEXT,
            relief="flat",
            font=(self.font_family, 9, "bold"),
        )
        style.map("History.Treeview", background=[("selected", "#312e81")])

    def _make_btn(self, parent, text, command, bg=BG_BTN, fg=FG_TEXT, hover=BG_BTN_HOVER, padx=12, pady=6, bold=False):
        weight = "bold" if bold else "normal"
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            activebackground=hover,
            activeforeground=fg,
            relief="flat",
            bd=0,
            padx=padx,
            pady=pady,
            cursor="hand2",
            font=(self.font_family, 9, weight),
            highlightthickness=1,
            highlightbackground=BORDER,
            highlightcolor=ACCENT,
        )
        return btn

    def _build_ui(self):
        outer = tk.Frame(self, bg=BG_ROOT)
        outer.pack(fill="both", expand=True, padx=16, pady=12)

        # Header
        header = tk.Frame(outer, bg=BG_ROOT)
        header.pack(fill="x", pady=(0, 10))

        title_wrap = tk.Frame(header, bg=BG_ROOT)
        title_wrap.pack(side="left", fill="x", expand=True)

        tk.Label(
            title_wrap,
            text="VI → EN Prompt Studio",
            bg=BG_ROOT,
            fg=FG_TEXT,
            font=(self.font_family, 15, "bold"),
            anchor="w",
        ).pack(anchor="w")
        tk.Label(
            title_wrap,
            text="Cửa sổ độc lập chạy trực tiếp trên máy tính • Gemini API",
            bg=BG_ROOT,
            fg=FG_MUTED,
            font=(self.font_family, 9),
            anchor="w",
        ).pack(anchor="w")

        self.api_toggle_btn = self._make_btn(
            header,
            text="Cấu hình API Key",
            command=self.toggle_settings,
            padx=12,
            pady=6,
            bold=True,
        )
        self.api_toggle_btn.pack(side="right", padx=(8, 0))

        # Collapsible Settings Card
        self.settings_card = tk.Frame(outer, bg=BG_CARD, highlightbackground=BORDER, highlightthickness=1)

        s_inner = tk.Frame(self.settings_card, bg=BG_CARD)
        s_inner.pack(fill="x", padx=14, pady=12)

        s_top = tk.Frame(s_inner, bg=BG_CARD)
        s_top.pack(fill="x", pady=(0, 8))
        tk.Label(
            s_top,
            text="Cấu hình Gemini API (lưu cục bộ tại ~/.vi_en_prompt_studio/config.json)",
            bg=BG_CARD,
            fg=FG_TEXT,
            font=(self.font_family, 10, "bold"),
        ).pack(side="left")

        get_key_btn = tk.Label(
            s_top,
            text="Lấy API Key tại Google AI Studio ↗",
            bg=BG_CARD,
            fg="#818cf8",
            font=(self.font_family, 9, "underline"),
            cursor="hand2",
        )
        get_key_btn.pack(side="right")
        get_key_btn.bind("<Button-1>", lambda e: webbrowser.open("https://aistudio.google.com/apikey"))

        s_grid = tk.Frame(s_inner, bg=BG_CARD)
        s_grid.pack(fill="x")
        s_grid.grid_columnconfigure(0, weight=5)
        s_grid.grid_columnconfigure(1, weight=3)
        s_grid.grid_columnconfigure(2, weight=0)

        tk.Label(s_grid, text="Gemini API Key", bg=BG_CARD, fg=FG_MUTED, font=(self.font_family, 8)).grid(
            row=0, column=0, sticky="w", pady=(0, 3)
        )
        tk.Label(s_grid, text="Model Gemini", bg=BG_CARD, fg=FG_MUTED, font=(self.font_family, 8)).grid(
            row=0, column=1, sticky="w", padx=(10, 0), pady=(0, 3)
        )

        key_frame = tk.Frame(s_grid, bg=BG_CARD)
        key_frame.grid(row=1, column=0, sticky="ew")
        self.api_key_var = tk.StringVar(value=self.cfg.get("api_key", ""))
        self.api_key_entry = tk.Entry(
            key_frame,
            textvariable=self.api_key_var,
            show="*",
            bg=BG_INPUT,
            fg=FG_TEXT,
            insertbackground=FG_TEXT,
            relief="flat",
            highlightthickness=1,
            highlightbackground=BORDER,
            highlightcolor=ACCENT,
            font=(self.font_family, 10),
        )
        self.api_key_entry.pack(side="left", fill="x", expand=True, ipady=6, padx=(0, 4))

        self.eye_btn = self._make_btn(key_frame, text="Hiện", command=self.toggle_key_visibility, padx=10, pady=5)
        self.eye_btn.pack(side="right")

        self.model_labels = [label for _, label in DEFAULT_MODELS]
        self.model_map_label_to_id = {label: mid for mid, label in DEFAULT_MODELS}
        self.model_map_id_to_label = {mid: label for mid, label in DEFAULT_MODELS}

        saved_model = self.cfg.get("model", "gemini-3.5-flash-lite")
        initial_label = self.model_map_id_to_label.get(saved_model, self.model_labels[0])
        self.model_var = tk.StringVar(value=initial_label)
        self.model_combo = ttk.Combobox(
            s_grid,
            textvariable=self.model_var,
            values=self.model_labels,
            state="readonly",
            font=(self.font_family, 9),
        )
        self.model_combo.grid(row=1, column=1, sticky="ew", padx=(10, 10), ipady=4)
        self.model_combo.bind("<<ComboboxSelected>>", self._on_model_change)

        self.save_cfg_btn = self._make_btn(
            s_grid,
            text="Lưu cấu hình",
            command=self.save_settings,
            bg=ACCENT,
            hover=ACCENT_HOVER,
            fg="#ffffff",
            padx=16,
            pady=6,
            bold=True,
        )
        self.save_cfg_btn.grid(row=1, column=2, sticky="e")

        self.custom_model_wrap = tk.Frame(s_inner, bg=BG_CARD)
        tk.Label(
            self.custom_model_wrap,
            text="Mã model tùy chỉnh:",
            bg=BG_CARD,
            fg=FG_MUTED,
            font=(self.font_family, 8),
        ).pack(side="left", padx=(0, 8))
        self.custom_model_var = tk.StringVar(value=self.cfg.get("custom_model", ""))
        self.custom_model_entry = tk.Entry(
            self.custom_model_wrap,
            textvariable=self.custom_model_var,
            bg=BG_INPUT,
            fg=FG_TEXT,
            insertbackground=FG_TEXT,
            relief="flat",
            highlightthickness=1,
            highlightbackground=BORDER,
            highlightcolor=ACCENT,
            font=(self.font_family, 9),
            width=36,
        )
        self.custom_model_entry.pack(side="left", ipady=4)

        # Mode Selector Bar
        mode_bar = tk.Frame(outer, bg=BG_ROOT)
        mode_bar.pack(fill="x", pady=(8, 8))
        tk.Label(mode_bar, text="Chế độ:", bg=BG_ROOT, fg=FG_MUTED, font=(self.font_family, 9)).pack(
            side="left", padx=(0, 8)
        )
        self.mode_buttons = {}
        for mode_id, mode_label in MODE_INFO:
            btn = self._make_btn(
                mode_bar,
                text=mode_label,
                command=lambda m=mode_id: self.set_mode(m),
                padx=12,
                pady=4,
            )
            btn.pack(side="left", padx=(0, 6))
            self.mode_buttons[mode_id] = btn

        # Main Editor Grid (VI & EN)
        editor = tk.Frame(outer, bg=BG_ROOT)
        editor.pack(fill="both", expand=True)
        editor.grid_columnconfigure(0, weight=1, uniform="col")
        editor.grid_columnconfigure(1, weight=1, uniform="col")
        editor.grid_rowconfigure(0, weight=1)

        # Left Card: Vietnamese Input
        vi_card = tk.Frame(editor, bg=BG_CARD, highlightbackground=BORDER, highlightthickness=1)
        vi_card.grid(row=0, column=0, sticky="nsew", padx=(0, 6))

        vi_hdr = tk.Frame(vi_card, bg=BG_CARD)
        vi_hdr.pack(fill="x", padx=12, pady=(10, 6))
        tk.Label(
            vi_hdr, text="VI", bg="#7f1d1d", fg="#fca5a5", font=(self.font_family, 8, "bold"), padx=6, pady=2
        ).pack(side="left")
        tk.Label(
            vi_hdr, text="Prompt tiếng Việt", bg=BG_CARD, fg=FG_TEXT, font=(self.font_family, 10, "bold")
        ).pack(side="left", padx=(8, 0))
        self._make_btn(vi_hdr, text="Xóa", command=self.clear_vi, padx=10, pady=3).pack(side="right", padx=(4, 0))
        self._make_btn(vi_hdr, text="Dán", command=self.paste_vi, padx=10, pady=3).pack(side="right")

        vi_text_wrap = tk.Frame(vi_card, bg=BG_CARD)
        vi_text_wrap.pack(fill="both", expand=True, padx=12)
        self.vi_text = tk.Text(
            vi_text_wrap,
            wrap="word",
            bg=BG_INPUT,
            fg=FG_TEXT,
            insertbackground=FG_TEXT,
            relief="flat",
            highlightthickness=1,
            highlightbackground=BORDER,
            highlightcolor=ACCENT,
            font=(self.font_family, 10),
            padx=10,
            pady=10,
            height=10,
        )
        vi_scroll = tk.Scrollbar(vi_text_wrap, command=self.vi_text.yview)
        self.vi_text.configure(yscrollcommand=vi_scroll.set)
        self.vi_text.pack(side="left", fill="both", expand=True)
        vi_scroll.pack(side="right", fill="y")
        self.vi_text.bind("<KeyRelease>", lambda e: self.update_stats())

        vi_ftr = tk.Frame(vi_card, bg=BG_CARD)
        vi_ftr.pack(fill="x", padx=12, pady=10)
        self.vi_stats = tk.Label(vi_ftr, text="0 ký tự • 0 từ", bg=BG_CARD, fg=FG_MUTED, font=(self.font_family, 8))
        self.vi_stats.pack(side="left")

        shortcut_label = "Cmd+Enter" if sys.platform == "darwin" else "Ctrl+Enter"
        self.translate_btn = self._make_btn(
            vi_ftr,
            text=f"Chuyển sang tiếng Anh ({shortcut_label})",
            command=self.start_translation,
            bg=ACCENT,
            hover=ACCENT_HOVER,
            fg="#ffffff",
            padx=14,
            pady=7,
            bold=True,
        )
        self.translate_btn.pack(side="right")

        # Right Card: English Output
        en_card = tk.Frame(editor, bg=BG_CARD, highlightbackground=BORDER, highlightthickness=1)
        en_card.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

        en_hdr = tk.Frame(en_card, bg=BG_CARD)
        en_hdr.pack(fill="x", padx=12, pady=(10, 6))
        tk.Label(
            en_hdr, text="EN", bg="#064e3b", fg="#6ee7b7", font=(self.font_family, 8, "bold"), padx=6, pady=2
        ).pack(side="left")
        tk.Label(
            en_hdr, text="Prompt tiếng Anh", bg=BG_CARD, fg=FG_TEXT, font=(self.font_family, 10, "bold")
        ).pack(side="left", padx=(8, 0))
        self.last_model_lbl = tk.Label(en_hdr, text="", bg=BG_CARD, fg=FG_MUTED, font=(self.font_family, 8))
        self.last_model_lbl.pack(side="left", padx=(10, 0))
        self.retranslate_btn = self._make_btn(en_hdr, text="Tạo lại", command=self.start_translation, padx=10, pady=3)
        self.retranslate_btn.pack(side="right")

        en_text_wrap = tk.Frame(en_card, bg=BG_CARD)
        en_text_wrap.pack(fill="both", expand=True, padx=12)
        self.en_text = tk.Text(
            en_text_wrap,
            wrap="word",
            bg=BG_INPUT,
            fg=FG_TEXT,
            insertbackground=FG_TEXT,
            relief="flat",
            highlightthickness=1,
            highlightbackground=BORDER,
            highlightcolor=SUCCESS,
            font=(self.font_family, 10),
            padx=10,
            pady=10,
            height=10,
        )
        en_scroll = tk.Scrollbar(en_text_wrap, command=self.en_text.yview)
        self.en_text.configure(yscrollcommand=en_scroll.set)
        self.en_text.pack(side="left", fill="both", expand=True)
        en_scroll.pack(side="right", fill="y")
        self.en_text.bind("<KeyRelease>", lambda e: self.update_stats())

        en_ftr = tk.Frame(en_card, bg=BG_CARD)
        en_ftr.pack(fill="x", padx=12, pady=10)
        self.en_stats = tk.Label(en_ftr, text="0 ký tự • 0 từ", bg=BG_CARD, fg=FG_MUTED, font=(self.font_family, 8))
        self.en_stats.pack(side="left")

        self.copy_en_btn = self._make_btn(
            en_ftr,
            text="Copy Prompt Tiếng Anh",
            command=self.copy_english,
            bg=SUCCESS,
            hover=SUCCESS_HOVER,
            fg="#ffffff",
            padx=16,
            pady=7,
            bold=True,
        )
        self.copy_en_btn.pack(side="right")

        # Popular AI Buttons Card
        ai_card = tk.Frame(outer, bg=BG_CARD, highlightbackground=BORDER, highlightthickness=1)
        ai_card.pack(fill="x", pady=(10, 8))

        ai_hdr = tk.Frame(ai_card, bg=BG_CARD)
        ai_hdr.pack(fill="x", padx=12, pady=(8, 6))
        tk.Label(
            ai_hdr,
            text="Chuyển Prompt qua các AI phổ biến",
            bg=BG_CARD,
            fg=FG_TEXT,
            font=(self.font_family, 10, "bold"),
        ).pack(side="left")
        tk.Label(
            ai_hdr,
            text="Tự động copy prompt tiếng Anh vào clipboard khi bấm",
            bg=BG_CARD,
            fg=FG_MUTED,
            font=(self.font_family, 8),
        ).pack(side="right")

        ai_grid = tk.Frame(ai_card, bg=BG_CARD)
        ai_grid.pack(fill="x", padx=12, pady=(0, 10))
        for col in range(4):
            ai_grid.grid_columnconfigure(col, weight=1, uniform="ai")

        for idx, (name, badge, color, url_fn) in enumerate(AI_TARGETS):
            r, c = divmod(idx, 4)
            btn = tk.Button(
                ai_grid,
                text=f"●  {name}  ({badge})",
                command=lambda n=name, b=badge, f=url_fn: self.send_to_ai(n, b, f),
                bg=BG_BTN,
                fg=FG_TEXT,
                activebackground=BG_BTN_HOVER,
                activeforeground="#ffffff",
                relief="flat",
                bd=0,
                padx=8,
                pady=8,
                cursor="hand2",
                anchor="w",
                font=(self.font_family, 9, "bold"),
                highlightthickness=1,
                highlightbackground=BORDER,
                highlightcolor=color,
            )
            btn.grid(row=r, column=c, sticky="ew", padx=4, pady=3)

        # Recent History Card
        hist_card = tk.Frame(outer, bg=BG_CARD, highlightbackground=BORDER, highlightthickness=1)
        hist_card.pack(fill="x", pady=(0, 6))

        hist_hdr = tk.Frame(hist_card, bg=BG_CARD)
        hist_hdr.pack(fill="x", padx=12, pady=(8, 4))
        self.hist_title_lbl = tk.Label(
            hist_hdr,
            text="Lịch sử chuyển đổi gần đây (0)",
            bg=BG_CARD,
            fg=FG_TEXT,
            font=(self.font_family, 9, "bold"),
        )
        self.hist_title_lbl.pack(side="left")
        self._make_btn(hist_hdr, text="Xóa lịch sử", command=self.clear_history, padx=8, pady=2).pack(
            side="right", padx=(4, 0)
        )
        self._make_btn(hist_hdr, text="Copy EN", command=self.copy_selected_history, padx=8, pady=2).pack(
            side="right", padx=(4, 0)
        )
        self._make_btn(hist_hdr, text="Mở lại", command=self.load_selected_history, padx=8, pady=2).pack(side="right")

        tree_wrap = tk.Frame(hist_card, bg=BG_CARD)
        tree_wrap.pack(fill="x", padx=12, pady=(0, 8))
        self.history_tree = ttk.Treeview(
            tree_wrap,
            columns=("time", "mode", "vi", "en"),
            show="headings",
            height=4,
            style="History.Treeview",
        )
        self.history_tree.heading("time", text="Giờ")
        self.history_tree.heading("mode", text="Chế độ")
        self.history_tree.heading("vi", text="Tiếng Việt")
        self.history_tree.heading("en", text="Tiếng Anh")
        self.history_tree.column("time", width=65, anchor="center", stretch=False)
        self.history_tree.column("mode", width=110, anchor="center", stretch=False)
        self.history_tree.column("vi", width=360, anchor="w")
        self.history_tree.column("en", width=380, anchor="w")
        self.history_tree.pack(side="left", fill="x", expand=True)
        self.history_tree.bind("<Double-1>", lambda e: self.load_selected_history())

        h_scroll = tk.Scrollbar(tree_wrap, command=self.history_tree.yview)
        self.history_tree.configure(yscrollcommand=h_scroll.set)
        h_scroll.pack(side="right", fill="y")

        # Status Bar
        self.status_var = tk.StringVar(value="Sẵn sàng.")
        self.status_lbl = tk.Label(
            outer,
            textvariable=self.status_var,
            bg=BG_ROOT,
            fg=FG_MUTED,
            font=(self.font_family, 9),
            anchor="w",
        )
        self.status_lbl.pack(fill="x", pady=(2, 0))

    def _apply_initial_state(self):
        if self.settings_visible:
            self.settings_card.pack(fill="x", pady=(0, 6), after=self.settings_card.master.winfo_children()[0])
        self._on_model_change()
        self.set_mode(self.current_mode, save=False)
        self._refresh_api_indicator()
        self.refresh_history_view()
        self.update_stats()

    def _bind_shortcuts(self):
        self.vi_text.bind("<Control-Return>", lambda e: (self.start_translation(), "break")[1])
        self.vi_text.bind("<Command-Return>", lambda e: (self.start_translation(), "break")[1])

    def set_status(self, message: str, color: str = FG_MUTED):
        self.status_var.set(message)
        self.status_lbl.configure(fg=color)

    def _refresh_api_indicator(self):
        has_key = bool(self.api_key_var.get().strip())
        self.api_toggle_btn.configure(
            text="API Key ●" if has_key else "Nhập API Key ●",
            fg=SUCCESS if has_key else WARN,
        )

    def toggle_settings(self):
        if self.settings_visible:
            self.settings_card.pack_forget()
            self.settings_visible = False
        else:
            header_widget = self.settings_card.master.winfo_children()[0]
            self.settings_card.pack(fill="x", pady=(0, 6), after=header_widget)
            self.settings_visible = True

    def toggle_key_visibility(self):
        self.show_key = not self.show_key
        self.api_key_entry.configure(show="" if self.show_key else "*")
        self.eye_btn.configure(text="Ẩn" if self.show_key else "Hiện")

    def _on_model_change(self, event=None):
        model_id = self.model_map_label_to_id.get(self.model_var.get(), "gemini-3.5-flash-lite")
        if model_id == "custom":
            self.custom_model_wrap.pack(fill="x", pady=(8, 0))
        else:
            self.custom_model_wrap.pack_forget()

    def get_active_model(self) -> str:
        model_id = self.model_map_label_to_id.get(self.model_var.get(), "gemini-3.5-flash-lite")
        if model_id == "custom":
            return self.custom_model_var.get().strip() or "gemini-3.5-flash-lite"
        return model_id

    def save_settings(self):
        self.cfg["api_key"] = self.api_key_var.get().strip()
        self.cfg["model"] = self.model_map_label_to_id.get(self.model_var.get(), "gemini-3.5-flash-lite")
        self.cfg["custom_model"] = self.custom_model_var.get().strip()
        self.cfg["mode"] = self.current_mode
        ok = save_config(self.cfg)
        self._refresh_api_indicator()
        if ok:
            if self.cfg["api_key"] and self.settings_visible:
                self.toggle_settings()
            self.set_status("Đã lưu cấu hình Gemini API thành công.", SUCCESS)
        else:
            self.set_status("Không thể ghi file cấu hình cục bộ.", DANGER)

    def set_mode(self, mode_id: str, save: bool = True):
        self.current_mode = mode_id
        for mid, btn in self.mode_buttons.items():
            if mid == mode_id:
                btn.configure(bg=ACCENT, fg="#ffffff", activebackground=ACCENT_HOVER)
            else:
                btn.configure(bg=BG_BTN, fg=FG_TEXT, activebackground=BG_BTN_HOVER)
        if save:
            self.cfg["mode"] = mode_id
            save_config(self.cfg)

    def update_stats(self):
        vi = self.vi_text.get("1.0", "end-1c")
        en = self.en_text.get("1.0", "end-1c")
        self.vi_stats.configure(text=f"{len(vi)} ký tự • {count_words(vi)} từ")
        self.en_stats.configure(text=f"{len(en)} ký tự • {count_words(en)} từ")

    def paste_vi(self):
        try:
            text = self.clipboard_get()
            if text:
                self.vi_text.delete("1.0", "end")
                self.vi_text.insert("1.0", text)
                self.update_stats()
                self.set_status("Đã dán văn bản từ clipboard.", FG_MUTED)
        except tk.TclError:
            self.set_status("Clipboard đang trống hoặc không chứa văn bản.", WARN)

    def clear_vi(self):
        self.vi_text.delete("1.0", "end")
        self.update_stats()
        self.vi_text.focus_set()

    def copy_to_clipboard(self, text: str) -> bool:
        try:
            self.clipboard_clear()
            self.clipboard_append(text)
            self.update()
            return True
        except tk.TclError:
            return False

    def copy_english(self):
        en = self.en_text.get("1.0", "end-1c").strip()
        if not en:
            self.set_status("Chưa có prompt tiếng Anh để copy.", WARN)
            return
        if self.copy_to_clipboard(en):
            self.copy_en_btn.configure(text="Đã copy!")
            self.set_status("Đã copy prompt tiếng Anh vào clipboard!", SUCCESS)
            self.after(1500, lambda: self.copy_en_btn.configure(text="Copy Prompt Tiếng Anh"))
        else:
            self.set_status("Không thể copy tự động vào clipboard.", DANGER)

    def send_to_ai(self, name: str, badge: str, url_fn):
        en = self.en_text.get("1.0", "end-1c").strip()
        if not en:
            self.set_status("Chưa có prompt tiếng Anh để chuyển. Hãy dịch hoặc nhập trước.", WARN)
            return
        copied = self.copy_to_clipboard(en)
        url = url_fn(en)
        webbrowser.open(url)
        if badge == "Tự điền":
            self.set_status(
                f"Đã mở {name}{' và copy dự phòng vào clipboard' if copied else ''}!",
                SUCCESS,
            )
        else:
            self.set_status(f"Đã copy & mở {name} — bấm Ctrl+V (hoặc Cmd+V) để dán!", SUCCESS)

    def start_translation(self):
        if self.is_translating:
            return
        vi = self.vi_text.get("1.0", "end-1c").strip()
        if not vi:
            self.set_status("Vui lòng nhập prompt tiếng Việt trước.", WARN)
            self.vi_text.focus_set()
            return

        api_key = self.api_key_var.get().strip()
        if not api_key:
            if not self.settings_visible:
                self.toggle_settings()
            self.api_key_entry.focus_set()
            self.set_status("Chưa có Gemini API Key. Hãy nhập API Key và bấm Lưu cấu hình.", WARN)
            return

        model = self.get_active_model()
        system_instruction = MODE_INSTRUCTIONS.get(self.current_mode, MODE_INSTRUCTIONS["accurate"])

        self.is_translating = True
        self.translate_btn.configure(state="disabled", text="Đang chuyển đổi...")
        self.retranslate_btn.configure(state="disabled")
        self.set_status(f"Đang gọi Gemini API ({model})...", "#818cf8")

        def worker():
            try:
                english = call_gemini_api(api_key, model, system_instruction, vi)
                self.after(0, lambda: self._on_translation_success(vi, english, model, self.current_mode))
            except Exception as exc:
                msg = str(exc)
                self.after(0, lambda: self._on_translation_error(model, msg))

        threading.Thread(target=worker, daemon=True).start()

    def _on_translation_success(self, vi: str, en: str, model: str, mode: str):
        self.is_translating = False
        shortcut_label = "Cmd+Enter" if sys.platform == "darwin" else "Ctrl+Enter"
        self.translate_btn.configure(state="normal", text=f"Chuyển sang tiếng Anh ({shortcut_label})")
        self.retranslate_btn.configure(state="normal")

        self.en_text.delete("1.0", "end")
        self.en_text.insert("1.0", en)
        self.last_model_lbl.configure(text=f"({model})")
        self.update_stats()

        self._add_history(vi, en, model, mode)
        self.set_status("Chuyển sang tiếng Anh thành công!", SUCCESS)

    def _on_translation_error(self, model: str, err_msg: str):
        self.is_translating = False
        shortcut_label = "Cmd+Enter" if sys.platform == "darwin" else "Ctrl+Enter"
        self.translate_btn.configure(state="normal", text=f"Chuyển sang tiếng Anh ({shortcut_label})")
        self.retranslate_btn.configure(state="normal")
        self.set_status(f"Lỗi Gemini API ({model}): {err_msg}", DANGER)

    def _add_history(self, vi: str, en: str, model: str, mode: str):
        history = self.cfg.get("history", [])
        if not isinstance(history, list):
            history = []
        entry = {
            "time": datetime.now().strftime("%H:%M"),
            "mode": mode,
            "model": model,
            "vi": vi,
            "en": en,
        }
        history = [entry] + [h for h in history if h.get("vi") != vi or h.get("en") != en]
        self.cfg["history"] = history[:15]
        save_config(self.cfg)
        self.refresh_history_view()

    def refresh_history_view(self):
        for row_id in self.history_tree.get_children():
            self.history_tree.delete(row_id)
        history = self.cfg.get("history", [])
        mode_map = dict(MODE_INFO)
        for idx, item in enumerate(history):
            vi_short = item.get("vi", "").replace("\n", " ")
            en_short = item.get("en", "").replace("\n", " ")
            self.history_tree.insert(
                "",
                "end",
                iid=str(idx),
                values=(
                    item.get("time", ""),
                    mode_map.get(item.get("mode", ""), item.get("mode", "")),
                    vi_short,
                    en_short,
                ),
            )
        self.hist_title_lbl.configure(text=f"Lịch sử chuyển đổi gần đây ({len(history)})")

    def _get_selected_history_item(self):
        sel = self.history_tree.selection()
        if not sel:
            return None
        try:
            idx = int(sel[0])
            return self.cfg.get("history", [])[idx]
        except Exception:
            return None

    def load_selected_history(self):
        item = self._get_selected_history_item()
        if not item:
            self.set_status("Hãy chọn một dòng trong lịch sử để mở lại.", WARN)
            return
        self.vi_text.delete("1.0", "end")
        self.vi_text.insert("1.0", item.get("vi", ""))
        self.en_text.delete("1.0", "end")
        self.en_text.insert("1.0", item.get("en", ""))
        self.last_model_lbl.configure(text=f"({item.get('model', '')})")
        self.update_stats()
        self.set_status("Đã tải lại prompt từ lịch sử.", FG_MUTED)

    def copy_selected_history(self):
        item = self._get_selected_history_item()
        if not item:
            self.set_status("Hãy chọn một dòng trong lịch sử để copy.", WARN)
            return
        if self.copy_to_clipboard(item.get("en", "")):
            self.set_status("Đã copy prompt tiếng Anh từ lịch sử!", SUCCESS)

    def clear_history(self):
        self.cfg["history"] = []
        save_config(self.cfg)
        self.refresh_history_view()
        self.set_status("Đã xóa toàn bộ lịch sử.", FG_MUTED)


if __name__ == "__main__":
    app = PromptStudioApp()
    app.mainloop()