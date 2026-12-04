#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GOLauncher — Source Studio
==========================
Create / edit / scrape JSON sources for GOLauncher.

  pip install requests beautifulsoup4 lxml
  python GOLauncherSourceStudio.py
"""

from __future__ import annotations

import json
import os
import re
import sys
import threading
import time
import tkinter as tk
from datetime import datetime, timezone
from html.parser import HTMLParser
from tkinter import filedialog, messagebox, ttk
from typing import Any, Dict, List, Optional, Set, Tuple
from urllib.parse import urljoin, urlparse, parse_qs, urlencode, urlunparse
from urllib.request import Request, urlopen

# ---------------------------------------------------------------------------
# i18n
# ---------------------------------------------------------------------------

LANG = "fr"  # default

STRINGS: Dict[str, Dict[str, str]] = {
    "fr": {
        "app_title": "GOLauncher — Source Studio",
        "source_name": "Nom de la source :",
        "btn_load": "Charger JSON…",
        "btn_save": "Sauvegarder JSON…",
        "tab_edit": "  Édition manuelle  ",
        "tab_scrape": "  Scraper WordPress  ",
        "label_title": "Titre *",
        "label_uris": "Liens (uris) *",
        "uris_hint": "magnet: ou http(s):// — plusieurs séparés par virgule",
        "label_size": "Taille",
        "label_date": "Date",
        "btn_now": "Maintenant",
        "label_project": "projectUrl",
        "label_thumb": "thumbnailUrl",
        "btn_add": "Ajouter la fiche",
        "btn_update": "Mettre à jour",
        "btn_clear_form": "Vider le formulaire",
        "table_title": "Fiches de la source (downloads)",
        "col_title": "Titre",
        "col_uris": "Liens",
        "col_size": "Taille",
        "col_date": "Date",
        "btn_edit": "Modifier",
        "btn_delete": "Supprimer",
        "btn_up": "Monter",
        "btn_down": "Descendre",
        "btn_clear_all": "Tout vider",
        "scrape_help": "Scraper optimisé WordPress : article .entry-title (liste) → article h1.entry-title + .entry-content (détail, magnets & hosters).",
        "label_list_url": "URL page liste *",
        "label_pages": "Nb pages max",
        "label_max_prod": "Max produits (0=∞)",
        "label_delay": "Délai (s)",
        "chk_append": "Ajouter aux fiches existantes (sinon remplacer)",
        "btn_scrape": "▶  Lancer le scrape",
        "btn_stop": "■  Arrêter",
        "ready": "Prêt — 0 fiche(s)",
        "status_n": "{n} fiche(s)",
        "lang": "Langue",
        "val_title": "Le titre est obligatoire.",
        "val_uris": "Au moins un lien est obligatoire.",
        "val_uri_fmt": "Chaque lien doit commencer par magnet: / http:// / https://",
        "val_list_url": "Indique une URL de page liste (http/https).",
        "info_select": "Sélectionne une ligne.",
        "confirm_del": "Supprimer « {title} » ?",
        "confirm_clear": "Supprimer les {n} fiches ?",
        "confirm_empty_save": "Aucune fiche dans la source. Sauvegarder quand même un JSON vide ?",
        "err_read": "Impossible de lire le fichier :\n{e}",
        "err_format": 'Attendu : { "name": "...", "downloads": [ ... ] }',
        "err_write": "Écriture impossible :\n{e}",
        "ok_saved": "Enregistré :\n{path}",
        "info_scrape_running": "Un scrape est déjà en cours.",
        "dlg_confirm": "Confirmer",
        "dlg_info": "Info",
        "dlg_warn": "Validation",
        "dlg_err": "Erreur",
        "dlg_ok": "OK",
        "engine": "Moteur : {engine}  |  Mode WordPress (entry-title / entry-content)",
        "loaded": "Chargé : {name} — {n} fiche(s)",
        "saved": "Sauvegardé : {name} — {n} fiche(s)",
        "added": "Ajouté : {title}",
        "updated": "Mis à jour : {title}",
    },
    "en": {
        "app_title": "GOLauncher — Source Studio",
        "source_name": "Source name:",
        "btn_load": "Load JSON…",
        "btn_save": "Save JSON…",
        "tab_edit": "  Manual edit  ",
        "tab_scrape": "  WordPress scraper  ",
        "label_title": "Title *",
        "label_uris": "Links (uris) *",
        "uris_hint": "magnet: or http(s):// — multiple links separated by commas",
        "label_size": "Size",
        "label_date": "Date",
        "btn_now": "Now",
        "label_project": "projectUrl",
        "label_thumb": "thumbnailUrl",
        "btn_add": "Add entry",
        "btn_update": "Update",
        "btn_clear_form": "Clear form",
        "table_title": "Source entries (downloads)",
        "col_title": "Title",
        "col_uris": "Links",
        "col_size": "Size",
        "col_date": "Date",
        "btn_edit": "Edit",
        "btn_delete": "Delete",
        "btn_up": "Move up",
        "btn_down": "Move down",
        "btn_clear_all": "Clear all",
        "scrape_help": "WordPress scraper: article .entry-title (list) → article h1.entry-title + .entry-content (detail, magnets & hosters).",
        "label_list_url": "List page URL *",
        "label_pages": "Max pages",
        "label_max_prod": "Max products (0=∞)",
        "label_delay": "Delay (s)",
        "chk_append": "Append to existing entries (otherwise replace)",
        "btn_scrape": "▶  Start scrape",
        "btn_stop": "■  Stop",
        "ready": "Ready — 0 entr(y/ies)",
        "status_n": "{n} entr(y/ies)",
        "lang": "Language",
        "val_title": "Title is required.",
        "val_uris": "At least one link is required.",
        "val_uri_fmt": "Each link must start with magnet: / http:// / https://",
        "val_list_url": "Enter a list page URL (http/https).",
        "info_select": "Select a row.",
        "confirm_del": "Delete “{title}”?",
        "confirm_clear": "Delete all {n} entries?",
        "confirm_empty_save": "No entries in the source. Save an empty JSON anyway?",
        "err_read": "Cannot read file:\n{e}",
        "err_format": 'Expected: { "name": "...", "downloads": [ ... ] }',
        "err_write": "Cannot write file:\n{e}",
        "ok_saved": "Saved:\n{path}",
        "info_scrape_running": "A scrape is already running.",
        "dlg_confirm": "Confirm",
        "dlg_info": "Info",
        "dlg_warn": "Validation",
        "dlg_err": "Error",
        "dlg_ok": "OK",
        "engine": "Engine: {engine}  |  WordPress mode (entry-title / entry-content)",
        "loaded": "Loaded: {name} — {n} entr(y/ies)",
        "saved": "Saved: {name} — {n} entr(y/ies)",
        "added": "Added: {title}",
        "updated": "Updated: {title}",
    },
}


def t(key: str, **kwargs: Any) -> str:
    s = STRINGS.get(LANG, STRINGS["en"]).get(key) or STRINGS["en"].get(key, key)
    if kwargs:
        try:
            return s.format(**kwargs)
        except Exception:
            return s
    return s


# ---------------------------------------------------------------------------
# HTTP / parsing
# ---------------------------------------------------------------------------

HAS_BS4 = False
HAS_REQUESTS = False
try:
    import requests as _requests
    HAS_REQUESTS = True
except Exception:
    _requests = None  # type: ignore

try:
    from bs4 import BeautifulSoup as _BeautifulSoup
    HAS_BS4 = True
except Exception:
    _BeautifulSoup = None  # type: ignore


USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)

HOSTERS_OK = (
    "datanodes.to", "fuckingfast.co", "1fichier.com", "pixeldrain.com",
    "gofile.io", "mediafire.com", "mega.nz", "qiwi.gg", "workupload.com",
    "krakenfiles.com", "rapidgator.net", "katfile.com", "rosefile.net",
)
FILE_EXTS = (".torrent", ".zip", ".rar", ".7z", ".iso", ".gz", ".bz2", ".exe")
HOSTERS_BLOCK = (
    "internetdownloadmanager.com", "jdownloader.org", "discord.com", "discord.gg",
    "twitter.com", "x.com", "facebook.com", "instagram.com", "youtube.com",
    "youtu.be", "t.me", "telegram", "wordpress.org", "w.org",
)


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def is_valid_uri(uri: str) -> bool:
    u = uri.strip().lower()
    return u.startswith(("magnet:", "http://", "https://"))


def split_uris(raw: str) -> List[str]:
    return [p.strip() for p in re.split(r"[,;\n]+", raw) if p.strip()]


def format_size(value: str, unit: str) -> str:
    value = value.strip().replace(",", ".")
    if not value:
        return ""
    try:
        float(value)
    except ValueError:
        return value
    return f"{value} {unit}"


def http_get(url: str, timeout: int = 25) -> str:
    if HAS_REQUESTS and _requests is not None:
        r = _requests.get(
            url, timeout=timeout,
            headers={"User-Agent": USER_AGENT, "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8"},
        )
        r.raise_for_status()
        r.encoding = r.apparent_encoding or "utf-8"
        return r.text
    req = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
        charset = resp.headers.get_content_charset() or "utf-8"
        return raw.decode(charset, errors="replace")


def make_soup(html: str):
    if HAS_BS4 and _BeautifulSoup is not None:
        try:
            return _BeautifulSoup(html, "lxml")
        except Exception:
            return _BeautifulSoup(html, "html.parser")
    return None


class _LinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: List[Tuple[str, str]] = []
        self._capture = False
        self._href = ""
        self._text: List[str] = []
        self.entry_title = ""
        self._in_entry_title = False
        self._title_buf: List[str] = []
        self.og_image = ""
        self.entry_content_text = ""
        self._in_entry_content = 0
        self._content_buf: List[str] = []
        self._in_article = 0
        self.article_title_links: List[str] = []

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        ad = {k: (v or "") for k, v in attrs}
        classes = ad.get("class", "")
        if tag == "article":
            self._in_article += 1
        if tag in ("h1", "h2") and "entry-title" in classes and self._in_article > 0:
            self._in_entry_title = True
            self._title_buf = []
        if tag == "div" and "entry-content" in classes:
            self._in_entry_content += 1
        if tag == "a" and "href" in ad:
            self._capture = True
            self._href = ad["href"]
            self._text = []
            if self._in_article > 0 and ("entry-title" in classes or self._in_entry_title):
                if ad["href"]:
                    self.article_title_links.append(ad["href"])
        if tag == "meta":
            prop = (ad.get("property") or ad.get("name") or "").lower()
            if prop in ("og:image", "og:image:url") and ad.get("content"):
                self.og_image = ad["content"]

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self._capture:
            text = re.sub(r"\s+", " ", "".join(self._text)).strip()
            self.links.append((self._href, text))
            if self._in_entry_title and self._href:
                self.article_title_links.append(self._href)
            self._capture = False
            self._href = ""
        if tag in ("h1", "h2") and self._in_entry_title:
            self._in_entry_title = False
            if not self.entry_title:
                self.entry_title = re.sub(r"\s+", " ", "".join(self._title_buf)).strip()
        if tag == "div" and self._in_entry_content > 0:
            self._in_entry_content -= 1
            if self._in_entry_content == 0:
                self.entry_content_text = re.sub(r"\s+", " ", "".join(self._content_buf)).strip()
        if tag == "article" and self._in_article > 0:
            self._in_article -= 1

    def handle_data(self, data: str) -> None:
        if self._capture:
            self._text.append(data)
        if self._in_entry_title:
            self._title_buf.append(data)
        if self._in_entry_content > 0:
            self._content_buf.append(data)


def is_excluded_list_url(url: str) -> bool:
    parsed = urlparse(url)
    if parsed.fragment and any(x in parsed.fragment.lower() for x in ("comment", "respond")):
        return True
    path = (parsed.path or "").lower()
    blocked = (
        "/category/", "/tag/", "/page/", "/faq", "/donations", "/donate",
        "/login", "/register", "/cart", "/author/", "/feed", "/wp-",
    )
    return any(b in path for b in blocked)


def is_download_url(url: str) -> bool:
    if not url:
        return False
    u = url.strip()
    low = u.lower()
    if low.startswith("magnet:"):
        return True
    if low.startswith(("javascript:", "mailto:", "#", "data:")):
        return False
    if any(b in low for b in HOSTERS_BLOCK):
        return False
    path = urlparse(u).path.lower()
    if any(path.endswith(ext) for ext in FILE_EXTS):
        return True
    host = urlparse(u).netloc.lower()
    if any(h in host for h in HOSTERS_OK):
        return True
    return False


def is_probably_detail_url(url: str, base_url: str) -> bool:
    if not url or url.startswith(("magnet:", "javascript:", "mailto:", "#", "data:")):
        return False
    parsed = urlparse(url)
    base = urlparse(base_url)
    if parsed.netloc and base.netloc and parsed.netloc != base.netloc:
        return False
    if is_excluded_list_url(url):
        return False
    path = (parsed.path or "").rstrip("/").lower()
    if not path or path == "/":
        return False
    return len(path.split("/")[-1]) >= 3


def collect_detail_links_wp(html: str, page_url: str) -> List[str]:
    links: List[str] = []
    seen: Set[str] = set()
    soup = make_soup(html)
    if soup is not None:
        for sel in [
            "article h1.entry-title a",
            "article h2.entry-title a",
            "article .entry-title a",
            "article .entry-header .entry-title a",
        ]:
            for a in soup.select(sel):
                href = (a.get("href") or "").strip()
                if not href:
                    continue
                full = urljoin(page_url, href).split("#")[0]
                if not full or full in seen:
                    continue
                if is_excluded_list_url(full) or not is_probably_detail_url(full, page_url):
                    continue
                seen.add(full)
                links.append(full)
        return links
    p = _LinkParser()
    try:
        p.feed(html)
    except Exception:
        pass
    for href in p.article_title_links:
        full = urljoin(page_url, href).split("#")[0]
        if not full or full in seen:
            continue
        if is_excluded_list_url(full) or not is_probably_detail_url(full, page_url):
            continue
        seen.add(full)
        links.append(full)
    return links


def extract_file_size(text: str) -> str:
    if not text:
        return ""
    for pat in [
        r"(?:Repack\s*Size|Original\s*Size|File\s*Size|Size)\s*[:：]\s*([0-9]+(?:[.,][0-9]+)?\s*(?:GB|MB|TB))",
        r"([0-9]+(?:[.,][0-9]+)?\s*(?:GB|MB|TB))",
    ]:
        m = re.search(pat, text, re.I)
        if m:
            return re.sub(r"\s+", " ", m.group(1)).strip()
    return ""


def extract_product_wp(html: str, page_url: str) -> Optional[Dict[str, Any]]:
    title = ""
    uris: List[str] = []
    seen: Set[str] = set()
    thumb = ""
    content_text = ""
    soup = make_soup(html)

    if soup is not None:
        for sel in [
            "article h1.entry-title",
            "article .entry-header .entry-title",
            "h1.entry-title",
            ".entry-header .entry-title",
            "article .entry-title",
        ]:
            el = soup.select_one(sel)
            if el:
                title = re.sub(r"\s+", " ", el.get_text()).strip()
                if len(title) >= 2:
                    break
        if not title:
            ogt = soup.select_one("meta[property='og:title']")
            if ogt and ogt.get("content"):
                title = ogt["content"].strip()

        content = soup.select_one("article .entry-content, .entry-content, article .post-content")
        if content is None:
            content = soup.select_one("article")
        if content is not None:
            content_text = content.get_text(" ", strip=True)
            for a in content.find_all("a", href=True):
                href = (a.get("href") or "").strip()
                if not href:
                    continue
                full = urljoin(page_url, href)
                if full in seen:
                    continue
                if full.lower().startswith("magnet:"):
                    seen.add(full)
                    uris.append(full)
            for a in content.find_all("a", href=True):
                href = (a.get("href") or "").strip()
                if not href:
                    continue
                full = urljoin(page_url, href)
                if full in seen or full.lower().startswith("magnet:"):
                    continue
                if is_download_url(full):
                    seen.add(full)
                    uris.append(full)

        og = soup.select_one("meta[property='og:image']")
        if og and og.get("content"):
            thumb = urljoin(page_url, og["content"])
        else:
            img = soup.select_one("article .entry-content img, article img.wp-post-image, article img")
            if img:
                src = img.get("src") or img.get("data-src") or ""
                if src and not src.startswith("data:"):
                    thumb = urljoin(page_url, src)
    else:
        p = _LinkParser()
        try:
            p.feed(html)
        except Exception:
            pass
        title = p.entry_title or ""
        content_text = p.entry_content_text
        for href, _ in p.links:
            full = urljoin(page_url, href)
            if full not in seen and is_download_url(full):
                seen.add(full)
                uris.append(full)
        uris = [u for u in uris if u.lower().startswith("magnet:")] + [
            u for u in uris if not u.lower().startswith("magnet:")
        ]
        if p.og_image:
            thumb = urljoin(page_url, p.og_image)

    title = re.sub(r"\s+", " ", title).strip() or "Sans titre"
    if not uris:
        return None
    entry: Dict[str, Any] = {
        "title": title,
        "uris": uris,
        "uploadDate": now_iso(),
        "fileSize": extract_file_size(content_text),
        "projectUrl": page_url.split("#")[0],
    }
    if thumb:
        entry["thumbnailUrl"] = thumb
    return entry


def get_next_page(html: str, current_url: str) -> Optional[str]:
    soup = make_soup(html)
    if soup is not None:
        el = soup.select_one("a[rel='next'], a.next, .pagination a.next, .nav-links a.next")
        if el and el.get("href"):
            return urljoin(current_url, el["href"])
        for a in soup.find_all("a", href=True):
            txt = re.sub(r"\s+", " ", a.get_text()).strip().lower()
            if any(w in txt for w in ["suivant", "next", "»", "older", "plus anciennes", "précédentes"]):
                if "prev" in txt and "next" not in txt and "older" not in txt:
                    continue
                return urljoin(current_url, a["href"])
    parsed = urlparse(current_url)
    qs = parse_qs(parsed.query)
    if "page" in qs:
        try:
            n = int(qs["page"][0]) + 1
            qs["page"] = [str(n)]
            return urlunparse(parsed._replace(query=urlencode(qs, doseq=True)))
        except Exception:
            pass
    m = re.search(r"/page/(\d+)/?", parsed.path)
    if m:
        n = int(m.group(1)) + 1
        new_path = re.sub(r"/page/\d+/?", f"/page/{n}/", parsed.path)
        return urlunparse(parsed._replace(path=new_path))
    if not re.search(r"/page/\d+", parsed.path):
        return urlunparse(parsed._replace(path=parsed.path.rstrip("/") + "/page/2/", query=""))
    return None


# ---------------------------------------------------------------------------
# GUI
# ---------------------------------------------------------------------------

class SourceStudio(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.geometry("1020x740")
        self.minsize(880, 580)

        self.downloads: List[Dict[str, Any]] = []
        self.edit_index: Optional[int] = None
        self.current_path: Optional[str] = None
        self._scrape_stop = threading.Event()
        self._scrape_thread: Optional[threading.Thread] = None

        # widgets that need re-translate
        self._i18n_widgets: Dict[str, Any] = {}

        self._build_ui()
        self._apply_language()
        self._refresh_table()
        self._update_scraper_status()

    def _build_ui(self) -> None:
        pad = {"padx": 8, "pady": 4}

        # Top bar
        top = ttk.Frame(self)
        top.pack(fill="x", **pad)

        self._i18n_widgets["lbl_source"] = ttk.Label(top, text="")
        self._i18n_widgets["lbl_source"].pack(side="left")
        self.name_var = tk.StringVar(value="Ma Source")
        ttk.Entry(top, textvariable=self.name_var, width=26).pack(side="left", padx=(4, 10))

        self._i18n_widgets["btn_load"] = ttk.Button(top, text="", command=self.load_json)
        self._i18n_widgets["btn_load"].pack(side="left", padx=2)
        self._i18n_widgets["btn_save"] = ttk.Button(top, text="", command=self.save_json)
        self._i18n_widgets["btn_save"].pack(side="left", padx=2)

        # Language selector
        ttk.Separator(top, orient="vertical").pack(side="left", fill="y", padx=10)
        self._i18n_widgets["lbl_lang"] = ttk.Label(top, text="")
        self._i18n_widgets["lbl_lang"].pack(side="left")
        self.lang_var = tk.StringVar(value="Français")
        lang_cb = ttk.Combobox(
            top, textvariable=self.lang_var, values=["Français", "English"],
            width=10, state="readonly",
        )
        lang_cb.pack(side="left", padx=4)
        lang_cb.bind("<<ComboboxSelected>>", self._on_lang_change)

        # Notebook
        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, **pad)
        self.tab_edit = ttk.Frame(self.nb)
        self.tab_scrape = ttk.Frame(self.nb)
        self.nb.add(self.tab_edit, text="edit")
        self.nb.add(self.tab_scrape, text="scrape")
        self._build_edit_tab()
        self._build_scrape_tab()

        # Table
        self.table_box = ttk.LabelFrame(self, text="")
        self.table_box.pack(fill="both", expand=True, **pad)
        self._i18n_widgets["table_box"] = self.table_box

        cols = ("title", "uris", "fileSize", "uploadDate")
        self.tree = ttk.Treeview(self.table_box, columns=cols, show="headings", selectmode="browse", height=12)
        for c in cols:
            self.tree.heading(c, text=c)
        self.tree.column("title", width=280)
        self.tree.column("uris", width=380)
        self.tree.column("fileSize", width=90, anchor="center")
        self.tree.column("uploadDate", width=170, anchor="center")

        sy = ttk.Scrollbar(self.table_box, orient="vertical", command=self.tree.yview)
        sx = ttk.Scrollbar(self.table_box, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        sy.grid(row=0, column=1, sticky="ns")
        sx.grid(row=1, column=0, sticky="ew")
        self.table_box.rowconfigure(0, weight=1)
        self.table_box.columnconfigure(0, weight=1)

        tbtns = ttk.Frame(self.table_box)
        tbtns.grid(row=2, column=0, columnspan=2, sticky="ew", pady=4)
        self._i18n_widgets["btn_edit"] = ttk.Button(tbtns, text="", command=self.load_selection_into_form)
        self._i18n_widgets["btn_edit"].pack(side="left", padx=2)
        self._i18n_widgets["btn_delete"] = ttk.Button(tbtns, text="", command=self.delete_selection)
        self._i18n_widgets["btn_delete"].pack(side="left", padx=2)
        self._i18n_widgets["btn_up"] = ttk.Button(tbtns, text="", command=lambda: self.move_selection(-1))
        self._i18n_widgets["btn_up"].pack(side="left", padx=2)
        self._i18n_widgets["btn_down"] = ttk.Button(tbtns, text="", command=lambda: self.move_selection(1))
        self._i18n_widgets["btn_down"].pack(side="left", padx=2)
        self._i18n_widgets["btn_clear_all"] = ttk.Button(tbtns, text="", command=self.clear_all)
        self._i18n_widgets["btn_clear_all"].pack(side="right", padx=2)

        self.status = tk.StringVar(value="")
        ttk.Label(self, textvariable=self.status, anchor="w").pack(fill="x", padx=8, pady=(0, 6))

    def _build_edit_tab(self) -> None:
        form = self.tab_edit
        pad = {"padx": 8, "pady": 4}

        r1 = ttk.Frame(form)
        r1.pack(fill="x", **pad)
        self._i18n_widgets["lbl_title"] = ttk.Label(r1, text="", width=14)
        self._i18n_widgets["lbl_title"].pack(side="left")
        self.title_var = tk.StringVar()
        ttk.Entry(r1, textvariable=self.title_var).pack(side="left", fill="x", expand=True)

        r2 = ttk.Frame(form)
        r2.pack(fill="x", **pad)
        self._i18n_widgets["lbl_uris"] = ttk.Label(r2, text="", width=14)
        self._i18n_widgets["lbl_uris"].pack(side="left")
        self.uris_var = tk.StringVar()
        ttk.Entry(r2, textvariable=self.uris_var).pack(side="left", fill="x", expand=True)

        r2b = ttk.Frame(form)
        r2b.pack(fill="x", padx=8)
        self._i18n_widgets["uris_hint"] = ttk.Label(r2b, text="", foreground="#666")
        self._i18n_widgets["uris_hint"].pack(side="left", padx=(100, 0))

        r3 = ttk.Frame(form)
        r3.pack(fill="x", **pad)
        self._i18n_widgets["lbl_size"] = ttk.Label(r3, text="", width=14)
        self._i18n_widgets["lbl_size"].pack(side="left")
        self.size_var = tk.StringVar()
        ttk.Entry(r3, textvariable=self.size_var, width=10).pack(side="left")
        self.unit_var = tk.StringVar(value="GB")
        ttk.Combobox(r3, textvariable=self.unit_var, values=["MB", "GB", "TB"], width=5, state="readonly").pack(
            side="left", padx=(4, 16)
        )
        self._i18n_widgets["lbl_date"] = ttk.Label(r3, text="")
        self._i18n_widgets["lbl_date"].pack(side="left")
        self.date_var = tk.StringVar(value=now_iso())
        ttk.Entry(r3, textvariable=self.date_var, width=26).pack(side="left", padx=4)
        self._i18n_widgets["btn_now"] = ttk.Button(r3, text="", command=lambda: self.date_var.set(now_iso()), width=10)
        self._i18n_widgets["btn_now"].pack(side="left")

        r4 = ttk.Frame(form)
        r4.pack(fill="x", **pad)
        self._i18n_widgets["lbl_project"] = ttk.Label(r4, text="", width=14)
        self._i18n_widgets["lbl_project"].pack(side="left")
        self.project_var = tk.StringVar()
        ttk.Entry(r4, textvariable=self.project_var).pack(side="left", fill="x", expand=True)

        r5 = ttk.Frame(form)
        r5.pack(fill="x", **pad)
        self._i18n_widgets["lbl_thumb"] = ttk.Label(r5, text="", width=14)
        self._i18n_widgets["lbl_thumb"].pack(side="left")
        self.thumb_var = tk.StringVar()
        ttk.Entry(r5, textvariable=self.thumb_var).pack(side="left", fill="x", expand=True)

        btns = ttk.Frame(form)
        btns.pack(fill="x", **pad)
        self.btn_add = ttk.Button(btns, text="", command=self.add_entry)
        self.btn_add.pack(side="left", padx=2)
        self._i18n_widgets["btn_add"] = self.btn_add
        self.btn_update = ttk.Button(btns, text="", command=self.update_entry, state="disabled")
        self.btn_update.pack(side="left", padx=2)
        self._i18n_widgets["btn_update"] = self.btn_update
        self._i18n_widgets["btn_clear_form"] = ttk.Button(btns, text="", command=self.clear_form)
        self._i18n_widgets["btn_clear_form"].pack(side="left", padx=2)

    def _build_scrape_tab(self) -> None:
        f = self.tab_scrape
        pad = {"padx": 8, "pady": 4}

        self._i18n_widgets["scrape_help"] = ttk.Label(f, text="", wraplength=920)
        self._i18n_widgets["scrape_help"].pack(fill="x", **pad)

        r1 = ttk.Frame(f)
        r1.pack(fill="x", **pad)
        self._i18n_widgets["lbl_list_url"] = ttk.Label(r1, text="", width=16)
        self._i18n_widgets["lbl_list_url"].pack(side="left")
        self.scrape_url = tk.StringVar()
        ttk.Entry(r1, textvariable=self.scrape_url).pack(side="left", fill="x", expand=True)

        r2 = ttk.Frame(f)
        r2.pack(fill="x", **pad)
        self._i18n_widgets["lbl_pages"] = ttk.Label(r2, text="", width=16)
        self._i18n_widgets["lbl_pages"].pack(side="left")
        self.scrape_pages = tk.StringVar(value="5")
        ttk.Entry(r2, textvariable=self.scrape_pages, width=8).pack(side="left")
        self._i18n_widgets["lbl_max_prod"] = ttk.Label(r2, text="")
        self._i18n_widgets["lbl_max_prod"].pack(side="left")
        self.scrape_max = tk.StringVar(value="0")
        ttk.Entry(r2, textvariable=self.scrape_max, width=8).pack(side="left", padx=4)
        self._i18n_widgets["lbl_delay"] = ttk.Label(r2, text="")
        self._i18n_widgets["lbl_delay"].pack(side="left")
        self.scrape_delay = tk.StringVar(value="1.0")
        ttk.Entry(r2, textvariable=self.scrape_delay, width=6).pack(side="left", padx=4)

        r3 = ttk.Frame(f)
        r3.pack(fill="x", **pad)
        self.scrape_append = tk.BooleanVar(value=True)
        self._i18n_widgets["chk_append"] = ttk.Checkbutton(r3, text="", variable=self.scrape_append)
        self._i18n_widgets["chk_append"].pack(side="left")

        r4 = ttk.Frame(f)
        r4.pack(fill="x", **pad)
        self.btn_scrape = ttk.Button(r4, text="", command=self.start_scrape)
        self.btn_scrape.pack(side="left", padx=2)
        self._i18n_widgets["btn_scrape"] = self.btn_scrape
        self.btn_stop = ttk.Button(r4, text="", command=self.stop_scrape, state="disabled")
        self.btn_stop.pack(side="left", padx=2)
        self._i18n_widgets["btn_stop"] = self.btn_stop

        self.scrape_status = tk.StringVar(value="")
        ttk.Label(f, textvariable=self.scrape_status, foreground="#333").pack(fill="x", **pad)

        self.scrape_log = tk.Text(f, height=10, wrap="word", state="disabled", font=("Consolas", 9))
        self.scrape_log.pack(fill="both", expand=True, **pad)

    def _on_lang_change(self, _event=None) -> None:
        global LANG
        LANG = "en" if self.lang_var.get().startswith("Eng") else "fr"
        self._apply_language()

    def _apply_language(self) -> None:
        self.title(t("app_title"))
        self._i18n_widgets["lbl_source"].configure(text=t("source_name"))
        self._i18n_widgets["btn_load"].configure(text=t("btn_load"))
        self._i18n_widgets["btn_save"].configure(text=t("btn_save"))
        self._i18n_widgets["lbl_lang"].configure(text=t("lang"))

        # Notebook tabs
        self.nb.tab(0, text=t("tab_edit"))
        self.nb.tab(1, text=t("tab_scrape"))

        self._i18n_widgets["lbl_title"].configure(text=t("label_title"))
        self._i18n_widgets["lbl_uris"].configure(text=t("label_uris"))
        self._i18n_widgets["uris_hint"].configure(text=t("uris_hint"))
        self._i18n_widgets["lbl_size"].configure(text=t("label_size"))
        self._i18n_widgets["lbl_date"].configure(text=t("label_date"))
        self._i18n_widgets["btn_now"].configure(text=t("btn_now"))
        self._i18n_widgets["lbl_project"].configure(text=t("label_project"))
        self._i18n_widgets["lbl_thumb"].configure(text=t("label_thumb"))
        self._i18n_widgets["btn_add"].configure(text=t("btn_add"))
        self._i18n_widgets["btn_update"].configure(text=t("btn_update"))
        self._i18n_widgets["btn_clear_form"].configure(text=t("btn_clear_form"))

        self._i18n_widgets["scrape_help"].configure(text=t("scrape_help"))
        self._i18n_widgets["lbl_list_url"].configure(text=t("label_list_url"))
        self._i18n_widgets["lbl_pages"].configure(text=t("label_pages"))
        self._i18n_widgets["lbl_max_prod"].configure(text="    " + t("label_max_prod"))
        self._i18n_widgets["lbl_delay"].configure(text="    " + t("label_delay"))
        self._i18n_widgets["chk_append"].configure(text=t("chk_append"))
        self._i18n_widgets["btn_scrape"].configure(text=t("btn_scrape"))
        self._i18n_widgets["btn_stop"].configure(text=t("btn_stop"))

        self.table_box.configure(text=t("table_title"))
        self.tree.heading("title", text=t("col_title"))
        self.tree.heading("uris", text=t("col_uris"))
        self.tree.heading("fileSize", text=t("col_size"))
        self.tree.heading("uploadDate", text=t("col_date"))
        self._i18n_widgets["btn_edit"].configure(text=t("btn_edit"))
        self._i18n_widgets["btn_delete"].configure(text=t("btn_delete"))
        self._i18n_widgets["btn_up"].configure(text=t("btn_up"))
        self._i18n_widgets["btn_down"].configure(text=t("btn_down"))
        self._i18n_widgets["btn_clear_all"].configure(text=t("btn_clear_all"))

        self._set_status(t("status_n", n=len(self.downloads)))
        self._update_scraper_status()

    def _update_scraper_status(self) -> None:
        engine = []
        engine.append("requests" if HAS_REQUESTS else "urllib")
        engine.append("beautifulsoup4" if HAS_BS4 else "html.parser")
        self.scrape_status.set(t("engine", engine=" + ".join(engine)))

    # ----- form -----
    def clear_form(self) -> None:
        self.edit_index = None
        self.title_var.set("")
        self.uris_var.set("")
        self.size_var.set("")
        self.unit_var.set("GB")
        self.date_var.set(now_iso())
        self.project_var.set("")
        self.thumb_var.set("")
        self.btn_add.configure(state="normal")
        self.btn_update.configure(state="disabled")
        self.tree.selection_remove(self.tree.selection())

    def _read_form(self) -> Optional[Dict[str, Any]]:
        title = self.title_var.get().strip()
        uris_raw = self.uris_var.get().strip()
        if not title:
            messagebox.showwarning(t("dlg_warn"), t("val_title"))
            return None
        if not uris_raw:
            messagebox.showwarning(t("dlg_warn"), t("val_uris"))
            return None
        uris = split_uris(uris_raw)
        bad = [u for u in uris if not is_valid_uri(u)]
        if bad:
            messagebox.showwarning(t("dlg_warn"), t("val_uri_fmt") + "\n" + "\n".join(bad[:5]))
            return None
        entry: Dict[str, Any] = {
            "title": title,
            "uris": uris,
            "uploadDate": self.date_var.get().strip() or now_iso(),
            "fileSize": format_size(self.size_var.get(), self.unit_var.get()),
        }
        if self.project_var.get().strip():
            entry["projectUrl"] = self.project_var.get().strip()
        if self.thumb_var.get().strip():
            entry["thumbnailUrl"] = self.thumb_var.get().strip()
        return entry

    def add_entry(self) -> None:
        e = self._read_form()
        if not e:
            return
        self.downloads.append(e)
        self._refresh_table()
        self.clear_form()
        self._set_status(t("added", title=e["title"]))

    def update_entry(self) -> None:
        if self.edit_index is None:
            return
        e = self._read_form()
        if not e:
            return
        self.downloads[self.edit_index] = e
        self._refresh_table()
        self.clear_form()
        self._set_status(t("updated", title=e["title"]))

    # ----- table -----
    def _refresh_table(self) -> None:
        self.tree.delete(*self.tree.get_children())
        for i, d in enumerate(self.downloads):
            uris = d.get("uris") or []
            preview = ", ".join(uris)
            if len(preview) > 90:
                preview = preview[:87] + "…"
            self.tree.insert(
                "", "end", iid=str(i),
                values=(d.get("title", ""), preview, d.get("fileSize", ""), d.get("uploadDate", "")),
            )
        self._set_status(t("status_n", n=len(self.downloads)))

    def _append_row_live(self, entry: Dict[str, Any]) -> None:
        self.downloads.append(entry)
        i = len(self.downloads) - 1
        uris = entry.get("uris") or []
        preview = ", ".join(uris)
        if len(preview) > 90:
            preview = preview[:87] + "…"
        self.tree.insert(
            "", "end", iid=str(i),
            values=(entry.get("title", ""), preview, entry.get("fileSize", ""), entry.get("uploadDate", "")),
        )
        self.tree.see(str(i))
        self._set_status(t("status_n", n=len(self.downloads)))

    def load_selection_into_form(self) -> None:
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo(t("dlg_info"), t("info_select"))
            return
        idx = int(sel[0])
        d = self.downloads[idx]
        self.edit_index = idx
        self.title_var.set(d.get("title", ""))
        self.uris_var.set(", ".join(d.get("uris") or []))
        size = d.get("fileSize", "") or ""
        m = re.match(r"^\s*([\d.,]+)\s*(MB|GB|TB)?\s*$", size, re.I)
        if m:
            self.size_var.set(m.group(1))
            if m.group(2):
                self.unit_var.set(m.group(2).upper())
        else:
            self.size_var.set(size)
        self.date_var.set(d.get("uploadDate", now_iso()))
        self.project_var.set(d.get("projectUrl", ""))
        self.thumb_var.set(d.get("thumbnailUrl", ""))
        self.btn_add.configure(state="disabled")
        self.btn_update.configure(state="normal")

    def delete_selection(self) -> None:
        sel = self.tree.selection()
        if not sel:
            return
        idx = int(sel[0])
        title = self.downloads[idx].get("title", "?")
        if not messagebox.askyesno(t("dlg_confirm"), t("confirm_del", title=title)):
            return
        del self.downloads[idx]
        self.clear_form()
        self._refresh_table()

    def move_selection(self, delta: int) -> None:
        sel = self.tree.selection()
        if not sel:
            return
        idx = int(sel[0])
        new = idx + delta
        if new < 0 or new >= len(self.downloads):
            return
        self.downloads[idx], self.downloads[new] = self.downloads[new], self.downloads[idx]
        self._refresh_table()
        self.tree.selection_set(str(new))

    def clear_all(self) -> None:
        if not self.downloads:
            return
        if messagebox.askyesno(t("dlg_confirm"), t("confirm_clear", n=len(self.downloads))):
            self.downloads.clear()
            self.clear_form()
            self._refresh_table()

    # ----- files -----
    def load_json(self) -> None:
        path = filedialog.askopenfilename(filetypes=[("JSON", "*.json"), ("*", "*.*")])
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:
            messagebox.showerror(t("dlg_err"), t("err_read", e=e))
            return
        if not isinstance(data, dict) or "downloads" not in data:
            messagebox.showerror(t("dlg_err"), t("err_format"))
            return
        self.name_var.set(data.get("name") or "Ma Source")
        cleaned: List[Dict[str, Any]] = []
        for item in data.get("downloads") or []:
            if not isinstance(item, dict):
                continue
            title = str(item.get("title") or "").strip()
            uris = item.get("uris") or []
            if isinstance(uris, str):
                uris = split_uris(uris)
            uris = [str(u).strip() for u in uris if str(u).strip()]
            if not title or not uris:
                continue
            e: Dict[str, Any] = {
                "title": title,
                "uris": uris,
                "uploadDate": str(item.get("uploadDate") or now_iso()),
                "fileSize": str(item.get("fileSize") or ""),
            }
            if item.get("projectUrl"):
                e["projectUrl"] = str(item["projectUrl"])
            if item.get("thumbnailUrl"):
                e["thumbnailUrl"] = str(item["thumbnailUrl"])
            cleaned.append(e)
        self.downloads = cleaned
        self.current_path = path
        self.clear_form()
        self._refresh_table()
        self._set_status(t("loaded", name=os.path.basename(path), n=len(cleaned)))

    def save_json(self) -> None:
        name = self.name_var.get().strip() or "Ma Source"
        if not self.downloads:
            if not messagebox.askyesno(t("dlg_confirm"), t("confirm_empty_save")):
                return
        payload = {"name": name, "downloads": self.downloads}
        initial = self.current_path or f"{re.sub(r'[^a-zA-Z0-9_-]+', '_', name)}.json"
        path = filedialog.asksaveasfilename(
            defaultextension=".json",
            initialfile=os.path.basename(initial),
            filetypes=[("JSON", "*.json")],
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False, indent=2)
                f.write("\n")
        except Exception as e:
            messagebox.showerror(t("dlg_err"), t("err_write", e=e))
            return
        self.current_path = path
        self._set_status(t("saved", name=os.path.basename(path), n=len(self.downloads)))
        messagebox.showinfo(t("dlg_ok"), t("ok_saved", path=path))

    # ----- scraper -----
    def _log(self, msg: str) -> None:
        def _do() -> None:
            self.scrape_log.configure(state="normal")
            self.scrape_log.insert("end", msg + "\n")
            self.scrape_log.see("end")
            self.scrape_log.configure(state="disabled")
        self.after(0, _do)

    def start_scrape(self) -> None:
        url = self.scrape_url.get().strip()
        if not url or not url.startswith("http"):
            messagebox.showwarning(t("dlg_warn"), t("val_list_url"))
            return
        try:
            pages = max(1, int(self.scrape_pages.get() or "5"))
        except ValueError:
            pages = 5
        try:
            max_prod = max(0, int(self.scrape_max.get() or "0"))
        except ValueError:
            max_prod = 0
        try:
            delay = max(0.2, float(self.scrape_delay.get() or "1.0"))
        except ValueError:
            delay = 1.0

        if self._scrape_thread and self._scrape_thread.is_alive():
            messagebox.showinfo(t("dlg_info"), t("info_scrape_running"))
            return

        self._scrape_stop.clear()
        self.btn_scrape.configure(state="disabled")
        self.btn_stop.configure(state="normal")
        self.scrape_log.configure(state="normal")
        self.scrape_log.delete("1.0", "end")
        self.scrape_log.configure(state="disabled")

        if not self.scrape_append.get():
            self.downloads.clear()
            self._refresh_table()

        self._scrape_thread = threading.Thread(
            target=self._scrape_worker, args=(url, pages, max_prod, delay), daemon=True,
        )
        self._scrape_thread.start()

    def stop_scrape(self) -> None:
        self._scrape_stop.set()
        self._log("… stop …")

    def _scrape_worker(self, start_url: str, max_pages: int, max_products: int, delay: float) -> None:
        try:
            self._log("=== PHASE 1 : list pages ===")
            detail_urls: List[str] = []
            seen: Set[str] = set()
            url: Optional[str] = start_url
            visited: Set[str] = set()
            page_i = 0

            while url and page_i < max_pages and not self._scrape_stop.is_set():
                if url in visited:
                    break
                visited.add(url)
                page_i += 1
                self._log(f"  [{page_i}/{max_pages}] {url}")
                try:
                    html = http_get(url)
                    found = collect_detail_links_wp(html, url)
                    new = 0
                    for link in found:
                        if link not in seen:
                            seen.add(link)
                            detail_urls.append(link)
                            new += 1
                    self._log(f"      +{new} (total {len(detail_urls)})")
                    nxt = get_next_page(html, url)
                    url = nxt if nxt and nxt not in visited else None
                except Exception as e:
                    self._log(f"      [Error] {e}")
                    break
                time.sleep(delay)

            if self._scrape_stop.is_set():
                self._log("Stopped (phase 1).")
                return
            if not detail_urls:
                self._log("No articles found.")
                return
            if max_products > 0:
                detail_urls = detail_urls[:max_products]

            self._log(f"\n=== PHASE 2 : detail ({len(detail_urls)}) ===")
            ok = skip = 0
            existing = {d.get("projectUrl") or d.get("title") for d in self.downloads}

            for i, du in enumerate(detail_urls, 1):
                if self._scrape_stop.is_set():
                    self._log("Stopped (phase 2).")
                    break
                self._log(f"  [{i}/{len(detail_urls)}] {du}")
                try:
                    html = http_get(du)
                    entry = extract_product_wp(html, du)
                    if entry:
                        key = entry.get("projectUrl") or entry.get("title")
                        if key in existing:
                            skip += 1
                            self._log("      · duplicate")
                        else:
                            existing.add(key)
                            ok += 1
                            size_info = f" [{entry['fileSize']}]" if entry.get("fileSize") else ""
                            self._log(f"      ✓ {entry['title'][:55]} ({len(entry['uris'])} links){size_info}")
                            self.after(0, lambda e=entry: self._append_row_live(e))
                    else:
                        skip += 1
                        self._log("      ✗ no download links")
                except Exception as e:
                    skip += 1
                    self._log(f"      [Error] {e}")
                time.sleep(delay)

            self._log(f"\n✅ +{ok} / skip {skip} / total {len(self.downloads)}")
        except Exception as e:
            self._log(f"[Fatal] {e}")
        finally:
            def _unlock() -> None:
                self.btn_scrape.configure(state="normal")
                self.btn_stop.configure(state="disabled")
            self.after(0, _unlock)

    def _set_status(self, msg: str) -> None:
        self.status.set(msg)


def main() -> None:
    if sys.platform == "win32":
        try:
            from ctypes import windll
            windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass
    app = SourceStudio()
    app.mainloop()


if __name__ == "__main__":
    main()
