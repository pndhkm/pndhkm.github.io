#!/usr/bin/env python3
"""Shared dual-theme nested-box animated SVG rendering engine."""
from html import escape

FONT = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"

BRAND_PATHS = {
    "kubernetes": (
        "M10.204 14.35l.007.01-.999 2.413a5.171 5.171 0 0 1-2.075-2.597l2.578-.437.004.005a.44.44 0 0 1 .484.606z"
        "m-.833-2.129a.44.44 0 0 0 .173-.756l.002-.011L7.585 9.7a5.143 5.143 0 0 0-.73 3.255l2.514-.725.002-.009z"
        "m1.145-1.98a.44.44 0 0 0 .699-.337l.01-.005.15-2.62a5.144 5.144 0 0 0-3.01 1.442l2.147 1.523.004-.002z"
        "m.76 2.75l.723.349.722-.347.18-.78-.5-.623h-.804l-.5.623.179.779z"
        "m1.5-3.095a.44.44 0 0 0 .7.336l.008.003 2.134-1.513a5.188 5.188 0 0 0-2.992-1.442l.148 2.615.002.001z"
        "m10.876 5.97l-5.773 7.181a1.6 1.6 0 0 1-1.248.594l-9.261.003a1.6 1.6 0 0 1-1.247-.596l-5.776-7.18"
        "a1.583 1.583 0 0 1-.307-1.34L2.1 5.573c.108-.47.425-.864.863-1.073L11.305.513a1.606 1.606 0 0 1 1.385 0"
        "l8.345 3.985c.438.209.755.604.863 1.073l2.062 8.955c.108.47-.005.963-.308 1.34z"
        "m-3.289-2.057c-.042-.01-.103-.026-.145-.034-.174-.033-.315-.025-.479-.038-.35-.037-.638-.067-.895-.148"
        "-.105-.04-.18-.165-.216-.216l-.201-.059a6.45 6.45 0 0 0-.105-2.332 6.465 6.465 0 0 0-.936-2.163"
        "c.052-.047.15-.133.177-.159.008-.09.001-.183.094-.282.197-.185.444-.338.743-.522.142-.084.273-.137.415-.242"
        ".032-.024.076-.062.11-.089.24-.191.295-.52.123-.736-.172-.216-.506-.236-.745-.045-.034.027-.08.062-.111.088"
        "-.134.116-.217.23-.33.35-.246.25-.45.458-.673.609-.097.056-.239.037-.303.033l-.19.135"
        "a6.545 6.545 0 0 0-4.146-2.003l-.012-.223c-.065-.062-.143-.115-.163-.25-.022-.268.015-.557.057-.905"
        ".023-.163.061-.298.068-.475.001-.04-.001-.099-.001-.142 0-.306-.224-.555-.5-.555-.275 0-.499.249-.499.555"
        "l.001.014c0 .041-.002.092 0 .128.006.177.044.312.067.475.042.348.078.637.056.906a.545.545 0 0 1-.162.258"
        "l-.012.211a6.424 6.424 0 0 0-4.166 2.003 8.373 8.373 0 0 1-.18-.128c-.09.012-.18.04-.297-.029"
        "-.223-.15-.427-.358-.673-.608-.113-.12-.195-.234-.329-.349-.03-.026-.077-.062-.111-.088"
        "a.594.594 0 0 0-.348-.132.481.481 0 0 0-.398.176c-.172.216-.117.546.123.737l.007.005.104.083"
        "c.142.105.272.159.414.242.299.185.546.338.743.522.076.082.09.226.1.288l.16.143a6.462 6.462 0 0 0-1.02 4.506"
        "l-.208.06c-.055.072-.133.184-.215.217-.257.081-.546.11-.895.147-.164.014-.305.006-.48.039"
        "-.037.007-.09.02-.133.03l-.004.002-.007.002c-.295.071-.484.342-.423.608.061.267.349.429.645.365l.007-.001"
        ".01-.003.129-.029c.17-.046.294-.113.448-.172.33-.118.604-.217.87-.256.112-.009.23.069.288.101l.217-.037"
        "a6.5 6.5 0 0 0 2.88 3.596l-.09.218c.033.084.069.199.044.282-.097.252-.263.517-.452.813"
        "-.091.136-.185.242-.268.399-.02.037-.045.095-.064.134-.128.275-.034.591.213.71.248.12.556-.007.69-.282"
        "v-.002c.02-.039.046-.09.062-.127.07-.162.094-.301.144-.458.132-.332.205-.68.387-.897.05-.06.13-.082.215-.105"
        "l.113-.205a6.453 6.453 0 0 0 4.609.012l.106.192c.086.028.18.042.256.155.136.232.229.507.342.84"
        ".05.156.074.295.145.457.016.037.043.09.062.129.133.276.442.402.69.282.247-.118.341-.435.213-.71"
        "-.02-.039-.045-.096-.065-.134-.083-.156-.177-.261-.268-.398-.19-.296-.346-.541-.443-.793"
        "-.04-.13.007-.21.038-.294-.018-.022-.059-.144-.083-.202a6.499 6.499 0 0 0 2.88-3.622"
        "c.064.01.176.03.213.038.075-.05.144-.114.28-.104.266.039.54.138.87.256.154.06.277.128.448.173"
        ".036.01.088.019.13.028l.009.003.007.001c.297.064.584-.098.645-.365.06-.266-.128-.537-.423-.608z"
        "M16.4 9.701l-1.95 1.746v.005a.44.44 0 0 0 .173.757l.003.01 2.526.728a5.199 5.199 0 0 0-.108-1.674"
        "A5.208 5.208 0 0 0 16.4 9.7zm-4.013 5.325a.437.437 0 0 0-.404-.232.44.44 0 0 0-.372.233h-.002l-1.268 2.292"
        "a5.164 5.164 0 0 0 3.326.003l-1.27-2.296h-.01zm1.888-1.293a.44.44 0 0 0-.27.036.44.44 0 0 0-.214.572"
        "l-.003.004 1.01 2.438a5.15 5.15 0 0 0 2.081-2.615l-2.6-.44-.004.005z"
    ),
    "gitlab": (
        "m23.6004 9.5927-.0337-.0862L20.3.9814a.851.851 0 0 0-.3362-.405.8748.8748 0 0 0-.9997.0539"
        ".8748.8748 0 0 0-.29.4399l-2.2055 6.748H7.5375l-2.2057-6.748a.8573.8573 0 0 0-.29-.4412"
        ".8748.8748 0 0 0-.9997-.0537.8585.8585 0 0 0-.3362.4049L.4332 9.5015l-.0325.0862"
        "a6.0657 6.0657 0 0 0 2.0119 7.0105l.0113.0087.03.0213 4.976 3.7264 2.462 1.8633 1.4995 1.1321"
        "a1.0085 1.0085 0 0 0 1.2197 0l1.4995-1.1321 2.4619-1.8633 5.006-3.7489.0125-.01"
        "a6.0682 6.0682 0 0 0 2.0094-7.003z"
    ),
    "harbor": (
        "m7.006 15.751 4.256 1.876.066.805-4.388-1.934.066-.747zm.304-3.435h-.605V11.21h.381V8.95h-.381v-.649"
        "l2.118-2.073v-.146c0-.11.09-.2.2-.2.11 0 .2.09.2.2v.146l2.12 2.073v.65h-.382v2.259h.381v1.106h-.514"
        "l.27 3.313L7.17 13.9l.14-1.583zm.39-1.106h.628v-.965c0-.383.313-.696.695-.696s.696.313.696.696v.965"
        "h.628V8.95H7.7v2.26zM6.89 17.05l-.066.747 4.618 2.035-.066-.805-4.486-1.977zm.23-2.6-.066.747"
        " 4.158 1.832-.065-.805-4.026-1.774zM24 12c0 6.617-5.383 12-12 12S0 18.617 0 12 5.383 0 12 0"
        "s12 5.383 12 12zm-2.43-.715a9.682 9.682 0 0 0-.223-1.523l-9.751.332 8.801-2.828-.019-.037"
        "A9.802 9.802 0 0 0 19.23 5.59l-7.786 4.03 5.712-5.941a9.675 9.675 0 0 0-5.14-1.474"
        "c-5.371 0-9.74 4.369-9.74 9.74 0 3.38 1.73 6.362 4.35 8.11l.151-1.704 4.715 2.078.102 1.246"
        "c.14.006.28.01.422.01 4.646 0 8.54-3.27 9.507-7.63l-10.08-3.497 10.128.727"
    ),
    "docker": (
        "M13.983 11.078h2.119a.186.186 0 00.186-.185V9.006a.186.186 0 00-.186-.186h-2.119a.185.185 0 00-.185.185v1.888"
        "c0 .102.083.185.185.185m-2.954-5.43h2.118a.186.186 0 00.186-.186V3.574a.186.186 0 00-.186-.185h-2.118"
        "a.185.185 0 00-.185.185v1.888c0 .102.082.185.185.185m0 2.716h2.118a.187.187 0 00.186-.186V6.29a.186.186 0 00-.186-.185"
        "h-2.118a.185.185 0 00-.185.185v1.887c0 .102.082.185.185.186m-2.93 0h2.12a.186.186 0 00.184-.186V6.29"
        "a.185.185 0 00-.185-.185H8.1a.185.185 0 00-.185.185v1.887c0 .102.083.185.185.186m-2.964 0h2.119"
        "a.186.186 0 00.185-.186V6.29a.185.185 0 00-.185-.185H5.136a.186.186 0 00-.186.185v1.887c0 .102.084.185.186.186"
        "m5.893 2.715h2.118a.186.186 0 00.186-.185V9.006a.186.186 0 00-.186-.186h-2.118a.185.185 0 00-.185.185v1.888"
        "c0 .102.082.185.185.185m-2.93 0h2.12a.185.185 0 00.184-.185V9.006a.185.185 0 00-.184-.186h-2.12"
        "a.185.185 0 00-.184.185v1.888c0 .102.083.185.185.185m-2.964 0h2.119a.185.185 0 00.185-.185V9.006"
        "a.185.185 0 00-.184-.186h-2.12a.186.186 0 00-.186.186v1.887c0 .102.084.185.186.185m-2.92 0h2.12"
        "a.185.185 0 00.184-.185V9.006a.185.185 0 00-.184-.186h-2.12a.185.185 0 00-.184.185v1.888c0 .102.082.185.185.185"
        "M23.763 9.89c-.065-.051-.672-.51-1.954-.51-.338.001-.676.03-1.01.087-.248-1.7-1.653-2.53-1.716-2.566"
        "l-.344-.199-.226.327c-.284.438-.49.922-.612 1.43-.23.97-.09 1.882.403 2.661-.595.332-1.55.413-1.744.42H.751"
        "a.751.751 0 00-.75.748 11.376 11.376 0 00.692 4.062c.545 1.428 1.355 2.48 2.41 3.124 1.18.723 3.1 1.137 5.275 1.137"
        ".983.003 1.963-.086 2.93-.266a12.248 12.248 0 003.823-1.389c.98-.567 1.86-1.288 2.61-2.136"
        " 1.252-1.418 1.998-2.997 2.553-4.4h.221c1.372 0 2.215-.549 2.68-1.009.309-.293.55-.65.707-1.046l.098-.288Z"
    ),
    "prometheus": (
        "M12 0C5.373 0 0 5.372 0 12c0 6.627 5.373 12 12 12s12-5.373 12-12c0-6.628-5.373-12-12-12z"
        "m0 22.46c-1.885 0-3.414-1.26-3.414-2.814h6.828c0 1.553-1.528 2.813-3.414 2.813z"
        "m5.64-3.745H6.36v-2.046h11.28v2.046zm-.04-3.098H6.391c-.037-.043-.075-.086-.111-.13"
        "-1.155-1.401-1.427-2.133-1.69-2.879-.005-.025 1.4.287 2.395.511 0 0 .513.119 1.262.255"
        "-.72-.843-1.147-1.915-1.147-3.01 0-2.406 1.845-4.508 1.18-6.207.648.053 1.34 1.367 1.387 3.422"
        ".689-.951.977-2.69.977-3.755 0-1.103.727-2.385 1.454-2.429-.648 1.069.168 1.984.894 4.256"
        ".272.854.237 2.29.447 3.201.07-1.892.395-4.652 1.595-5.605-.529 1.2.079 2.702.494 3.424"
        ".671 1.164 1.078 2.047 1.078 3.716a4.642 4.642 0 01-1.11 2.996c.792-.149 1.34-.283 1.34-.283"
        "l2.573-.502s-.374 1.538-1.81 3.019z"
    ),
}

