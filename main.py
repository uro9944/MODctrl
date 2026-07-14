#!/usr/bin/env python3
"""
MODctrl - Minecraft MOD Manager
"""

import customtkinter as ctk
import json
import os

# アプリの基本設定
ctk.set_appearance_mode("dark")  # ダークモード
ctk.set_default_color_theme("blue")

# データファイルのパス
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
MODS_FILE = os.path.join(DATA_DIR, "mods.json")


def load_mods():
    """MODデータを読み込む"""
    if os.path.exists(MODS_FILE):
        with open(MODS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def save_mods(mods):
    """MODデータを保存する"""
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(MODS_FILE, "w", encoding="utf-8") as f:
        json.dump(mods, f, ensure_ascii=False, indent=2)


class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        # ウィンドウ設定
        self.title("MODctrl - Minecraft MOD Manager")
        self.geometry("900x600")

        # MODデータ
        self.mods = load_mods()

        # UIを作成
        self.create_ui()

    def create_ui(self):
        """UIを作成する"""
        # メインフレーム
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # ヘッダー部分
        header = ctk.CTkFrame(self)
        header.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        header.grid_columnconfigure(1, weight=1)

        title_label = ctk.CTkLabel(
            header, text="MODctrl", font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.grid(row=0, column=0, padx=10, pady=10)

        # ローダー選択
        self.loader_var = ctk.StringVar(value="Fabric")
        loader_menu = ctk.CTkOptionMenu(
            header,
            values=["Fabric", "Forge", "NeoForge"],
            variable=self.loader_var,
            command=self.on_loader_change,
        )
        loader_menu.grid(row=0, column=2, padx=10, pady=10)

        # MOD追加ボタン
        add_btn = ctk.CTkButton(header, text="+ MODを追加", command=self.add_mod)
        add_btn.grid(row=0, column=3, padx=10, pady=10)

        # MODリスト表示エリア（スクロール可能）
        self.mod_list_frame = ctk.CTkScrollableFrame(self)
        self.mod_list_frame.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
        self.mod_list_frame.grid_columnconfigure(0, weight=1)

        # MODリストを表示
        self.refresh_mod_list()

    def refresh_mod_list(self):
        """MODリストを更新する"""
        # 既存のウィジェットを削除
        for widget in self.mod_list_frame.winfo_children():
            widget.destroy()

        if not self.mods:
            # MODがない場合
            empty_label = ctk.CTkLabel(
                self.mod_list_frame,
                text="MODがありません。「+ MODを追加」ボタンで追加してください。",
                font=ctk.CTkFont(size=14),
            )
            empty_label.grid(row=0, column=0, pady=50)
            return

        # 現在のローダーでフィルタリング
        current_loader = self.loader_var.get()

        # MODを表示
        row = 0
        for i, mod in enumerate(self.mods):
            # ローダーが一致するMODのみ表示
            if mod.get("loader", "Fabric") != current_loader:
                continue

            mod_frame = self.create_mod_card(i, mod)
            mod_frame.grid(row=row, column=0, padx=5, pady=5, sticky="ew")
            row += 1

        if row == 0:
            empty_label = ctk.CTkLabel(
                self.mod_list_frame,
                text=f"{current_loader}用のMODがありません。",
                font=ctk.CTkFont(size=14),
            )
            empty_label.grid(row=0, column=0, pady=50)

    def create_mod_card(self, index, mod):
        """MODカードを作成する"""
        frame = ctk.CTkFrame(self.mod_list_frame)
        frame.grid_columnconfigure(1, weight=1)

        # インストール状態のインジケーター
        status_color = "#4CAF50" if mod.get("installed", False) else "#757575"
        status_label = ctk.CTkLabel(
            frame, text="●", text_color=status_color, font=ctk.CTkFont(size=20)
        )
        status_label.grid(row=0, column=0, rowspan=2, padx=10, pady=10)

        # MOD名
        name_label = ctk.CTkLabel(
            frame, text=mod.get("name", "不明"), font=ctk.CTkFont(size=16, weight="bold")
        )
        name_label.grid(row=0, column=1, padx=5, pady=(10, 0), sticky="w")

        # バージョン
        version_label = ctk.CTkLabel(
            frame,
            text=f"MC {mod.get('mc_version', '?')} | {mod.get('loader', 'Fabric')}",
            font=ctk.CTkFont(size=12),
            text_color="gray",
        )
        version_label.grid(row=1, column=1, padx=5, pady=(0, 10), sticky="w")

        # メモ（あれば）
        if mod.get("memo"):
            memo_label = ctk.CTkLabel(
                frame, text=mod.get("memo"), font=ctk.CTkFont(size=12), wraplength=400
            )
            memo_label.grid(row=0, column=2, rowspan=2, padx=10, pady=10, sticky="w")

        # 編集ボタン
        edit_btn = ctk.CTkButton(
            frame, text="編集", width=60, command=lambda i=index: self.edit_mod(i)
        )
        edit_btn.grid(row=0, column=3, rowspan=2, padx=5, pady=10)

        # 削除ボタン
        delete_btn = ctk.CTkButton(
            frame,
            text="削除",
            width=60,
            fg_color="#d32f2f",
            hover_color="#b71c1c",
            command=lambda i=index: self.delete_mod(i),
        )
        delete_btn.grid(row=0, column=4, rowspan=2, padx=10, pady=10)

        return frame

    def add_mod(self):
        """新しいMODを追加するダイアログを開く"""
        dialog = ModDialog(self, "MODを追加", self.loader_var.get())
        self.wait_window(dialog)

        if dialog.result:
            self.mods.append(dialog.result)
            save_mods(self.mods)
            self.refresh_mod_list()

    def edit_mod(self, index):
        """MODを編集するダイアログを開く"""
        dialog = ModDialog(self, "MODを編集", self.loader_var.get(), self.mods[index])
        self.wait_window(dialog)

        if dialog.result:
            self.mods[index] = dialog.result
            save_mods(self.mods)
            self.refresh_mod_list()

    def delete_mod(self, index):
        """MODを削除する"""
        confirm = ctk.CTkInputDialog(
            text="削除するには 'delete' と入力してください", title="削除確認"
        )
        if confirm.get_input() == "delete":
            del self.mods[index]
            save_mods(self.mods)
            self.refresh_mod_list()

    def on_loader_change(self, value):
        """ローダーが変更されたとき"""
        self.refresh_mod_list()


class ModDialog(ctk.CTkToplevel):
    """MOD追加/編集ダイアログ"""

    def __init__(self, parent, title, loader, mod_data=None):
        super().__init__(parent)

        self.title(title)
        self.geometry("400x400")
        self.transient(parent)
        self.grab_set()

        self.result = None
        self.mod_data = mod_data or {}

        # フォーム作成
        self.grid_columnconfigure(0, weight=1)

        # MOD名
        ctk.CTkLabel(self, text="MOD名").grid(row=0, column=0, padx=20, pady=(20, 5), sticky="w")
        self.name_entry = ctk.CTkEntry(self, width=300)
        self.name_entry.grid(row=1, column=0, padx=20, pady=5)
        self.name_entry.insert(0, self.mod_data.get("name", ""))

        # MCバージョン
        ctk.CTkLabel(self, text="Minecraftバージョン").grid(row=2, column=0, padx=20, pady=(15, 5), sticky="w")
        self.version_entry = ctk.CTkEntry(self, width=300)
        self.version_entry.grid(row=3, column=0, padx=20, pady=5)
        self.version_entry.insert(0, self.mod_data.get("mc_version", ""))

        # ローダー
        ctk.CTkLabel(self, text="ローダー").grid(row=4, column=0, padx=20, pady=(15, 5), sticky="w")
        self.loader_var = ctk.StringVar(value=self.mod_data.get("loader", loader))
        self.loader_menu = ctk.CTkOptionMenu(
            self, values=["Fabric", "Forge", "NeoForge"], variable=self.loader_var, width=300
        )
        self.loader_menu.grid(row=5, column=0, padx=20, pady=5)

        # インストール済み
        self.installed_var = ctk.BooleanVar(value=self.mod_data.get("installed", False))
        self.installed_check = ctk.CTkCheckBox(
            self, text="インストール済み", variable=self.installed_var
        )
        self.installed_check.grid(row=6, column=0, padx=20, pady=15)

        # メモ
        ctk.CTkLabel(self, text="メモ").grid(row=7, column=0, padx=20, pady=(15, 5), sticky="w")
        self.memo_entry = ctk.CTkTextbox(self, width=300, height=80)
        self.memo_entry.grid(row=8, column=0, padx=20, pady=5)
        self.memo_entry.insert("1.0", self.mod_data.get("memo", ""))

        # ボタン
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=9, column=0, pady=20)

        ctk.CTkButton(btn_frame, text="キャンセル", command=self.cancel).grid(row=0, column=0, padx=10)
        ctk.CTkButton(btn_frame, text="保存", command=self.save).grid(row=0, column=1, padx=10)

    def save(self):
        """保存してダイアログを閉じる"""
        name = self.name_entry.get().strip()
        if not name:
            return

        self.result = {
            "name": name,
            "mc_version": self.version_entry.get().strip(),
            "loader": self.loader_var.get(),
            "installed": self.installed_var.get(),
            "memo": self.memo_entry.get("1.0", "end-1c").strip(),
        }
        self.destroy()

    def cancel(self):
        """キャンセルしてダイアログを閉じる"""
        self.destroy()


if __name__ == "__main__":
    app = App()
    app.mainloop()
