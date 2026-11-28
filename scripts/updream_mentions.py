"""Adapt existing asset-name prose using exact inputs observed on one Updream node.

Use only after confirming the active editor's native serialization. Call the
site's save tool separately and reopen the editor to verify the rendered chips.
"""
import re
from urllib.parse import urlsplit


MENTION = re.compile(r'@\[([^\]\r\n]+)\]\((https://[^\s()]+)\)')


def bind_legacy_prompt(text, assets):
    """assets maps a unique current input name to its native media URL."""
    def replace(match):
        name = match[1]
        if name not in assets:
            return match[0]  # E.g. the title of a film in the script.
        url = assets[name]
        token = f'@[{name}]({url})'
        if not MENTION.fullmatch(token) or not urlsplit(url).hostname:
            raise ValueError(f'Use the native picker for unsupported name or URL: {name}')
        return token
    return re.sub(r'《([^《》\n]+)》', replace, text)