STROKE_ICONS = {
    "key-round": '<path d="M2.586 17.414A2 2 0 0 0 2 18.828V21a1 1 0 0 0 1 1h3a1 1 0 0 0 1-1v-1a1 1 0 0 1 1-1h1a1 1 0 0 0 1-1v-1a1 1 0 0 1 1-1h.172a2 2 0 0 0 1.414-.586l.814-.814a6.5 6.5 0 1 0-4-4z"/><circle cx="16.5" cy="7.5" r=".5" fill="currentColor"/>',
    "shield-check": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>',
    "layers": '<path d="M12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83z"/><path d="M2 12a1 1 0 0 0 .58.91l8.6 3.91a2 2 0 0 0 1.65 0l8.58-3.9A1 1 0 0 0 22 12"/><path d="M2 17a1 1 0 0 0 .58.91l8.6 3.91a2 2 0 0 0 1.65 0l8.58-3.9A1 1 0 0 0 22 17"/>',
    "refresh-cw": '<path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/><path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16"/><path d="M8 16H3v5"/>',
    "database": '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14a9 3 0 0 0 18 0V5"/><path d="M3 12a9 3 0 0 0 18 0"/>',
    "archive": '<rect width="20" height="5" x="2" y="3" rx="1"/><path d="M4 8v11a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8"/><path d="M10 12h4"/>',
    "server": '<rect width="20" height="8" x="2" y="2" rx="2" ry="2"/><rect width="20" height="8" x="2" y="14" rx="2" ry="2"/><line x1="6" x2="6.01" y1="6" y2="6"/><line x1="6" x2="6.01" y1="18" y2="18"/>',
    "activity": '<path d="M22 12h-2.48a2 2 0 0 0-1.93 1.46l-2.35 8.36a.25.25 0 0 1-.48 0L9.24 2.18a.25.25 0 0 0-.48 0l-2.35 8.36A2 2 0 0 1 4.49 12H2"/>',
    "user": '<path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
    "git": '<circle cx="18" cy="18" r="3"/><circle cx="6" cy="6" r="3"/><path d="M13 6h3a2 2 0 0 1 2 2v7"/><path d="M6 9v12"/>',
    "git-merge": '<circle cx="18" cy="18" r="3"/><circle cx="6" cy="6" r="3"/><path d="M6 21V9a9 9 0 0 0 9 9"/>',
    "tag": '<path d="M12.586 2.586A2 2 0 0 0 11.172 2H4a2 2 0 0 0-2 2v7.172a2 2 0 0 0 .586 1.414l8.704 8.704a2.426 2.426 0 0 0 3.42 0l6.58-6.58a2.426 2.426 0 0 0 0-3.42z"/><circle cx="7.5" cy="7.5" r=".5" fill="currentColor"/>',
    "rocket": '<path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/><path d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0"/><path d="M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5"/>',
    "bell": '<path d="M10.268 21a2 2 0 0 0 3.464 0"/><path d="M3.262 15.326A1 1 0 0 0 4 17h16a1 1 0 0 0 .74-1.673C19.41 13.956 18 12.499 18 8A6 6 0 0 0 6 8c0 4.499-1.411 5.956-2.738 7.326"/>',
    "scroll": '<path d="M19 17V5a2 2 0 0 0-2-2H4"/><path d="M8 21h12a2 2 0 0 0 2-2v-1a1 1 0 0 0-1-1H11a1 1 0 0 0-1 1v1a2 2 0 1 1-4 0V5a2 2 0 1 0-4 0v2a1 1 0 0 0 1 1h3"/>',
    "radar": '<path d="M19.07 4.93A10 10 0 0 0 6.99 3.34"/><path d="M4 6h.01"/><path d="M2.29 9.62A10 10 0 1 0 21.31 8.35"/><path d="M16.24 7.76A6 6 0 1 0 8.23 16.67"/><path d="M12 18h.01"/><path d="M17.99 11.66A6 6 0 0 1 15.77 16.67"/><circle cx="12" cy="12" r="2"/><path d="m13.41 10.59 5.66-5.66"/>',
    "scan": '<path d="M3 7V5a2 2 0 0 1 2-2h2"/><path d="M17 3h2a2 2 0 0 1 2 2v2"/><path d="M21 17v2a2 2 0 0 1-2 2h-2"/><path d="M7 21H5a2 2 0 0 1-2-2v-2"/><circle cx="12" cy="12" r="3"/><path d="m16 16-1.9-1.9"/>',
}

