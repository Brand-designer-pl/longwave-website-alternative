"""Standardize content disclosures while leaving navigation and calendar controls alone."""
import re

TOGGLE = ('<svg class="faq-toggle" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
          '<path d="M5 12h14"/><path class="faq-toggle-vertical" d="M12 5v14"/></svg>')


def add_disclosure_controls(text):
    def format_summary(match):
        detail, summary, label = match.groups()
        if 'calendar-month' in detail or 'data-disclosure' in detail:
            return match[0]
        if 'brief-topic-card' in detail:
            label = re.split(r'<span class="brief-topic-(?:more|less)"', label, maxsplit=1)[0]
        label = re.sub(r'<svg\b[^>]*>.*?</svg>',
                       lambda icon: '' if any(token in icon[0] for token in
                                              ('faq-toggle', 'brief-topic-toggle', '#i-plus'))
                       else icon[0], label, flags=re.S)
        label = re.sub(r'<span class="answer-toggle"[^>]*></span>', '', label)
        return f'{detail[:-1]} data-disclosure>{summary}{label}{TOGGLE}</summary>'

    return re.sub(r'<main\b[^>]*>.*?</main>', lambda main: re.sub(
        r'(<details\b[^>]*>)(\s*<summary\b[^>]*>)(.*?)</summary>',
        format_summary, main[0], flags=re.S), text, flags=re.S)