THEMES = {
    "light": {
        "halo": "#ECEFF4",
        "panel_blue": "#F3F6FB",
        "panel_green": "#F4F9F6",
        "panel_amber": "#FBF7F0",
        "panel_purple": "#F6F4FB",
        "panel_rose": "#FBF3F5",
        "sub_bg": "#F8FAFC",
        "chip_bg": "#FFFFFF",
        "card_bg": "#FFFFFF",
        "text_pri": "#2E3440",
        "text_mut": "#4C566A",
        "edge_lbl": "#2E3440",
        "dot_ring": "#ECEFF4",
        "shadow_op": "0.08",
        "teal": "#007190",
        "purple": "#6D28D9",
        "green": "#2B8A3E",
        "amber": "#D97706",
        "blue": "#1D4ED8",
        "orange": "#C2410C",
        "rose": "#BE123C",
        "slate": "#4C566A",
        "gitlab_brand": "#FC6D26",
        "docker_brand": "#0284C7",
        "harbor_brand": "#2B8A3E",
        "k8s_brand": "#2563EB",
        "prom_brand": "#E6522C",
    },
    "dark": {
        "halo": "#000000",
        "panel_blue": "#0D121B",
        "panel_green": "#0C1411",
        "panel_amber": "#14110B",
        "panel_purple": "#110E18",
        "panel_rose": "#160D11",
        "sub_bg": "#1A1F26",
        "chip_bg": "#222831",
        "card_bg": "#141414",
        "text_pri": "#E5E5E5",
        "text_mut": "#B3B3B3",
        "edge_lbl": "#E5E5E5",
        "dot_ring": "#000000",
        "shadow_op": "0.45",
        "teal": "#4CD7D0",
        "purple": "#A78BFA",
        "green": "#40C057",
        "amber": "#F59F00",
        "blue": "#4DABF7",
        "orange": "#FF922B",
        "rose": "#FB7185",
        "slate": "#94A3B8",
        "gitlab_brand": "#FC6D26",
        "docker_brand": "#38BDF8",
        "harbor_brand": "#60B932",
        "k8s_brand": "#60A5FA",
        "prom_brand": "#F97316",
    },
}


class Canvas:
    def __init__(self, width, height, title, subtitle, header_icon, theme_name):
        self.w = width
        self.h = height
        self.title = title
        self.th = THEMES[theme_name]
        self.out = []
        self.edges = []
        self.brand = {
            "gitlab": self.th["gitlab_brand"],
            "docker": self.th["docker_brand"],
            "harbor": self.th["harbor_brand"],
            "kubernetes": self.th["k8s_brand"],
            "prometheus": self.th["prom_brand"],
        }
        self.icon(header_icon, 36, 18, 30, self.th["teal"])
        self.text(76, 40, title, size=22, weight="800", color=self.th["text_pri"])
        self.text(76, 62, subtitle, size=13, color=self.th["text_mut"])

    def icon(self, name, x, y, size, color=None):
        s = size / 24
        c = color or self.th["text_mut"]
        if name in BRAND_PATHS:
            self.out.append(
                f'<g transform="translate({x},{y}) scale({s})">'
                f'<path d="{BRAND_PATHS[name]}" fill="{self.brand[name]}"/></g>'
            )
        else:
            self.out.append(
                f'<g transform="translate({x},{y}) scale({s})" fill="none" stroke="{c}" stroke-width="2" '
                f'stroke-linecap="round" stroke-linejoin="round">{STROKE_ICONS[name]}</g>'
            )

    def text(self, x, y, s, size=13, weight="normal", color=None, anchor="start", italic=False, halo=False):
        c = color or self.th["text_pri"]
        extra = ' font-style="italic"' if italic else ""
        if halo:
            extra += f' stroke="{self.th["halo"]}" stroke-width="4" paint-order="stroke" stroke-linejoin="round"'
        self.out.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{c}" '
            f'text-anchor="{anchor}"{extra}>{escape(s)}</text>'
        )

    def panel(self, x, y, w, h, fill, stroke, ic, title, sub="", tx=0):
        self.out.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{fill}" stroke="{stroke}" '
            f'stroke-opacity="0.55" stroke-width="1.5" stroke-dasharray="8 6"/>'
        )
        self.icon(ic, x + tx + 18, y + 12, 22, stroke)
        self.text(x + tx + 48, y + 28, title, size=15.5, weight="800", color=stroke)
        if sub:
            self.text(x + w - 20, y + 28, sub, size=12, color=self.th["text_mut"], anchor="end", italic=True)

    def container(self, x, y, w, h, stroke, ic, title, sub=""):
        self.out.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="13" fill="{self.th["card_bg"]}" '
            f'stroke="{stroke}" stroke-width="1.5" filter="url(#sh)"/>'
        )
        self.icon(ic, x + 14, y + 12, 22, stroke)
        self.text(x + 44, y + 28, title, size=14, weight="700", color=stroke)
        if sub:
            self.text(x + 44, y + 44, sub, size=11, color=self.th["text_mut"], italic=True)

    def subbox(self, x, y, w, h, stroke, title, sub=None, ic=None, bg=None):
        fill = bg or self.th["sub_bg"]
        self.out.append(
            f'<g class="node"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" '
            f'stroke="{stroke}" stroke-opacity="0.55" stroke-width="1.15"/>'
        )
        if sub:
            if ic:
                self.icon(ic, x + 10, y + 10, 16, stroke)
                self.text(x + 31, y + 22, title, size=12, weight="700", color=stroke)
            else:
                self.text(x + w / 2, y + 20, title, size=12, weight="700", color=stroke, anchor="middle")
            self.text(x + (12 if ic else w / 2), y + 38, sub, size=10.8, color=self.th["text_mut"],
                      anchor=("start" if ic else "middle"))
        else:
            if ic:
                self.icon(ic, x + 10, y + (h - 16) / 2, 16, stroke)
                self.text(x + 31, y + h / 2 + 4.5, title, size=11.8, weight="600", color=self.th["text_pri"])
            else:
                self.text(x + w / 2, y + h / 2 + 4.5, title, size=11.5, weight="600",
                          color=self.th["text_pri"], anchor="middle")
        self.out.append("</g>")

    def boxgrid(self, x, y, w, h, stroke, cols, items, gap=8, bg=None):
        rows = (len(items) + cols - 1) // cols
        bw = (w - gap * (cols - 1)) / cols
        bh = (h - gap * (rows - 1)) / rows
        for idx, item in enumerate(items):
            r, c = divmod(idx, cols)
            bx = x + c * (bw + gap)
            by = y + r * (bh + gap)
            if isinstance(item, tuple):
                self.subbox(bx, by, bw, bh, stroke, item[0], sub=item[1], bg=bg)
            else:
                self.subbox(bx, by, bw, bh, stroke, item, bg=bg)

    def edge(self, d, color, label=None, lx=0, ly=0, anchor="middle"):
        self.edges.append((d, color, label, lx, ly, anchor))

    def legend(self, y, items):
        step = (self.w - 76) / len(items)
        for k, (color, label) in enumerate(items):
            lx = 40 + k * step
            self.out.append(
                f'<line class="flow" x1="{lx:.1f}" y1="{y - 4}" x2="{lx + 28:.1f}" y2="{y - 4}" '
                f'stroke="{color}" stroke-width="2.2"/>'
            )
            self.text(lx + 35, y, label, size=11.5, color=self.th["text_mut"])

    def build(self):
        out = list(self.out)
        out.append('<g fill="none" stroke-width="2.2">')
        used_colors = []
        for i, (d, color, *_rest) in enumerate(self.edges):
            out.append(f'<path id="t{i}" class="flow" d="{d}" stroke="{color}" marker-end="url(#a{color[1:]})"/>')
            if color not in used_colors:
                used_colors.append(color)
        out.append("</g>")

        step, dur = 0.38, 1.9
        for i, (d, color, label, lx, ly, anchor) in enumerate(self.edges):
            begin = -(len(self.edges) - i) * step
            out.append(
                f'<circle r="4.5" fill="{color}" stroke="{self.th["dot_ring"]}" stroke-width="1.5">'
                f'<animateMotion dur="{dur}s" begin="{begin:.2f}s" repeatCount="indefinite" rotate="auto">'
                f'<mpath href="#t{i}" xlink:href="#t{i}"/></animateMotion></circle>'
            )
            if label:
                self.text_to(out, lx, ly, label, size=11.5, color=self.th["edge_lbl"], anchor=anchor, italic=True, halo=True)

        markers = "".join(
            f'<marker id="a{c[1:]}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
            f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
            for c in used_colors
        )
        style = (
            ".flow{stroke-dasharray:7 6;animation:flow 0.9s linear infinite}"
            "@keyframes flow{to{stroke-dashoffset:-13}}"
            "@media (prefers-reduced-motion:reduce){.flow{animation:none}}"
        )
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" font-family="{FONT}">'
            f'<title>{escape(self.title)}</title>'
            f'<defs><style>{style}</style>{markers}'
            f'<filter id="sh" x="-10%" y="-10%" width="120%" height="130%">'
            f'<feDropShadow dx="0" dy="2" stdDeviation="2.5" flood-color="#000" flood-opacity="{self.th["shadow_op"]}"/></filter></defs>'
            + "\n".join(out)
            + "</svg>\n"
        )

    def text_to(self, buf, x, y, s, size=11.5, color=None, anchor="middle", italic=True, halo=True):
        c = color or self.th["edge_lbl"]
        extra = ' font-style="italic"' if italic else ""
        if halo:
            extra += f' stroke="{self.th["halo"]}" stroke-width="4" paint-order="stroke" stroke-linejoin="round"'
        buf.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="normal" fill="{c}" '
            f'text-anchor="{anchor}"{extra}>{escape(s)}</text>'
        )
